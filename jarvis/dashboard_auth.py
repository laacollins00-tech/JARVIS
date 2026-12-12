"""Single-owner dashboard login; separate from tool and action authorization."""
from contextlib import closing
import getpass
import hashlib
import hmac
from http.cookies import SimpleCookie, CookieError
import os
from pathlib import Path
import re
import secrets
import sqlite3
import sys
from time import monotonic, time

COOKIE = "jarvis_operator"
SESSION_SECONDS = 8 * 60 * 60
ITERATIONS = 600_000


def valid_password(password):
    return type(password) is str and 12 <= len(password) <= 256


def verifier(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)


class OperatorSessions:
    def __init__(self, root, *, clock=monotonic, wall=time):
        self.path = Path(root) / ".runtime" / "dashboard-auth" / "operator.sqlite3"
        self.clock = clock
        self.wall = wall
        self._sessions = {}

    def _connect(self):
        return sqlite3.connect(self.path.resolve().as_uri() + "?mode=rw", uri=True, timeout=2)

    def enroll(self, password):
        """Trusted local terminal only. Never replace an existing verifier."""
        if not valid_password(password):
            raise ValueError("Choose a passphrase of 12–256 characters")
        salt = secrets.token_bytes(32)
        digest = verifier(password, salt)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        # An interrupted setup fails closed; do not auto-delete or reset it.
        with closing(self._connect()) as db, db:
            db.execute("CREATE TABLE operator (id INTEGER PRIMARY KEY CHECK(id=1), "
                       "salt BLOB NOT NULL, digest BLOB NOT NULL, "
                       "failures INTEGER NOT NULL, blocked_until REAL NOT NULL)")
            db.execute("INSERT INTO operator VALUES (1, ?, ?, 0, 0)", (salt, digest))
        self._sessions.clear()

    def login(self, password):
        if not valid_password(password):
            return None
        try:
            with closing(self._connect()) as db, db:
                db.execute("BEGIN IMMEDIATE")
                row = db.execute("SELECT salt,digest,failures,blocked_until FROM operator WHERE id=1").fetchone()
                if row is None or len(row[0]) != 32 or len(row[1]) != 32:
                    return None
                salt, digest, failures, blocked = row
                now = self.wall()
                if now < blocked:
                    return None
                valid = hmac.compare_digest(verifier(password, salt), digest)
                failures = 0 if valid else failures + 1
                blocked = now + 300 if failures >= 5 else 0
                db.execute("UPDATE operator SET failures=?, blocked_until=? WHERE id=1",
                           (failures, blocked))
        except (OSError, sqlite3.Error, ValueError, TypeError, UnicodeError):
            return None
        if not valid:
            return None
        self._sessions.clear()  # one active owner browser session
        token = secrets.token_urlsafe(32)
        self._sessions[hashlib.sha256(token.encode("ascii")).digest()] = self.clock() + SESSION_SECONDS
        return token

    @staticmethod
    def token_digest(header):
        if type(header) is not str or len(header) > 8192:
            return None
        # Reject ambiguous duplicate credentials rather than picking one.
        if sum(part.strip().split("=", 1)[0] == COOKIE for part in header.split(";")) != 1:
            return None
        try:
            cookies = SimpleCookie()
            cookies.load(header)
            value = cookies[COOKIE].value
        except (CookieError, KeyError, ValueError):
            return None
        if not re.fullmatch(r"[A-Za-z0-9_-]{43}", value):
            return None
        return hashlib.sha256(value.encode("ascii")).digest()

    def authorized(self, header):
        key = self.token_digest(header)
        now = self.clock()
        self._sessions = {k: expires for k, expires in self._sessions.items() if expires > now}
        return key is not None and key in self._sessions and self.path.is_file()

    def logout(self, header):
        key = self.token_digest(header)
        if key is not None:
            self._sessions.pop(key, None)

    @staticmethod
    def cookie(token):
        # Loopback HTTP is not TLS. Do not claim a Secure-cookie/TLS boundary.
        return COOKIE + "=" + token + "; Path=/; HttpOnly; SameSite=Strict"

    @staticmethod
    def expired_cookie():
        return COOKIE + "=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"


def main():
    if sys.argv[1:] != ["enroll"] or not sys.stdin.isatty():
        print("Run interactively: python -m jarvis.dashboard_auth enroll")
        return 1
    sessions = OperatorSessions(Path(__file__).resolve().parents[1])
    if sessions.path.exists():
        print("Already enrolled. Existing credentials were not changed.")
        return 1
    first = getpass.getpass("Choose dashboard passphrase (12–256 characters): ")
    if first != getpass.getpass("Repeat dashboard passphrase: "):
        print("Passphrases do not match.")
        return 1
    try:
        sessions.enroll(first)
    except (OSError, ValueError, sqlite3.Error):
        print("Enrollment failed; existing files were not overwritten.")
        return 1
    print("Dashboard login enrolled. Open the local dashboard and sign in.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
