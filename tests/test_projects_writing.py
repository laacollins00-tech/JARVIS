import unittest
import test_dashboard as fixtures
from test_intelligence import Backend
from jarvis.local_ai import enable_synthetic_route
from jarvis.errors import FoundationError
from jarvis.workflows import dispatch


class ProjectTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def test_dependencies_and_completion_evidence(self):
        p = self.app.projects.create('Release', 'Deliver a reviewed build')
        p = self.app.projects.add(p['id'], 1, 'Test', '', [])
        first = p['tasks'][0]['id']
        p = self.app.projects.add(p['id'], 2, 'Release', '', [first])
        second = p['tasks'][1]['id']
        with self.assertRaises(FoundationError): self.app.projects.update(p['id'], 3, second, 'done', 'Done')
        with self.assertRaises(FoundationError): self.app.projects.update(p['id'], 3, first, 'done', '')
        p = self.app.projects.update(p['id'], 3, first, 'done', 'Tests passed in recorded run')
        p = self.app.projects.update(p['id'], 4, second, 'active', '')
        with self.assertRaises(FoundationError): self.app.projects.update(p['id'], 5, first, 'todo', '')
        self.assertTrue(p['tasks'][1]['ready'])

    def test_stale_edit_and_export_blocked(self):
        p = self.app.projects.create('Project', 'Objective')
        plan = self.app.projects.preview(p['id'])
        self.app.projects.add(p['id'], 1, 'Task', '2026-10-10', [])
        with self.assertRaises(FoundationError): self.app.projects.add(p['id'], 1, 'Stale', '', [])
        with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])

    def test_restart_and_verified_handoff(self):
        p = self.app.projects.create('Project', 'Objective')
        p = self.app.projects.add(p['id'], 1, 'Task', '', [])
        fixtures.DashboardTests.reopen(self)
        self.assertEqual(self.app.projects.view(p['id'])['revision'], 2)
        plan = self.app.projects.preview(p['id'])
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'], 'verified')

    def test_workflow_schema_rejects_extra_fields_and_unknown_action(self):
        for data in [{'action': 'projects', 'path': 'C:/secret'}, {'action': []}, {'action':'execute'}]:
            with self.assertRaises(ValueError): dispatch(self.app, data)


class WritingTests(unittest.TestCase):
    setUp = fixtures.DashboardTests.setUp
    tearDown = fixtures.DashboardTests.tearDown

    def test_revisions_preserve_canon_and_old_drafts(self):
        s = self.app.writing.create('Moon story', 'Mira cannot fly.')
        s = self.app.writing.draft(s['id'], 1, 'Mira walked to the moon gate.')
        first = s['drafts'][0]['id']
        s = self.app.writing.draft(s['id'], 2, 'Mira walked slowly to the moon gate.')
        self.assertEqual(s['canon'], 'Mira cannot fly.')
        self.assertEqual(len(s['drafts']), 2)
        plan = self.app.writing.preview(s['id'], first)
        self.assertEqual(self.app.artifacts.commit(plan['id'])['state'], 'verified')

    def test_generation_is_unsaved_and_cancel_does_not_write(self):
        enable_synthetic_route(self.app.policy, self.app.fixture)
        self.app.backend = Backend()
        s = self.app.writing.create('Story', 'Fiction only.')
        result = self.app.writing.generate(s['id'], 1, 'Write one line')
        self.assertEqual(result['state'], 'unsaved_suggestion')
        self.assertEqual(self.app.writing.view(s['id'])['drafts'], [])
        with self.assertRaises(FoundationError): self.app.writing.generate(s['id'], 1, 'Line', lambda:True)

    def test_changed_context_withholds_generated_suggestion(self):
        enable_synthetic_route(self.app.policy, self.app.fixture)
        self.app.backend = Backend()
        s = self.app.writing.create('Story', 'Fiction only.')
        self.app.backend.effect = lambda: self.app.writing.draft(s['id'], 1, 'A concurrent edit.')
        with self.assertRaises(FoundationError): self.app.writing.generate(s['id'], 1, 'Write a line')

    def test_stale_export_and_stop(self):
        s = self.app.writing.create('Story', 'Fiction only.')
        s = self.app.writing.draft(s['id'], 1, 'First')
        plan = self.app.writing.preview(s['id'], s['drafts'][0]['id'])
        self.app.writing.draft(s['id'], 2, 'Second')
        with self.assertRaises(FoundationError): self.app.artifacts.commit(plan['id'])
        self.app.policy.stop()
        with self.assertRaises(FoundationError): self.app.writing.view(s['id'])
