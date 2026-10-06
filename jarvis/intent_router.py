import re
from .orchestration_models import RouteDecision,RouteKind
class IntentRouter:
    ACTION=re.compile(r'\b(create|save|write|revise|schedule|pause|resume|cancel|confirm|change|update)\b',re.I)
    LOOKUP=re.compile(r'\b(show|list|inspect|find|look up|research|search|status|health)\b',re.I)
    WORKFLOW=re.compile(r'\b(and then|then|compare.*and|research.*and|look through.*and|find.*and.*(create|save|update|tell))\b',re.I)
    def route(self,r,context=None):
        t=r.content
        if self.WORKFLOW.search(t):return RouteDecision(RouteKind.WORKFLOW,.78,'dependent operations')
        if self.ACTION.search(t):return RouteDecision(RouteKind.ACTION,.72,'effect language')
        if self.LOOKUP.search(t):return RouteDecision(RouteKind.LOOKUP,.70,'lookup language')
        return RouteDecision(RouteKind.DIRECT,.65,'direct conversation')

