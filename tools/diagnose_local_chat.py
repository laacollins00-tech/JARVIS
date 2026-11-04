"""JARVIS local chat readiness: safe diagnostics, no implicit downloads or changes.

By default only /api/tags and /api/show are queried on the dedicated 127.0.0.1:11435
instance. --probe explicitly runs one non-sensitive, no-tool model request.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def diagnose(root=ROOT, *, probe=False):
    from jarvis.local_ai import configured_backend, local_model_health
    report = local_model_health(root)
    if report["state"] != "ready" or not probe:
        return report
    backend = configured_backend(root)
    if backend is None:
        return {**report, "state": "configuration_unavailable"}
    try:
        response = backend.generate_messages(
            [{"role": "system", "content": "Answer briefly. This is a local connection probe."},
             {"role": "user", "content": "Say hello."}],
            max_tokens=96, timeout=240,
        )
        if (type(response) is not dict
                or type(response.get("text")) is not str or not response["text"].strip()
                or response.get("finish") != "stop"):
            return {**report, "state": "generation_invalid", "generation_tested": True,
                    "next_step": "Model generation did not finish a valid response. Inspect local Ollama logs."}
        return {**report, "state": "generation_responded", "generation_tested": True,
                "next_step": "Local model responded; now validate the browser conversation flow."}
    except TimeoutError:
        return {**report, "state": "generation_timeout", "generation_tested": True,
                "next_step": "CPU inference exceeded 240 seconds. Review model size and context budget."}
    except (OSError, ValueError, KeyError, TypeError, ConnectionError):
        return {**report, "state": "generation_failed", "generation_tested": True,
                "next_step": "Read the dedicated Ollama stderr log; no automatic retry attempted."}


def main(argv=None):
    args = argparse.ArgumentParser(description="JARVIS dedicated local chat diagnosis")
    args.add_argument("--probe", action="store_true",
                      help="Explicitly run one non-sensitive local model generation")
    opts = args.parse_args(argv)
    result = diagnose(probe=opts.probe)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["state"] in (("generation_responded",) if opts.probe else ("ready",)) else 1


if __name__ == "__main__":
    sys.exit(main())
