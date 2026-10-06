from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Callable, Iterable

from .expansion_models import ObservationEnvelope


class PerceptionState(str, Enum):
    AVAILABLE = "AVAILABLE"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"
    REQUIRES_SETUP = "REQUIRES_SETUP"


@dataclass
class PerceptionProvider:
    id: str
    kinds: tuple[str, ...]

    observe: Callable[..., Iterable[ObservationEnvelope]]

    state: PerceptionState = PerceptionState.AVAILABLE

    description: str = ""

    execution: str = "unspecified"
    source_types: tuple[str, ...] = ()
    capture_trigger: str = "explicit_request"
    retention: str = "structured_observation_only"
    max_input_bytes: int | None = None
    timeout_seconds: float | None = None
    confidence_semantics: str = "provider_reported_evidence_not_truth"
    raw_media_leaves_pc: bool | None = None
    stop_behavior: str = "checked_before_observation"


class PerceptionRegistry:
    def __init__(self):
        self._providers: dict[str, PerceptionProvider] = {}

    def register(self, provider: PerceptionProvider):
        if not isinstance(provider, PerceptionProvider):
            raise TypeError("PerceptionProvider required")

        if not provider.id:
            raise ValueError("provider id required")

        if provider.id in self._providers:
            raise ValueError("duplicate provider")

        if not callable(provider.observe):
            raise TypeError("provider observe must be callable")

        self._providers[provider.id] = provider

        return provider

    def get(self, provider_id):
        return self._providers.get(provider_id)

    def available_for(self, kind: str):
        return tuple(
            provider
            for provider in self._providers.values()
            if kind in provider.kinds
            and provider.state in {
                PerceptionState.AVAILABLE,
                PerceptionState.DEGRADED,
            }
        )

    def observe(
        self,
        provider_id,
        *,
        endpoint_id,
        **kwargs,
    ):
        provider = self._providers.get(provider_id)

        if not provider:
            raise KeyError(provider_id)

        if provider.state not in {
            PerceptionState.AVAILABLE,
            PerceptionState.DEGRADED,
        }:
            raise RuntimeError(
                f"provider unavailable: {provider_id}"
            )

        observations = provider.observe(
            endpoint_id=endpoint_id,
            **kwargs,
        )

        result = []

        for observation in observations:
            if not isinstance(
                observation,
                ObservationEnvelope,
            ):
                raise TypeError(
                    "perception providers must return "
                    "ObservationEnvelope objects"
                )

            result.append(observation)

        return tuple(result)

    def public(self):
        return [
            {
                "id": provider.id,
                "kinds": list(provider.kinds),
                "state": provider.state.value,
                "description": provider.description,
                "contract": {
                    "execution": provider.execution,
                    "source_types": list(provider.source_types),
                    "capture_trigger": provider.capture_trigger,
                    "retention": provider.retention,
                    "max_input_bytes": provider.max_input_bytes,
                    "timeout_seconds": provider.timeout_seconds,
                    "confidence_semantics": provider.confidence_semantics,
                    "raw_media_leaves_pc": provider.raw_media_leaves_pc,
                    "stop_behavior": provider.stop_behavior,
                },
            }
            for provider in self._providers.values()
        ]
