from dataclasses import dataclass,field,asdict
from time import time
VALID_PRESENCE={"ONLINE","ACTIVE","IDLE","BACKGROUND","DISCONNECTED"}
@dataclass
class Endpoint:
    id:str;type:str;name:str;input_capabilities:tuple[str,...]=();output_capabilities:tuple[str,...]=()
    interaction_capabilities:tuple[str,...]=();connected:bool=True;presence:str="ONLINE"
    trusted_operator:bool=True;metadata:dict=field(default_factory=dict);last_seen:float=field(default_factory=time)
class EndpointRegistry:
    def __init__(self):self._items={}
    def register(self,e):
        if not isinstance(e,Endpoint) or not e.id or e.id in self._items or e.presence not in VALID_PRESENCE:raise ValueError("invalid endpoint")
        self._items[e.id]=e;return e
    def get(self,i):return self._items.get(i)
    def touch(self,i,presence="ACTIVE"):
        if presence not in VALID_PRESENCE:raise ValueError("invalid presence")
        e=self._items[i];e.presence=presence;e.connected=presence!="DISCONNECTED";e.last_seen=time();return e
    def public(self):return [asdict(x) for x in self._items.values()]
def default_endpoints():
    r=EndpointRegistry()
    r.register(Endpoint("desktop-main","desktop","JARVIS Desktop",("text","voice"),("text","audio","2d-ui","notification"),("keyboard","mouse","voice")))
    r.register(Endpoint("voice-desktop","voice","Desktop Voice",("voice",),("audio","text"),("voice",)))
    return r
