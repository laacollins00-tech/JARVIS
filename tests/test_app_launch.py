"""Contract tests for governed application launching; no real processes spawned."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from jarvis.app_launch import ApprovedAppCatalog, ApprovedWindowsAppDriver
from jarvis.computer_interaction import (
    ComputerAction, ComputerActionKind, ComputerInteractionService,
)


class FakeInputDriver:
    def execute(self, action):
        return {"kind": action.kind.value, "observed": False}


class AppLaunchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.executable = Path(self.temp.name) / "example.exe"
        self.executable.write_bytes(b"fixture executable; never executed")
        self.catalog = ApprovedAppCatalog()
        self.catalog.enroll("example", self.executable)
        self.launches = []

        def fake_popen(command, **kwargs):
            self.launches.append((command, kwargs))
            return SimpleNamespace(pid=1234)

        self.driver = ApprovedWindowsAppDriver(
            FakeInputDriver(), self.catalog, popen=fake_popen,
        )
        self.action = ComputerAction(ComputerActionKind.OPEN_APPROVED_APP, target="example")

    def test_enrollment_and_digest_guard(self):
        self.assertEqual(self.catalog.require("example"), self.executable.resolve())
        self.executable.write_bytes(b"changed executable")
        with self.assertRaises(PermissionError):
            self.catalog.require("example")
        self.assertTrue(self.catalog.revoke("example"))
        with self.assertRaises(PermissionError):
            self.catalog.require("example")

    def test_denies_unenrolled_and_injected_parameters(self):
        with self.assertRaises(PermissionError):
            self.driver.execute(ComputerAction(ComputerActionKind.OPEN_APPROVED_APP, target="other"))
        with self.assertRaises(ValueError):
            self.driver.execute(ComputerAction(
                ComputerActionKind.OPEN_APPROVED_APP, target="example", metadata={"args": ["--unsafe"]},
            ))
        self.assertFalse(self.launches)

    def test_requires_real_external_authorizer(self):
        locked = ComputerInteractionService(self.driver)
        with self.assertRaises(PermissionError):
            locked.execute(self.action)
        denied = ComputerInteractionService(self.driver, authorizer=lambda a, token: False)
        with self.assertRaises(PermissionError):
            denied.execute(self.action, authorization="invalid")
        self.assertFalse(self.launches)

    def test_authorized_launch_is_request_not_verified_outcome(self):
        allowed = ComputerInteractionService(
            self.driver, authorizer=lambda action, token: (
                token == "fixture-authorized" and action.target == "example"
            ),
        )
        result = allowed.execute(self.action, authorization="fixture-authorized")
        self.assertEqual(result["state"], "requested")
        self.assertFalse(result["observed"])
        self.assertEqual(result["verification"], "window_or_process_observation_required")
        self.assertEqual(len(self.launches), 1)
        argv, kwargs = self.launches[0]
        self.assertEqual(argv, [str(self.executable.resolve())])
        self.assertIs(kwargs["shell"], False)
        self.assertEqual(kwargs["cwd"], str(self.executable.resolve().parent))

    def test_non_launch_input_passes_through(self):
        result = self.driver.execute(ComputerAction(ComputerActionKind.KEY_PRESS, key="enter"))
        self.assertEqual(result["kind"], "key_press")
