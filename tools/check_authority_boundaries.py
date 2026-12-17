from __future__ import annotations

import ast
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
FILES = (
    "jarvis/semantic_response_contract.py",
    "jarvis/response_assembler.py",
    "jarvis/intelligence.py",
    "jarvis/capability_adapters.py",
    "jarvis/capability_registry.py",
    "jarvis/computer_interaction.py",
    "jarvis/computer_operator.py",
    "jarvis/app_agent.py",
    "jarvis/app_proposer.py",
    "jarvis/windows_app_discovery.py",
    "jarvis/uia_app_driver.py",
    "jarvis/device_service.py",
    "jarvis/endpoint_auth.py",
    "jarvis/endpoint_protocol.py",
    "jarvis/endpoint_transport.py",
    "jarvis/execution_engine.py",
    "jarvis/expansion_platform.py",
    "jarvis/orchestrator.py",
    "jarvis/presentation_router.py",
    "jarvis/quest_endpoint.py",
    "jarvis/spatial_input.py",
    "jarvis/state_sync.py",
    "jarvis/unified_jarvis.py",
    "jarvis/screen_perception.py",
    "jarvis/screen_observation_provider.py",
    "jarvis/windows_computer_driver.py",
    "jarvis/browser_policy.py",
    "jarvis/browser_service.py",
    "jarvis/browser_downloads.py",
    "jarvis/autonomous_workflows.py",
    "jarvis/workflow_checkpoint.py",
    "jarvis/workflow_resume.py",
    "jarvis/workflow_supervisor.py",
    "jarvis/context_records.py",
    "jarvis/context_ranker.py",
    "jarvis/context_budget.py",
    "jarvis/context_provenance.py",
    "jarvis/context_maturation.py",
    "jarvis/project_context.py",
    "jarvis/context_references.py",
    "jarvis/memory_context_bridge.py",
    "jarvis/context_assembler.py",
    "jarvis/proactive_models.py",
    "jarvis/proactive_queue.py",
    "jarvis/background_runs.py",
    "jarvis/notification_router.py",
    "jarvis/proactive_supervisor.py",
    "jarvis/monitor_registry.py",
    "jarvis/background_supervisor.py",
    "jarvis/scheduler.py",
    "jarvis/device_effects.py",
    "jarvis/device_authority.py",
    "jarvis/device_control.py",
    "jarvis/device_receipts.py",
    "jarvis/device_reconciliation.py",
    "jarvis/device_capabilities.py",
    "jarvis/device_observation.py",
    "jarvis/device_provider_lifecycle.py",
    "jarvis/device_state_cache.py",
    "jarvis/device_groups.py",
    "jarvis/device_group_control.py",
    "jarvis/smart_home_models.py",
    "jarvis/smart_home_bridge.py",
    "jarvis/perception_models.py",
    "jarvis/perception_pipeline.py",
    "jarvis/perception_fusion.py",
    "jarvis/spatial_scene.py",
    "jarvis/perception_privacy.py",
    "jarvis/camera_registry.py",
    "jarvis/visual_context.py",
    "jarvis/perception_session.py",
    "jarvis/perception_service.py",
)


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def inspect_file(path):
    violations = []
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    parents = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = dotted(node.func)
        if name in {"eval", "exec", "os.system"}:
            violations.append((node.lineno, f"forbidden call: {name}"))
        if name.startswith("subprocess."):
            shell_true = any(
                keyword.arg == "shell"
                and isinstance(keyword.value, ast.Constant)
                and keyword.value.value is True
                for keyword in node.keywords
            )
            if shell_true:
                violations.append((node.lineno, "subprocess shell=True"))
        if name.endswith("._put") and node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == "confirmation":
            violations.append((node.lineno, "direct confirmation-state mutation"))
        if name.endswith(".execute"):
            current = parents.get(node)
            function_name = ""
            while current is not None:
                if isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    function_name = current.name
                    break
                current = parents.get(current)
            if path.name == "spatial_input.py" or any(word in function_name.lower() for word in ("gaze", "gesture", "hint")):
                violations.append((node.lineno, "spatial input directly executes an effect"))
        for keyword in node.keywords:
            if keyword.arg == "authorized" and isinstance(keyword.value, ast.Constant) and keyword.value.value is True:
                violations.append((node.lineno, "caller-supplied authorized=True"))
    return violations


def check():
    results = []
    for relative in FILES:
        path = ROOT / relative
        if not path.is_file():
            results.append({"file": relative, "line": None, "reason": "required scan target missing"})
            continue
        for line, reason in inspect_file(path):
            results.append({"file": relative, "line": line, "reason": reason})
    return {
        "state": "passed" if not results else "failed",
        "files_scanned": len(FILES),
        "violations": results,
        "allowlist": [],
    }


def main():
    report = check()
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["state"] == "passed" else 1)


if __name__ == "__main__":
    main()
