from dataclasses import dataclass,field,asdict
from time import time
from uuid import uuid4
KINDS={"confirmation","clarification","blocked_dependency","uncertain_effect","paused_workflow","awaited_external_result"}
@dataclass
class PendingWork:
    type:str;reason:str;run_id:str|None=None;requires_user:bool=True;state:str="PENDING";resume_context:dict=field(default_factory=dict)
    expires_at:float|None=None;id:str=field(default_factory=lambda:str(uuid4()));created_at:float=field(default_factory=time)
    def __post_init__(self):
        if self.type not in KINDS:raise ValueError("invalid pending-work type")
class PendingWorkRegistry:
    def __init__(self):self._items={}
    def add(self,x):
        if not isinstance(x,PendingWork):raise TypeError("PendingWork required")
        self._items[x.id]=x;return x
    def resolve(self,i,state="RESOLVED"):self._items[i].state=state;return self._items[i]
    def for_run(self,r):return [asdict(x) for x in self._items.values() if x.run_id==r and x.state=="PENDING"]
    def public(self):
        now=time();return [asdict(x) for x in self._items.values() if x.state=="PENDING" and (x.expires_at is None or x.expires_at>now)]
