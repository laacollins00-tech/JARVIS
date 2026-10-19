from time import time
from .orchestration_models import RunState,StepState,Confirmation
class ExecutionEngine:
    def __init__(self,registry,adapters,verifier):self.registry,self.adapters,self.verifier=registry,adapters,verifier
    def execute(self,run,*,confirmed=frozenset(),cancelled=lambda:False):
        run.touch(RunState.EXECUTING);done=set()
        while len(done)<len(run.plan.steps):
            progressed=False
            for s in run.plan.steps:
                if s.id in done:continue
                if any(d not in done for d in s.dependencies):continue
                if cancelled():s.state=StepState.CANCELLED;run.touch(RunState.CANCELLED);return run
                cap=self.registry.require(s.capability_id)
                s.confirmation_required=cap.confirmation==Confirmation.REQUIRED
                s.confirmation_satisfied=s.confirmation_required and s.id in confirmed
                if cap.confirmation==Confirmation.REQUIRED and s.id not in confirmed:
                    s.state=StepState.AWAITING_CONFIRMATION;run.touch(RunState.AWAITING_CONFIRMATION);return run
                s.state=StepState.EXECUTING
                try:result=self.adapters.execute(cap,s.inputs,cancelled=cancelled)
                except Exception as error:
                    s.state=StepState.FAILED;s.error=error;run.errors.append(error);run.touch(RunState.FAILED);return run
                if result.state==StepState.FAILED:s.state=StepState.FAILED;s.error=result.error;run.errors.append(result.error);run.touch(RunState.FAILED);return run
                if result.state==StepState.CANCELLED:s.state=StepState.CANCELLED;run.touch(RunState.CANCELLED);return run
                s.state=StepState.VERIFYING
                try:result=self.verifier.verify(cap,result)
                except Exception as error:
                    s.state=StepState.FAILED;s.error=error;run.errors.append(error);run.touch(RunState.FAILED);return run
                s.result=result.value;s.receipt=result.receipt;s.error=result.error
                s.verified=result.verified is True and not result.uncertain
                if result.uncertain or result.state==StepState.UNCERTAIN:
                    s.state=StepState.UNCERTAIN;run.uncertain_effects.append({'step':s.id,'capability':s.capability_id});run.touch(RunState.UNCERTAIN);return run
                s.state=StepState.COMPLETED;done.add(s.id);run.results.append(result.value)
                if result.receipt:run.receipts.append(result.receipt)
                progressed=True
            if not progressed:run.errors.append('dependency deadlock');run.touch(RunState.BLOCKED);return run
        run.completed_at=time();run.touch(RunState.COMPLETED);return run
