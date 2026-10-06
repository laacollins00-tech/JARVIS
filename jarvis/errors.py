class FoundationError(Exception):
    """A sanitized diagnostic; never interpolate raw input or exception messages."""

    def __init__(self, code, message, effect_state="not_attempted"):
        super().__init__(message)
        self.code = code
        self.effect_state = effect_state

    def result(self):
        return {"error": self.code, "message": str(self), "automatic_retry": False,
                "effect_state": self.effect_state}
