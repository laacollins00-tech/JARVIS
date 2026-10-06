from __future__ import annotations

from dataclasses import dataclass, field, asdict
from threading import RLock
from time import time
from uuid import uuid4

from .endpoint_protocol import (
    EndpointMessage,
    MessageType,
)


@dataclass
class SharedState:
    revision: int = 0

    active_project: str | None = None
    active_subject: str | None = None
    active_run: str | None = None

    mode: str = "idle"

    visible_objects: list[str] = field(
        default_factory=list
    )

    updated_at: float = field(
        default_factory=time
    )


class StateSynchronizer:
    """
    Synchronizes PRESENTATIONAL state between endpoints.

    This is not an authority store.

    Synced state cannot:
    - grant permissions
    - confirm actions
    - establish execution success
    - replace receipts
    """

    def __init__(
        self,
        transport,
    ):
        self.transport = transport

        self._state = SharedState()
        self._lock = RLock()

    def snapshot(self):
        with self._lock:
            return asdict(self._state)

    def update(
        self,
        **changes,
    ):
        allowed = {
            "active_project",
            "active_subject",
            "active_run",
            "mode",
            "visible_objects",
        }

        unknown = (
            set(changes)
            - allowed
        )

        if unknown:
            raise ValueError(
                "unsupported shared-state fields: "
                + ", ".join(
                    sorted(unknown)
                )
            )

        if "visible_objects" in changes:
            value = changes["visible_objects"]
            if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
                raise ValueError("visible_objects must be a list of strings")
            changes = {**changes, "visible_objects": list(value)}

        if "mode" in changes and (
            not isinstance(changes["mode"], str)
            or not changes["mode"].strip()
            or len(changes["mode"]) > 80
        ):
            raise ValueError("invalid presentation mode")

        with self._lock:
            for key, value in changes.items():
                setattr(
                    self._state,
                    key,
                    value,
                )

            self._state.revision += 1
            self._state.updated_at = time()

            return self.snapshot()

    def snapshot_message(
        self,
        endpoint_id,
    ):
        return EndpointMessage(
            type=MessageType.STATE_SNAPSHOT,
            endpoint_id=endpoint_id,
            payload=self.snapshot(),
        )

    def delta_message(
        self,
        endpoint_id,
        changes,
    ):
        snapshot = self.update(
            **changes
        )

        return EndpointMessage(
            type=MessageType.STATE_DELTA,
            endpoint_id=endpoint_id,
            payload={
                "revision": snapshot[
                    "revision"
                ],
                "changes": changes,
            },
        )

    def send_snapshot(
        self,
        endpoint_id,
    ):
        message = self.snapshot_message(
            endpoint_id
        )

        self.transport.send(
            endpoint_id,
            message,
        )

        return message

    def broadcast_delta(
        self,
        changes,
        endpoint_ids,
    ):
        snapshot = self.update(
            **changes
        )

        failures = {}

        for endpoint_id in endpoint_ids:
            message = EndpointMessage(
                type=MessageType.STATE_DELTA,
                endpoint_id=endpoint_id,
                payload={
                    "revision": snapshot[
                        "revision"
                    ],
                    "changes": changes,
                },
            )

            try:
                self.transport.send(
                    endpoint_id,
                    message,
                )

            except Exception as exc:
                failures[
                    endpoint_id
                ] = str(exc)

        return {
            "revision": snapshot[
                "revision"
            ],
            "failures": failures,
        }
