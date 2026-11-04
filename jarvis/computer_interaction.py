from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Protocol, Any


class ComputerActionKind(str, Enum):
    FOCUS_WINDOW = "focus_window"
    OPEN_APPROVED_APP = "open_approved_app"

    POINTER_MOVE = "pointer_move"
    POINTER_CLICK = "pointer_click"

    TYPE_TEXT = "type_text"
    KEY_PRESS = "key_press"

    UIA_INSPECT = "uia_inspect"
    UIA_INVOKE = "uia_invoke"
    UIA_SET_VALUE = "uia_set_value"


@dataclass(frozen=True)
class ComputerAction:
    kind: ComputerActionKind

    target: str | None = None

    x: int | None = None
    y: int | None = None

    text: str | None = None
    key: str | None = None

    metadata: dict | None = None


class ComputerDriver(Protocol):
    def execute(
        self,
        action: ComputerAction,
    ) -> dict:
        ...


class ComputerInteractionService:
    """
    Governed computer-effect dispatcher.

    This service deliberately has no built-in automation library.

    A platform-specific driver must be qualified and installed separately.

    The service requires authorization to be supplied by the existing
    JARVIS authority/confirmation layer.
    """

    def __init__(
        self,
        driver: ComputerDriver | None = None,
        *,
        authorizer=None,
    ):
        self.driver = driver
        self.authorizer = authorizer

    @property
    def available(self):
        return self.driver is not None and self.authorizer is not None

    @property
    def driver_available(self):
        return self.driver is not None

    def execute(
        self,
        action: ComputerAction,
        *,
        authorization=None,
    ):
        if not isinstance(
            action,
            ComputerAction,
        ):
            raise TypeError(
                "ComputerAction required"
            )

        if (
            self.authorizer is None
            or not self.authorizer(
                action,
                authorization,
            )
        ):
            raise PermissionError(
                "computer effects require verified external authorization"
            )

        if self.driver is None:
            raise RuntimeError(
                "computer driver unavailable"
            )

        return self.driver.execute(
            action
        )
