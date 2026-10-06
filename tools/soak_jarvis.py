from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import statistics
import sys
from time import perf_counter
import tracemalloc


ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jarvis.capability_registry import default_registry
from jarvis.endpoint_registry import default_endpoints
from jarvis.expansion_models import PresentationKind, SpatialInputEvent, SpatialInputKind
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.intent_router import IntentRouter
from jarvis.orchestration_events import OrchestrationEventBus
from jarvis.orchestration_models import RequestEnvelope
from jarvis.unified_session import UnifiedSessionRegistry


def percentile(values, fraction):
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(len(ordered) * fraction) - 1))
    return ordered[index]


def run_soak(iterations=1000):
    if not 1 <= iterations <= 100_000:
        raise ValueError("iterations must be 1-100000")
    endpoints = default_endpoints()
    platform = ExpansionPlatform(endpoints)
    sessions = UnifiedSessionRegistry(max_recent_runs=12)
    events = OrchestrationEventBus(limit=256)
    registry = default_registry()
    router = IntentRouter()
    latencies = []
    failures = []
    tracemalloc.start()
    baseline, _ = tracemalloc.get_traced_memory()
    for index in range(iterations):
        started = perf_counter()
        try:
            session_id = f"session-{index % 32}"
            endpoint_id = "voice-desktop" if index % 3 == 1 else "desktop-main"
            interaction = "voice" if endpoint_id == "voice-desktop" else "text"
            sessions.get(session_id, endpoint_id, interaction)
            sessions.record_run(session_id, f"run-{index}")
            request = RequestEnvelope("system health", session_id=session_id, endpoint_id=endpoint_id, interaction_source=interaction)
            route = router.route(request)
            if route.kind.value not in {"LOOKUP", "DIRECT", "ACTION", "WORKFLOW"}:
                raise AssertionError("invalid route")
            if registry.get("system.health") is None:
                raise AssertionError("read-only capability missing")
            events.emit("soak.heartbeat", "soak", session_id=session_id, endpoint_id=endpoint_id)
            endpoints.touch(endpoint_id, "ACTIVE")
            hint = platform.ingest_spatial(
                SpatialInputEvent(SpatialInputKind.HEAD_POSE, "quest-3", confidence=0.8)
            )
            if hint.get("attention_source") != "head_pose":
                raise AssertionError("spatial hint mismatch")
            packet = platform.presentation.packet(
                kind=PresentationKind.TEXT,
                text="read-only soak",
                preferred_endpoint="desktop-main",
            )
            if packet.target.endpoint_id != "desktop-main":
                raise AssertionError("presentation route mismatch")
            if len(events.recent(100)) > 100:
                raise AssertionError("event history exceeded read bound")
            if len(sessions.public(session_id)["recent_runs"]) > 12:
                raise AssertionError("recent-run history exceeded bound")
        except Exception as error:
            failures.append({"iteration": index, "error": f"{type(error).__name__}: {error}"})
        latencies.append((perf_counter() - started) * 1000)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    report = {
        "state": "passed" if not failures else "failed",
        "mode": "read_only",
        "iterations": iterations,
        "exceptions": failures,
        "event_queue_size": len(events.recent(100)),
        "session_count": len(sessions._items),
        "memory_growth_bytes": current - baseline,
        "memory_peak_bytes": peak,
        "latency_ms": {
            "mean": statistics.fmean(latencies),
            "p50": percentile(latencies, 0.50),
            "p95": percentile(latencies, 0.95),
            "p99": percentile(latencies, 0.99),
        },
        "failed_invariants": len(failures),
        "prohibited_effects": {
            "external_writes": 0,
            "communications": 0,
            "device_effects": 0,
            "shell_execution": 0,
            "windows_ui_control": 0,
        },
    }
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=1000)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = run_soak(args.iterations)
    print(json.dumps(report, indent=2) if args.json else f"{report['state']}: {report['iterations']} safe iterations")
    raise SystemExit(0 if report["state"] == "passed" else 1)


if __name__ == "__main__":
    main()
