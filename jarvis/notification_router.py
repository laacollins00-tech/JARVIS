from __future__ import annotations


class NotificationRouter:
    """Routes proactive information to a local endpoint; it grants no authority."""

    def __init__(self, endpoints, presenter=None):
        self.endpoints = endpoints
        self.presenter = presenter

    def choose(self, preferred=None):
        if preferred:
            endpoint = self.endpoints.get(preferred)
            if endpoint and getattr(endpoint, "connected", False) and "notification" in getattr(endpoint, "output_capabilities", ()):
                return preferred
        for endpoint in self.endpoints.public():
            if endpoint.get("connected") and "notification" in endpoint.get("output_capabilities", []):
                return endpoint["id"]
        return None

    def notify(self, item, preferred=None):
        endpoint = self.choose(preferred or item.endpoint_id)
        if endpoint is None:
            return {"state": "unavailable", "reason": "no notification endpoint"}
        if self.presenter is None:
            return {"state": "queued", "endpoint_id": endpoint, "item_id": item.id}
        return self.presenter(endpoint, item)
