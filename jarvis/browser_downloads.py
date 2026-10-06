from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class DownloadCandidate:
    source_url: str
    filename: str
    content_type: str | None
    size: int | None


class DownloadStager:
    """Stage downloaded bytes for the existing artifact workflow."""

    def __init__(self, staging_root, *, max_bytes=50 * 1024 * 1024):
        self.staging_root = Path(staging_root).resolve()
        self.max_bytes = int(max_bytes)
        self.staging_root.mkdir(parents=True, exist_ok=True)

    def _safe_name(self, filename):
        name = Path(str(filename)).name
        if not name:
            raise ValueError("filename required")
        if name in {".", ".."}:
            raise ValueError("invalid filename")
        return name

    def stage(self, candidate: DownloadCandidate, data: bytes):
        if not isinstance(data, bytes):
            raise TypeError("download data must be bytes")
        if len(data) > self.max_bytes:
            raise ValueError("download exceeds size limit")

        filename = self._safe_name(candidate.filename)
        digest = hashlib.sha256(data).hexdigest()
        final_name = f"{digest[:16]}-{filename}"
        destination = (self.staging_root / final_name).resolve()
        if destination.parent != self.staging_root:
            raise ValueError("invalid download path")

        fd, temporary = tempfile.mkstemp(
            dir=self.staging_root,
            prefix=".download-",
            suffix=".tmp",
        )
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, destination)
        except Exception:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise

        return {
            "state": "staged",
            "path": str(destination),
            "filename": filename,
            "sha256": digest,
            "bytes": len(data),
            "source_url": candidate.source_url,
            "content_type": candidate.content_type,
        }
