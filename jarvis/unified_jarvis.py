from .unified_session import UnifiedSessionRegistry
from .endpoint_registry import default_endpoints
from .pending_work import PendingWorkRegistry,PendingWork
from .orchestration_events import OrchestrationEventBus
from .proactive_engine import ProactiveEngine
from .response_model import JarvisResponse
from .expansion_platform import ExpansionPlatform
from inspect import signature
from .semantic_response_contract import build_plan, contract_from_run, render, ResponseMode

class UnifiedJarvis:
    """Batch-2 facade around Batch-1 Orchestrator. No authority is added here."""
    def __init__(self,orchestrator,sessions=None,endpoints=None,pending=None,events=None,expansion=None):
        self.orchestrator=orchestrator;self.sessions=sessions or UnifiedSessionRegistry()
        self.endpoints=endpoints or default_endpoints();self.pending=pending or PendingWorkRegistry()
        self.events=events or OrchestrationEventBus();self.proactive=ProactiveEngine(self.endpoints,self.events)
        self.expansion=expansion or ExpansionPlatform(self.endpoints)

    def handle(self,request,*,cancelled=lambda:False,confirmed=frozenset()):
        endpoint_id=getattr(request,"endpoint_id",None) or "desktop-main"
        interaction=getattr(request,"interaction_source",None) or "text"
        session_id=getattr(request,"session_id",None)
        if self.endpoints.get(endpoint_id) is None:raise ValueError("unknown endpoint")
        if not self.expansion.endpoint_ready(endpoint_id):raise PermissionError("endpoint unavailable or unauthenticated")
        self.endpoints.touch(endpoint_id,"ACTIVE")
        state=self.sessions.get(session_id,endpoint_id,interaction) if session_id else None
        if state and getattr(request,'active_project',None):
            try:self.orchestrator.app.projects.view(request.active_project)
            except Exception:pass
            else:self.sessions.set_project(session_id,request.active_project)
        if state and getattr(request,'active_object',None):self.sessions.set_object(session_id,request.active_object)
        self.events.emit("request.received","unified",session_id=session_id,endpoint_id=endpoint_id)
        controls=signature(self.orchestrator.handle).parameters
        result=self.orchestrator.handle(request,cancelled=cancelled,confirmed=confirmed) if "cancelled" in controls else self.orchestrator.handle(request)
        run=result.get("run") if isinstance(result,dict) else result
        assembled=result.get("response") if isinstance(result,dict) else result
        run_id=getattr(run,"id",None) or getattr(result,"run_id",None)
        if state and run_id:self.sessions.record_run(session_id,run_id)
        raw_state=getattr(run,"state",getattr(result,"state","COMPLETED"))
        state_name=getattr(raw_state,"value",str(raw_state))
        if "AWAITING_CONFIRMATION" in state_name:
            item=self.pending.add(PendingWork("confirmation","An orchestrated action requires confirmation.",run_id=run_id))
            if state:state.pending_work.append(item.id)
        elif "BLOCKED" in state_name and any('clarification required' in str(error).lower() for error in (getattr(run,'errors',None) or [])):
            item=self.pending.add(PendingWork("clarification","A reference is ambiguous and requires clarification.",run_id=run_id))
            if state:state.pending_work.append(item.id)
        primary=None
        results=getattr(run,"results",None) or []
        if results and isinstance(results[-1],dict):primary=results[-1]
        plan=build_plan(contract_from_run(run))
        rendered=render(plan)
        if plan.contract.mode == ResponseMode.CONVERSATION and primary and isinstance(primary.get('answer'),str):
            # Revalidate alternate conversation adapters; metadata is not evidence.
            candidate=primary['answer']
            rendered=render(plan,candidate)
        text=rendered.text
        if primary and 'answer' in primary:
            primary={**primary,'answer':text}
        if state and state_name=='COMPLETED' and isinstance(primary,dict) and not plan.contradiction:
            steps=list(getattr(getattr(run,'plan',None),'steps',None) or [])
            capability=getattr(steps[-1],'capability_id','') if steps else ''
            kind='research' if capability.startswith('research.') else 'artifact' if capability.startswith('artifact.') else 'execution'
            self.sessions.record_result(session_id,run_id,primary,kind=kind,project_id=state.active_project)
        receipts=list(getattr(run,"receipts",None) or [])
        response=JarvisResponse(text=text,speech=text,primary_object=primary or (assembled if isinstance(assembled,dict) else None),receipts=receipts,target_endpoint=endpoint_id,run_id=run_id,state=state_name)
        response._execution_run=run
        response.supporting_objects.append({'semantic_response':rendered.metadata()})
        event_type={
            "COMPLETED":"run.completed",
            "FAILED":"run.failed",
            "UNCERTAIN":"run.uncertain",
            "AWAITING_CONFIRMATION":"confirmation.required",
            "BLOCKED":"workflow.paused",
        }.get(state_name)
        if event_type:
            summaries={
                "run.completed":"Run finished; inspect the governed response and receipts for the operation outcome.",
                "run.failed":"Run failed and requires review.",
                "run.uncertain":"Run outcome is uncertain and requires reconciliation.",
                "confirmation.required":"Run is waiting for an existing confirmation flow.",
                "workflow.paused":"Run is blocked and requires clarification or dependency review.",
            }
            self.events.emit(event_type,"unified",run_id=run_id,session_id=session_id,endpoint_id=endpoint_id,state=state_name,payload={"summary":summaries[event_type]})
        ev=self.events.emit("response.ready","unified",run_id=run_id,session_id=session_id,endpoint_id=endpoint_id,state=state_name)
        response.supporting_objects.append({"attention":self.proactive.evaluate(ev)})
        return response
