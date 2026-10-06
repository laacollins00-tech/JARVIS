import unittest
import test_dashboard as fixtures
from jarvis.errors import FoundationError
from jarvis.workflows import dispatch


class ProjectEditTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def project(self):
        p = self.app.projects.create('Synthetic release', 'Preserve work through corrections')
        for title in ['Build', 'Review', 'Release']:
            p = self.app.projects.add(p['id'], p['revision'], title, '',
                                      [p['tasks'][-1]['id']] if p['tasks'] else [])
        return p

    def edit(self, p, index=0, **fields):
        task = p['tasks'][index]
        data = dict(action='project_edit', id=p['id'], revision=p['revision'], task_id=task['id'],
                    title=task['title'], due=task['due'], depends_on=task['depends_on'])
        data.update(fields)
        return dispatch(self.app, data)

    def test_corrections_preserve_siblings_evidence_and_restart(self):
        p = self.project()
        p = self.app.projects.update(p['id'], p['revision'], p['tasks'][0]['id'], 'waiting', 'Awaiting local review')
        changed = self.edit(p, title='Build corrected', due='2000-01-01')
        self.assertEqual(changed['tasks'][1:], p['tasks'][1:])
        self.assertEqual(changed['tasks'][0]['evidence'], 'Awaiting local review')
        self.assertTrue(changed['tasks'][0]['overdue'])
        fixtures.DashboardTests.reopen(self)
        self.assertEqual(self.app.projects.view(p['id']), changed)
        plan = self.app.projects.preview(p['id'])
        self.assertIn('Build corrected', plan['content'])
        self.assertIn('2000-01-01', plan['content'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'], 'verified')

    def test_transitive_cycle_and_self_dependency_roll_back_entire_edit(self):
        p = self.project()
        for dependency in [p['tasks'][0]['id'], p['tasks'][2]['id']]:
            with self.assertRaises(FoundationError):
                self.edit(p, title='Must not persist', depends_on=[dependency])
            self.assertEqual(self.app.projects.view(p['id']), p)

    def test_revise_dependencies_changes_readiness_without_changing_state(self):
        p = self.project()
        self.assertFalse(p['tasks'][2]['ready'])
        changed = self.edit(p, 2, depends_on=[])
        self.assertTrue(changed['tasks'][2]['ready'])
        self.assertEqual(changed['tasks'][2]['state'], 'todo')
        self.assertEqual(changed['tasks'][0], p['tasks'][0])

    def test_active_task_cannot_gain_unfinished_dependency(self):
        p = self.project()
        p = self.edit(p, 2, depends_on=[])
        p = self.app.projects.update(p['id'], p['revision'], p['tasks'][0]['id'], 'active', '')
        with self.assertRaises(FoundationError): self.edit(p, depends_on=[p['tasks'][2]['id']])
        self.assertEqual(self.app.projects.view(p['id']), p)

    def test_completed_task_requires_reopen_and_new_completion_evidence(self):
        p = self.project()
        p = self.app.projects.update(p['id'], p['revision'], p['tasks'][0]['id'], 'done', 'Original build checked')
        with self.assertRaises(FoundationError): self.edit(p, title='A different build')
        p = self.app.projects.update(p['id'], p['revision'], p['tasks'][0]['id'], 'todo', '')
        p = self.edit(p, title='A different build')
        with self.assertRaises(FoundationError):
            self.app.projects.update(p['id'], p['revision'], p['tasks'][0]['id'], 'done', '')

    def test_stale_edit_and_old_export_rejected(self):
        p = self.project()
        plan = self.app.projects.preview(p['id'])
        changed = self.edit(p, title='Corrected')
        with self.assertRaises(FoundationError): self.edit(p, title='Stale overwrite')
        with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])
        self.assertEqual(self.app.projects.view(p['id']), changed)

    def test_invalid_input_and_stop_preserve_record(self):
        p = self.project()
        for fields in [dict(due='2026-02-30'), dict(due=True), dict(title=''),
                       dict(depends_on=['missing']), dict(depends_on=[p['tasks'][1]['id']]*2),
                       dict(revision=True)]:
            with self.assertRaises(FoundationError): self.edit(p, **fields)
            self.assertEqual(self.app.projects.view(p['id']), p)
        self.app.policy.stop()
        with self.assertRaises(FoundationError): self.edit(p, title='Blocked by Stop')


if __name__ == '__main__': unittest.main()
