from .orchestration_models import StepResult,StepState
class AdapterError(RuntimeError):pass
class CapabilityAdapters:
    def __init__(self,app):self.app=app
    def execute(self,capability,inputs,*,cancelled=lambda:False):
        if cancelled():return StepResult(StepState.CANCELLED,error='cancelled')
        fn=getattr(self,capability.adapter.replace('.','_'),None)
        if not fn:raise AdapterError('adapter unavailable: '+capability.adapter)
        try:return fn(inputs,cancelled=cancelled)
        except Exception as e:return StepResult(StepState.FAILED,error=e)
    def system_health(self,i,**k):
        fn=getattr(getattr(self.app,'maintenance',None),'health',None); value=fn() if callable(fn) else {'available':False,'reason':'health hook unavailable'}
        return StepResult(StepState.COMPLETED,value=value,verified=True)
    def projects_inventory(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.projects.inventory(),verified=True)
    def projects_view(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.projects.view(i['id']),verified=True)
    def research_preview(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.research.preview(i['query']),verified=True)
    def research_fetch(self,i,**k):
        v=self.app.research.fetch(i['id']);ok=v.get('state')=='ready';return StepResult(StepState.COMPLETED if ok else StepState.UNCERTAIN,value=v,receipt=v,verified=ok,uncertain=not ok)
    def artifact_preview(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.artifacts.preview(i['name'],i['content'],i.get('prior')),verified=True)
    def artifact_commit(self,i,**k):
        v=self.app.artifacts.commit(i['id']);ok=v.get('state')=='verified';return StepResult(StepState.COMPLETED if ok else StepState.UNCERTAIN,value=v,receipt=v,verified=ok,uncertain=not ok)
    def artifact_status(self,i,**k):
        v=self.app.artifacts.status(i['id'])
        if v.get('state') in {'authorized','attempting','unverified','verified'}:v=self.app.artifacts.reconcile(i['id'])
        return StepResult(StepState.COMPLETED,value=v,receipt=v,verified=True)
    def schedule_inventory(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.scheduler.inventory(),verified=True)
    def windows_app_list(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.windows_capabilities.list_apps(),verified=True)
    def screen_observe(self,i,**k):
        observations=self.app.unified.expansion.observe_screen(i.get('endpoint_id','desktop-main'))
        values=[self.app.unified.expansion.screen_provider.public(item) for item in observations]
        return StepResult(StepState.COMPLETED,value={'observations':values},verified=True)
    def endpoints_inventory(self,i,**k):return StepResult(StepState.COMPLETED,value={'endpoints':self.app.unified.endpoints.public()},verified=True)
    def devices_inventory(self,i,**k):return StepResult(StepState.COMPLETED,value={'devices':self.app.unified.expansion.devices.public()},verified=True)
    def device_read(self,i,**k):
        from .device_effects import DeviceEffect,DeviceEffectKind
        effect=i.get('effect')
        if not isinstance(effect,DeviceEffect):
            effect=DeviceEffect(i['device_id'],DeviceEffectKind.READ_STATE,i.get('capability','state'),dict(i.get('parameters') or {}))
        value=self.app.unified.expansion.device_control.execute(effect)
        return StepResult(StepState.COMPLETED,value=value,verified=True)
    def device_execute(self,i,**k):
        from .device_effects import DeviceEffect
        effect=i.get('effect')
        if not isinstance(effect,DeviceEffect):raise AdapterError('trusted DeviceEffect required')
        value=self.app.unified.expansion.device_control.execute(effect,i.get('authorization'))
        receipt=value['receipt']
        self.app.unified.expansion.device_reconciler.reconcile(receipt,dict(effect.parameters))
        public=receipt.public()
        if public['state']=='VERIFIED':
            return StepResult(StepState.COMPLETED,value=value['result'],receipt=public,verified=True)
        return StepResult(StepState.UNCERTAIN,value=value['result'],receipt=public,uncertain=True)
    def smart_home_inventory(self,i,**k):return StepResult(StepState.COMPLETED,value={'providers':self.app.unified.expansion.smart_home.public()},verified=True)
    def browser_status(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.unified.expansion.public()['browser'],verified=True)
    def expansion_status(self,i,**k):return StepResult(StepState.COMPLETED,value=self.app.unified.expansion.public(),verified=True)
    def conversation_direct(self,i,*,cancelled=lambda:False,**k):
        fn=getattr(self.app,'orchestrated_conversation',None)
        if not callable(fn):raise AdapterError('conversation integration hook not installed')
        return StepResult(StepState.COMPLETED,value=fn(i['prompt'],i.get('session_id'),cancelled=cancelled,
                                                        mature_context=bool(i.get('mature_context'))),verified=True)
