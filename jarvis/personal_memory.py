"""Explicit local owner notes. No automatic extraction or inferred admission."""
from uuid import uuid4
from .contracts import canonical,strict_json,identifier
from .policy import check,digest


class PersonalMemory:
    def __init__(self,app):
        self.app=app;self.policy=app.policy;self.fixture=app.fixture

    def _rows(self):
        return [strict_json(r[0]) for r in self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='personal_memory'")]

    def execute(self,action,**payload):
        operations={'save':'memory.admit','list':'memory.search','correct':'memory.correct','delete':'memory.cleanup'}
        check(type(action) is str and action in operations,'memory_action')
        bound={'action':action,**payload}
        request=self.fixture.request(operation=operations[action],parameter_digest=digest(canonical(bound)))
        permit=self.policy.issue(request,self.fixture.key)
        with self.policy.transaction():
            now,epoch=self.policy._time_and_control()
            self.policy._consume(request,self.fixture.key,permit,now,epoch)
            if action=='list':
                check(not payload,'memory_input')
                return {'records':[r for r in self._rows() if r['resource']==self.fixture.resource and r['state']=='active'],
                        'notice':'Only explicitly saved local notes. Kept until you delete them. Local Windows account is the access boundary.'}
            if action=='save':
                check(set(payload)=={'scope','content'},'memory_input')
                check(len(self._rows())<1000,'memory_registry_limit')
                row={'id':str(uuid4()),'resource':self.fixture.resource,'version':0,'created_at':now,'source':'explicit_owner_entry'}
            else:
                check(set(payload)==({'id','version'} if action=='delete' else {'id','version','scope','content'}),'memory_input')
                identifier(payload['id'])
                row=self.policy._get('personal_memory',payload['id'])
                check(row['resource']==self.fixture.resource and row['state']=='active','memory_unavailable')
                check(type(payload['version']) is int and row['version']==payload['version'],'stale_memory')
            row={**row,'version':row['version']+1,'updated_at':now}
            if action=='delete':
                # Tombstone retains identity/version only, never deleted content.
                row.pop('content',None);row.pop('scope',None);row['state']='deleted'
            else:
                scope,content=payload['scope'],payload['content']
                check(type(scope) is str and (scope=='personal' or (scope.startswith('project:') and 8<len(scope)<=80)),'memory_scope_label')
                check(type(content) is str and 0<len(content.strip())<=2000 and all(ord(c)>=32 or c in '\n\t' for c in content),'memory_content')
                check(all(ord(c)>=32 for c in scope),'memory_scope_label')
                row.update(scope=scope,content=content,state='active')
            self.policy._put('personal_memory',row['id'],row)
        if action in {'correct','delete'}:
            self.app.sessions.invalidate_history()
        return row

    def context(self):
        return [{k:r[k] for k in ('id','version','scope','content','source')} for r in self.execute('list')['records']]

    def export_recovery(self):
        """Return current explicit records, including content-free deletion tombstones."""
        rows=[r for r in self._rows() if r['resource']==self.fixture.resource]
        return [self._validate_recovery(r, self.fixture.resource, exporting=True) for r in rows]

    @staticmethod
    def _validate_recovery(row, resource, exporting=False):
        check(type(row) is dict,'recovery_memory_format')
        required={'id','resource','version','created_at','updated_at','source','state'}
        check(required <= set(row) and set(row) <= required|{'scope','content'},'recovery_memory_format')
        identifier(row['id']);identifier(resource);identifier(row['resource'])
        check(type(row['version']) is int and row['version']>0
              and type(row['created_at']) in (int,float) and type(row['updated_at']) in (int,float)
              and row['source']=='explicit_owner_entry' and row['state'] in {'active','deleted'},'recovery_memory_format')
        if exporting:
            check(row['resource']==resource,'recovery_memory_format')
        if row['state']=='deleted':
            check('scope' not in row and 'content' not in row,'recovery_memory_format')
        else:
            scope,content=row.get('scope'),row.get('content')
            check(type(scope) is str and (scope=='personal' or (scope.startswith('project:') and 8<len(scope)<=80))
                  and type(content) is str and 0<len(content.strip())<=2000
                  and all(ord(c)>=32 or c in '\n\t' for c in content),'recovery_memory_format')
        return {**row,'resource':resource}

    def import_recovery(self, rows):
        check(type(rows) is list and len(rows)<=1000,'recovery_memory_format')
        existing=self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='personal_memory'").fetchone()[0]
        check(existing==0,'recovery_requires_fresh_memory')
        validated=[];seen=set()
        for row in rows:
            value=self._validate_recovery(row,self.fixture.resource)
            check(value['id'] not in seen,'recovery_memory_format');seen.add(value['id']);validated.append(value)
        with self.policy.transaction():
            for value in validated:self.policy._put('personal_memory',value['id'],value)
        return {'active':sum(v['state']=='active' for v in validated),'deleted':sum(v['state']=='deleted' for v in validated)}
