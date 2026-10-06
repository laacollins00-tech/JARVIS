from types import SimpleNamespace
from jarvis.orchestration_models import *
from jarvis.capability_registry import default_registry
from jarvis.intent_router import IntentRouter
from jarvis.planner import Planner,PlanError
from jarvis.execution_engine import ExecutionEngine
from jarvis.result_verifier import ResultVerifier
class Adapters:
 def execute(self,c,i,cancelled=lambda:False):return StepResult(StepState.COMPLETED,value={'capability':c.id},verified=True)
def test_registry_has_no_device_capability():
 r=default_registry();assert r.get('device.control') is None
 assert r.require('artifact.commit').effect_class==EffectClass.LOCAL_WRITE
def test_router_fast_path_and_workflow():
 x=IntentRouter();assert x.route(RequestEnvelope('hello')).kind==RouteKind.DIRECT
 assert x.route(RequestEnvelope('research batteries and then save a report')).kind==RouteKind.WORKFLOW
def test_planner_rejects_unknown_and_cycles():
 p=Planner(default_registry())
 try:p.validate(Plan('x',[PlanStep('fake.cap','x')]))
 except KeyError:pass
 else:assert False
 a=PlanStep('system.health','a');b=PlanStep('system.health','b',dependencies=[a.id]);a.dependencies=[b.id]
 try:p.validate(Plan('x',[a,b]))
 except PlanError:pass
 else:assert False
def test_engine_executes_dependencies():
 r=default_registry();p=Plan('x',[PlanStep('system.health','a')]);run=ExecutionRun('req','x',p)
 ExecutionEngine(r,Adapters(),ResultVerifier()).execute(run)
 assert run.state==RunState.COMPLETED and p.steps[0].state==StepState.COMPLETED
def test_engine_stops_immediately():
 r=default_registry();p=Plan('x',[PlanStep('system.health','a')]);run=ExecutionRun('req','x',p)
 ExecutionEngine(r,Adapters(),ResultVerifier()).execute(run,cancelled=lambda:True)
 assert run.state==RunState.CANCELLED
def test_receipt_required_becomes_uncertain():
 cap=Capability('x','x',EffectClass.LOCAL_WRITE,Confirmation.NONE,'x',verification='RECEIPT_REQUIRED')
 v=ResultVerifier().verify(cap,StepResult(StepState.COMPLETED,value={},verified=True))
 assert v.uncertain

