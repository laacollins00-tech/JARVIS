import json
import io
from pathlib import Path
import re
import unittest
import zipfile

from jarvis.evidence_registry import (
    GENERATED_EVIDENCE,
    GENERATOR_OUTPUTS,
    IMPLEMENTATION_EVIDENCE,
    REGISTRY,
    canonical_reference,
    resolve_public_file,
)
from jarvis.source_verification import source_files


ROOT = Path(__file__).resolve().parent.parent


class EvidenceArchitectureTests(unittest.TestCase):
    def test_categories_are_disjoint(self):
        self.assertFalse(GENERATED_EVIDENCE & IMPLEMENTATION_EVIDENCE)

    def test_generated_registry_is_json_only(self):
        self.assertTrue(GENERATED_EVIDENCE)
        self.assertTrue(all(Path(name).suffix == ".json" for name in GENERATED_EVIDENCE))

    def test_implementation_registry_is_human_readable_only(self):
        self.assertTrue(IMPLEMENTATION_EVIDENCE)
        self.assertTrue(all(Path(name).suffix in {".md", ".txt"} for name in IMPLEMENTATION_EVIDENCE))

    def test_registry_names_are_basenames(self):
        for name in GENERATED_EVIDENCE | IMPLEMENTATION_EVIDENCE:
            self.assertEqual(Path(name).name, name)
            self.assertNotIn("\\", name)

    def test_public_stores_have_no_unregistered_files(self):
        generated = {p.name for p in (ROOT / "evidence").iterdir() if p.is_file()}
        implementation = {p.name for p in (ROOT / "docs/implementation").iterdir() if p.is_file()}
        self.assertFalse(generated - GENERATED_EVIDENCE)
        self.assertFalse(implementation - IMPLEMENTATION_EVIDENCE)

    def test_generated_files_parse_as_json(self):
        for name in GENERATED_EVIDENCE:
            path = ROOT / "evidence" / name
            if path.is_file():
                json.loads(path.read_text(encoding="utf-8"))

    def test_implementation_files_decode_as_utf8(self):
        for name in IMPLEMENTATION_EVIDENCE:
            path = ROOT / "docs/implementation" / name
            if path.is_file():
                self.assertTrue(path.read_text(encoding="utf-8"))

    def test_resolves_registered_generated_file(self):
        self.assertEqual(
            resolve_public_file(ROOT, "generated", "FULL_SYSTEM_QUALIFICATION.json"),
            (ROOT / "evidence/FULL_SYSTEM_QUALIFICATION.json").resolve(),
        )

    def test_resolves_registered_implementation_file(self):
        self.assertEqual(
            resolve_public_file(ROOT, "implementation", "M00-M01.md"),
            (ROOT / "docs/implementation/M00-M01.md").resolve(),
        )

    def assertRejected(self, category, value):
        with self.assertRaises(KeyError):
            resolve_public_file(ROOT, category, value)

    def test_rejects_parent_traversal(self):
        self.assertRejected("generated", "../project_status.json")

    def test_rejects_encoded_traversal(self):
        self.assertRejected("generated", "%2e%2e%2fproject_status.json")

    def test_rejects_absolute_path(self):
        self.assertRejected("generated", "C:%5CWindows%5Cwin.ini")

    def test_rejects_forward_separator(self):
        self.assertRejected("generated", "folder/file.json")

    def test_rejects_back_separator(self):
        self.assertRejected("generated", "folder\\file.json")

    def test_rejects_unknown_file(self):
        self.assertRejected("generated", "not-registered.json")

    def test_rejects_category_crossover(self):
        self.assertRejected("implementation", "FULL_SYSTEM_QUALIFICATION.json")
        self.assertRejected("generated", "M00-M01.md")

    def test_canonical_reference_includes_store(self):
        self.assertEqual(canonical_reference("generated", "FULL_SYSTEM_QUALIFICATION.json"), "evidence/FULL_SYSTEM_QUALIFICATION.json")
        self.assertEqual(canonical_reference("implementation", "M00-M01.md"), "docs/implementation/M00-M01.md")

    def test_status_references_are_canonical_and_resolve(self):
        status = json.loads((ROOT / "project_status.json").read_text(encoding="utf-8"))
        values = []
        def visit(value):
            if isinstance(value, dict):
                for child in value.values(): visit(child)
            elif isinstance(value, list):
                for child in value: visit(child)
            elif isinstance(value, str) and value.startswith(("evidence/", "docs/implementation/")) and Path(value).suffix:
                values.append(value)
        visit(status)
        self.assertTrue(values)
        self.assertTrue(all((ROOT / value).is_file() for value in values))

    def test_every_qualifier_has_registered_outputs(self):
        qualifiers = {path.relative_to(ROOT).as_posix() for path in (ROOT / "tools").glob("qualify_*.py")}
        self.assertTrue(qualifiers)
        self.assertTrue(qualifiers <= GENERATOR_OUTPUTS.keys())
        for tool in qualifiers:
            self.assertTrue(GENERATOR_OUTPUTS[tool])
            self.assertTrue(GENERATOR_OUTPUTS[tool] <= GENERATED_EVIDENCE)

    def test_generators_do_not_target_json_in_implementation_docs(self):
        stale = []
        pattern = re.compile(r"docs/implementation/[A-Za-z0-9_.-]+\.json")
        for tool in GENERATOR_OUTPUTS:
            text = (ROOT / tool).read_text(encoding="utf-8")
            if pattern.search(text): stale.append(tool)
        self.assertEqual(stale, [])

    def test_source_collection_includes_canonical_evidence(self):
        files = source_files(ROOT)
        for name in GENERATED_EVIDENCE:
            if (ROOT / "evidence" / name).is_file():
                self.assertIn(f"evidence/{name}", files)

    def test_source_collection_includes_implementation_records(self):
        files = source_files(ROOT)
        for name in IMPLEMENTATION_EVIDENCE:
            if (ROOT / "docs/implementation" / name).is_file():
                self.assertIn(f"docs/implementation/{name}", files)

    def test_source_collection_excludes_runtime_and_secret_locations(self):
        files = source_files(ROOT)
        forbidden = (".runtime/", ".venv/", "backups/", "deliverables/", "artifacts/")
        self.assertFalse(any(name.startswith(forbidden) for name in files))

    def test_source_archive_round_trip_contains_evidence(self):
        files = source_files(ROOT)
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for name, data in files.items(): bundle.writestr(name, data)
        archive.seek(0)
        with zipfile.ZipFile(archive) as bundle:
            names = set(bundle.namelist())
            self.assertIn("evidence/FULL_SYSTEM_QUALIFICATION.json", names)
            self.assertIn("docs/implementation/FULL_SYSTEM_QUALIFICATION.md", names)
            self.assertFalse(any(name.startswith(".runtime/") for name in names))

    def test_checkpoint_uses_shared_source_collector(self):
        text = (ROOT / "tools/source_checkpoint.py").read_text(encoding="utf-8")
        self.assertIn("from jarvis.source_verification import source_files", text)
        self.assertIn("files = source_files(ROOT)", text)

    def test_dashboard_ui_routes_both_categories(self):
        text = (ROOT / "jarvis/ui/app.js").read_text(encoding="utf-8")
        self.assertIn("/evidence/", text)
        self.assertIn("/implementation/", text)

    def test_machine_audit_uses_canonical_output(self):
        text = (ROOT / "tools/audit_evidence_architecture.py").read_text(encoding="utf-8")
        self.assertIn('ROOT / "evidence" / "GLOBAL_EVIDENCE_AUDIT.json"', text)


if __name__ == "__main__":
    unittest.main()
