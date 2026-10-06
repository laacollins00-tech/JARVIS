from __future__ import annotations

from .expansion_models import ObservationEnvelope
from .perception_models import SceneObservation


class AdvancedPerceptionService:
    """Coordinates qualified providers and privacy. No provider/hardware is assumed."""

    def __init__(
        self, providers, pipeline, privacy, sessions, stop_requested=None
    ):
        self.providers = providers
        self.pipeline = pipeline
        self.privacy = privacy
        self.sessions = sessions
        self.stop_requested = stop_requested or (lambda: False)

    def observe(
        self,
        session,
        provider_id,
        source_kind="camera",
        private_mode=False,
        **kwargs,
    ):
        if self.stop_requested():
            self.sessions.stop_all()
            raise RuntimeError("persistent Stop active")
        if not session.active or session not in self.sessions.active():
            raise RuntimeError("inactive perception session")
        if provider_id not in session.source_ids:
            raise PermissionError("provider is outside the explicit perception session")
        decision = self.privacy.decide(
            source_kind,
            explicit_capture=session.explicit,
            private_mode=private_mode,
        )
        if not decision.allowed:
            raise PermissionError(decision.reason)
        observations = self.providers.observe(
            provider_id,
            endpoint_id=session.endpoint_id,
            **kwargs,
        )
        result = []
        for observation in observations:
            scene = observation if isinstance(observation, SceneObservation) else None
            if isinstance(observation, ObservationEnvelope):
                scene = observation.payload.get("scene")
            if scene is None:
                scene = kwargs.get("scene")
            if scene is None:
                continue
            if not isinstance(scene, SceneObservation):
                raise TypeError("provider scene must be a SceneObservation")
            if scene.endpoint_id != session.endpoint_id:
                raise ValueError("provider scene endpoint mismatch")
            result.append(self.pipeline.run(scene))
        return tuple(result)
