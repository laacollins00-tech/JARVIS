from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from time import time
from urllib.parse import urlparse
from uuid import uuid4


class BrowserActionKind(str, Enum):
    NAVIGATE = "navigate"
    BACK = "back"
    FORWARD = "forward"
    RELOAD = "reload"

    CLICK = "click"
    TYPE = "type"
    SELECT = "select"

    READ_PAGE = "read_page"
    READ_LINKS = "read_links"

    DOWNLOAD = "download"


class BrowserEffect(str, Enum):
    READ = "READ"
    NAVIGATION = "NAVIGATION"
    LOCAL_WRITE = "LOCAL_WRITE"
    EXTERNAL_EFFECT = "EXTERNAL_EFFECT"


@dataclass(frozen=True)
class BrowserTarget:
    url: str

    def __post_init__(self):
        parsed = urlparse(self.url)
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("only HTTP(S) URLs are supported")
        if not parsed.hostname:
            raise ValueError("URL hostname required")

    @property
    def hostname(self):
        return (urlparse(self.url).hostname or "").lower()


@dataclass(frozen=True)
class BrowserAction:
    kind: BrowserActionKind
    target: BrowserTarget | None = None
    selector: str | None = None
    text: str | None = None
    value: str | None = None
    metadata: dict = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: float = field(default_factory=time)


@dataclass(frozen=True)
class BrowserPage:
    url: str
    title: str
    text: str
    links: tuple[dict, ...]
    observed_at: float = field(default_factory=time)

    def public(self):
        return asdict(self)


@dataclass(frozen=True)
class BrowserResult:
    action_id: str
    state: str
    observed_url: str | None = None
    page: BrowserPage | None = None
    receipt: dict | None = None
    error: str | None = None

    def public(self):
        result = asdict(self)
        if self.page:
            result["page"] = self.page.public()
        return result
