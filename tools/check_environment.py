"""M01 compatibility checks; no application or external services are started."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import sqlite3
import sys
import uuid


def main():
    root = Path(__file__).resolve().parents[1]
    if sys.version_info[:2] != (3, 13):
        raise RuntimeError("This baseline is qualified only on Python 3.13")
    sources = root / "docs" / "blueprint"
    matches = re.findall(r"^\| ([^|]+\.md) \| \d+ \| ([0-9a-f]{64}) \|$",
                         (sources / "SOURCE_INDEX.md").read_text(encoding="utf-8"), re.M)
    if len(matches) != 24:
        raise RuntimeError("Expected 24 indexed source documents")
    for name, digest in matches:
        if hashlib.sha256((sources / name).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"Imported source changed: {name}")
    temporary = root / ".runtime" / ("baseline-" + uuid.uuid4().hex)
    temporary.mkdir(parents=True)
    try:
        db = temporary / "probe.sqlite3"
        connection = sqlite3.connect(db)
        try:
            connection.execute("CREATE TABLE probe (id TEXT PRIMARY KEY, value TEXT NOT NULL)")
            with connection:
                connection.execute("INSERT INTO probe VALUES (?, ?)", ("stable-id", "committed"))
            connection.execute("UPDATE probe SET value = 'uncommitted'")
            connection.rollback()
        finally:
            connection.close()
        connection = sqlite3.connect(db)
        try:
            if connection.execute("SELECT id, value FROM probe").fetchall() != [("stable-id", "committed")]:
                raise RuntimeError("Persistence/rollback check failed")
            try:
                connection.execute("INSERT INTO probe VALUES ('stable-id', 'duplicate')")
            except sqlite3.IntegrityError:
                connection.rollback()
            else:
                raise RuntimeError("Unique identity constraint failed")
            if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise RuntimeError("SQLite integrity check failed")
        finally:
            connection.close()
    finally:
        shutil.rmtree(temporary)
    memory = None
    if os.name == "nt":
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (name, ctypes.c_ulonglong) for name in
                ("total_physical", "available_physical", "total_page", "available_page",
                 "total_virtual", "available_virtual", "extended")]
        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            memory = status.total_physical
    print(json.dumps({
        "python": platform.python_version(), "executable": sys.executable,
        "os": platform.platform(), "architecture": platform.machine(),
        "logical_processors": os.cpu_count(), "physical_memory_bytes": memory,
        "disk_free_bytes": shutil.disk_usage(root).free,
        "sqlite": sqlite3.sqlite_version, "isolated_environment": sys.prefix != sys.base_prefix,
        "checks": {"source_hashes": len(matches), "sqlite_reopen": "passed",
                   "transaction_rollback": "passed", "unique_identity": "passed",
                   "database_integrity": "passed"},
        "limitations": "Compatibility evidence only; no application, auth, AI or authority implementation."
    }, indent=2))


if __name__ == "__main__":
    main()
