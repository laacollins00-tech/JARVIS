"""Confirmed immutable text revisions in one output folder, with durable receipts."""
from dataclasses import asdict
import hashlib
import os
import shutil
from pathlib import Path
import re
from uuid import uuid4

from .contracts import canonical, identifier
from .errors import FoundationError
from .policy import FILE_OPERATIONS, Request, check, digest


def enable(policy, fixture):
    """Trusted local demo setup; never revives expired/revoked grants."""
    with policy.transaction():
        current, _ = policy._time_and_control()
        policy._evaluate(fixture.request(), fixture.key, current)
        for identity in (fixture.parent,fixture.grant):
            grant=policy._get('grant',identity)
            grant['operations']=sorted(set(grant['operations'])|FILE_OPERATIONS)
            grant['processing']=sorted(set(grant['processing'])|{'local-deliverables'})
            policy._put('grant',identity,grant)
        resource=policy._get('resource',fixture.resource)
        resource['processing']=sorted(set(resource['processing'])|{'local-deliverables'})
        policy._put('resource',fixture.resource,resource)


class Artifacts:
    def __init__(self, project, policy, fixture):
        self.project=Path(project).absolute()
        check(self.project.resolve()==self.project,'artifact_path_denied')
        self.root=self.project/'deliverables'
        self.policy,self.fixture=policy,fixture
        self.root.mkdir(exist_ok=True)
        self._safe_root()

    def _safe_root(self):
        check(self.root.resolve()==self.root and not self.root.is_symlink()
              and not self.root.is_junction(), 'artifact_path_denied')

    def _path(self, name):
        self._safe_root()
        check(type(name) is str and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,99}\.txt',name) is not None,
              'artifact_path_denied')
        path=self.root/name
        check(path.resolve()==path and not path.is_symlink() and not path.is_junction(), 'artifact_path_denied')
        return path

    def _access(self):
        request=self.fixture.request()
        self.policy.execute(request,self.fixture.key,self.policy.issue(request,self.fixture.key))

    def preview(self, name, content, previous=None, *, extension='txt'):
        self._access()
        check(extension == 'txt', 'artifact_format')
        check(type(name) is str and re.fullmatch(r'[a-z][a-z0-9-]{0,39}',name) is not None,'artifact_name')
        check(name.upper() not in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(10)],*[f'LPT{i}' for i in range(10)]},'artifact_name')
        check(type(content) is str and 0 < len(content.encode('utf-8')) <= 8000
              and all(ord(c)>=32 or c in '\n\r\t' for c in content),'artifact_content')
        revision=1
        parent=None
        if previous is not None:
            prior=self.status(previous)
            check(prior['state']=='verified','artifact_not_verified')
            check(prior['name']==name,'artifact_name_mismatch')
            check(prior['filename'].endswith('.'+extension),'artifact_format_mismatch')
            check(self._hash(self._path(prior['filename']))==prior['sha256'],'artifact_source_changed')
            revision=prior['revision']+1
            parent={'filename':prior['filename'],'sha256':prior['sha256'],'id':previous}
        identity=str(uuid4())
        filename=f'{name}-v{revision}-{identity[:8]}.{extension}'
        check(not self._path(filename).exists(),'artifact_exists')
        payload={'name':name,'filename':filename,'content':content,'revision':revision,'previous':parent}
        request=self.fixture.request(operation='artifact.revise' if parent else 'artifact.create',
                                     processing='local-deliverables',parameter_digest=digest(canonical(payload)))
        plan={**payload,'id':identity,'request':asdict(request),'state':'preview',
              'expires':self.policy.clock()+600,'sha256':digest(content),'automatic_retry':False}
        with self.policy.transaction():
            self.policy._put('artifact_plan',identity,plan)
        return self.public(plan)

    def public(self, plan):
        return {k:v for k,v in plan.items() if k!='request'}

    def _load(self, identity):
        identifier(identity)
        plan=self.policy._get('artifact_plan',identity)
        check(plan['request']['resource_id']==self.fixture.resource
              and plan['request']['principal_id']==self.fixture.actor,'artifact_scope_denied')
        return plan

    def status(self, identity):
        self._access()
        return self.public(self._load(identity))

    def _hash(self, path):
        try:
            if path.stat().st_size>8000:
                return None
            return hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            return None

    def cancel(self, identity):
        self._access()
        with self.policy.transaction():
            plan=self._load(identity)
            check(plan['state']=='preview','artifact_already_attempted')
            plan['state']='cancelled'
            self.policy._put('artifact_plan',identity,plan)
        return self.public(plan)

    def _sources_current(self, plan):
        if 'document_guards' in plan:
            check(type(plan['document_guards']) is list and 1 <= len(plan['document_guards']) <= 2, 'document_guard_limit')
            for guard in plan['document_guards']:
                self._sources_current({'document_guard':guard})
        if 'project_guard' in plan:
            from .projects import validate_guard
            validate_guard(self, plan['project_guard'])
        if 'writing_guard' in plan:
            from .writing import validate_guard
            validate_guard(self, plan['writing_guard'])
        if 'evidence_guard' in plan:
            from .evidence import validate_guard
            validate_guard(self, plan['evidence_guard'])
        if 'document_guard' in plan:
            from .documents import fingerprint
            guard = plan['document_guard']
            document = self.policy._get('document', guard['id'])
            check(document['resource'] == self.fixture.resource and document['state'] == 'available'
                  and document['sha256'] == guard['sha256']
                  and fingerprint(document) == guard['sha256'], 'document_changed_or_excluded')
        if 'source_guards' in plan:
            check(type(plan['source_guards']) is list and len(plan['source_guards']) == 2, 'research_scope')
            for guard in plan['source_guards']:
                self._sources_current({'source_guard':guard})
        guard = plan.get('source_guard')
        if not guard:
            return
        check(guard['resource'] == self.fixture.resource, 'research_scope')
        provider = guard.get('provider','wikipedia-en-v1')
        check(provider in ('wikipedia-en-v1','crossref-metadata-v1'), 'research_provider')
        prefix = 'research' if provider == 'wikipedia-en-v1' else 'literature'
        connection = self.policy._get(prefix+'_connection', guard['resource'])
        run = self.policy._get(prefix+'_run', guard['run'])
        check(connection['enabled'] and connection['epoch'] == guard['epoch']
              and run['resource'] == self.fixture.resource and run['provider'] == provider
              and run['state'] == 'ready' and self.policy.clock() < run['expires']
              and run['source_digest'] == guard['digest']
              and digest(canonical(run['sources'])) == guard['digest'], 'research_source_changed')

    def commit(self, identity, after_publish=lambda:None):
        check(shutil.disk_usage(self.project).free >= 64*1024*1024, 'storage_pressure')
        # Confirm the exact stored preview; no content/path overrides accepted.
        with self.policy.transaction():
            plan=self._load(identity)
            self._sources_current(plan)
            check(plan['state']=='preview' and self.policy.clock()<plan['expires'],'artifact_expired_or_used')
            payload={k:plan[k] for k in ('name','filename','content','revision','previous')}
            request=Request(**plan['request'])
            check(request.parameter_digest==digest(canonical(payload)),'artifact_binding')
            target=self._path(plan['filename'])
            check(not target.exists(),'artifact_exists')
            if plan['previous']:
                check(self._hash(self._path(plan['previous']['filename']))==plan['previous']['sha256'],
                      'artifact_source_changed')
            current,epoch=self.policy._time_and_control()
            self.policy._put('confirmation',digest(request.validate()),{
                'principal_id':request.principal_id,'expires':current+30,'used':False})
            self.policy._evaluate(request,self.fixture.key,current)
            plan['state']='authorized'
            self.policy._put('artifact_plan',identity,plan)
        # Consume a fresh bound permit and durably mark uncertainty BEFORE IO.
        permit=self.policy.issue(request,self.fixture.key)
        with self.policy.transaction():
            current,epoch=self.policy._time_and_control()
            self._sources_current(plan)
            self.policy._consume(request,self.fixture.key,permit,current,epoch)
            plan['state']='attempting'
            self.policy._put('artifact_plan',identity,plan)
            self.policy.db.execute('UPDATE policy_actions SET outcome=? WHERE id=?',('file_effect_unverified',request.action_id))
        stage=self.root/('.pending-'+identity)
        try:
            self._safe_root()
            if plan['previous']:
                check(self._hash(self._path(plan['previous']['filename']))==plan['previous']['sha256'],
                      'artifact_source_changed')
            with stage.open('xb') as file:
                file.write(plan['content'].encode('utf-8'))
                file.flush()
                os.fsync(file.fileno())
            # Hard-link publication is atomic and refuses any existing target.
            os.link(stage,self._path(plan['filename']))
            after_publish()
            check(self._hash(target)==plan['sha256'],'artifact_verification_failed')
            plan['state']='verified'
        except Exception:
            plan['state']='unverified'
        finally:
            if stage.exists():
                self._safe_root()
                stage.unlink()
        with self.policy.transaction():
            self.policy._put('artifact_plan',identity,plan)
            self.policy.db.execute('UPDATE policy_actions SET outcome=? WHERE id=?',(plan['state'],request.action_id))
        return self.public(plan)

    def reconcile(self, identity):
        self._access()
        plan=self._load(identity)
        check(plan['state'] in {'authorized','attempting','unverified','verified'},'artifact_not_attempted')
        return {**self.public(plan),'observed_now': 'matching_content' if self._hash(self._path(plan['filename']))==plan['sha256']
                else 'missing_or_changed', 'notice':'Observation only; no write replay or historical completion inferred.'}
