from dataclasses import dataclass,field,asdict
from collections import deque
from time import time
from uuid import uuid4
@dataclass(frozen=True)
class OrchestrationEvent:
    type:str;source:str;run_id:str|None=None;session_id:str|None=None;endpoint_id:str="desktop-main"
    state:str|None=None;subject:str|None=None;payload:dict=field(default_factory=dict)
    id:str=field(default_factory=lambda:str(uuid4()));timestamp:float=field(default_factory=time)
class OrchestrationEventBus:
    def __init__(self,limit=256):self._events=deque(maxlen=limit);self._listeners=[]
    def emit(self,event_type,source,**kw):
        e=OrchestrationEvent(type=event_type,source=source,**kw);self._events.append(e)
        for f in tuple(self._listeners):
            try:f(e)
            except Exception:pass
        return e
    def subscribe(self,f):
        self._listeners.append(f)
        def unsub():
            if f in self._listeners:self._listeners.remove(f)
        return unsub
    def recent(self,limit=50):return [asdict(e) for e in list(self._events)[-max(0,min(limit,100)):]]
