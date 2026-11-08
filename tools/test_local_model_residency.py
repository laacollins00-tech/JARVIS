"""One-click, opt-in residence/latency test on the operator's own Windows PC.

Three fixed fictional prompts over the same pinned local, no-tool streaming
transport as JARVIS Communications. Does not store generated text or access
chat history, user files, private memory or governed commands.
"""
from __future__ import annotations

import argparse
import ctypes
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from time import monotonic, sleep

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.local_ai import configured_backend, local_request
from jarvis.local_model_identity import MODEL
from jarvis.streaming_preview import stream_model, STREAMING_KEEP_ALIVE

IDLE_SECONDS = 480
MESSAGES = (
    ("initial", "For a fictional training example, explain a car starter motor in 40 words."),
    ("immediate", "For a fictional training example, explain an alternator in 40 words."),
    ("after_idle", "For a fictional training example, explain a clutch in 40 words."),
)
SYSTEM = ("You are a local, text-only benchmark. Respond briefly to the "
          "fictional public training prompt. No tools, private data, or actions.")


class MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def windows_memory():
    """System-wide memory availability, not the model's process allocation."""
    if sys.platform != "win32":
        return {"available": False}
    try:
        status = MemoryStatus()
        status.dwLength = ctypes.sizeof(MemoryStatus)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return {"available": False}
        return {"available": True, "memory_load_percent": int(status.dwMemoryLoad),
                "available_ram_gb": round(status.ullAvailPhys / (1024 ** 3), 2),
                "total_ram_gb": round(status.ullTotalPhys / (1024 ** 3), 2)}
    except (OSError, AttributeError, ValueError):
        return {"available": False}


def model_status(*, request=local_request):
    """Read-only Ollama resident-model inventory; do not change keep-alive."""
    data = request("/api/ps", timeout=5)
    if type(data) is not dict or type(data.get("models")) is not list:
        raise ValueError("Unexpected local loaded-model inventory")
    matches = [item for item in data["models"] if type(item) is dict
               and item.get("name") == MODEL]
    if len(matches) > 1:
        raise ValueError("Duplicate pinned model in resident inventory")
    if not matches:
        return {"loaded": False}
    item = matches[0]
    expires = item.get("expires_at")
    if expires is not None and type(expires) is not str:
        raise ValueError("Invalid loaded-model expiration")
    if type(item.get("digest")) is not str:
        raise ValueError("Invalid loaded-model digest")
    return {"loaded": True, "digest": item["digest"],
            "expires_at": expires,
            "size_ram_gb": round(item.get("size", 0) / (1024 ** 3), 2)
            if type(item.get("size")) is int and item.get("size") >= 0 else None}


def timed_generation(backend, name, question, *, model_stream=stream_model,
                     clock=monotonic):
    begin = clock()
    first = None
    def on_chunk(text):
        nonlocal first
        if text and first is None:
            first = clock()
    result = model_stream(
        backend, [{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": question}],
        on_chunk, lambda: False, max_tokens=128, timeout=240,
    )
    done = clock()
    if first is None or result.get("finish") != "stop":
        raise ValueError("No completed visible response")
    return {"step": name, "first_text_seconds": round(first - begin, 3),
            "total_seconds": round(done - begin, 3),
            "output_tokens": result.get("output_tokens")}


def run_residency(*, backend, status_fn=model_status,
                  memory_fn=windows_memory, generation=timed_generation,
                  sleeping=sleep, idle_seconds=IDLE_SECONDS,
                  progress=print):
    if idle_seconds != IDLE_SECONDS:
        raise ValueError("This test uses the fixed 8-minute interval")
    backend.verify()  # Verify exact pinned digest and no remote model.
    report = {
        "test": "JARVIS local model residency",
        "version": 1,
        "model": MODEL,
        "requested_keep_alive": STREAMING_KEEP_ALIVE,
        "idle_seconds": idle_seconds,
        "production_qualified": False,
        "private_data_used": False,
        "tools_executed": False,
        "generated_text_saved": False,
        "memory_before": memory_fn(),
    }
    progress("Running initial local generation...")
    initial = generation(backend, *MESSAGES[0])
    progress("Running immediate second generation...")
    immediate = generation(backend, *MESSAGES[1])
    after_initial = status_fn()
    if after_initial["loaded"] and after_initial.get("digest") != backend.expected_digest:
        raise ValueError("Loaded model differs from the pinned digest")
    report.update({"initial": initial, "immediate": immediate,
                   "model_after_generations": {
                       k: v for k, v in after_initial.items() if k != "digest"},
                   "memory_after_generations": memory_fn()})
    progress("No model calls for 8 minutes. Keep the laptop awake.")
    sleeping(idle_seconds)
    after_idle = status_fn()  # Read-only inventory before waking the model.
    if after_idle["loaded"] and after_idle.get("digest") != backend.expected_digest:
        raise ValueError("Loaded model differs from the pinned digest")
    report.update({"model_after_8min_idle": {
                       k: v for k, v in after_idle.items() if k != "digest"},
                   "memory_after_idle": memory_fn()})
    progress("Running post-idle generation...")
    after_wait = generation(backend, *MESSAGES[2])
    report["after_idle"] = after_wait
    report["memory_after_final"] = memory_fn()
    report["model_resident_after_8min"] = after_idle["loaded"]
    report["finding"] = (
        "Model remained listed in Ollama after 8 idle minutes."
        if after_idle["loaded"] else
        "Model was not listed after 8 idle minutes. Possible eviction or unload."
    )
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="JARVIS opt-in local model residency test")
    parser.add_argument("--run", action="store_true",
                        help="Explicitly run three fictional prompts with an 8-minute idle gap")
    args = parser.parse_args(argv)
    if not args.run:
        print("No model calls made. Use --run only on the JARVIS Windows PC.")
        return 0
    backend = configured_backend(ROOT)
    if backend is None:
        print("Test aborted: pinned local model is not configured.")
        return 1
    try:
        result = run_residency(backend=backend)
    except (OSError, TimeoutError, ValueError, KeyError, TypeError) as exc:
        print("Test did not complete:", type(exc).__name__,
              "(no automatic retries, downloads, or model changes)")
        return 1
    target = ROOT / ".runtime" / "residency-test.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("\n=== JARVIS LOCAL RESIDENCY REPORT ===")
    print(json.dumps(result, indent=2))
    print("\nReport saved locally to .runtime\\residency-test.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
