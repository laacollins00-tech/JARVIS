"""Development-only, governed exclusive creation of a *new* text artifact.

Unlike the retired UIA Save As implementation, this writer itself owns the
filesystem operation. It cannot rely on another app honoring a UIA field.

The trusted host fixes the exact absolute directory, basename and bytes,
then requires a one-use, short-lived permit. It NEVER overwrites files and
does not accept instructions from models, GitHub issues or other apps.

Limitations: Windows/POSIX same-user directory races and compromised
processes are NOT confined by this preview. Do not treat these in-memory
grants as authenticated Windows-principal permissions or full sandboxing.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest
import os
from pathlib import Path
import secrets
import stat
from threading import RLock
from time import monotonic

from .file_save_verification import ApprovedFileSaveEvidence, SaveEvidenceError, _junction


@dataclass(frozen=True)
class FileCreationRequest:
    """Exact host-selected scope; validation is free of filesystem effects."""

    directory: Path
    filename: str
    contents: bytes

    def __post_init__(self):
        # Share the same bounded filename/extension and content validation
        # as the independently maintained disk verification contract.
        ApprovedFileSaveEvidence(self.directory, self.filename, self.contents)

    def fingerprint(self):
        payload = (
            str(self.directory).encode("utf-8") + b"\0"
            + self.filename.encode("utf-8") + b"\0"
            + len(self.contents).to_bytes(8, "big")
            + sha256(self.contents).digest()
        )
        return sha256(payload).digest()


@dataclass(frozen=True)
class FileCreationPermit:
    """Opaque one-use token. A model cannot mint one from this structure."""
    token: str


class FileCreationAuthority:
    """One process-local operator and one outstanding exact-scope permit."""

    MAX_LIFETIME = 30

    def __init__(self, *, clock=monotonic):
        if not callable(clock):
            raise TypeError("clock required")
        self._clock = clock
        self._lock = RLock()
        self._owner_digest = None
        self._record = None
        self._stopped = False

    def enroll_operator(self):
        with self._lock:
            if self._owner_digest is not None or self._stopped:
                raise PermissionError("owner already enrolled or stopped")
            secret = secrets.token_urlsafe(48)
            self._owner_digest = sha256(secret.encode()).digest()
            return secret

    def issue(self, secret, request, *, lifetime=15):
        with self._lock:
            if self._stopped or self._owner_digest is None:
                raise PermissionError("authority not active")
            if not isinstance(secret, str) or not compare_digest(
                sha256(secret.encode()).digest(), self._owner_digest
            ):
                raise PermissionError("trusted local operator required")
            if not isinstance(request, FileCreationRequest):
                raise TypeError("fixed file-creation request required")
            if type(lifetime) not in (int, float) or not 0 < lifetime <= self.MAX_LIFETIME:
                raise ValueError("permit lifetime outside bounds")
            if self._record is not None:
                raise PermissionError("outstanding permit must be consumed or revoked")
            token = secrets.token_urlsafe(32)
            self._record = (
                sha256(token.encode()).digest(),
                request.fingerprint(),
                self._clock() + lifetime,
            )
            return FileCreationPermit(token)

    def consume(self, permit, request):
        """Consume before any effect; expired/replayed/changed scope fails."""
        with self._lock:
            if self._stopped or not isinstance(request, FileCreationRequest):
                return False
            recorded = self._record
            self._record = None
            if recorded is None or not isinstance(permit, FileCreationPermit):
                return False
            if not isinstance(permit.token, str):
                return False
            token_digest, scope_digest, expiry = recorded
            return (
                self._clock() < expiry
                and compare_digest(token_digest, sha256(permit.token.encode()).digest())
                and compare_digest(scope_digest, request.fingerprint())
            )

    def stop(self):
        with self._lock:
            self._stopped = True
            self._record = None

    @property
    def stopped(self):
        with self._lock:
            return self._stopped


def _unlinked_directory_chain(directory):
    """Reject a linked/junction ancestor without resolving any target path."""
    item = directory
    try:
        while True:
            if item.is_symlink() or _junction(item):
                return False
            if item == item.parent:
                return True
            item = item.parent
    except OSError:
        return False


class GovernedExclusiveFileWriter:
    """Single creation attempt; exact-size byte readback or uncertain result."""

    def __init__(self, authority):
        if not isinstance(authority, FileCreationAuthority):
            raise TypeError("file creation authority required")
        self.authority = authority

    def create(self, request, permit):
        if not isinstance(request, FileCreationRequest):
            raise TypeError("file creation request required")
        if not self.authority.consume(permit, request):
            return {"state": "blocked_authorization", "file_created": False,
                    "production_ready": False}
        if self.authority.stopped:
            return {"state": "cancelled", "file_created": False,
                    "production_ready": False}
        if not _unlinked_directory_chain(request.directory):
            return {"state": "blocked_directory", "file_created": False,
                    "production_ready": False}
        evidence = ApprovedFileSaveEvidence(
            request.directory, request.filename, request.contents,
        )
        try:
            evidence.arm()
        except (OSError, ValueError, SaveEvidenceError):
            return {"state": "blocked_scope", "file_created": False,
                    "production_ready": False}
        if not evidence.ready_to_save() or self.authority.stopped:
            return {"state": "blocked_scope", "file_created": False,
                    "production_ready": False}

        # O_EXCL | O_CREAT makes an existing target fail atomically,
        # including a link inserted by another process before open.
        # No delete/retry/rename ever occurs. This is not a filesystem sandbox.
        target = evidence._target
        flags = (os.O_WRONLY | os.O_CREAT | os.O_EXCL
                 | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0))
        created = False
        descriptor = None
        close_failed = False
        try:
            descriptor = os.open(target, flags, 0o600)
            created = True
            metadata = os.fstat(descriptor)
            if not stat.S_ISREG(metadata.st_mode):
                raise OSError("not a regular file")
            view = memoryview(request.contents)
            while view:
                written = os.write(descriptor, view)
                if written <= 0:
                    raise OSError("short or failed file write")
                view = view[written:]
            os.fsync(descriptor)
        except FileExistsError:
            return {"state": "blocked_existing_target", "file_created": False,
                    "production_ready": False}
        except OSError:
            return {"state": "uncertain", "file_created": created,
                    "production_ready": False}
        finally:
            if descriptor is not None:
                try:
                    os.close(descriptor)
                except OSError:
                    # Do not claim successful creation when the OS cannot
                    # confirm the newly written handle was closed cleanly.
                    close_failed = True
        if close_failed:
            return {"state": "uncertain", "file_created": created,
                    "production_ready": False}

        # Effect already happened. Never rollback, overwrite or retry if the
        # user cancels or verification fails: preserve evidence for inspection.
        if self.authority.stopped:
            return {"state": "uncertain", "file_created": True,
                    "production_ready": False}
        verification = evidence.verify()
        return {
            "state": "verified" if verification["state"] == "verified" else "uncertain",
            "file_created": True,
            "bytes": verification.get("bytes"),
            "independent_disk_readback": verification["independent_disk_readback"],
            "production_ready": False,
        }
