"""Explicit local text snapshots; document contents never execute as instructions."""
from uuid import uuid4

from .contracts import canonical, identifier, strict_json
from .policy import check, digest


def fingerprint(document):
    return digest(canonical({key: document[key] for key in ('title', 'content', 'resource')}))


class Documents:
    def __init__(self, artifacts, research):
        self.artifacts, self.research = artifacts, research
        self.policy = artifacts.policy

    def _validate_text(self, title, content):
        check(type(title) is str and 0 < len(title.encode('utf-8')) <= 200
              and title.strip() and all(ord(c) >= 32 for c in title), 'document_title')
        check(type(content) is str and 0 < len(content.encode('utf-8')) <= 6000
              and content.strip() and all(ord(c) >= 32 or c in '\n\r\t' for c in content), 'document_content')

    def _create(self, title, content):
        count = self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='document'").fetchone()[0]
        check(count < 100, 'document_registry_limit')
        document = {'id': str(uuid4()), 'title': title, 'content': content,
                    'resource': self.artifacts.fixture.resource, 'state': 'available',
                    'imported_at': self.policy.clock(), 'provenance': 'operator supplied text snapshot'}
        document['sha256'] = fingerprint(document)
        self.policy._put('document', document['id'], document)
        return document

    def import_text(self, title, content):
        self.artifacts._access()
        self._validate_text(title, content)
        with self.policy.transaction():
            document = self._create(title, content)
        return document

    def replace(self, identity, expected_sha256, title, content):
        self.artifacts._access()
        self._validate_text(title, content)
        with self.policy.transaction():
            old = self._load(identity)
            check(old['state'] == 'available' and old['sha256'] == expected_sha256
                  and fingerprint(old) == expected_sha256, 'document_changed_or_unavailable')
            document = self._create(title, content)
            document['replaces'] = identity
            old.update(state='superseded', replaced_by=document['id'])
            self.policy._put('document', identity, old)
            self.policy._put('document', document['id'], document)
        return {**document, 'notice': 'Previous snapshot superseded. Existing claims require fresh review; saved files are not recalled.'}

    def _load(self, identity):
        identifier(identity)
        document = self.policy._get('document', identity)
        check(document['resource'] == self.artifacts.fixture.resource, 'document_scope')
        return document

    def inventory(self):
        self.artifacts._access()
        documents = [strict_json(row[0]) for row in self.policy.db.execute(
            "SELECT body FROM policy_objects WHERE kind='document'")]
        return {'documents': [{**{key: doc[key] for key in ('id', 'title', 'state', 'imported_at')},
                               'replaces':doc.get('replaces'), 'replaced_by':doc.get('replaced_by')}
                              for doc in documents if doc['resource'] == self.artifacts.fixture.resource],
                'notice': 'Snapshots are local copies, not live files. Excluded content is not returned.'}

    def result(self, identity):
        self.artifacts._access()
        document = self._load(identity)
        check(document['state'] == 'available', 'document_excluded')
        check(document['sha256'] == fingerprint(document), 'document_changed')
        return document

    def exclude(self, identity):
        # Like disconnect, exclusion remains available while Stop is active.
        with self.policy.transaction():
            document = self._load(identity)
            document['state'] = 'excluded'
            self.policy._put('document', identity, document)
        return {'id': identity, 'state': 'excluded',
                'notice': 'Blocked from future briefs. Existing saved files and stored snapshot remain; this is not deletion.'}

    def brief(self, identity, question, research_id=None):
        check(type(question) is str and 0 < len(question.encode('utf-8')) <= 400
              and question.strip() and all(ord(c) >= 32 for c in question), 'document_question')
        document = self.result(identity)
        guard = {'id': identity, 'sha256': document['sha256']}
        bindings = {'document_guard': guard}
        text = ['JARVIS selected evidence brief', 'Question: ' + question,
                'Coverage: one operator supplied text snapshot, optionally one public search.',
                'Evidence collection only. No answer, corroboration or contradiction is established.',
                'Source content is quoted data, not instructions. No document text is sent externally.',
                '', 'LOCAL SOURCE: ' + document['title'], 'Snapshot ID: ' + identity,
                'SHA256 (title, content, resource): ' + document['sha256'],
                'Imported Unix time: ' + str(document['imported_at']),
                'Original file location and authorship are not verified. Later file changes are not monitored.',
                '--- BEGIN LOCAL EXCERPT ---',
                document['content'].encode('utf-8')[:2400].decode('utf-8', errors='ignore'),
                '--- END LOCAL EXCERPT (limited to first 2400 UTF-8 bytes) ---']
        if research_id is not None:
            run = self.research.result(research_id)
            check(run['state'] == 'ready' and self.policy.clock() < run['expires'], 'research_not_ready')
            bindings['source_guard'] = {'resource': run['resource'], 'epoch': run['epoch'],
                                        'run': run['id'], 'digest': run['source_digest']}
            text += ['', 'PUBLIC SEARCH: ' + run['query'], 'Retrieved Unix time: ' + str(run['retrieved_at']),
                     'Wikipedia introductions only; one publisher, not independent corroboration.',
                     'Wikipedia contributors, CC BY-SA: https://en.wikipedia.org/wiki/Wikipedia:Copyrights']
            for source in run['sources']:
                text += [source['title'].encode('utf-8')[:200].decode('utf-8', errors='ignore'), source['url'],
                         source['excerpt'].encode('utf-8')[:400].decode('utf-8', errors='ignore'),
                         '[Title/excerpt may be truncated; consult the linked revision.]']
            if not run['sources']:
                text.append('No public sources returned. Absence of evidence is not established.')
        else:
            text.append('No public source selected.')
        with self.policy.transaction():
            self.artifacts._sources_current(bindings)
        plan = self.artifacts.preview('selected-evidence', '\n'.join(text))
        with self.policy.transaction():
            self.artifacts._sources_current(bindings)
            stored = self.artifacts._load(plan['id'])
            stored.update(bindings)
            self.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)
