"""Durable bounded schedules for explicitly reviewed text artifacts only."""
from uuid import uuid4

from .contracts import identifier, strict_json
from .policy import check


class Scheduler:
    def __init__(self, artifacts, event_bus=None):
        self.artifacts=artifacts
        self.policy=artifacts.policy
        self.db=self.policy.db
        self.owner=str(uuid4())
        self.events=event_bus

    def _emit(self, event_type, row, *, state=None, summary=None):
        if self.events:
            self.events.emit(
                event_type,
                'scheduler',
                run_id=row.get('id'),
                state=state or row.get('state'),
                subject='Scheduled task',
                payload={
                    'schedule_id':row.get('task'),
                    'occurrence_id':row.get('id'),
                    'summary':summary or event_type.replace('.', ' '),
                },
            )

    def _rows(self, kind):
        return [strict_json(r[0]) for r in self.db.execute('SELECT body FROM policy_objects WHERE kind=?',(kind,))]

    def _task(self, identity):
        identifier(identity)
        task=self.policy._get('schedule',identity)
        check(task['resource']==self.artifacts.fixture.resource,'schedule_scope')
        return task

    def preview(self, name, content, delay, interval, count):
        self.artifacts._access()
        check(type(delay) is int and 5<=delay<=300,'schedule_delay')
        check(type(interval) is int and 10<=interval<=60,'schedule_interval')
        check(type(count) is int and 1<=count<=5 and delay+(count-1)*interval<=480,'schedule_budget')
        check(len(self._rows('schedule'))<100,'schedule_registry_limit')
        identity=str(uuid4())
        current=self.policy.clock()
        occurrences=[]
        for n in range(count):
            plan=self.artifacts.preview(name,content)
            occurrences.append({'id':f'{identity}:{n}', 'task':identity,'index':n,
                'plan':plan['id'],'filename':plan['filename'],'sha256':plan['sha256'],
                'due':current+delay+n*interval,'deadline':current+delay+n*interval+60,
                'state':'pending','owner':None,'lease_until':None})
        task={'id':identity,'resource':self.artifacts.fixture.resource,'state':'preview',
              'created':current,'name':name,'content':content,'count':count,
              'budget_bytes':len(content.encode('utf-8'))*count,'occurrences':occurrences,
              'automatic_retry':False}
        with self.policy.transaction():
            check(len(self._rows('schedule'))<100,'schedule_registry_limit')
            self.policy._put('schedule',identity,task)
        return task

    def confirm(self, identity):
        self.artifacts._access()
        with self.policy.transaction():
            current,_=self.policy._time_and_control()
            task=self._task(identity)
            check(task['state']=='preview' and task['occurrences'][0]['due']>current,'schedule_preview_expired')
            for occurrence in task['occurrences']:
                plan=self.artifacts._load(occurrence['plan'])
                check(plan['state']=='preview' and plan['expires']>occurrence['deadline'],'schedule_plan_expired')
                check(plan['sha256']==occurrence['sha256'] and plan['filename']==occurrence['filename']
                      and plan['content']==task['content'],'schedule_binding')
                self.policy._put('occurrence',occurrence['id'],occurrence)
            task['state']='active'
            self.policy._put('schedule',identity,task)
        return self.status(identity)

    def control(self, identity, action):
        self.artifacts._access()
        check(action in {'pause','resume','cancel'},'schedule_control')
        with self.policy.transaction():
            self.policy._time_and_control()
            task=self._task(identity)
            check(task['state'] in {'active','paused'},'schedule_not_active')
            task['state']={'pause':'paused','resume':'active','cancel':'cancelled'}[action]
            self.policy._put('schedule',identity,task)
            if action=='cancel':
                for occurrence in self._rows('occurrence'):
                    if occurrence['task']==identity and occurrence['state'] in {'pending','claimed'}:
                        occurrence['state']='cancelled'
                        self.policy._put('occurrence',occurrence['id'],occurrence)
        return self.status(identity)

    def status(self, identity):
        self.artifacts._access()
        task=self._task(identity)
        if task['state']!='preview':
            task['occurrences']=sorted([o for o in self._rows('occurrence') if o['task']==identity],key=lambda o:o['index'])
        if task['state']=='active' and all(o['state']=='verified' for o in task['occurrences']):
            task['state']='complete'
        if task['state']=='active' and all(o['state'] in {'verified','missed','needs_review','cancelled'} for o in task['occurrences']):
            task['state']='finished_with_issues'
        return task

    def inventory(self):
        self.artifacts._access()
        tasks=[self.status(t['id']) for t in self._rows('schedule') if t['resource']==self.artifacts.fixture.resource]
        workers=self._rows('worker')
        return {'tasks':tasks,'workers':workers,'observed_at':self.policy.clock(),
                'notice':'Worker must be running and PC awake. Missed deadlines are not replayed.'}

    def claim(self):
        with self.policy.transaction():
            current,_=self.policy._time_and_control()
            self.policy._put('worker',self.owner,{'id':self.owner,'last_seen':current})
            rows=sorted(self._rows('occurrence'),key=lambda o:o['due'])
            for row in rows:
                task=self.policy._get('schedule',row['task'])
                if task['resource']!=self.artifacts.fixture.resource:
                    continue
                if row['state'] in {'claimed','attempting'} and current>=row['lease_until']:
                    row['state']='needs_review' if row['state']=='attempting' else 'pending'
                    row['owner']=None
                    self.policy._put('occurrence',row['id'],row)
                if row['state']!='pending' or task['state']!='active':
                    continue
                if current>row['deadline']:
                    row['state']='missed'
                    self.policy._put('occurrence',row['id'],row)
                    self._emit('scheduled.missed',row,state='MISSED',summary='A scheduled occurrence missed its deadline.')
                    continue
                if current<row['due']:
                    continue
                row.update(state='claimed',owner=self.owner,lease_until=current+60)
                self.policy._put('occurrence',row['id'],row)
                self._emit('scheduled.due',row,state='CLAIMED',summary='A scheduled occurrence is due and has been claimed.')
                return row
        return None

    def execute(self, claimed):
        with self.policy.transaction():
            current,_=self.policy._time_and_control()
            row=self.policy._get('occurrence',claimed['id'])
            task=self._task(row['task'])
            if row['state']=='cancelled':
                return row
            check(row['state']=='claimed' and row['owner']==self.owner and current<row['lease_until'],'schedule_claim_lost')
            if task['state']=='paused':
                row.update(state='pending',owner=None,lease_until=None)
                self.policy._put('occurrence',row['id'],row)
                return row
            check(task['state']=='active','schedule_not_active')
            if current>row['deadline']:
                row['state']='missed'
                self.policy._put('occurrence',row['id'],row)
                return row
            row['state']='attempting'
            self.policy._put('occurrence',row['id'],row)
        try:
            result=self.artifacts.commit(row['plan'])
            state='verified' if result['state']=='verified' else 'needs_review'
        except Exception:
            state='needs_review'
        with self.policy.transaction():
            latest=self.policy._get('occurrence',row['id'])
            if latest['state']=='attempting' and latest['owner']==self.owner:
                latest['state']=state
                self.policy._put('occurrence',row['id'],latest)
        if latest['state']=='verified':
            self._emit('scheduled.completed',latest,state='COMPLETED',summary='A scheduled occurrence completed with a verified result.')
        elif latest['state']=='needs_review':
            self._emit('scheduled.failed',latest,state='FAILED',summary='A scheduled occurrence needs review; it will not be replayed automatically.')
        return latest

    def tick(self):
        claimed=self.claim()
        return self.execute(claimed) if claimed else None
