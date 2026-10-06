"""Local project records with optimistic edits, dependencies and evidence of completion."""
from datetime import date
from uuid import uuid4

from .contracts import canonical, identifier, strict_json
from .evidence import text
from .policy import check, digest


class Projects:
    def __init__(self, artifacts):
        self.artifacts, self.policy = artifacts, artifacts.policy

    def _load(self, identity):
        identifier(identity)
        project = self.policy._get('work_project', identity)
        check(project['resource'] == self.artifacts.fixture.resource, 'project_scope')
        return project

    def create(self, title, objective):
        self.artifacts._access(); text(title, 120, 'project_title'); text(objective, 600, 'project_objective')
        with self.policy.transaction():
            count = self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='work_project'").fetchone()[0]
            check(count < 100, 'project_registry_limit')
            project = {'id': str(uuid4()), 'resource': self.artifacts.fixture.resource,
                       'title': title, 'objective': objective, 'revision': 1, 'tasks': [], 'updated_at': self.policy.clock()}
            self.policy._put('work_project', project['id'], project)
        return self.view(project['id'])

    def inventory(self):
        self.artifacts._access()
        rows = [strict_json(row[0]) for row in self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='work_project'")]
        return {'projects': [{k: p[k] for k in ('id','title','revision')} for p in rows if p['resource'] == self.artifacts.fixture.resource]}

    def view(self, identity):
        self.artifacts._access(); project = self._load(identity)
        completed = {t['id'] for t in project['tasks'] if t['state'] == 'done'}
        today = date.today().isoformat()
        return {**project, 'tasks': [{**t, 'ready': all(d in completed for d in t['depends_on']),
                                    'overdue': bool(t['due'] and t['due'] < today and t['state'] != 'done')}
                                   for t in project['tasks']],
                'notice': 'Local planning records. Completion evidence is operator supplied. No notifications, assignments to others, calendar writes or task execution.'}

    def _task_fields(self, title, due, depends_on):
        text(title, 200, 'project_task_title')
        check(type(due) is str, 'project_due')
        if due:
            try: check(date.fromisoformat(due).isoformat() == due, 'project_due')
            except ValueError: check(False, 'project_due')
        check(type(depends_on) is list and len(depends_on) <= 8
              and all(type(d) is str for d in depends_on) and len(set(depends_on)) == len(depends_on), 'project_dependencies')

    def add(self, identity, revision, title, due, depends_on):
        self.artifacts._access(); self._task_fields(title, due, depends_on)
        with self.policy.transaction():
            project = self._load(identity)
            check(type(revision) is int and revision == project['revision'], 'project_stale_revision')
            check(len(project['tasks']) < 8, 'project_task_limit')
            existing = {t['id'] for t in project['tasks']}
            check(all(d in existing for d in depends_on), 'project_dependencies')
            project['tasks'].append({'id': str(uuid4()), 'title': title, 'due': due, 'depends_on': depends_on,
                                     'state': 'todo', 'evidence': ''})
            self._save(project)
        return self.view(identity)

    def edit(self, identity, revision, task_id, title, due, depends_on):
        self.artifacts._access(); identifier(task_id); self._task_fields(title, due, depends_on)
        with self.policy.transaction():
            project = self._load(identity)
            check(type(revision) is int and revision == project['revision'], 'project_stale_revision')
            tasks = {t['id']: t for t in project['tasks']}
            check(task_id in tasks, 'project_task_missing')
            task = tasks[task_id]
            # Existing completion evidence must not silently apply to a changed task.
            check(task['state'] != 'done', 'project_reopen_before_edit')
            check(all(d in tasks and d != task_id for d in depends_on), 'project_dependencies')
            task.update(title=title, due=due, depends_on=depends_on)
            visiting, visited = set(), set()
            def visit(node):
                check(node not in visiting, 'project_dependency_cycle')
                if node in visited:
                    return
                visiting.add(node)
                for dependency in tasks[node]['depends_on']:
                    visit(dependency)
                visiting.remove(node); visited.add(node)
            for node in tasks:
                visit(node)
            if task['state'] == 'active':
                check(all(tasks[d]['state'] == 'done' for d in depends_on), 'project_dependencies_unfinished')
            self._save(project)
        return self.view(identity)

    def _save(self, project):
        project['revision'] += 1; project['updated_at'] = self.policy.clock()
        self.policy._put('work_project', project['id'], project)

    def update(self, identity, revision, task_id, state, evidence):
        self.artifacts._access(); identifier(task_id)
        check(state in ('todo','active','waiting','done'), 'project_task_state')
        check(type(evidence) is str and len(evidence.encode('utf-8')) <= 400
              and all(ord(c) >= 32 or c in '\n\r\t' for c in evidence), 'project_task_evidence')
        if state == 'done': text(evidence, 400, 'project_completion_evidence_required')
        with self.policy.transaction():
            project = self._load(identity)
            check(type(revision) is int and revision == project['revision'], 'project_stale_revision')
            tasks = {t['id']: t for t in project['tasks']}
            check(task_id in tasks, 'project_task_missing')
            task = tasks[task_id]
            if state in ('active','done'):
                check(all(tasks[d]['state'] == 'done' for d in task['depends_on']), 'project_dependencies_unfinished')
            if task['state'] == 'done' and state != 'done':
                check(not any(task_id in t['depends_on'] and t['state'] in ('active','done') for t in tasks.values()),
                      'project_reopen_dependents_first')
            task.update(state=state, evidence=evidence)
            self._save(project)
        return self.view(identity)

    def preview(self, identity):
        self.artifacts._access(); project = self._load(identity)
        lines = ['JARVIS local project handoff', 'Project: '+project['title'], 'Objective: '+project['objective'],
                 'Revision: '+str(project['revision']), 'Completion is based on operator supplied evidence; external work is not independently verified.']
        for task in project['tasks']:
            lines += ['', task['title']+' / '+task['state'], 'ID: '+task['id'], 'Due: '+(task['due'] or 'unscheduled'),
                      'Dependencies: '+', '.join(task['depends_on']), 'Evidence: '+(task['evidence'] or 'none recorded')]
        plan = self.artifacts.preview('project-handoff', '\n'.join(lines))
        guard = {'id': identity, 'digest': digest(canonical(project))}
        with self.policy.transaction():
            validate_guard(self.artifacts, guard)
            stored = self.artifacts._load(plan['id']); stored['project_guard'] = guard
            self.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)

    def export_recovery(self):
        """Export current local planning records without permissions or actions."""
        rows=[strict_json(row[0]) for row in self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='work_project'")]
        return [self._validate_recovery(row,self.artifacts.fixture.resource,exporting=True)
                for row in rows if row.get('resource')==self.artifacts.fixture.resource]

    @staticmethod
    def _validate_recovery(project,resource,exporting=False):
        required={'id','resource','title','objective','revision','tasks','updated_at'}
        check(type(project) is dict and required<=set(project) and set(project)<=required|{'imported_from'},'recovery_project_format')
        identifier(project['id']);identifier(resource);identifier(project['resource'])
        if exporting:check(project['resource']==resource,'recovery_project_format')
        text(project['title'],120,'recovery_project_format');text(project['objective'],600,'recovery_project_format')
        check(type(project['revision']) is int and project['revision']>0
              and type(project['updated_at']) in (int,float)
              and type(project['tasks']) is list and len(project['tasks'])<=8,'recovery_project_format')
        if 'imported_from' in project:
            imported=project['imported_from']
            check(type(imported) is dict and set(imported)=={'format','version','sha256','notice'}
                  and imported['format']=='jarvis-project' and imported['version']==1
                  and type(imported['sha256']) is str and len(imported['sha256'])==64
                  and all(c in '0123456789abcdef' for c in imported['sha256'])
                  and imported['notice']=='Imported planning claims; source authorship and completion evidence are not independently verified.',
                  'recovery_project_format')
        ids=set()
        for task in project['tasks']:
            check(type(task) is dict and set(task)=={'id','title','due','depends_on','state','evidence'},'recovery_project_format')
            identifier(task['id']);check(task['id'] not in ids,'recovery_project_format');ids.add(task['id'])
            text(task['title'],200,'recovery_project_format')
            due_valid=False
            if type(task['due']) is str:
                try:due_valid=not task['due'] or date.fromisoformat(task['due']).isoformat()==task['due']
                except ValueError:pass
            check(due_valid
                  and type(task['depends_on']) is list and len(task['depends_on'])<=8
                  and len(set(task['depends_on']))==len(task['depends_on'])
                  and task['state'] in {'todo','active','waiting','done'}
                  and type(task['evidence']) is str and len(task['evidence'].encode())<=400
                  and all(ord(c)>=32 or c in '\n\r\t' for c in task['evidence']),'recovery_project_format')
        tasks={t['id']:t for t in project['tasks']}
        check(all(dependency in tasks and dependency!=task['id'] for task in project['tasks'] for dependency in task['depends_on']),'recovery_project_format')
        visiting=set();visited=set()
        def visit(identity):
            check(identity not in visiting,'recovery_project_format')
            if identity in visited:return
            visiting.add(identity)
            for dependency in tasks[identity]['depends_on']:visit(dependency)
            visiting.remove(identity);visited.add(identity)
        for identity in tasks:visit(identity)
        return {**project,'resource':resource}

    def import_recovery(self,projects):
        check(type(projects) is list and len(projects)<=100,'recovery_project_format')
        existing=self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='work_project'").fetchone()[0]
        check(existing==0,'recovery_requires_fresh_projects')
        values=[];seen=set()
        for project in projects:
            value=self._validate_recovery(project,self.artifacts.fixture.resource)
            check(value['id'] not in seen,'recovery_project_format');seen.add(value['id']);values.append(value)
        with self.policy.transaction():
            for value in values:self.policy._put('work_project',value['id'],value)
        return {'projects':len(values),'tasks':sum(len(value['tasks']) for value in values)}


def validate_guard(artifacts, guard):
    project = artifacts.policy._get('work_project', guard['id'])
    check(project['resource'] == artifacts.fixture.resource and digest(canonical(project)) == guard['digest'], 'project_changed')
