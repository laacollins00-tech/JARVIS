"""Independent, read-only verification of an approved UI Save As result.

This does NOT click a dialog, write files, grant filesystem access, or claim
which application produced the bytes. Call `arm` BEFORE an explicitly
authorized UI save and `verify` afterwards. A filename/parent switch, an
existing file, a link/junction, a mismatched value, or an unstable read blocks
success. The caller decides which directory/filename the operator approved.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import re
import stat


class SaveEvidenceError(RuntimeError):
    """A saved file was not independently verifiable."""


_FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}\.((?:txt)|(?:md))\Z")


def _junction(path):
    checker = getattr(path, "is_junction", None)
    return bool(callable(checker) and checker())


@dataclass
class ApprovedFileSaveEvidence:
    """A single-use, same-directory, no-overwrite file verification contract."""

    directory: Path
    filename: str
    expected_bytes: bytes
    MAX_BYTES = 16384

    def __post_init__(self):
        if not isinstance(self.directory, Path):
            raise TypeError("trusted directory must be a Path")
        if not self.directory.is_absolute():
            raise ValueError("approved save directory must be absolute")
        if not isinstance(self.filename, str) or not _FILENAME.fullmatch(self.filename):
            raise ValueError("bounded .txt/.md basename required")
        if self.filename in (".", "..") or ".." in self.filename:
            raise ValueError("path traversal and ambiguous filenames are forbidden")
        stem = self.filename.split(".", 1)[0].casefold()
        if stem in {"con", "prn", "aux", "nul"} or (
            len(stem) == 4 and stem[:3] in {"com", "lpt"} and stem[3] in "123456789"
        ):
            raise ValueError("Windows reserved device names are forbidden")
        if not isinstance(self.expected_bytes, bytes) or (
            not 1 <= len(self.expected_bytes) <= self.MAX_BYTES
        ):
            raise ValueError("1-16384 expected bytes required")
        self._armed = False
        self._consumed = False
        self._root = None
        self._root_identity = None
        self._target = None

    def arm(self):
        """Prepare pre-save evidence. No file or directory creation occurs."""
        if self._armed or self._consumed:
            raise SaveEvidenceError("cannot arm same save contract twice")
        root = self.directory
        if root.is_symlink() or _junction(root) or not root.is_dir():
            raise SaveEvidenceError("approved save directory unavailable or linked")
        resolved = root.resolve(strict=True)
        if not resolved.is_dir() or resolved.is_symlink() or _junction(resolved):
            raise SaveEvidenceError("unsafe resolved save directory")
        target = resolved / self.filename
        if target.exists() or target.is_symlink() or _junction(target):
            raise SaveEvidenceError("approved target already exists")
        root_stat = resolved.stat()
        if not stat.S_ISDIR(root_stat.st_mode):
            raise SaveEvidenceError("approved root is not a directory")
        self._root = resolved
        self._root_identity = (root_stat.st_dev, root_stat.st_ino)
        self._target = target
        self._armed = True
        return {"state": "armed", "target_preexisting": False}

    def ready_to_save(self):
        """Conservatively recheck no-overwrite scope immediately before UI save.

        This is NOT an atomic lock; only an app with verified exclusive
        creation can eliminate all same-user filesystem races.
        """
        if not self._armed or self._consumed:
            return False
        try:
            if self.directory.is_symlink() or _junction(self.directory):
                return False
            if self.directory.resolve(strict=True) != self._root:
                return False
            root_stat = self._root.stat()
            if not stat.S_ISDIR(root_stat.st_mode) or (
                root_stat.st_dev, root_stat.st_ino
            ) != self._root_identity:
                return False
            target = self._target
            if target.exists() or target.is_symlink() or _junction(target):
                return False
            return True
        except (OSError, ValueError):
            return False

    def verify(self):
        """Return bounded status. Consumes contract even when verification fails."""
        if not self._armed or self._consumed:
            raise SaveEvidenceError("save contract not armed or already consumed")
        self._consumed = True
        try:
            if self.directory.resolve(strict=True) != self._root:
                raise SaveEvidenceError("save parent path changed")
            if self.directory.is_symlink() or _junction(self.directory):
                raise SaveEvidenceError("save directory redirected")
            directory_stat = self._root.stat()
            if (directory_stat.st_dev, directory_stat.st_ino) != self._root_identity:
                raise SaveEvidenceError("save parent identity changed")
            target = self._target
            if target.is_symlink() or _junction(target):
                raise SaveEvidenceError("save target linked or reparse-pointed")
            flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            descriptor = os.open(target, flags)
            try:
                before = os.fstat(descriptor)
                if (not stat.S_ISREG(before.st_mode)
                        or before.st_size != len(self.expected_bytes)
                        or before.st_nlink != 1):
                    raise SaveEvidenceError("file type, length or link count invalid")
                with os.fdopen(os.dup(descriptor), "rb", closefd=True) as stream:
                    observed = stream.read(self.MAX_BYTES + 1)
                after = os.fstat(descriptor)
            finally:
                os.close(descriptor)
            path_stat = target.stat()
            identity = lambda st: (
                st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns
            )
            if identity(before) != identity(after) or identity(after) != identity(path_stat):
                raise SaveEvidenceError("file changed while verification occurred")
            if not stat.S_ISREG(path_stat.st_mode) or target.is_symlink():
                raise SaveEvidenceError("not a stable regular file")
            if sha256(observed).digest() != sha256(self.expected_bytes).digest():
                raise SaveEvidenceError("file bytes do not match approved content")
            return {"state": "verified", "bytes": len(observed),
                    "independent_disk_readback": True}
        except (OSError, SaveEvidenceError, ValueError):
            return {"state": "unverified", "independent_disk_readback": False}
