from dataclasses import dataclass


@dataclass(frozen=True)
class PerceptionPrivacyDecision:
    allowed: bool
    retain_pixels: bool
    retain_observation: bool
    reason: str


class PerceptionPrivacyPolicy:
    """Fail-closed capture/retention policy. Existing privacy/authority may be stricter."""

    def decide(self, source_kind, explicit_capture=False, private_mode=False):
        if private_mode:
            return PerceptionPrivacyDecision(False, False, False, "private mode")
        if source_kind in {"camera", "microphone"} and not explicit_capture:
            return PerceptionPrivacyDecision(
                False, False, False, "explicit capture required"
            )
        # Default: process transient pixels, retain structured observation only.
        return PerceptionPrivacyDecision(
            True, False, True, "bounded explicit perception"
        )
