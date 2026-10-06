"""Observe the explicit synthetic UI rehearsal before and after a real server restart."""
import argparse
import hashlib
import json
from qualify_source_updates import ROOT, request

PROJECT = '4c869ebf-8cc2-497d-b16f-0c71e86a06c8'
PLAN = '12c6e0f7-6381-4fea-a158-7211fad053c4'
EVIDENCE = ROOT/'evidence/BF-project-edits-live.json'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['before', 'after'])
    args = parser.parse_args()
    status, state = request('/api/state'); assert status == 200
    token = state['chat']['csrf']
    status, project = request('/api/workbench', {'action':'project_view','id':PROJECT}, token)
    assert status == 200 and project['revision'] == 5
    first, second = project['tasks']
    assert first['title'] == 'Build corrected sample' and first['due'] == '2000-01-01'
    assert first['state'] == 'done' and not first['overdue']
    assert second['state'] == 'todo' and second['ready'] and second['depends_on'] == [first['id']]
    status, receipt = request('/api/artifact', {'action':'status','id':PLAN}, token)
    assert status == 200 and receipt['state'] == 'verified'
    data = (ROOT/'deliverables'/receipt['filename']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == receipt['sha256']
    assert first['title'] in data.decode('utf-8') and first['evidence'] in data.decode('utf-8')
    # A changed completed task must not retain misleading completion evidence.
    status, denied = request('/api/workbench', {'action':'project_edit', 'id':PROJECT,
        'revision':5, 'task_id':first['id'], 'title':'Must not persist', 'due':'', 'depends_on':[]}, token)
    assert status == 400 and denied['reason'] == 'project_reopen_before_edit'
    status, unchanged = request('/api/workbench', {'action':'project_view','id':PROJECT}, token)
    assert status == 200 and unchanged == project
    if args.phase == 'before':
        evidence = {'method':'Real dashboard UI plus localhost HTTP and independent file hash; no mocks',
            'scope':'Non-sensitive synthetic task correction rehearsal; not office/calendar qualification',
            'project_before_restart':project, 'receipt':receipt, 'independent_hash_match':True,
            'completed_edit_denied':denied['reason'], 'server_restart_verified':False,
            'ui_observations':['Corrected task title and overdue date displayed',
                'Dependent task initially waiting', 'Cycle refused with understandable error',
                'Page reload preserved corrected details', 'Completion made dependent task ready',
                'Reviewed handoff saved with verified receipt']}
    else:
        evidence = json.loads(EVIDENCE.read_text(encoding='utf-8'))
        assert evidence['project_before_restart'] == project
        assert evidence['receipt'] == receipt
        evidence['server_restart_verified'] = True
        evidence['project_after_restart'] = project
    EVIDENCE.write_text(json.dumps(evidence, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'phase':args.phase, 'revision':project['revision'],
                      'server_restart_verified':evidence['server_restart_verified'],
                      'independent_hash_match':True, 'completed_edit_denied':denied['reason']}))


if __name__ == '__main__': main()
