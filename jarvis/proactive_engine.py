from .attention_policy import AttentionPolicy
class ProactiveEngine:
    """Chooses whether observed facts deserve presentation. Never executes actions."""
    def __init__(self,endpoints,events,attention=None):
        self.endpoints=endpoints;self.events=events;self.attention=attention or AttentionPolicy()
    def evaluate(self,event,requires_user=False,uncertain=False):
        level=self.attention.classify(event.type,event.state,requires_user,uncertain)
        endpoint=self.endpoints.get(event.endpoint_id) or self.endpoints.get("desktop-main")
        presence=endpoint.presence if endpoint else "DISCONNECTED"
        return {"surface":self.attention.should_surface(level,presence),"level":level.name,
                "endpoint_id":endpoint.id if endpoint else None,"event_id":event.id}
