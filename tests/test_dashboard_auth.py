"""Local authentication contract tests; never use the real owner runtime."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from jarvis.dashboard_auth import OperatorSessions, COOKIE, SESSION_SECONDS


class DashboardAuthTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.tick = 100.0
        self.wall = 500.0
        self.auth = OperatorSessions(self.root, clock=lambda: self.tick, wall=lambda: self.wall)
        self.password = 'synthetic test fixture passphrase'

    def test_not_enrolled_fails_closed(self):
        self.assertIsNone(self.auth.login(self.password))
        self.assertFalse(self.auth.path.exists())
        self.assertFalse(self.auth.authorized(''))

    def test_session_expiry_logout_and_restart(self):
        self.auth.enroll(self.password)
        token = self.auth.login(self.password)
        cookie = COOKIE + '=' + token
        self.assertTrue(self.auth.authorized(cookie))
        self.assertFalse(self.auth.authorized(cookie + '; ' + cookie))
        self.assertFalse(OperatorSessions(self.root).authorized(cookie))
        self.auth.logout(cookie)
        self.assertFalse(self.auth.authorized(cookie))
        token = self.auth.login(self.password)
        self.tick += SESSION_SECONDS
        self.assertFalse(self.auth.authorized(COOKIE + '=' + token))

    def test_throttle_persists_and_no_automatic_reenrollment(self):
        self.auth.enroll(self.password)
        for _ in range(5):
            self.assertIsNone(self.auth.login('incorrect fixture passphrase'))
        other = OperatorSessions(self.root, clock=lambda: self.tick, wall=lambda: self.wall)
        self.assertIsNone(other.login(self.password))
        self.wall += 301
        self.assertIsNotNone(other.login(self.password))
        with self.assertRaises(FileExistsError):
            other.enroll('different fixture passphrase')

    def test_new_login_revokes_previous_cookie(self):
        self.auth.enroll(self.password)
        old = self.auth.login(self.password)
        new = self.auth.login(self.password)
        self.assertFalse(self.auth.authorized(COOKIE + '=' + old))
        self.assertTrue(self.auth.authorized(COOKIE + '=' + new))
        self.assertIn('HttpOnly; SameSite=Strict', self.auth.cookie(new))


if __name__ == '__main__':
    unittest.main()
