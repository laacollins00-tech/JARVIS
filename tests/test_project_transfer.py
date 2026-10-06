import copy
import json
import unittest
import test_dashboard as fixtures
from jarvis.dashboard import Dashboard
from jarvis.errors import FoundationError
from jarvis.workflows import dispatch


class ProjectTransferTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def source(self):
        p = self.app.projects.create('Portable project', 'Keep reviewed planning data')
        p = self.app.projects.add(p['id'],1,'Prepare','2000-01-01',[])
        first = p['tasks'][0]['id']
        p = self.app.projects.update(p['id'],2,first,'done','Operator checked the sample')
        p = self.app.projects.add(p['id'],3,'Review','',[first])
        plan = dispatch(self.app,{'action':'project_export','id':p['id']})
        return p,plan,json.loads(plan['content'])

    def test_round_trip_fresh_installation_preserves_content_not_ids_or_authority(self):
        p,plan,payload = self.source()
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'],'verified')
        destination = Dashboard(self.root/'destination',persistent=False)
        try:
            grant_before = copy.deepcopy(destination.policy._get('grant',destination.fixture.grant))
            imported = dispatch(destination,{'action':'project_import','content':plan['content']})
            self.assertNotEqual(imported['id'],p['id'])
            self.assertEqual(imported['revision'],1)
            self.assertEqual(imported['resource'],destination.fixture.resource)
            self.assertNotEqual(imported['resource'],p['resource'])
            self.assertEqual(imported['tasks'][1]['depends_on'],[imported['tasks'][0]['id']])
            for old,new in zip(p['tasks'],imported['tasks']):
                self.assertNotEqual(old['id'],new['id'])
                for key in ['title','due','evidence','state','ready','overdue']:self.assertEqual(old[key],new[key])
            self.assertEqual(destination.policy._get('grant',destination.fixture.grant),grant_before)
            self.assertEqual(json.loads(destination.project_transfer.export(imported['id'])['content']),payload)
        finally:
            destination.sessions.close(); destination.store.close()
        self.assertEqual(self.app.projects.view(p['id']),p)

    def test_unknown_privilege_or_runtime_fields_rejected_without_partial_import(self):
        _,_,payload=self.source(); count=len(self.app.projects.inventory()['projects'])
        for extra in ['resource','grant','schedule','path','command','id','imported_from']:
            bad={**payload,extra:'do-not-import'}
            with self.assertRaises(FoundationError):self.app.project_transfer.import_copy(json.dumps(bad))
        bad=copy.deepcopy(payload);bad['tasks'][0]['command']='echo forbidden'
        with self.assertRaises(FoundationError):self.app.project_transfer.import_copy(json.dumps(bad))
        self.assertEqual(len(self.app.projects.inventory()['projects']),count)

    def test_dependency_graph_and_completion_validation_are_atomic(self):
        _,_,payload=self.source(); count=len(self.app.projects.inventory()['projects'])
        invalid=[]
        bad=copy.deepcopy(payload);bad['tasks'][0]['depends_on']=['t2'];invalid.append(bad)
        bad=copy.deepcopy(payload);bad['tasks'][1]['depends_on']=['t7'];invalid.append(bad)
        bad=copy.deepcopy(payload);bad['tasks'][1]['depends_on']=['t2'];invalid.append(bad)
        bad=copy.deepcopy(payload);bad['tasks'][0]['state']='todo';bad['tasks'][1]['state']='active';invalid.append(bad)
        bad=copy.deepcopy(payload);bad['tasks'][0]['evidence']='';invalid.append(bad)
        bad=copy.deepcopy(payload);bad['tasks'][0]['state']='todo';bad['tasks'][0]['depends_on']=['t2'];invalid.append(bad)
        for bad in invalid:
            with self.assertRaises(FoundationError):self.app.project_transfer.import_copy(json.dumps(bad))
        self.assertEqual(len(self.app.projects.inventory()['projects']),count)

    def test_duplicate_keys_version_types_and_oversize_rejected(self):
        _,plan,payload=self.source()
        invalid=[plan['content'].replace('"version":1','"version":1,"version":1'), 'x'*8001, '[]']
        for version in [True,2,'1']:
            invalid.append(json.dumps({**payload,'version':version}))
        bad=copy.deepcopy(payload);bad['tasks'][1]['key']='t1';invalid.append(json.dumps(bad))
        bad=copy.deepcopy(payload);bad['tasks'][0]['due']='2026-02-30';invalid.append(json.dumps(bad))
        for content in invalid:
            with self.assertRaises(FoundationError):self.app.project_transfer.import_copy(content)

    def test_export_excludes_controls_and_changes_invalidate_unsaved_file(self):
        p,plan,payload=self.source()
        self.assertEqual(set(payload),{'format','version','title','objective','tasks'})
        for value in [p['id'],p['resource'],self.app.fixture.key,self.app.fixture.grant]:
            self.assertNotIn(value,plan['content'])
        self.app.projects.edit(p['id'],p['revision'],p['tasks'][1]['id'],'Changed review','',[])
        with self.assertRaises(FoundationError):self.app.artifacts.commit(plan['id'])

    def test_stop_and_revocation_cannot_be_repaired_by_import(self):
        p,plan,_=self.source()
        self.app.policy.revoke('grant',self.app.fixture.grant,self.app.fixture.manager_session,self.app.fixture.manager_key)
        with self.assertRaises(FoundationError):self.app.project_transfer.import_copy(plan['content'])
        with self.assertRaises(FoundationError):self.app.project_transfer.export(p['id'])
        self.app.policy.stop()
        with self.assertRaises(FoundationError):self.app.project_transfer.import_copy(plan['content'])

    def test_import_survives_restart_and_remains_explicitly_unverified_claims(self):
        _,plan,_=self.source()
        imported=self.app.project_transfer.import_copy(plan['content'])
        self.assertIn('not independently verified',imported['imported_from']['notice'])
        fixtures.DashboardTests.reopen(self)
        self.assertEqual(self.app.projects.view(imported['id']),imported)

    def test_forward_dependency_can_round_trip_after_edit(self):
        p,_,_=self.source()
        p=self.app.projects.edit(p['id'],p['revision'],p['tasks'][1]['id'],'Review','',[])
        p=self.app.projects.update(p['id'],p['revision'],p['tasks'][0]['id'],'todo','')
        p=self.app.projects.edit(p['id'],p['revision'],p['tasks'][0]['id'],'Prepare','',[p['tasks'][1]['id']])
        plan=self.app.project_transfer.export(p['id'])
        imported=self.app.project_transfer.import_copy(plan['content'])
        self.assertEqual(imported['tasks'][0]['depends_on'],[imported['tasks'][1]['id']])
        self.assertFalse(imported['tasks'][0]['ready'])


if __name__=='__main__':unittest.main()
