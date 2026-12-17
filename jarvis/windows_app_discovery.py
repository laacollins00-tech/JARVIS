"""Read-only Windows application discovery; candidates never imply authority.

Only registered App Paths executable defaults and an explicitly requested
foreground image are considered. No shortcut/command execution, installation
changes, network paths, shell expansion or automatic enrollment.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import re


@dataclass(frozen=True)
class ApplicationCandidate:
    name: str
    executable: Path
    source: str


def _local_executable(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 32767:
        return None
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        value = value[1:-1]
    # App Paths defaults should contain only an absolute local image, no args.
    if not re.match(r"^[A-Za-z]:[\\/]", value) or any(c in value for c in '\x00\r\n"'):
        return None
    try:
        image = Path(value).resolve(strict=True)
        if not re.match(r"^[A-Za-z]:[\\/]", str(image)):
            return None
        if image.suffix.casefold() != ".exe" or not image.is_file():
            return None
        return image
    except (OSError, ValueError, RuntimeError):
        return None


def normalize_candidates(rows, *, resolve=_local_executable):
    """Validate untrusted registry rows; deduplicate by executable identity."""
    found = {}
    for name, value, source in rows:
        if not isinstance(name, str) or not 1 <= len(name) <= 160:
            continue
        image = resolve(value)
        if not isinstance(image, Path):
            continue
        key = str(image).casefold()
        found.setdefault(key, ApplicationCandidate(name, image, source))
    return tuple(sorted(found.values(), key=lambda item: (item.name.casefold(), str(item.executable).casefold())))


def discover_registered_apps():
    """Enumerate HKCU/HKLM App Paths in both registry views; no enrollment."""
    if os.name != "nt":
        raise RuntimeError("Windows registry discovery requires Windows")
    import winreg
    rows = []
    root_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"
    for source, hive in (("user", winreg.HKEY_CURRENT_USER), ("machine", winreg.HKEY_LOCAL_MACHINE)):
        for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
            access = winreg.KEY_READ | view
            try:
                with winreg.OpenKey(hive, root_path, 0, access) as root:
                    count = min(winreg.QueryInfoKey(root)[0], 4096)
                    for index in range(count):
                        try:
                            name = winreg.EnumKey(root, index)
                            with winreg.OpenKey(root, name, 0, access) as entry:
                                value, kind = winreg.QueryValueEx(entry, "")
                            if kind == winreg.REG_EXPAND_SZ:
                                value = winreg.ExpandEnvironmentStrings(value)
                            elif kind != winreg.REG_SZ:
                                continue
                            rows.append((name, value, source))
                        except OSError:
                            continue
            except OSError:
                continue
    return normalize_candidates(rows)
