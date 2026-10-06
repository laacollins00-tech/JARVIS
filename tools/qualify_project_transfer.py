"""Real localhost transfer plus a separate fresh local database; no external service."""
import hashlib
import json
import sys
from uuid import uuid4
from qualify_source_updates import ROOT, request

sys.path.insert(0,str(ROOT))
from jarvis.dashboard import Dashboard
from jarvis.errors import FoundationError


def main():
    status,state=request('/api/state');assert status==200
    token=state['chat']['csrf']
    def post(action,**data):
        status,result=request('/api/workbench',dict(action=action,**data),token)
        assert status==200,(status,result)
        return result
    source=post('project_view',id='4c869ebf-8cc2-497d-b16f-0c71e86a06c8')
    plan=post('project_export',id=source['id'])
    status,receipt=request('/api/artifact',{'action':'commit','id':plan['id']},token)
    assert status==200 and receipt['state']=='verified'
    data=(ROOT/'deliverables'/receipt['filename']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==receipt['sha256']
    content=data.decode('utf-8')
    live_copy=post('project_import',content=content)
    assert live_copy['id']!=source['id']
    assert json.loads(post('project_export',id=live_copy['id'])['content'])==json.loads(content)
    assert post('project_view',id=source['id'])==source
    # Separate fresh state, retained as qualification evidence, never substituting live controls.
    destination=ROOT/'.runtime'/('portable-qualification-'+str(uuid4()))
    app=Dashboard(destination,persistent=False)
    try:
        grant_before=app.policy._get('grant',app.fixture.grant)
        copied=app.project_transfer.import_copy(content)
        assert copied['resource']!=source['resource'] and copied['id']!=source['id']
        assert json.loads(app.project_transfer.export(copied['id'])['content'])==json.loads(content)
        assert app.policy._get('grant',app.fixture.grant)==grant_before
    finally:
        app.sessions.close();app.store.close()
    app=Dashboard(destination,persistent=False)
    try:
        assert app.projects.view(copied['id'])==copied
        app.policy.stop()
        try:app.project_transfer.import_copy(content)
        except FoundationError:stop_denied=True
        else:raise AssertionError('Stopped destination accepted an import')
    finally:
        app.sessions.close();app.store.close()
    evidence={'method':'Live localhost export, verified file read and API import; separate fresh Dashboard database and reopen',
              'source_project':source['id'],'live_imported_project':live_copy['id'],
              'destination_directory':str(destination),'destination_project':copied['id'],
              'different_resource_and_ids':True,'planning_payload_round_trip_equal':True,
              'source_preserved':True,'destination_grant_unchanged':True,
              'destination_reopen_equal':True,'stopped_destination_import_denied':stop_denied,
              'filename':receipt['filename'],'sha256':receipt['sha256'],'independent_hash_match':True,
              'scope':'Project planning content only. No deployment to a second PC, authentication restore or complete disaster recovery.'}
    (ROOT/'evidence/BF-portability-live.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':main()
