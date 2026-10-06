from .orchestration_models import RequestEnvelope,ExecutionRun,RunState
from .capability_registry import default_registry
from .capability_adapters import CapabilityAdapters
from .context_assembler import ContextAssembler
from .intent_router import IntentRouter
from .planner import Planner,PlanError
from .result_verifier import ResultVerifier
from .response_assembler import ResponseAssembler
from .execution_engine import ExecutionEngine
from .context_references import ReferenceResolutionError
class Orchestrator:
    def __init__(self,app,registry=None):
        self.app=app;self.registry=registry or default_registry();self.context=ContextAssembler(app,self.registry);self.router=IntentRouter();self.planner=Planner(self.registry);self.adapters=CapabilityAdapters(app);self.verifier=ResultVerifier();self.engine=ExecutionEngine(self.registry,self.adapters,self.verifier);self.responses=ResponseAssembler()
    def handle(self,request,*,cancelled=lambda:False,confirmed=frozenset()):
        if not isinstance(request,RequestEnvelope):raise TypeError('RequestEnvelope required')
        run=ExecutionRun(request.id,request.content,session_id=request.session_id)
        try:
            run.touch(RunState.CONTEXTUALIZING);ctx=self.context.assemble(request)
            run.touch(RunState.ROUTING);route=self.router.route(request,ctx)
            run.touch(RunState.PLANNING);run.plan=self.planner.validate(self.planner.deterministic(request,route))
            if route.kind.value=='DIRECT' and run.plan.steps and run.plan.steps[0].capability_id=='conversation.direct':
                run.plan.steps[0].inputs['mature_context']=True
            self.engine.execute(run,confirmed=confirmed,cancelled=cancelled)
        except ReferenceResolutionError as e:run.errors.append(str(e));run.touch(RunState.BLOCKED)
        except PlanError as e:run.errors.append(str(e));run.touch(RunState.BLOCKED)
        except KeyError as e:run.errors.append('capability unavailable: '+str(e));run.touch(RunState.BLOCKED)
        except Exception as e:run.errors.append(e);run.touch(RunState.FAILED)
        run.touch(run.state);return {'run':run,'response':self.responses.assemble(run)}
