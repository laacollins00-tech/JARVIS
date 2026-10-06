"""Portable planning data only. No identities, permissions, schedules or executable paths."""
from uuid import uuid4

from .contracts import canonical, fields, strict_json
from .evidence import text
from .policy import check, digest
from .projects import validate_guard


class ProjectTransfer:
    def __init__(self, projects):
        self.projects = projects
        self.artifacts, self.policy = projects.artifacts, projects.policy

    def export(self, identity):
        self.artifacts._access()
        project = self.projects._load(identity)
        keys = {task['id']: 't'+str(i+1) for i, task in enumerate(project['tasks'])}
        payload = {'format':'jarvis-project', 'version':1, 'title':project['title'],
                   'objective':project['objective'], 'tasks':[
                       {'key':keys[t['id']], 'title':t['title'], 'due':t['due'],
                        'depends_on':[keys[d] for d in t['depends_on']],
                        'state':t['state'], 'evidence':t['evidence']} for t in project['tasks']]}
        content = canonical(payload)
        check(len(content.encode('utf-8')) <= 8000, 'project_transfer_too_large')
        plan = self.artifacts.preview('project-transfer', content)
        guard = {'id':identity, 'digest':digest(canonical(project))}
        with self.policy.transaction():
            validate_guard(self.artifacts, guard)
            stored = self.artifacts._load(plan['id']); stored['project_guard'] = guard
            self.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)

    def import_copy(self, content):
        self.artifacts._access()
        text(content, 8000, 'project_transfer_content')
        payload = strict_json(content)
        fields(payload, 'format version title objective tasks')
        check(payload['format'] == 'jarvis-project' and type(payload['version']) is int
              and payload['version'] == 1, 'project_transfer_version')
        text(payload['title'],120,'project_title'); text(payload['objective'],600,'project_objective')
        tasks = payload['tasks']
        check(type(tasks) is list and len(tasks) <= 8, 'project_task_limit')
        by_key = {}
        for task in tasks:
            fields(task, 'key title due depends_on state evidence')
            key = task['key']
            check(type(key) is str and key in {'t'+str(i) for i in range(1,9)}
                  and key not in by_key, 'project_transfer_key')
            self.projects._task_fields(task['title'],task['due'],task['depends_on'])
            check(type(task['state']) is str and task['state'] in ('todo','active','waiting','done'), 'project_task_state')
            evidence = task['evidence']
            check(type(evidence) is str and len(evidence.encode('utf-8')) <= 400
                  and all(ord(c)>=32 or c in '\n\r\t' for c in evidence), 'project_task_evidence')
            if task['state'] == 'done':text(evidence,400,'project_completion_evidence_required')
            by_key[key] = task
        for key, task in by_key.items():
            check(all(d in by_key and d != key for d in task['depends_on']), 'project_dependencies')
            if task['state'] in ('active','done'):
                check(all(by_key[d]['state']=='done' for d in task['depends_on']), 'project_dependencies_unfinished')
        visiting, visited = set(), set()
        def visit(key):
            check(key not in visiting,'project_dependency_cycle')
            if key in visited:return
            visiting.add(key)
            for dependency in by_key[key]['depends_on']:visit(dependency)
            visiting.remove(key); visited.add(key)
        for key in by_key:visit(key)
        ids = {key:str(uuid4()) for key in by_key}
        project = {'id':str(uuid4()), 'resource':self.artifacts.fixture.resource,
                   'title':payload['title'], 'objective':payload['objective'], 'revision':1,
                   'updated_at':self.policy.clock(),
                   'imported_from':{'format':'jarvis-project', 'version':1, 'sha256':digest(content),
                                    'notice':'Imported planning claims; source authorship and completion evidence are not independently verified.'},
                   'tasks':[{**{k:t[k] for k in ('title','due','state','evidence')},
                             'id':ids[t['key']], 'depends_on':[ids[d] for d in t['depends_on']]} for t in tasks]}
        with self.policy.transaction():
            count = self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='work_project'").fetchone()[0]
            check(count < 100,'project_registry_limit')
            self.policy._put('work_project',project['id'],project)
        return self.projects.view(project['id'])
