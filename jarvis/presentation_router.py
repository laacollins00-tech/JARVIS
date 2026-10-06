from __future__ import annotations

from .expansion_models import (
    PresentationKind,
    PresentationPacket,
    PresentationTarget,
)
from .endpoint_protocol import (
    EndpointMessage,
    MessageType,
)


class PresentationRoutingError(RuntimeError):
    pass


class PresentationRouter:
    """
    Chooses an endpoint capable of presenting information and sends a
    presentation packet through the endpoint transport.

    This layer controls presentation only.

    It does not:
    - authorize actions
    - execute capabilities
    - confirm operations
    - alter receipts
    - override Stop
    """

    OUTPUT_MAP = {
        PresentationKind.TEXT: "text",
        PresentationKind.AUDIO: "audio",
        PresentationKind.PANEL_2D: "2d-ui",
        PresentationKind.OBJECT_3D: "3d-ui",
        PresentationKind.NOTIFICATION: "notification",
        PresentationKind.SPATIAL_OVERLAY: "spatial-ui",
    }

    def __init__(
        self,
        endpoints,
        transport,
    ):
        self.endpoints = endpoints
        self.transport = transport

    def supports(
        self,
        endpoint_id: str,
        kind: PresentationKind,
    ) -> bool:
        endpoint = self.endpoints.get(endpoint_id)

        if endpoint is None:
            return False

        required = self.OUTPUT_MAP[kind]

        outputs = set(
            getattr(
                endpoint,
                "output_capabilities",
                (),
            )
        )

        return required in outputs

    def choose(
        self,
        kind: PresentationKind,
        preferred_endpoint: str | None = None,
    ) -> str:
        if (
            preferred_endpoint
            and self.supports(
                preferred_endpoint,
                kind,
            )
        ):
            return preferred_endpoint

        for endpoint in self.endpoints.public():
            endpoint_id = endpoint["id"]

            if (
                endpoint.get("connected", True)
                and self.supports(
                    endpoint_id,
                    kind,
                )
            ):
                return endpoint_id

        raise PresentationRoutingError(
            f"No endpoint supports {kind.value}"
        )

    def packet(
        self,
        *,
        kind: PresentationKind,
        text: str | None = None,
        speech: str | None = None,
        object_data: dict | None = None,
        preferred_endpoint: str | None = None,
        object_id: str | None = None,
        priority: float = 0.5,
        run_id: str | None = None,
        subject: str | None = None,
    ) -> PresentationPacket:

        endpoint_id = self.choose(
            kind,
            preferred_endpoint,
        )

        target = PresentationTarget(
            endpoint_id=endpoint_id,
            kind=kind,
            object_id=object_id,
            priority=priority,
        )

        return PresentationPacket(
            target=target,
            text=text,
            speech=speech,
            object_data=object_data,
            run_id=run_id,
            subject=subject,
        )

    def send(
        self,
        packet: PresentationPacket,
        *,
        session_id: str | None = None,
    ):
        if not isinstance(
            packet,
            PresentationPacket,
        ):
            raise TypeError(
                "PresentationPacket required"
            )

        message = EndpointMessage(
            type=MessageType.PRESENTATION,
            endpoint_id=packet.target.endpoint_id,
            session_id=session_id,
            correlation_id=packet.run_id,
            payload=packet.public(),
        )

        self.transport.send(
            packet.target.endpoint_id,
            message,
        )

        return packet
