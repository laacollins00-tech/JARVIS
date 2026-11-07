"""Built-in no-tool tests. All prompts are fixed, synthetic and non-sensitive."""
from dataclasses import dataclass
import ctypes
from pathlib import Path
import sys
from time import monotonic, sleep

from jarvis.local_ai import configured_backend, local_model_health, local_request
from .memory_profile import memory_breakdown as profile_process_memory
from jarvis.local_model_identity import MODEL
from jarvis import streaming_preview

stream_model = streaming_preview.stream_model
# Current main uses a literal 5m; PR #13 proposes a named 30m setting.
STREAMING_KEEP_ALIVE = getattr(streaming_preview, "STREAMING_KEEP_ALIVE", "5m")

EIGHT_MINUTES = 480
PROMPTS = (
    ("initial", "In a fictional classroom, describe the purpose of a car alternator in about 45 words."),
    ("immediate", "In a fictional classroom, explain a starter motor in about 45 words."),
    ("after_idle", "In a fictional classroom, explain a clutch mechanism in about 45 words."),
)
SYSTEM = "Answer short fictional mechanical-education questions. No tools, actions or personal data."


class Cancelled(Exception):
    """A local operator stop or test deadline interrupted the test."""


@dataclass
class TestContext:
    root: Path
    stopped: object
    report: object = print
    clock: object = monotonic
    pause: object = sleep

    def guard(self):
        if self.stopped():
            raise Cancelled()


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


def memory_snapshot():
    if sys.platform != "win32":
        return {"available": False}
    status = MemoryStatus()
    status.dwLength = ctypes.sizeof(MemoryStatus)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return {"available": False}
    return {"available": True, "load_percent": int(status.dwMemoryLoad),
            "free_gib": round(status.ullAvailPhys / 1024**3, 2),
            "total_gib": round(status.ullTotalPhys / 1024**3, 2)}


def resident_state(request=local_request):
    result = request("/api/ps", timeout=5)
    if type(result) is not dict or type(result.get("models")) is not list:
        raise ValueError("Invalid local model inventory")
    matches = [m for m in result["models"] if type(m) is dict and m.get("name") == MODEL]
    if len(matches) > 1:
        raise ValueError("Duplicate models in local inventory")
    if not matches:
        return {"loaded": False}, None
    model = matches[0]
    if type(model.get("digest")) is not str:
        raise ValueError("Missing model digest")
    expiry = model.get("expires_at")
    if expiry is not None and type(expiry) is not str:
        raise ValueError("Invalid model expiry")
    return {"loaded": True,
            "expires_at": expiry,
            "size_gib": round(model["size"] / 1024**3, 2)
            if type(model.get("size")) is int and model["size"] >= 0 else None}, model["digest"]


def environment_health(ctx):
    ctx.guard()
    health = local_model_health(ctx.root)
    ctx.guard()
    # Return only deliberately whitelisted operational fields.
    return {"model_state": health.get("state", "unknown"),
            "pinned_model": MODEL,
            "ram": memory_snapshot()}


def memory_breakdown(ctx):
    """Read-only categorized memory usage; no individual process names uploaded."""
    ctx.guard()
    return {"ram": memory_snapshot(), "processes": profile_process_memory()}


def _safe_memory_profile():
    """Optional per-phase diagnostic; never fail inference because a process is hidden."""
    try:
        return profile_process_memory()
    except (RuntimeError, OSError, ValueError):
        return {"available": False}


def _generate(ctx, backend, label, prompt):
    ctx.guard()
    start = ctx.clock()
    first = [None]

    def on_chunk(fragment):
        ctx.guard()
        if fragment and first[0] is None:
            first[0] = ctx.clock()

    result = stream_model(backend, [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt},
    ], on_chunk, ctx.stopped, max_tokens=128, timeout=240)
    end = ctx.clock()
    ctx.guard()
    if first[0] is None or result.get("finish") != "stop":
        raise ValueError("No completed local generation")
    # Never persist, upload or display the model's generated text.
    return {"step": label, "first_text_s": round(first[0] - start, 3),
            "total_s": round(end - start, 3),
            "output_tokens": result.get("output_tokens")}


def run_residency(ctx, *, backend=None, inventory=resident_state,
                  generate=_generate, idle_seconds=EIGHT_MINUTES):
    if idle_seconds != EIGHT_MINUTES:
        raise ValueError("Fixed residency test interval required")
    ctx.guard()
    if backend is None:
        backend = configured_backend(ctx.root)
    if backend is None:
        raise ValueError("Pinned local model not configured")
    backend.verify()
    ctx.guard()
    report = {"model": MODEL, "stream_keep_alive": STREAMING_KEEP_ALIVE,
              "idle_s": EIGHT_MINUTES, "memory_before": memory_snapshot(),
              "process_memory_before": _safe_memory_profile()}
    ctx.report("First synthetic generation")
    report["initial"] = generate(ctx, backend, *PROMPTS[0])
    ctx.report("Second synthetic generation")
    report["immediate"] = generate(ctx, backend, *PROMPTS[1])
    before, digest = inventory()
    if before["loaded"] and digest != backend.expected_digest:
        raise ValueError("Loaded model digest differs from pinned digest")
    report["resident_before_idle"] = before
    report["memory_before_idle"] = memory_snapshot()
    report["process_memory_before_idle"] = _safe_memory_profile()
    ctx.report("Checking residency after eight idle minutes")
    deadline = ctx.clock() + EIGHT_MINUTES
    while ctx.clock() < deadline:
        ctx.guard()
        ctx.pause(min(1, max(0, deadline - ctx.clock())))
    ctx.guard()
    after, digest = inventory()  # Check BEFORE a third model call can reload it.
    if after["loaded"] and digest != backend.expected_digest:
        raise ValueError("Loaded model digest differs from pinned digest")
    report["resident_after_idle"] = after
    report["memory_after_idle"] = memory_snapshot()
    report["process_memory_after_idle"] = _safe_memory_profile()
    ctx.report("Third synthetic generation")
    report["after_idle"] = generate(ctx, backend, *PROMPTS[2])
    report["memory_after_final"] = memory_snapshot()
    report["process_memory_after_final"] = _safe_memory_profile()
    report["model_stayed_loaded"] = after["loaded"]
    return report


def model_residency(ctx):
    return run_residency(ctx)
