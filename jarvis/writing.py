"""Canon-preserving local fiction drafts; generated suggestions never change canon."""
from uuid import uuid4

from .contracts import canonical, identifier, strict_json
from .evidence import text
from .errors import FoundationError
from .intelligence import Conversation, Route
from .local_ai import MODEL, PROCESSING, authorize
from .policy import check, digest


class Writing:
    def __init__(self, app):
        self.app, self.policy, self.artifacts = app, app.policy, app.artifacts

    def _load(self, identity):
        identifier(identity)
        story = self.policy._get('writing_project', identity)
        check(story['resource'] == self.app.fixture.resource, 'writing_scope')
        return story

    def create(self, title, canon):
        self.artifacts._access(); text(title, 120, 'writing_title'); text(canon, 2000, 'writing_canon')
        with self.policy.transaction():
            count = self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='writing_project'").fetchone()[0]
            check(count < 100, 'writing_registry_limit')
            story = {'id': str(uuid4()), 'resource': self.app.fixture.resource, 'title': title,
                     'canon': canon, 'revision': 1, 'drafts': [], 'kind': 'fiction'}
            self.policy._put('writing_project', story['id'], story)
        return story

    def view(self, identity):
        self.artifacts._access(); return self._load(identity)

    def inventory(self):
        self.artifacts._access()
        rows = [strict_json(row[0]) for row in self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='writing_project'")]
        return {'stories': [{k: s[k] for k in ('id','title','revision')} for s in rows if s['resource'] == self.app.fixture.resource]}

    def draft(self, identity, revision, content):
        self.artifacts._access(); text(content, 4000, 'writing_content')
        with self.policy.transaction():
            story = self._load(identity)
            check(type(revision) is int and story['revision'] == revision, 'writing_stale_revision')
            check(len(story['drafts']) < 20, 'writing_revision_limit')
            story['drafts'].append({'id': str(uuid4()), 'content': content, 'created_at': self.policy.clock(),
                                     'state': 'draft', 'canon_digest': digest(story['canon'])})
            story['revision'] += 1
            self.policy._put('writing_project', identity, story)
        return story

    def generate_sentences(self, identity, revision, prompt, count, cancelled=lambda:False):
        check(type(count) is int and 1 <= count <= 4, 'writing_sentence_count')
        return self.generate(identity, revision, prompt, cancelled, sentence_count=count)

    def generate(self, identity, revision, prompt, cancelled=lambda:False, *, sentence_count=None):
        story = self.view(identity)
        check(type(revision) is int and story['revision'] == revision, 'writing_stale_revision')
        text(prompt, 1200, 'writing_prompt')
        def context():
            current = self.view(identity)
            return {'kind': 'fiction', 'title': current['title'], 'approved_canon': current['canon'],
                    'revision': current['revision'],
                    'latest_draft': current['drafts'][-1]['content'] if current['drafts'] else '',
                    'instruction': 'Canon is fixed project data. Propose prose only; do not claim factual events or overwrite canon.'}
        route = Route('ollama-loopback', MODEL, PROCESSING, bool(self.app.backend))
        engine = Conversation(route, self.app.backend, context,
                              lambda *args: authorize(self.policy, self.app.fixture, *args), draft_content=True)
        instruction = 'Draft a short fictional passage following the supplied canon. '+prompt
        if sentence_count is not None:
            instruction += ('\nReturn ONLY JSON with exactly one field: "sentences", an array of exactly '
                            +str(sentence_count)+' short sentences. Each string must end in one period, question mark or '
                            'exclamation mark and contain no other . ! ? characters. Avoid abbreviations, ellipses and '
                            'quoted punctuation. No headings or commentary. Follow the fixed canon.')
        result = engine.turn(instruction, cancelled)
        if sentence_count is not None:
            try:
                data = strict_json(result['answer'])
                valid = type(data) is dict and set(data)=={'sentences'} and type(data['sentences']) is list
                valid = valid and len(data['sentences'])==sentence_count
                if valid:
                    valid = all(type(s) is str and s==s.strip() and 2 <= len(s.encode('utf-8')) <= 800
                                and s[-1] in '.!?' and not any(c in '.!?' for c in s[:-1])
                                and all(ord(c)>=32 for c in s) for s in data['sentences'])
                if not valid:raise ValueError()
            except (FoundationError, ValueError):
                raise FoundationError('writing_format', 'The local model did not meet the sentence format. No suggestion delivered or saved; no automatic retry.') from None
            result = {**result, 'answer':' '.join(data['sentences']), 'sentence_count':sentence_count,
                      'format_verified':True, 'quality_notice':'Only the requested sentence format is checked. Canon, meaning and prose quality still require review.'}
        return {**result, 'state': 'unsaved_suggestion', 'project': identity, 'revision': revision,
                'notice': 'Review continuity and wording. Save a draft explicitly; canon is unchanged.'}

    def preview(self, identity, draft_id):
        story = self.view(identity); identifier(draft_id)
        selected = [d for d in story['drafts'] if d['id'] == draft_id]
        check(len(selected) == 1, 'writing_draft_missing')
        draft = selected[0]
        content = '\n'.join(['JARVIS fiction draft', 'Title: '+story['title'], 'Canon: '+story['canon'],
                              'Draft ID: '+draft_id, 'Not a factual record. Continuity review remains the operator\'s responsibility.',
                              '', draft['content']])
        plan = self.artifacts.preview('fiction-draft', content)
        guard = {'id': identity, 'digest': digest(canonical(story))}
        with self.policy.transaction():
            validate_guard(self.artifacts, guard)
            stored = self.artifacts._load(plan['id']); stored['writing_guard'] = guard
            self.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)


def validate_guard(artifacts, guard):
    story = artifacts.policy._get('writing_project', guard['id'])
    check(story['resource'] == artifacts.fixture.resource and digest(canonical(story)) == guard['digest'], 'writing_changed')
