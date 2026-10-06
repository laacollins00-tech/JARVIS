from __future__ import annotations

from .browser_models import BrowserPage
from .expansion_models import ObservationEnvelope, ObservationKind


class BrowserObservationProvider:
    ID = "browser.page"

    def observation(
        self,
        *,
        endpoint_id,
        page: BrowserPage,
        session_id=None,
        project_id=None,
    ):
        if not isinstance(page, BrowserPage):
            raise TypeError("BrowserPage required")

        return ObservationEnvelope(
            kind=ObservationKind.TEXT,
            endpoint_id=endpoint_id,
            session_id=session_id,
            project_id=project_id,
            source_provider=self.ID,
            confidence=1.0,
            payload={
                "type": "browser_page",
                "url": page.url,
                "title": page.title,
                "text": page.text,
                "links": list(page.links),
                "observed_at": page.observed_at,
            },
        )
