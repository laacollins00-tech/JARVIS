from __future__ import annotations

from dataclasses import asdict, dataclass
import importlib
import json
from pathlib import Path
import sys


TESTS = Path(__file__).resolve().parent.parent / "tests"
if str(TESTS) not in sys.path:
    sys.path.insert(0, str(TESTS))


@dataclass(frozen=True)
class RequiredComponent:
    id: str
    module: str
    symbol: str


BATCH_MANIFEST = {
    "batch_1": (
        RequiredComponent("orchestration_models", "jarvis.orchestration_models", "RequestEnvelope"),
        RequiredComponent("capability_registry", "jarvis.capability_registry", "CapabilityRegistry"),
        RequiredComponent("capability_adapters", "jarvis.capability_adapters", "CapabilityAdapters"),
        RequiredComponent("context_assembler", "jarvis.context_assembler", "ContextAssembler"),
        RequiredComponent("intent_router", "jarvis.intent_router", "IntentRouter"),
        RequiredComponent("planner", "jarvis.planner", "Planner"),
        RequiredComponent("execution_engine", "jarvis.execution_engine", "ExecutionEngine"),
        RequiredComponent("result_verifier", "jarvis.result_verifier", "ResultVerifier"),
        RequiredComponent("response_assembler", "jarvis.response_assembler", "ResponseAssembler"),
        RequiredComponent("orchestrator", "jarvis.orchestrator", "Orchestrator"),
    ),
    "batch_2": (
        RequiredComponent("unified_session", "jarvis.unified_session", "UnifiedSessionRegistry"),
        RequiredComponent("endpoint_registry", "jarvis.endpoint_registry", "EndpointRegistry"),
        RequiredComponent("response_model", "jarvis.response_model", "JarvisResponse"),
        RequiredComponent("pending_work", "jarvis.pending_work", "PendingWorkRegistry"),
        RequiredComponent("orchestration_events", "jarvis.orchestration_events", "OrchestrationEventBus"),
        RequiredComponent("attention_policy", "jarvis.attention_policy", "AttentionPolicy"),
        RequiredComponent("proactive_engine", "jarvis.proactive_engine", "ProactiveEngine"),
        RequiredComponent("application_registry", "jarvis.application_registry", "ApplicationRegistry"),
        RequiredComponent("windows_capabilities", "jarvis.windows_capabilities", "WindowsCapabilities"),
        RequiredComponent("unified_jarvis", "jarvis.unified_jarvis", "UnifiedJarvis"),
    ),
    "batch_3": (
        RequiredComponent("expansion_models", "jarvis.expansion_models", "ObservationEnvelope"),
        RequiredComponent("endpoint_protocol", "jarvis.endpoint_protocol", "EndpointProtocol"),
        RequiredComponent("endpoint_transport", "jarvis.endpoint_transport", "EndpointTransportHub"),
        RequiredComponent("endpoint_auth", "jarvis.endpoint_auth", "EndpointAuthenticator"),
        RequiredComponent("perception_registry", "jarvis.perception_registry", "PerceptionRegistry"),
        RequiredComponent("spatial_input", "jarvis.spatial_input", "SpatialInputBuffer"),
        RequiredComponent("presentation_router", "jarvis.presentation_router", "PresentationRouter"),
        RequiredComponent("state_sync", "jarvis.state_sync", "StateSynchronizer"),
        RequiredComponent("device_registry", "jarvis.device_registry", "DeviceRegistry"),
        RequiredComponent("device_service", "jarvis.device_service", "DeviceService"),
        RequiredComponent("smart_home", "jarvis.smart_home", "SmartHomeRegistry"),
        RequiredComponent("computer_interaction", "jarvis.computer_interaction", "ComputerInteractionService"),
        RequiredComponent("quest_endpoint", "jarvis.quest_endpoint", "QuestEndpointProfile"),
        RequiredComponent("expansion_platform", "jarvis.expansion_platform", "ExpansionPlatform"),
        RequiredComponent("batch_3_tests", "test_batch3_expansion", "Batch3ExpansionTests"),
    ),
    "section_2": (
        RequiredComponent("screen_perception", "jarvis.screen_perception", "WindowsScreenPerception"),
        RequiredComponent("screen_observation_provider", "jarvis.screen_observation_provider", "ScreenObservationProvider"),
        RequiredComponent("windows_computer_driver", "jarvis.windows_computer_driver", "WindowsComputerDriver"),
        RequiredComponent("section_2_tests", "test_section2_computer_use", "Section2ComputerUseTests"),
    ),
    "section_3": (
        RequiredComponent("browser_models", "jarvis.browser_models", "BrowserAction"),
        RequiredComponent("browser_policy", "jarvis.browser_policy", "BrowserPolicy"),
        RequiredComponent("browser_driver", "jarvis.browser_driver", "BrowserDriverRegistry"),
        RequiredComponent("browser_service", "jarvis.browser_service", "BrowserService"),
        RequiredComponent("browser_observation", "jarvis.browser_observation", "BrowserObservationProvider"),
        RequiredComponent("browser_research", "jarvis.browser_research", "BrowserResearchCoordinator"),
        RequiredComponent("browser_downloads", "jarvis.browser_downloads", "DownloadStager"),
        RequiredComponent("section_3_tests", "test_section3_browser", "Section3BrowserTests"),
    ),
    "section_4": (
        RequiredComponent("workflow_models", "jarvis.workflow_models", "AutonomousWorkflow"),
        RequiredComponent("workflow_budget", "jarvis.workflow_budget", "WorkflowBudget"),
        RequiredComponent("workflow_checkpoint", "jarvis.workflow_checkpoint", "WorkflowCheckpointStore"),
        RequiredComponent("autonomous_workflows", "jarvis.autonomous_workflows", "AutonomousWorkflowEngine"),
        RequiredComponent("workflow_resume", "jarvis.workflow_resume", "WorkflowResumeService"),
        RequiredComponent("workflow_supervisor", "jarvis.workflow_supervisor", "WorkflowSupervisor"),
        RequiredComponent("section_4_tests", "test_section4_autonomous_workflows", "Section4AutonomousWorkflowTests"),
    ),
    "section_5": (
        RequiredComponent("context_records", "jarvis.context_records", "ContextRecord"),
        RequiredComponent("context_ranker", "jarvis.context_ranker", "ContextRanker"),
        RequiredComponent("context_budget", "jarvis.context_budget", "ContextBudget"),
        RequiredComponent("context_provenance", "jarvis.context_provenance", "ProvenanceLedger"),
        RequiredComponent("context_maturation", "jarvis.context_maturation", "MatureContextAssembler"),
        RequiredComponent("project_context", "jarvis.project_context", "ProjectContextRegistry"),
        RequiredComponent("context_references", "jarvis.context_references", "ContextReferenceResolver"),
        RequiredComponent("memory_context_bridge", "jarvis.memory_context_bridge", "MemoryContextBridge"),
        RequiredComponent("section_5_tests", "test_section5_context_maturation", "Section5ContextMaturationTests"),
    ),
    "section_6": (
        RequiredComponent("proactive_models", "jarvis.proactive_models", "ProactiveItem"),
        RequiredComponent("proactive_queue", "jarvis.proactive_queue", "ProactiveQueue"),
        RequiredComponent("background_runs", "jarvis.background_runs", "BackgroundRun"),
        RequiredComponent("notification_router", "jarvis.notification_router", "NotificationRouter"),
        RequiredComponent("proactive_supervisor", "jarvis.proactive_supervisor", "ProactiveSupervisor"),
        RequiredComponent("monitor_registry", "jarvis.monitor_registry", "MonitorRegistry"),
        RequiredComponent("background_supervisor", "jarvis.background_supervisor", "BackgroundSupervisor"),
        RequiredComponent("section_6_tests", "test_section6_proactive_background", "Section6ProactiveBackgroundTests"),
    ),
    "section_7": (
        RequiredComponent("device_effects", "jarvis.device_effects", "DeviceEffect"),
        RequiredComponent("device_authority", "jarvis.device_authority", "PolicyDeviceAuthorizer"),
        RequiredComponent("device_control", "jarvis.device_control", "GovernedDeviceControl"),
        RequiredComponent("device_receipts", "jarvis.device_receipts", "DeviceReceipt"),
        RequiredComponent("device_reconciliation", "jarvis.device_reconciliation", "DeviceReconciler"),
        RequiredComponent("device_capabilities", "jarvis.device_capabilities", "DeviceCapabilityProjector"),
        RequiredComponent("device_observation", "jarvis.device_observation", "DeviceObservationProvider"),
        RequiredComponent("device_provider_lifecycle", "jarvis.device_provider_lifecycle", "DeviceProviderLifecycleRegistry"),
        RequiredComponent("device_state_cache", "jarvis.device_state_cache", "DeviceStateCache"),
        RequiredComponent("device_groups", "jarvis.device_groups", "DeviceGroupRegistry"),
        RequiredComponent("device_group_control", "jarvis.device_group_control", "DeviceGroupController"),
        RequiredComponent("smart_home_models", "jarvis.smart_home_models", "SmartHomeEntity"),
        RequiredComponent("smart_home_bridge", "jarvis.smart_home_bridge", "SmartHomeBridge"),
        RequiredComponent("section_7_tests", "test_section7_devices", "Section7DeviceTests"),
    ),
    "section_8": (
        RequiredComponent("perception_models", "jarvis.perception_models", "SceneObservation"),
        RequiredComponent("perception_pipeline", "jarvis.perception_pipeline", "PerceptionPipeline"),
        RequiredComponent("perception_fusion", "jarvis.perception_fusion", "PerceptionFusion"),
        RequiredComponent("spatial_scene", "jarvis.spatial_scene", "SpatialScene"),
        RequiredComponent("perception_privacy", "jarvis.perception_privacy", "PerceptionPrivacyPolicy"),
        RequiredComponent("camera_registry", "jarvis.camera_registry", "CameraRegistry"),
        RequiredComponent("visual_context", "jarvis.visual_context", "VisualContextBridge"),
        RequiredComponent("perception_session", "jarvis.perception_session", "PerceptionSessionRegistry"),
        RequiredComponent("perception_service", "jarvis.perception_service", "AdvancedPerceptionService"),
        RequiredComponent("section_8_tests", "test_section8_advanced_perception", "Section8AdvancedPerceptionTests"),
    ),
}


def inspect_manifest():
    batches = {}
    for batch, entries in BATCH_MANIFEST.items():
        components = []
        for entry in entries:
            record = {**asdict(entry), "state": "present"}
            try:
                module = importlib.import_module(entry.module)
                if not hasattr(module, entry.symbol):
                    raise AttributeError(entry.symbol)
            except Exception as error:
                record["state"] = "missing"
                record["error"] = f"{type(error).__name__}: {error}"
            components.append(record)
        batches[batch] = {
            "state": "complete" if all(item["state"] == "present" for item in components) else "incomplete",
            "components": components,
        }
    return {
        "state": "complete" if all(item["state"] == "complete" for item in batches.values()) else "incomplete",
        "batches": batches,
    }


def main():
    report = inspect_manifest()
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["state"] == "complete" else 1)


if __name__ == "__main__":
    main()
