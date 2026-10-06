from .orchestration_models import Capability,EffectClass as E,Confirmation as C,Availability as A
class CapabilityRegistry:
    def __init__(self):self._items={}
    def register(self,c):
        if not isinstance(c,Capability) or not c.id or c.id in self._items:raise ValueError('invalid or duplicate capability')
        self._items[c.id]=c;return c
    def get(self,i):return self._items.get(i)
    def require(self,i):
        c=self.get(i)
        if c is None or c.availability not in {A.AVAILABLE,A.DEGRADED}:raise KeyError(i)
        return c
    def available(self):return tuple(c for c in self._items.values() if c.availability in {A.AVAILABLE,A.DEGRADED})
    def describe(self):return [{'id':c.id,'description':c.description,'effect_class':c.effect_class.value,'confirmation':c.confirmation.value,'availability':c.availability.value} for c in self._items.values()]
def default_registry():
    r=CapabilityRegistry()
    specs=[('system.health','Read bounded local health.',E.LOCAL_READ,C.NONE,'system.health','RESULT_REQUIRED'),('projects.inventory','List local projects.',E.LOCAL_READ,C.EXISTING_WORKFLOW,'projects.inventory','RESULT_REQUIRED'),('projects.view','Read a local project.',E.LOCAL_READ,C.EXISTING_WORKFLOW,'projects.view','RESULT_REQUIRED'),('research.preview','Prepare bounded public research.',E.EXTERNAL_READ,C.EXISTING_WORKFLOW,'research.preview','PREVIEW_REQUIRED'),('research.fetch','Execute an existing research preview.',E.EXTERNAL_READ,C.EXISTING_WORKFLOW,'research.fetch','RESULT_REQUIRED'),('artifact.preview','Create exact file preview.',E.LOCAL_WRITE,C.EXISTING_WORKFLOW,'artifact.preview','PREVIEW_REQUIRED'),('artifact.commit','Commit approved artifact preview.',E.LOCAL_WRITE,C.REQUIRED,'artifact.commit','RECEIPT_REQUIRED'),('artifact.status','Inspect/reconcile artifact receipt.',E.LOCAL_READ,C.NONE,'artifact.status','RESULT_REQUIRED'),('schedule.inventory','Read scheduled tasks.',E.LOCAL_READ,C.NONE,'schedule.inventory','RESULT_REQUIRED'),('windows.app.list','List the fixed Windows application allowlist.',E.LOCAL_READ,C.NONE,'windows.app.list','RESULT_REQUIRED'),('screen.observe','Read local screen and visible-window metadata without pixels.',E.LOCAL_READ,C.NONE,'screen.observe','RESULT_REQUIRED'),('endpoints.inventory','List registered endpoint presentation state.',E.LOCAL_READ,C.NONE,'endpoints.inventory','RESULT_REQUIRED'),('devices.inventory','List registered device state without executing effects.',E.LOCAL_READ,C.NONE,'devices.inventory','RESULT_REQUIRED'),('smart_home.inventory','List configured smart-home providers without executing effects.',E.LOCAL_READ,C.NONE,'smart_home.inventory','RESULT_REQUIRED'),('browser.status','Read governed browser driver and authority readiness.',E.LOCAL_READ,C.NONE,'browser.status','RESULT_REQUIRED'),('expansion.status','Read the expansion-platform foundation status.',E.LOCAL_READ,C.NONE,'expansion.status','RESULT_REQUIRED'),('conversation.direct','Use existing qualified conversation.',E.PURE,C.EXISTING_WORKFLOW,'conversation.direct','RESULT_REQUIRED')]
    for i,d,e,c,a,v in specs:r.register(Capability(i,d,e,c,a,verification=v))
    r.register(Capability('device.execute','Device effect foundation; provider and policy binding required.',E.DEVICE_EFFECT,C.REQUIRED,'device.execute',availability=A.REQUIRES_SETUP,verification='RECEIPT_REQUIRED'))
    r.register(Capability('computer.interact','Computer-effect foundation; Win32 driver installed but policy binding and observed-result verification required.',E.SECURITY_SENSITIVE,C.REQUIRED,'computer.interact',availability=A.REQUIRES_SETUP,verification='RECEIPT_REQUIRED'))
    return r
