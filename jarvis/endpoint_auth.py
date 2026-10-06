from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import secrets
from threading import RLock
from time import time


@dataclass(frozen=True)
class EndpointSession:
    id: str
    endpoint_id: str
    trusted_operator: bool
    created_at: float
    expires_at: float

    def public(self):
        return asdict(self)


class EndpointAuthenticationError(PermissionError):
    pass


class EndpointAuthenticator:
    """In-memory endpoint credential and session foundation.

    Credentials and session tokens are never included in public inventory.
    Registration is an internal setup operation; no dashboard route exposes it.
    """

    def __init__(self, clock=time, default_ttl=300):
        self._clock = clock
        self._default_ttl = default_ttl
        self._credentials = {}
        self._sessions = {}
        self._lock = RLock()

    @staticmethod
    def _credential_digest(endpoint_id, credential):
        if not isinstance(credential, str) or not 32 <= len(credential) <= 512:
            raise ValueError("endpoint credential must be 32-512 characters")
        return hashlib.sha256((endpoint_id + "\0" + credential).encode("utf-8")).digest()

    @staticmethod
    def _token_digest(token):
        if not isinstance(token, str) or not 32 <= len(token) <= 512:
            raise EndpointAuthenticationError("invalid endpoint session")
        return hashlib.sha256(token.encode("utf-8")).digest()

    def register(self, endpoint_id, credential, *, trusted_operator=False):
        endpoint_id = str(endpoint_id or "").strip()
        if not endpoint_id:
            raise ValueError("endpoint_id required")
        digest = self._credential_digest(endpoint_id, credential)
        with self._lock:
            if endpoint_id in self._credentials:
                raise ValueError("duplicate endpoint credential")
            self._credentials[endpoint_id] = (digest, bool(trusted_operator))
        return {"endpoint_id": endpoint_id, "trusted_operator": bool(trusted_operator)}

    def authenticate(self, endpoint_id, credential, *, ttl=None):
        endpoint_id = str(endpoint_id or "").strip()
        candidate = self._credential_digest(endpoint_id, credential)
        with self._lock:
            stored = self._credentials.get(endpoint_id)
            if stored is None or not secrets.compare_digest(candidate, stored[0]):
                raise EndpointAuthenticationError("endpoint authentication failed")
            lifetime = self._default_ttl if ttl is None else int(ttl)
            if not 1 <= lifetime <= 3600:
                raise ValueError("endpoint session ttl must be 1-3600 seconds")
            now = float(self._clock())
            token = secrets.token_urlsafe(32)
            session = EndpointSession(
                id=secrets.token_urlsafe(18),
                endpoint_id=endpoint_id,
                trusted_operator=stored[1],
                created_at=now,
                expires_at=now + lifetime,
            )
            self._sessions[self._token_digest(token)] = session
            return token, session

    def validate(self, endpoint_id, token):
        digest = self._token_digest(token)
        with self._lock:
            session = self._sessions.get(digest)
            if session is None or session.endpoint_id != endpoint_id:
                raise EndpointAuthenticationError("invalid endpoint session")
            if float(self._clock()) >= session.expires_at:
                self._sessions.pop(digest, None)
                raise EndpointAuthenticationError("expired endpoint session")
            return session

    def revoke(self, token):
        digest = self._token_digest(token)
        with self._lock:
            return self._sessions.pop(digest, None) is not None

    def active(self, endpoint_id):
        now = float(self._clock())
        with self._lock:
            expired = [key for key, value in self._sessions.items() if now >= value.expires_at]
            for key in expired:
                self._sessions.pop(key, None)
            return any(value.endpoint_id == endpoint_id for value in self._sessions.values())

    def public(self):
        now = float(self._clock())
        with self._lock:
            registered = [
                {"endpoint_id": endpoint_id, "trusted_operator": value[1]}
                for endpoint_id, value in self._credentials.items()
            ]
            sessions = [session.public() for session in self._sessions.values() if now < session.expires_at]
        return {"registered": registered, "active_sessions": sessions}
