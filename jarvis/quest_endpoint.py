from __future__ import annotations

from dataclasses import dataclass, field

from .endpoint_registry import Endpoint


QUEST_INPUTS = (
    "voice",
    "controller",
    "head_pose",
)

QUEST_OUTPUTS = (
    "text",
    "audio",
    "3d-ui",
    "spatial-ui",
)

QUEST_INTERACTIONS = (
    "voice",
    "controller",
    "head_pose",
)


@dataclass
class QuestEndpointProfile:
    endpoint_id: str = "quest-3"

    name: str = "Meta Quest 3"

    gaze_supported: bool = False
    hand_tracking_supported: bool = False

    metadata: dict = field(
        default_factory=dict
    )

    def endpoint(self):
        interactions = list(
            QUEST_INTERACTIONS
        )

        inputs = list(
            QUEST_INPUTS
        )

        if self.gaze_supported:
            interactions.append(
                "gaze"
            )

            inputs.append(
                "gaze"
            )

        if self.hand_tracking_supported:
            interactions.append(
                "gesture"
            )

            inputs.append(
                "gesture"
            )

        return Endpoint(
            id=self.endpoint_id,
            type="quest",
            name=self.name,
            input_capabilities=tuple(
                inputs
            ),
            output_capabilities=(
                QUEST_OUTPUTS
            ),
            interaction_capabilities=tuple(
                interactions
            ),
            connected=False,
            presence="DISCONNECTED",
            trusted_operator=False,
            metadata={
                **self.metadata,
                "gaze_supported":
                    self.gaze_supported,
                "hand_tracking_supported":
                    self.hand_tracking_supported,
            },
        )


def register_quest(
    endpoints,
    profile=None,
):
    profile = (
        profile
        or QuestEndpointProfile()
    )

    existing = endpoints.get(
        profile.endpoint_id
    )

    if existing:
        return existing

    return endpoints.register(
        profile.endpoint()
    )
