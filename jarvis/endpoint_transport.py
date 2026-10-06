from __future__ import annotations

from dataclasses import dataclass
from threading import RLock
from typing import Callable

from .endpoint_protocol import EndpointMessage


class EndpointTransportError(RuntimeError):
    pass


@dataclass
class TransportConnection:
    endpoint_id: str
    send: Callable[[EndpointMessage], None]
    connected: bool = True


class EndpointTransportHub:
    """
    Transport-neutral endpoint routing.

    This class deliberately knows nothing about WebSockets, HTTP, Quest,
    Bluetooth, LAN discovery, or authentication.

    Concrete transports attach qualified connections to this hub.
    """

    def __init__(self):
        self._connections: dict[str, TransportConnection] = {}
        self._lock = RLock()

    def attach(
        self,
        endpoint_id: str,
        send: Callable[[EndpointMessage], None],
    ):
        endpoint_id = str(endpoint_id or "").strip()

        if not endpoint_id:
            raise ValueError("endpoint_id required")

        if not callable(send):
            raise TypeError("send must be callable")

        with self._lock:
            self._connections[endpoint_id] = TransportConnection(
                endpoint_id=endpoint_id,
                send=send,
            )

    def detach(self, endpoint_id: str):
        with self._lock:
            connection = self._connections.pop(endpoint_id, None)

        if connection:
            connection.connected = False

    def connected(self, endpoint_id: str) -> bool:
        with self._lock:
            connection = self._connections.get(endpoint_id)

            return bool(
                connection
                and connection.connected
            )

    def send(
        self,
        endpoint_id: str,
        message: EndpointMessage,
    ):
        if not isinstance(message, EndpointMessage):
            raise TypeError("EndpointMessage required")

        if message.endpoint_id != endpoint_id:
            raise ValueError("message endpoint does not match route")

        with self._lock:
            connection = self._connections.get(endpoint_id)

        if not connection or not connection.connected:
            raise EndpointTransportError(
                f"endpoint unavailable: {endpoint_id}"
            )

        connection.send(message)

    def broadcast(
        self,
        message_factory,
        endpoint_ids=None,
    ):
        with self._lock:
            ids = list(
                endpoint_ids
                if endpoint_ids is not None
                else self._connections.keys()
            )

        failures = {}

        for endpoint_id in ids:
            try:
                self.send(
                    endpoint_id,
                    message_factory(endpoint_id),
                )

            except Exception as exc:
                failures[endpoint_id] = str(exc)

        return failures

    def inventory(self):
        with self._lock:
            return [
                {
                    "endpoint_id": endpoint_id,
                    "connected": connection.connected,
                }
                for endpoint_id, connection
                in self._connections.items()
            ]
