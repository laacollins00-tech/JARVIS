"""Contract tests for opt-in, in-memory app permissions."""
import unittest

from jarvis.app_permissions import ApplicationPermissionAuthority, ApplicationAccessDenied
from jarvis.computer_interaction import ComputerAction, ComputerActionKind, ComputerInteractionService
from jarvis.expansion_platform import ExpansionPlatform


class CountingDriver:
    def __init__(self):
        self.executed = []
    def execute(self, action):
        self.executed.append(action)
        return {"state": "requested", "observed": False}


class PermissionsTests(unittest.TestCase):
    def setUp(self):
        self.now = [100.0]
        self.authority = ApplicationPermissionAuthority(clock=lambda: self.now[0])
        self.secret = self.authority.enroll_operator()
        self.action = ComputerAction(ComputerActionKind.UIA_INVOKE, target="editor", metadata={
            "automation_id": "save", "control_type": "Button",
        })
        self.driver = CountingDriver()
        self.computer = ComputerInteractionService(self.driver, authorizer=self.authority.authorize)

    def test_default_deny_without_grant(self):
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.issue(self.secret, self.action)
        self.assertFalse(self.authority.authorize(self.action, None))
        self.assertFalse(self.driver.executed)

    def test_scoped_grant_and_one_use_token(self):
        self.authority.grant(self.secret, "editor", {ComputerActionKind.UIA_INVOKE.value})
        permit = self.authority.issue(self.secret, self.action)
        self.computer.execute(self.action, authorization=permit)
        self.assertEqual(len(self.driver.executed), 1)
        with self.assertRaises(PermissionError):
            self.computer.execute(self.action, authorization=permit)
        self.assertEqual(len(self.driver.executed), 1)

    def test_tampered_action_consumes_ticket_and_denies(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        permit = self.authority.issue(self.secret, self.action)
        changed = ComputerAction(ComputerActionKind.UIA_INVOKE, target="editor", metadata={
            "automation_id": "delete", "control_type": "Button",
        })
        with self.assertRaises(PermissionError):
            self.computer.execute(changed, authorization=permit)
        with self.assertRaises(PermissionError):
            self.computer.execute(self.action, authorization=permit)
        self.assertFalse(self.driver.executed)

    def test_per_app_and_operation_scope(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.issue(self.secret, ComputerAction(ComputerActionKind.UIA_INSPECT, target="editor"))
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.issue(self.secret, ComputerAction(ComputerActionKind.UIA_INVOKE, target="browser"))
        self.assertFalse(self.driver.executed)

    def test_expired_permit_and_grant(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"}, duration=5)
        permit = self.authority.issue(self.secret, self.action, lifetime=15)
        self.now[0] += 6
        with self.assertRaises(PermissionError):
            self.computer.execute(self.action, authorization=permit)
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.issue(self.secret, self.action)

    def test_revocation_invalidates_outstanding_permits(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        permit = self.authority.issue(self.secret, self.action)
        self.authority.revoke(self.secret, "editor")
        with self.assertRaises(PermissionError):
            self.computer.execute(self.action, authorization=permit)
        self.assertFalse(self.driver.executed)

    def test_grant_epoch_invalidates_prior_permit(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        permit = self.authority.issue(self.secret, self.action)
        self.authority.grant(self.secret, "other", {"uia_invoke"})
        with self.assertRaises(PermissionError):
            self.computer.execute(self.action, authorization=permit)

    def test_invalid_owner_cannot_enroll_grant_or_issue(self):
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.enroll_operator()
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.grant("not-the-owner", "editor", {"uia_invoke"})
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.issue("not-the-owner", self.action)

    def test_stop_cannot_be_resumed_by_owner_or_agent(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        permit = self.authority.issue(self.secret, self.action)
        self.authority.stop()
        self.assertFalse(self.authority.authorize(self.action, permit))
        with self.assertRaises(ApplicationAccessDenied):
            self.authority.grant(self.secret, "editor", {"uia_invoke"})
        self.assertTrue(self.authority.status()["stopped"])

    def test_invalid_payload_cannot_issue_permit(self):
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        for metadata in ({"unexpected": float("nan")}, {"bad": object()}):
            with self.subTest(metadata=metadata):
                bad = ComputerAction(ComputerActionKind.UIA_INVOKE, target="editor", metadata=metadata)
                with self.assertRaises(ApplicationAccessDenied):
                    self.authority.issue(self.secret, bad)


    def test_explicit_preview_install_does_not_override_authorizer(self):
        class Platform:
            def __init__(self):
                self.computer = ComputerInteractionService(CountingDriver())
        platform = Platform()
        ExpansionPlatform.configure_preview_app_permission_authority(platform, self.authority)
        self.assertTrue(callable(platform.computer.authorizer))
        self.authority.grant(self.secret, "editor", {"uia_invoke"})
        ticket = self.authority.issue(self.secret, self.action)
        platform.computer.execute(self.action, authorization=ticket)
        with self.assertRaises(PermissionError):
            ExpansionPlatform.configure_preview_app_permission_authority(platform, self.authority)
        self.assertEqual(len(platform.computer.driver.executed), 1)

    def test_preview_install_refuses_unenrolled_operator(self):
        class Platform:
            def __init__(self):
                self.computer = ComputerInteractionService(CountingDriver())
        platform = Platform()
        fresh = ApplicationPermissionAuthority()
        with self.assertRaises(PermissionError):
            ExpansionPlatform.configure_preview_app_permission_authority(platform, fresh)
        self.assertIsNone(platform.computer.authorizer)

    def test_explicit_no_auto_enrollment(self):
        self.assertEqual(self.authority.status()["active_app_grants"], [])
        self.assertTrue(self.authority.status()["preview_only"])
        self.assertFalse(self.authority.status()["real_windows_authentication"])
