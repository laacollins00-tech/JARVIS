from .orchestration_models import StepState
class ResultVerifier:
    def verify(self,capability,result):
        if result.state in {StepState.CANCELLED,StepState.FAILED,StepState.UNCERTAIN}:return result
        if capability.verification=='RECEIPT_REQUIRED' and not result.receipt:return type(result)(StepState.UNCERTAIN,value=result.value,error='missing receipt',uncertain=True)
        if not result.verified:return type(result)(StepState.UNCERTAIN,value=result.value,receipt=result.receipt,error='unverified result',uncertain=True)
        return result

