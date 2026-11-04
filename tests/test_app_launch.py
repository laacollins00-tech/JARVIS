"""Contract tests for governed application launching; no real processes spawned."""
import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace

from jarvis.app_launch import ApprovedAppCatalog, ApprovedWindowsAppDriver
from jarvis.foreground_app_guard import ForegroundAppGuard, ForegroundIdentityUnavailable
from jarvis.expansion_platform import ExpansionPlatform
from jarvis.uia_app_driver import UIAutomationDispatchDriver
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


    def test_foreground_guard_denies_missing_target_and_wrong_app(self):
        class Identity:
            def __init__(self, path):
                self.path = path

            def foreground(self):
                return {"pid": 123, "path": self.path}

        guard = ForegroundAppGuard(
            FakeInputDriver(), self.catalog,
            identity=Identity(Path(self.temp.name) / "other.exe"),
        )
        with self.assertRaises(PermissionError):
            guard.execute(ComputerAction(ComputerActionKind.KEY_PRESS, key="enter"))
        with self.assertRaises(PermissionError):
            guard.execute(ComputerAction(
                ComputerActionKind.KEY_PRESS, target="example", key="enter",
            ))

    def test_foreground_guard_denies_unavailable_identity(self):
        class BrokenIdentity:
            def foreground(self):
                raise ForegroundIdentityUnavailable("access denied")

        guard = ForegroundAppGuard(
            FakeInputDriver(), self.catalog, identity=BrokenIdentity(),
        )
        with self.assertRaises(ForegroundIdentityUnavailable):
            guard.execute(ComputerAction(
                ComputerActionKind.KEY_PRESS, target="example", key="enter",
            ))

    def test_foreground_guard_accepts_exact_app_but_does_not_claim_success(self):
        class Identity:
            def __init__(self, path):
                self.path = path

            def foreground(self):
                return {"pid": 4321, "path": self.path}

        guard = ForegroundAppGuard(
            FakeInputDriver(), self.catalog,
            identity=Identity(self.executable.resolve()),
        )
        result = guard.execute(ComputerAction(
            ComputerActionKind.KEY_PRESS, target="example", key="enter",
        ))
        self.assertFalse(result["observed"])
        self.assertEqual(result["foreground_pid_at_dispatch"], 4321)
        self.assertEqual(result["verification"], "post_action_observation_required")

    def test_foreground_guard_requires_actual_enrollment(self):
        class Identity:
            def foreground(self):
                raise AssertionError("should deny before observation")

        guard = ForegroundAppGuard(FakeInputDriver(), self.catalog, identity=Identity())
        with self.assertRaises(PermissionError):
            guard.execute(ComputerAction(
                ComputerActionKind.KEY_PRESS, target="unknown", key="enter",
            ))


    def test_platform_wiring_requires_external_authority(self):
        platform = SimpleNamespace(
            computer=ComputerInteractionService(FakeInputDriver()),
        )
        with self.assertRaises(PermissionError):
            ExpansionPlatform.configure_approved_app_launch(platform, self.catalog)
        self.assertIsInstance(platform.computer.driver, FakeInputDriver)

    def test_platform_rejects_catalog_switch_and_double_setup(self):
        executable = self.executable.resolve()
        class Foreground:
            def foreground(self):
                return {
                    "path": executable,
                    "pid": 123,
                    "hwnd": 55,
                }

        platform = SimpleNamespace(computer=ComputerInteractionService(
            FakeInputDriver(), authorizer=lambda action, token: token == "approved"
        ))
        ExpansionPlatform.configure_approved_app_launch(
            platform, self.catalog, foreground_identity=Foreground()
        )
        with self.assertRaises(RuntimeError):
            ExpansionPlatform.configure_approved_app_launch(platform, self.catalog)
        with self.assertRaises(PermissionError):
            ExpansionPlatform.configure_approved_app_uia(platform, ApprovedAppCatalog())
        ExpansionPlatform.configure_approved_app_uia(
            platform, self.catalog, foreground_identity=Foreground(),
            uia_backend=SimpleNamespace(controls=lambda hwnd, pid: []),
        )
        self.assertIsInstance(platform.computer.driver, UIAutomationDispatchDriver)
        with self.assertRaises(RuntimeError):
            ExpansionPlatform.configure_approved_app_launch(
                platform, self.catalog, foreground_identity=Foreground()
            )
        self.assertIsInstance(platform.computer.driver, UIAutomationDispatchDriver)
        result = platform.computer.execute(
            ComputerAction(ComputerActionKind.UIA_INSPECT, target="example"),
            authorization="approved",
        )
        self.assertEqual(result["state"], "observed")
        self.assertEqual(result["controls"], [])

    def test_launch_does_not_leak_parent_environment_secrets(self):
        authorized = ComputerInteractionService(
            self.driver,
            authorizer=lambda action, token: token == "explicit-permit",
        )
        with patch.dict(os.environ, {
            "JARVIS_API_KEY": "private-token-not-for-child",
            "OPENAI_API_KEY": "private-openai-key",
            "SystemRoot": "C:\\Windows",
        }):
            authorized.execute(self.action, authorization="explicit-permit")
        self.assertEqual(len(self.launches), 1)
        command, kwargs = self.launches[0]
        self.assertNotIn("JARVIS_API_KEY", kwargs["env"])
        self.assertNotIn("OPENAI_API_KEY", kwargs["env"])
        allowed = {key.upper(): value for key, value in kwargs["env"].items()}
        self.assertEqual(allowed["SYSTEMROOT"], "C:\\Windows")
        self.assertIs(kwargs["stdin"], __import__("subprocess").DEVNULL)
        self.assertIs(kwargs["stdout"], __import__("subprocess").DEVNULL)
        self.assertIs(kwargs["stderr"], __import__("subprocess").DEVNULL)

    def test_non_launch_input_passes_through(self):
        result = self.driver.execute(ComputerAction(ComputerActionKind.KEY_PRESS, key="enter"))
        self.assertEqual(result["kind"], "key_press")
