"""Windows 11 Notepad acceptance adapter for reusable governed ValuePattern.

Thin application-specific policy only: bind to enrolled app 'notepad',
Document control type with empty automation ID, and at most one visible tab.
All authorization, window pinning, blank checks, writes and verification
are provided by the reusable, opt-in UIA ValuePattern subsystem.
"""
from __future__ import annotations

from .uia_value_control import (
    BoundUIAValueSession,
    GovernedSingleValueWorkflow,
    GovernedUIAValueDispatch,
    ValueControlScope,
)


NOTEPAD_SCOPE = ValueControlScope(
    app_id="notepad",
    control_type="Document",
    automation_id="",
    max_visible_tabs=1,
)


class NotepadDocumentVerifier(BoundUIAValueSession):
    """Notepad-specific pre-approved scope, retaining the live-tested interface."""

    APP_ID = NOTEPAD_SCOPE.app_id
    SELECTOR = NOTEPAD_SCOPE.selector

    def __init__(self, uia_driver):
        super().__init__(uia_driver, NOTEPAD_SCOPE)


class NotepadDocumentDispatch(GovernedUIAValueDispatch):
    """Notepad-specific adapter, using the existing per-action service gate."""

    def __init__(self, ui_driver, verifier):
        if not isinstance(verifier, NotepadDocumentVerifier):
            raise TypeError("NotepadDocumentVerifier required")
        super().__init__(ui_driver, verifier)


class SupervisedNotepadDocument(GovernedSingleValueWorkflow):
    """One authorized blank Notepad Document write; never a file-save tool."""

    TEXT_MAX = BoundUIAValueSession.MAX_TEXT

    def __init__(self, computer, *, authorizations, verifier,
                 stop_requested=lambda: False):
        if not isinstance(verifier, NotepadDocumentVerifier):
            raise TypeError("NotepadDocumentVerifier required")
        super().__init__(
            computer,
            authorizations=authorizations,
            session=verifier,
            stop_requested=stop_requested,
        )
        self.verifier = verifier
