from enum import IntEnum
class AttentionLevel(IntEnum):
    BACKGROUND=0;INFORMATIONAL=1;ATTENTION=2;URGENT=3;CRITICAL=4
class AttentionPolicy:
    def classify(self,event_type,state=None,requires_user=False,uncertain=False):
        if uncertain:return AttentionLevel.URGENT
        if state in {"FAILED","BLOCKED"} or requires_user:return AttentionLevel.ATTENTION
        if event_type in {"run.completed","response.ready"}:return AttentionLevel.INFORMATIONAL
        return AttentionLevel.BACKGROUND
    def should_surface(self,level,endpoint_presence="ACTIVE"):
        if level>=AttentionLevel.URGENT:return True
        if endpoint_presence in {"ACTIVE","ONLINE"}:return level>=AttentionLevel.INFORMATIONAL
        return level>=AttentionLevel.ATTENTION
