from .orchestration_models import Plan,PlanStep,RouteKind
class PlanError(ValueError):pass
class Planner:
    def __init__(self,registry):self.registry=registry
    def validate(self,p):
        if not isinstance(p,Plan) or not p.steps:raise PlanError('plan requires steps')
        ids={s.id for s in p.steps};by={s.id:s for s in p.steps}
        if len(ids)!=len(p.steps):raise PlanError('duplicate step')
        for s in p.steps:
            self.registry.require(s.capability_id)
            if any(d not in ids or d==s.id for d in s.dependencies):raise PlanError('invalid dependency')
        visiting=set();done=set()
        def visit(i):
            if i in visiting:raise PlanError('dependency cycle')
            if i in done:return
            visiting.add(i)
            for d in by[i].dependencies:visit(d)
            visiting.remove(i);done.add(i)
        for i in ids:visit(i)
        return p
    def deterministic(self,r,route):
        t=r.content.strip();low=t.lower()
        if route.kind==RouteKind.DIRECT:return Plan(t,[PlanStep('conversation.direct','Answer request',{'prompt':t,'session_id':r.session_id})])
        if 'health' in low or 'system status' in low:return Plan(t,[PlanStep('system.health','Read local health')])
        if low in {'show tasks','list tasks'}:return Plan(t,[PlanStep('schedule.inventory','Read scheduled tasks')])
        if low in {'show projects','list projects'}:return Plan(t,[PlanStep('projects.inventory','Read projects')])
        if low in {'show apps','list apps','show applications','list applications'}:return Plan(t,[PlanStep('windows.app.list','List approved Windows applications')])
        if low in {'show screen','inspect screen','show windows','list windows'}:return Plan(t,[PlanStep('screen.observe','Read local screen metadata',{'endpoint_id':r.endpoint_id})])
        if low in {'show endpoints','list endpoints'}:return Plan(t,[PlanStep('endpoints.inventory','List endpoint state')])
        if low in {'show devices','list devices'}:return Plan(t,[PlanStep('devices.inventory','List device state')])
        if low in {'show smart home','list smart home providers'}:return Plan(t,[PlanStep('smart_home.inventory','List smart-home provider state')])
        if low in {'show browser','browser status'}:return Plan(t,[PlanStep('browser.status','Read governed browser readiness')])
        if low in {'show expansion','expansion status'}:return Plan(t,[PlanStep('expansion.status','Read expansion-platform status')])
        if low.startswith('research '):return Plan(t,[PlanStep('research.preview','Prepare research',{'query':t[9:].strip()})])
        raise PlanError('requires validated model-assisted or explicit planning; nothing executed')
