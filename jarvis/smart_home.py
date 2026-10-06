from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class SmartHomeProvider:
    id: str

    discover: Callable
    read_state: Callable

    execute: Callable | None = None

    connected: bool = False


class SmartHomeRegistry:
    """
    Provider abstraction only.

    No cloud account, Home Assistant, Alexa, Google Home, or other
    provider is assumed to exist.
    """

    def __init__(self):
        self._providers = {}

    def register(
        self,
        provider: SmartHomeProvider,
    ):
        if not isinstance(
            provider,
            SmartHomeProvider,
        ):
            raise TypeError(
                "SmartHomeProvider required"
            )

        if not provider.id:
            raise ValueError(
                "provider id required"
            )

        if provider.id in self._providers:
            raise ValueError(
                "duplicate provider"
            )

        if not callable(provider.discover) or not callable(provider.read_state):
            raise TypeError(
                "provider discovery and state readers must be callable"
            )

        if provider.execute is not None and not callable(provider.execute):
            raise TypeError(
                "provider execute must be callable"
            )

        self._providers[
            provider.id
        ] = provider

        return provider

    def get(
        self,
        provider_id,
    ):
        return self._providers.get(
            provider_id
        )

    def public(self):
        return [
            {
                "id": provider.id,
                "connected":
                    provider.connected,
                "read_only":
                    provider.execute is None,
            }
            for provider
            in self._providers.values()
        ]
