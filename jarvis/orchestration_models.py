from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
from time import time
from uuid import uuid4
class RouteKind(str,Enum): DIRECT='DIRECT'; LOOKUP='LOOKUP'; ACTION='ACTION'; WORKFLOW='WORKFLOW'
class EffectClass(str,Enum): PURE='PURE'; LOCAL_READ='LOCAL_READ'; LOCAL_WRITE='LOCAL_WRITE'; EXTERNAL_READ='EXTERNAL_READ'; EXTERNAL_WRITE='EXTERNAL_WRITE'; COMMUNICATION='COMMUNICATION'; SCHEDULED_EFFECT='SCHEDULED_EFFECT'; DEVICE_EFFECT='DEVICE_EFFECT'; SECURITY_SENSITIVE='SECURITY_SENSITIVE'
class Availability(str,Enum): AVAILABLE='AVAILABLE'; DEGRADED='DEGRADED'; UNAVAILABLE='UNAVAILABLE'; BLOCKED='BLOCKED'; REQUIRES_SETUP='REQUIRES_SETUP'
class Confirmation(str,Enum): NONE='NONE'; REQUIRED='REQUIRED'; EXISTING_WORKFLOW='EXISTING_WORKFLOW'
class RunState(str,Enum): RECEIVING='RECEIVING'; CONTEXTUALIZING='CONTEXTUALIZING'; ROUTING='ROUTING'; PLANNING='PLANNING'; AWAITING_CONFIRMATION='AWAITING_CONFIRMATION'; EXECUTING='EXECUTING'; VERIFYING='VERIFYING'; RECONCILING='RECONCILING'; RESPONDING='RESPONDING'; COMPLETED='COMPLETED'; BLOCKED='BLOCKED'; CANCELLED='CANCELLED'; UNCERTAIN='UNCERTAIN'; FAILED='FAILED'
class StepState(str,Enum): PENDING='PENDING'; READY='READY'; AWAITING_CONFIRMATION='AWAITING_CONFIRMATION'; EXECUTING='EXECUTING'; VERIFYING='VERIFYING'; COMPLETED='COMPLETED'; BLOCKED='BLOCKED'; CANCELLED='CANCELLED'; UNCERTAIN='UNCERTAIN'; FAILED='FAILED'
@dataclass(frozen=True)
class RequestEnvelope:
    content:str; session_id:str|None=None; endpoint_id:str='desktop-main'; input_type:str='text'; interaction_source:str='text'; attachments:tuple=(); active_project:str|None=None; active_object:str|None=None; id:str=field(default_factory=lambda:str(uuid4())); created_at:float=field(default_factory=time)
    def __post_init__(self):
        if not isinstance(self.content,str) or not self.content.strip() or len(self.content)>8000: raise ValueError('invalid request content')
@dataclass(frozen=True)
class Capability:
    id:str; description:str; effect_class:EffectClass; confirmation:Confirmation; adapter:str; availability:Availability=Availability.AVAILABLE; verification:str='RESULT_REQUIRED'; retry_policy:str='VERIFY_BEFORE_RETRY'; reversible:bool=False; input_schema:dict=field(default_factory=dict); output_schema:dict=field(default_factory=dict); timeout_seconds:int=90
@dataclass
class ContextSnapshot:
    request_id:str; conversation:list=field(default_factory=list); active_project:dict|None=None; relevant_memory:list=field(default_factory=list); recent_actions:list=field(default_factory=list); pending_workflows:list=field(default_factory=list); system_state:dict=field(default_factory=dict); available_capabilities:list=field(default_factory=list); matured_context:object=None; created_at:float=field(default_factory=time)
@dataclass
class PlanStep:
    capability_id:str; purpose:str; inputs:dict=field(default_factory=dict); dependencies:list=field(default_factory=list); id:str=field(default_factory=lambda:str(uuid4())); state:StepState=StepState.PENDING; result:object=None; receipt:object=None; error:object=None
    verified:bool=False
    confirmation_required:bool=False
    confirmation_satisfied:bool=False
@dataclass
class Plan: goal:str; steps:list[PlanStep]; id:str=field(default_factory=lambda:str(uuid4()))
@dataclass
class ExecutionRun:
    request_id:str; goal:str; plan:Plan|None=None; session_id:str|None=None; id:str=field(default_factory=lambda:str(uuid4())); state:RunState=RunState.RECEIVING; confirmations:list=field(default_factory=list); receipts:list=field(default_factory=list); results:list=field(default_factory=list); errors:list=field(default_factory=list); uncertain_effects:list=field(default_factory=list); created_at:float=field(default_factory=time); updated_at:float=field(default_factory=time); completed_at:float|None=None
    def touch(self,state=None):
        if state is not None:self.state=state
        self.updated_at=time()
    def public(self):return asdict(self)
@dataclass(frozen=True)
class RouteDecision: kind:RouteKind; confidence:float; reason:str
@dataclass(frozen=True)
class StepResult: state:StepState; value:object=None; receipt:object=None; error:object=None; verified:bool=False; uncertain:bool=False
