"""Read-only aggregate Windows memory profiler for JARVIS test plugins.

Reports no raw process names/IDs/paths or user-specific applications.
Working-set sums can double-count shared pages; private bytes measure
committed memory rather than resident physical memory. Both are diagnostics.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
from pathlib import Path
import sys

CATEGORIES = ("ollama", "jarvis_python", "edge", "other")
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010


class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
        ("PrivateUsage", ctypes.c_size_t),
    ]


def _live_processes():
    """Best-effort Windows process read with no elevation or mutation."""
    if sys.platform != "win32":
        raise RuntimeError("Windows memory profiling is only supported on Windows")

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.QueryFullProcessImageNameW.argtypes = (
        wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
        ctypes.POINTER(wintypes.DWORD))
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    psapi.EnumProcesses.argtypes = (
        ctypes.POINTER(wintypes.DWORD), wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD))
    psapi.EnumProcesses.restype = wintypes.BOOL
    psapi.GetProcessMemoryInfo.argtypes = (
        wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS_EX),
        wintypes.DWORD)
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL

    capacity = 4096
    while True:
        ids = (wintypes.DWORD * capacity)()
        used = wintypes.DWORD()
        if not psapi.EnumProcesses(ids, ctypes.sizeof(ids), ctypes.byref(used)):
            raise OSError("Windows process inventory unavailable")
        if used.value < ctypes.sizeof(ids):
            break
        capacity *= 2
        if capacity > 32768:
            raise ValueError("Windows process inventory exceeds diagnostic limit")
    count = used.value // ctypes.sizeof(wintypes.DWORD)
    for pid in ids[:count]:
        if not pid:
            continue
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION |
                                      PROCESS_VM_READ, False, pid)
        if not handle:
            # Inaccessible system processes are excluded from aggregates.
            yield None
            continue
        try:
            buffer = ctypes.create_unicode_buffer(32768)
            length = wintypes.DWORD(len(buffer))
            if not kernel32.QueryFullProcessImageNameW(
                    handle, 0, buffer, ctypes.byref(length)):
                yield None
                continue
            counters = PROCESS_MEMORY_COUNTERS_EX()
            counters.cb = ctypes.sizeof(counters)
            if not psapi.GetProcessMemoryInfo(
                    handle, ctypes.byref(counters), counters.cb):
                yield None
                continue
            exe = Path(buffer.value).name.lower()
            yield exe, int(counters.WorkingSetSize), int(counters.PrivateUsage)
        finally:
            kernel32.CloseHandle(handle)


def _group(exe):
    if "ollama" in exe or "llama-server" in exe or "llama_server" in exe:
        return "ollama"
    if exe.startswith("python") and exe.endswith(".exe"):
        return "jarvis_python"
    if exe in {"msedge.exe", "msedgewebview2.exe"}:
        return "edge"
    return "other"


def summarize_processes(processes):
    """Sanitize per-process observations to four public, fixed categories."""
    summary = {name: {"process_count": 0, "working_set_gib": 0,
                      "private_commit_gib": 0} for name in CATEGORIES}
    totals = {name: [0, 0] for name in CATEGORIES}
    inaccessible = 0
    for record in processes:
        if record is None:
            inaccessible += 1
            continue
        if (type(record) not in (list, tuple) or len(record) != 3
                or type(record[0]) is not str
                or any(type(v) is not int or v < 0 for v in record[1:])):
            raise ValueError("Invalid local memory sample")
        exe, working_set, private_commit = record
        cat = _group(exe)
        summary[cat]["process_count"] += 1
        totals[cat][0] += working_set
        totals[cat][1] += private_commit
    for cat in CATEGORIES:
        summary[cat]["working_set_gib"] = round(totals[cat][0] / 1024**3, 3)
        summary[cat]["private_commit_gib"] = round(totals[cat][1] / 1024**3, 3)
    return {
        "categories": summary,
        "inaccessible_process_count": inaccessible,
        "process_names_uploaded": False,
        "process_ids_uploaded": False,
        "limitations": "Working sets may double-count shared pages; private commit is not physical RAM.",
    }


def memory_breakdown(*, provider=_live_processes):
    return summarize_processes(provider())
