"""Isolated temp-file qualification of the reusable governed writer.

No real user folder, Notepad dialog, UIA control, or model tool is touched.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os
import unittest

from jarvis.governed_file_writer import (
    FileCreationAuthority, FileCreationRequest,
    GovernedExclusiveFileWriter,
)


class GovernedFileWriterTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "approved"
        self.folder.mkdir()
        self.contents = b"Fixed UAC-02 governed output.\n"
        self.request = FileCreationRequest(
            self.folder, "approved-document.txt", self.contents,
        )
        self.target = self.folder / "approved-document.txt"
        self.authority = FileCreationAuthority()
        self.secret = self.authority.enroll_operator()
        self.writer = GovernedExclusiveFileWriter(self.authority)

    def permit(self, request=None):
        return self.authority.issue(self.secret, request or self.request)

    def test_exact_bytes_created_and_independently_verified(self):
        result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "verified")
        self.assertEqual(result["bytes"], len(self.contents))
        self.assertTrue(result["file_created"])
        self.assertTrue(result["independent_disk_readback"])
        self.assertFalse(result["production_ready"])
        self.assertEqual(self.target.read_bytes(), self.contents)
        self.assertNotIn(str(self.target), str(result))
        self.assertNotIn("governed output", str(result))

    def test_existing_file_cannot_be_overwritten(self):
        self.target.write_bytes(b"precious data")
        result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "blocked_scope")
        self.assertFalse(result["file_created"])
        self.assertEqual(self.target.read_bytes(), b"precious data")

    def test_same_permit_replay_denied(self):
        permit = self.permit()
        self.assertEqual(self.writer.create(self.request, permit)["state"], "verified")
        self.assertEqual(
            self.writer.create(self.request, permit)["state"], "blocked_authorization"
        )
        self.assertEqual(self.target.read_bytes(), self.contents)

    def test_changed_path_cannot_reuse_approved_permit(self):
        permit = self.permit()
        alternate = FileCreationRequest(
            self.folder, "not-approved.txt", self.contents,
        )
        result = self.writer.create(alternate, permit)
        self.assertEqual(result["state"], "blocked_authorization")
        self.assertFalse((self.folder / "not-approved.txt").exists())
        self.assertFalse(self.target.exists())

    def test_changed_content_cannot_reuse_approved_permit(self):
        permit = self.permit()
        alternate = FileCreationRequest(
            self.folder, self.request.filename, b"other content",
        )
        self.assertEqual(
            self.writer.create(alternate, permit)["state"], "blocked_authorization"
        )
        self.assertFalse(self.target.exists())

    def test_unapproved_operator_denied(self):
        with self.assertRaises(PermissionError):
            self.authority.issue("not-my-secret", self.request)
        self.assertFalse(self.target.exists())

    def test_expired_permit_denied_without_file_creation(self):
        now = [10.0]
        authority = FileCreationAuthority(clock=lambda: now[0])
        secret = authority.enroll_operator()
        permit = authority.issue(secret, self.request, lifetime=3)
        now[0] = 14.0
        result = GovernedExclusiveFileWriter(authority).create(self.request, permit)
        self.assertEqual(result["state"], "blocked_authorization")
        self.assertFalse(self.target.exists())

    def test_stop_revokes_permit(self):
        permit = self.permit()
        self.authority.stop()
        self.assertEqual(
            self.writer.create(self.request, permit)["state"], "blocked_authorization"
        )
        self.assertFalse(self.target.exists())

    def test_stop_cannot_be_resumed_by_operator(self):
        self.authority.stop()
        with self.assertRaises(PermissionError):
            self.authority.issue(self.secret, self.request)

    def test_second_unconsumed_permit_is_denied(self):
        self.permit()
        with self.assertRaises(PermissionError):
            self.permit()
        self.assertFalse(self.target.exists())

    def test_invalid_filenames_and_traversal_fail_before_effect(self):
        for name in ("../escape.txt", "secret.exe", "CON.txt",
                     "other\\file.txt", "a.txt:stream", ""):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    FileCreationRequest(self.folder, name, b"data")
        self.assertFalse(list(self.folder.iterdir()))

    def test_unapproved_content_size_and_relative_path_denied(self):
        for data in (b"", b"x" * 16385, "not bytes"):
            with self.subTest(data_type=type(data).__name__):
                with self.assertRaises((TypeError, ValueError)):
                    FileCreationRequest(self.folder, "test.txt", data)
        with self.assertRaises(ValueError):
            FileCreationRequest(Path("relative"), "test.txt", b"data")

    def test_missing_parent_is_denied_and_not_created(self):
        folder = self.folder / "missing"
        request = FileCreationRequest(folder, "test.txt", b"data")
        result = self.writer.create(request, self.permit(request))
        self.assertEqual(result["state"], "blocked_scope")
        self.assertFalse(folder.exists())

    def test_existing_symlink_parent_denied(self):
        root = Path(self.temp.name) / "other"
        root.mkdir()
        link = Path(self.temp.name) / "linked"
        try:
            link.symlink_to(root, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("host does not allow symlinks")
        request = FileCreationRequest(link, "test.txt", b"test")
        result = self.writer.create(request, self.permit(request))
        self.assertEqual(result["state"], "blocked_directory")
        self.assertFalse((root / "test.txt").exists())

    def test_linked_parent_guard_is_exercised_even_without_symlink_privileges(self):
        # Windows users without Developer Mode cannot create symlinks.
        # Mock the guard so denial is still regression-tested everywhere.
        with patch("jarvis.governed_file_writer._unlinked_directory_chain",
                   return_value=False) as guard:
            result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "blocked_directory")
        self.assertFalse(result["file_created"])
        self.assertFalse(self.target.exists())
        guard.assert_called_once_with(self.folder)

    def test_denied_preflight_never_reaches_exclusive_open(self):
        with patch("jarvis.governed_file_writer.ApprovedFileSaveEvidence.arm",
                   side_effect=OSError("linked parent")):
            with patch("jarvis.governed_file_writer.os.open") as open_target:
                result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "blocked_scope")
        self.assertFalse(self.target.exists())
        open_target.assert_not_called()

    def test_concurrent_existing_target_at_exclusive_open_denied(self):
        # Simulate another process creating the target AFTER arm/preflight.
        real_open = os.open
        def occupied(path, flags, mode=0o777):
            self.target.write_bytes(b"somebody else's content")
            return real_open(path, flags, mode)
        with patch("jarvis.governed_file_writer.os.open", side_effect=occupied):
            result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "blocked_existing_target")
        self.assertFalse(result["file_created"])
        self.assertEqual(self.target.read_bytes(), b"somebody else's content")

    def test_disk_write_failure_is_uncertain_and_never_retried(self):
        # The exclusive create already happened when write() returns zero.
        with patch("jarvis.governed_file_writer.os.write", return_value=0) as write:
            result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "uncertain")
        self.assertTrue(result["file_created"])
        self.assertEqual(write.call_count, 1)
        self.assertTrue(self.target.exists())
        self.assertEqual(self.target.stat().st_size, 0)

    def test_os_close_failure_cannot_claim_verified(self):
        real_close = os.close
        def fail_after_close(fd):
            real_close(fd)
            raise OSError("simulated close uncertainty")
        with patch("jarvis.governed_file_writer.os.close", side_effect=fail_after_close):
            result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "uncertain")
        self.assertTrue(result["file_created"])
        self.assertFalse(result["production_ready"])
        self.assertEqual(self.target.read_bytes(), self.contents)

    def test_emergency_stop_after_create_does_not_claim_verified(self):
        original_fsync = os.fsync
        def stop_after_sync(fd):
            original_fsync(fd)
            self.authority.stop()
        with patch("jarvis.governed_file_writer.os.fsync", side_effect=stop_after_sync):
            result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "uncertain")
        self.assertTrue(result["file_created"])
        self.assertFalse(result["production_ready"])
        self.assertEqual(self.target.read_bytes(), self.contents)

    def test_corrupted_write_does_not_pass_independent_readback(self):
        real_write = os.write
        def corrupted(fd, data):
            return real_write(fd, b"Z" * len(data))
        with patch("jarvis.governed_file_writer.os.write", side_effect=corrupted):
            result = self.writer.create(self.request, self.permit())
        self.assertEqual(result["state"], "uncertain")
        self.assertFalse(result["independent_disk_readback"])
        self.assertTrue(result["file_created"])
        self.assertEqual(self.target.read_bytes(), b"Z" * len(self.contents))

    def test_missing_permit_is_denied(self):
        self.assertEqual(
            self.writer.create(self.request, None)["state"], "blocked_authorization"
        )
        self.assertFalse(self.target.exists())

    def test_direct_invalid_request_is_rejected(self):
        with self.assertRaises(TypeError):
            self.writer.create("arbitrary model text", None)


if __name__ == "__main__":
    unittest.main()
