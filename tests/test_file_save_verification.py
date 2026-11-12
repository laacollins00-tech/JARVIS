"""Offline independent disk-readback contracts; never start an app or dialog."""
import tempfile
import unittest
from pathlib import Path

from jarvis.file_save_verification import ApprovedFileSaveEvidence, SaveEvidenceError


class SaveEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.expected = b"JARVIS UAC-02 supervised save acceptance.\r\n"

    def contract(self, filename="uac02-demo.txt", content=None):
        return ApprovedFileSaveEvidence(
            self.root, filename, self.expected if content is None else content
        )

    def test_arm_is_read_only_and_complete_save_is_verified(self):
        request = self.contract()
        self.assertEqual(request.arm(), {"state": "armed", "target_preexisting": False})
        self.assertFalse((self.root / "uac02-demo.txt").exists())
        (self.root / "uac02-demo.txt").write_bytes(self.expected)
        result = request.verify()
        self.assertEqual(result, {
            "state": "verified",
            "bytes": len(self.expected),
            "independent_disk_readback": True,
        })
        self.assertNotIn("JARVIS", str(result))
        self.assertNotIn(str(self.root), str(result))

    def test_ready_to_save_is_false_before_arm_and_after_existing_target(self):
        request = self.contract()
        self.assertFalse(request.ready_to_save())
        request.arm()
        self.assertTrue(request.ready_to_save())
        (self.root / "uac02-demo.txt").write_bytes(b"another file")
        self.assertFalse(request.ready_to_save())

    def test_wrong_bytes_cannot_claim_success(self):
        request = self.contract()
        request.arm()
        (self.root / "uac02-demo.txt").write_bytes(b"wrong bytes")
        self.assertEqual(request.verify()["state"], "unverified")

    def test_wrong_encoding_or_line_endings_cannot_claim_success(self):
        request = self.contract()
        request.arm()
        (self.root / "uac02-demo.txt").write_bytes(
            self.expected.replace(b"\r\n", b"\n")
        )
        self.assertEqual(request.verify()["state"], "unverified")

    def test_absent_file_does_not_count_as_saved(self):
        request = self.contract()
        request.arm()
        self.assertEqual(request.verify()["state"], "unverified")

    def test_preexisting_file_is_never_armed_for_overwrite(self):
        (self.root / "uac02-demo.txt").write_bytes(self.expected)
        with self.assertRaises(SaveEvidenceError):
            self.contract().arm()

    def test_no_directory_created_as_side_effect(self):
        missing = self.root / "no-such-directory"
        with self.assertRaises(SaveEvidenceError):
            ApprovedFileSaveEvidence(missing, "uac02-demo.txt", b"a").arm()
        self.assertFalse(missing.exists())

    def test_reject_path_traversal_and_unapproved_types(self):
        for name in ["../other.txt", "foo/bar.txt", "out.exe", "a.txt:stream",
                     "", "..hidden.txt", "secret\\path.txt",
                     "has spaces.txt", "x" * 100 + ".txt",
                     "CON.txt", "nul.md", "COM1.txt", "lpt9.txt"]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    self.contract(name)

    def test_reject_relative_approved_directory(self):
        with self.assertRaises(ValueError):
            ApprovedFileSaveEvidence(Path("relative"), "uac02-demo.txt", b"a")

    def test_reject_empty_or_unbounded_expected_content(self):
        for payload in (b"", b"a" * 16385, "not bytes"):
            with self.subTest(length=len(payload)):
                with self.assertRaises((TypeError, ValueError)):
                    self.contract(content=payload)

    def test_contract_cannot_rearm_or_reverify(self):
        request = self.contract()
        request.arm()
        with self.assertRaises(SaveEvidenceError):
            request.arm()
        (self.root / "uac02-demo.txt").write_bytes(self.expected)
        self.assertEqual(request.verify()["state"], "verified")
        with self.assertRaises(SaveEvidenceError):
            request.verify()
        with self.assertRaises(SaveEvidenceError):
            request.arm()

    def test_directory_symlink_denied(self):
        alias = self.root / "alias"
        directory = self.root / "real"
        directory.mkdir()
        try:
            alias.symlink_to(directory, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("local host does not allow symlinks")
        request = ApprovedFileSaveEvidence(alias, "uac02-demo.txt", self.expected)
        with self.assertRaises(SaveEvidenceError):
            request.arm()

    def test_file_symlink_inserted_after_arm_denied(self):
        real = self.root / "other.txt"
        real.write_bytes(self.expected)
        request = self.contract()
        request.arm()
        try:
            (self.root / "uac02-demo.txt").symlink_to(real)
        except (OSError, NotImplementedError):
            self.skipTest("local host does not allow symlinks")
        self.assertEqual(request.verify()["state"], "unverified")


if __name__ == "__main__":
    unittest.main()
