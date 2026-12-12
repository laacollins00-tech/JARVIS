"""Explicit public registry for JARVIS implementation and qualification files."""
from pathlib import Path
from urllib.parse import unquote


GENERATED_EVIDENCE = frozenset({
    "SEMANTIC_RESPONSE_CONTRACT_V1_2026-10-18.json",
    "FULL_SYSTEM_QUALIFICATION_semantic_v1_2026-10-18.json",
    "GLOBAL_EVIDENCE_AUDIT_semantic_v1_2026-10-18.json",
    "BF-crossref-live.json",
    "BF-expansion-live.json",
    "BF-portability-live.json",
    "BF-project-edits-live.json",
    "BF-research-review-live.json",
    "BF-source-update-live.json",
    "BF-source-verification-live.json",
    "BF-synthesis-live.json",
    "BF-writing-format-live.json",
    "BF01-documents-live.json",
    "BF01-live.json",
    "chat-tools-live.json",
    "environment-evidence.json",
    "FULL_SYSTEM_QUALIFICATION.json",
    "GLOBAL_EVIDENCE_AUDIT.json",
    "INFERENCE_V2_MODEL_BAKEOFF.json",
    "local-reliability-baseline.json",
    "local-reliability-candidate.json",
    "local-reliability-guard-live.json",
    "local-reliability-installed-2b.json",
    "local-reliability-reasoning.json",
    "local-reliability-rejected-long-prompt.json",
    "local-reliability-rejected-short-prompt.json",
    "M05-continuity-evaluation.json",
    "M05-final-evaluation.json",
    "M05-integration-evaluation.json",
    "M05-model-comparison.json",
    "M05-model-evaluation.json",
    "M05-prompt-recheck.json",
    "M05-relevance-evaluation.json",
    "M08-M09-live.json",
    "M10-engine-check.json",
    "M11-measurements.json",
    "M13-clean-setup.json",
    "M13-live-deployment.json",
    "M13-voice-controls.json",
    "M13-voice-engine.json",
    "M13-workflows.json",
    "personal-memory-live.json",
    "PERSONALITY_MODEL_QUALIFICATION.json",
    "planning-repair.json",
    "recovery-live.json",
    "SECTION2_WINDOWS_LIVE.json",
    "SECTION3_BROWSER_QUALIFICATION.json",
    "SECTION4_AUTONOMOUS_WORKFLOWS.json",
    "SECTION5_CONTEXT_MATURATION.json",
    "SECTION6_PROACTIVE_BACKGROUND.json",
    "SECTION7_DEVICE_SMARTHOME.json",
    "SECTION8_ADVANCED_PERCEPTION.json",
    "windows-endpoint-app-live.json",
    "windows-endpoint-live.json",
})


IMPLEMENTATION_EVIDENCE = frozenset({
    "GEMMA4_LOCAL_BRAIN_MIGRATION.md",
    "CHAT_CONVERSATION_RECOVERY.md",
    "REPOSITORY_CLEANOUT_2026-11-04.md",
    "UAC-01-APP-LAUNCH.md",
    "PHASE-A-STABILIZATION.md",
    "UAC-02-NOTEPAD.md",
    "UAC-02-SAVE-AS.md",
    "UAC-02-FILE-WRITER.md",
    "SEMANTIC_RESPONSE_CONTRACT_V1.md",
    "FULL_SYSTEM_QUALIFICATION_semantic_v1_2026-10-18.md",
    "BF-build-queue.md",
    "BF-crossref-tests.txt", "BF-crossref.md",
    "BF-expansion-tests.txt", "BF-expansion.md",
    "BF-portability-tests.txt", "BF-portability.md",
    "BF-project-edits-tests.txt", "BF-project-edits.md",
    "BF-research-review-tests.txt", "BF-research-review.md",
    "BF-source-update-tests.txt", "BF-source-updates.md",
    "BF-source-verification-tests.txt", "BF-source-verification.md",
    "BF-synthesis-tests.txt", "BF-synthesis.md",
    "BF-writing-format-tests.txt", "BF-writing-format.md",
    "BF01-tests.txt", "BF01.md",
    "chat-tools-tests.txt", "chat-tools.md",
    "feature-removal-tests.txt",
    "FULL_SYSTEM_QUALIFICATION.md",
    "GLOBAL-evidence-architecture-tests.txt",
    "GLOBAL-evidence-architecture.md",
    "INFERENCE_V2_MODEL_REVIEW.md",
    "local-reliability-acceptance.md",
    "local-reliability-progress.md",
    "local-reliability-tests.txt",
    "M00-M01.md",
    "M02-tests.txt", "M02.md",
    "M03-tests.txt", "M03.md",
    "M04-tests.txt", "M04.md",
    "M05-completion.md",
    "M05-continuity-tests.txt", "M05-continuity.md",
    "M05-final-tests.txt",
    "M05-integration-tests.txt", "M05-integration.md",
    "M05-local-preview.md",
    "M05-preparation-tests.txt", "M05-preparation.md",
    "M05-relevance-tests.txt", "M05-tests.txt",
    "M06-tests.txt", "M06.md",
    "M07-tests.txt", "M07.md",
    "M08-M09.md", "M08-M13-tests.txt",
    "M10.md", "M11.md", "M12.md",
    "M13-final-tests.txt", "M13-release.md",
    "operator-access-tests.txt", "operator-access.md",
    "persistent-access-tests.txt", "persistent-access.md",
    "personal-memory-tests.txt", "personal-memory.md",
    "PERSONALITY_MODEL_REVIEW.md",
    "planning-history-recovered.md",
    "recovery-tests.txt",
    "SECTION2-computer-use.md",
    "SECTION3-browser-tests.txt", "SECTION3-browser.md",
    "SECTION4-autonomous-workflows-tests.txt", "SECTION4-autonomous-workflows.md",
    "SECTION5-context-maturation-tests.txt", "SECTION5-context-maturation.md",
    "SECTION6-proactive-background-tests.txt", "SECTION6-proactive-background.md",
    "SECTION7-device-smart-home-tests.txt", "SECTION7-device-smart-home.md",
    "SECTION8-advanced-perception-tests.txt", "SECTION8-advanced-perception.md",
    "UI-01-tests.txt", "UI-01.md",
    "windows-endpoint-full-tests.txt", "windows-endpoint-tests.txt", "windows-endpoint.md",
})


REGISTRY = {
    "generated": {"directory": "evidence", "route": "/evidence/", "files": GENERATED_EVIDENCE},
    "implementation": {
        "directory": "docs/implementation",
        "route": "/implementation/",
        "files": IMPLEMENTATION_EVIDENCE,
    },
}


# Tools that currently regenerate evidence. Files without an entry are retained
# historical artifacts; their original producing run cannot be reconstructed
# merely from the current checkout.
GENERATOR_OUTPUTS = {
    "tools/audit_evidence_architecture.py": frozenset({"GLOBAL_EVIDENCE_AUDIT.json"}),
    "tools/compare_local_models.py": frozenset({"M05-model-comparison.json"}),
    "tools/compare_reliability_model.py": frozenset({"local-reliability-installed-2b.json"}),
    "tools/measure_local_reliability.py": frozenset({"local-reliability-baseline.json", "local-reliability-candidate.json"}),
    "tools/probe_reasoning_mode.py": frozenset({"local-reliability-reasoning.json"}),
    "tools/qualify_chat_tools.py": frozenset({"chat-tools-live.json"}),
    "tools/qualify_conversation.py": frozenset({"M05-final-evaluation.json"}),
    "tools/qualify_crossref_lifecycle.py": frozenset({"BF-crossref-live.json"}),
    "tools/qualify_full_system.py": frozenset({"FULL_SYSTEM_QUALIFICATION.json"}),
    "tools/qualify_personal_memory.py": frozenset({"personal-memory-live.json"}),
    "tools/qualify_personality_model.py": frozenset({"PERSONALITY_MODEL_QUALIFICATION.json", "INFERENCE_V2_MODEL_BAKEOFF.json"}),
    "tools/qualify_project_edits.py": frozenset({"BF-project-edits-live.json"}),
    "tools/qualify_project_transfer.py": frozenset({"BF-portability-live.json"}),
    "tools/qualify_reliability_guard.py": frozenset({"local-reliability-guard-live.json"}),
    "tools/qualify_research_review.py": frozenset({"BF-research-review-live.json"}),
    "tools/qualify_section2.py": frozenset({"SECTION2_WINDOWS_LIVE.json"}),
    "tools/qualify_section3.py": frozenset({"SECTION3_BROWSER_QUALIFICATION.json"}),
    "tools/qualify_section4.py": frozenset({"SECTION4_AUTONOMOUS_WORKFLOWS.json"}),
    "tools/qualify_section5.py": frozenset({"SECTION5_CONTEXT_MATURATION.json"}),
    "tools/qualify_section6.py": frozenset({"SECTION6_PROACTIVE_BACKGROUND.json"}),
    "tools/qualify_section7.py": frozenset({"SECTION7_DEVICE_SMARTHOME.json"}),
    "tools/qualify_section8.py": frozenset({"SECTION8_ADVANCED_PERCEPTION.json"}),
    "tools/qualify_source_updates.py": frozenset({"BF-source-update-live.json"}),
    "tools/qualify_synthesis.py": frozenset({"BF-synthesis-live.json"}),
    "tools/qualify_writing_format.py": frozenset({"BF-writing-format-live.json"}),
}


def canonical_reference(category, filename):
    entry = REGISTRY[category]
    if filename not in entry["files"]:
        raise KeyError(filename)
    return f'{entry["directory"]}/{filename}'


def resolve_public_file(root, category, raw_filename):
    """Resolve one explicitly registered basename; reject every path form."""
    if category not in REGISTRY or not isinstance(raw_filename, str):
        raise KeyError(raw_filename)
    filename = unquote(raw_filename)
    if (
        not filename
        or filename != raw_filename
        or filename in {".", ".."}
        or "/" in filename
        or "\\" in filename
        or ":" in filename
        or Path(filename).name != filename
        or filename not in REGISTRY[category]["files"]
    ):
        raise KeyError(raw_filename)
    base = (Path(root) / REGISTRY[category]["directory"]).resolve()
    target = (base / filename).resolve()
    if target.parent != base or not target.is_file():
        raise KeyError(raw_filename)
    return target


def registry_snapshot():
    return {
        name: {
            "directory": value["directory"],
            "route": value["route"],
            "files": sorted(value["files"]),
        }
        for name, value in REGISTRY.items()
    }
