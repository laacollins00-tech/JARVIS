from __future__ import annotations

from dataclasses import dataclass, field
from time import time

from .browser_models import BrowserAction, BrowserActionKind, BrowserPage, BrowserTarget


@dataclass
class BrowserSource:
    url: str
    title: str
    observed_at: float
    text_length: int


@dataclass
class BrowserResearchRun:
    query: str
    pages: list[BrowserPage] = field(default_factory=list)
    sources: list[BrowserSource] = field(default_factory=list)
    started_at: float = field(default_factory=time)
    completed_at: float | None = None


class BrowserResearchCoordinator:
    """Coordinate bounded multi-page navigation and reading only."""

    def __init__(self, browser_service, *, max_pages=10):
        self.browser = browser_service
        self.max_pages = max(1, min(int(max_pages), 25))

    def read_urls(self, urls, *, query="", context=None):
        urls = list(urls)
        if len(urls) > self.max_pages:
            raise ValueError("page limit exceeded")

        run = BrowserResearchRun(query=query)
        seen = set()

        for raw_url in urls:
            target = BrowserTarget(str(raw_url))
            normalized = target.url
            if normalized in seen:
                continue
            seen.add(normalized)

            self.browser.execute(
                BrowserAction(kind=BrowserActionKind.NAVIGATE, target=target),
                context=context,
            )
            result = self.browser.execute(
                BrowserAction(kind=BrowserActionKind.READ_PAGE),
                context=context,
            )
            if result.page is None:
                continue

            page = result.page
            run.pages.append(page)
            run.sources.append(
                BrowserSource(
                    url=page.url,
                    title=page.title,
                    observed_at=page.observed_at,
                    text_length=len(page.text),
                )
            )

        run.completed_at = time()
        return run
