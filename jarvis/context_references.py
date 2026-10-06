class ReferenceResolutionError(ValueError):
    pass


class ContextReferenceResolver:
    """Resolve only explicit, deterministic recent references."""

    PROJECT = {"this project", "the project", "our project"}
    OBJECT = {"this", "that", "it", "this thing", "that thing"}
    RESULT = {"that result", "those results", "what you found", "the results"}
    REFERENCES = PROJECT | OBJECT | RESULT

    def is_reference(self, phrase):
        return isinstance(phrase, str) and phrase.strip().lower() in self.REFERENCES

    def resolve(self, phrase, *, active_project=None, active_object=None, recent_objects=()):
        value = (phrase or "").strip().lower()
        if value in self.PROJECT and active_project:
            return {"type": "project", "id": active_project}
        if value in self.OBJECT and active_object:
            return {"type": "object", "id": active_object}
        if value in self.RESULT and recent_objects:
            return {"type": "object", "id": str(recent_objects[-1])}
        raise ReferenceResolutionError("reference is ambiguous; clarification required")
