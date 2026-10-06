"""Durable operator-reviewed claim maps with exact passages and current source checks."""
from uuid import uuid4

from .contracts import canonical, identifier, strict_json
from .policy import check, digest


def text(value, maximum, code):
    check(type(value) is str and value.strip() and len(value.encode('utf-8')) <= maximum
          and all(ord(c) >= 32 or c in '\n\r\t' for c in value), code)
    return value


class Evidence:
    def __init__(self, documents):
        self.documents = documents
        self.artifacts = documents.artifacts
        self.policy = documents.policy

    def _load(self, identity):
        identifier(identity)
        book = self.policy._get('evidence_notebook', identity)
        check(book['resource'] == self.artifacts.fixture.resource, 'evidence_scope')
        return book

    def create(self, question, scope):
        self.artifacts._access()
        text(question, 400, 'evidence_question'); text(scope, 800, 'evidence_scope')
        with self.policy.transaction():
            count = self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind='evidence_notebook'").fetchone()[0]
            check(count < 100, 'evidence_registry_limit')
            book = {'id': str(uuid4()), 'resource': self.artifacts.fixture.resource,
                    'question': question, 'scope': scope, 'revision': 1, 'claims': [],
                    'created_at': self.policy.clock(), 'updated_at': self.policy.clock()}
            self.policy._put('evidence_notebook', book['id'], book)
        return self.view(book['id'])

    def inventory(self):
        self.artifacts._access()
        books = [strict_json(row[0]) for row in self.policy.db.execute(
            "SELECT body FROM policy_objects WHERE kind='evidence_notebook'")]
        return {'notebooks': [{key: book[key] for key in ('id','question','revision','updated_at')}
                              for book in books if book['resource'] == self.artifacts.fixture.resource]}

    def view(self, identity):
        self.artifacts._access()
        book = self._load(identity)
        visible = []
        for claim in book['claims']:
            try:
                document = self.documents.result(claim['document'])
                check(document['sha256'] == claim['source_sha256'], 'evidence_source_changed')
            except Exception as exc:
                from .errors import FoundationError
                if not isinstance(exc, FoundationError):
                    raise
                visible.append({'id': claim['id'], 'state': 'source_unavailable',
                                'notice': 'Claim and quotation withheld; source is excluded, changed or unavailable.'})
                continue
            visible.append({**claim, 'state': 'operator_reviewed_not_independently_verified'})
        return {**book, 'claims': visible,
                'coverage': 'Only explicitly selected passages. Relation labels are operator judgments, not automatic verification.'}

    def add(self, identity, revision, document_id, quote, claim, relation, limitation):
        self.artifacts._access()
        check(type(revision) is int, 'evidence_revision')
        check(relation in ('supports', 'challenges', 'context'), 'evidence_relation')
        text(quote, 800, 'evidence_quote'); text(claim, 400, 'evidence_claim')
        text(limitation, 400, 'evidence_limitation')
        document = self.documents.result(document_id)
        with self.policy.transaction():
            self.artifacts._sources_current({'document_guard': {'id': document_id, 'sha256': document['sha256']}})
            check(quote in document['content'], 'evidence_quote_not_in_source')
            book = self._load(identity)
            check(book['revision'] == revision, 'evidence_stale_revision')
            check(len(book['claims']) < 3, 'evidence_claim_limit')
            start = document['content'].index(quote)
            book['claims'].append({'id': str(uuid4()), 'document': document_id,
                                   'source_sha256': document['sha256'], 'quote': quote,
                                   'line': document['content'][:start].count('\n') + 1,
                                   'claim': claim, 'relation': relation, 'limitation': limitation})
            book['revision'] += 1; book['updated_at'] = self.policy.clock()
            self.policy._put('evidence_notebook', identity, book)
        return self.view(identity)

    def assess(self, identity, max_age_days):
        check(type(max_age_days) is int and 1 <= max_age_days <= 3650, 'evidence_age_limit')
        book = self.view(identity)
        now = self.policy.clock()
        groups = {}
        unavailable = []
        for claim in book['claims']:
            if claim['state'] == 'source_unavailable':
                unavailable.append(claim['id'])
                continue
            document = self.documents.result(claim['document'])
            age = max(0, now - document['imported_at']) / 86400
            group = groups.setdefault(claim['claim'], {'claim':claim['claim'], 'selections':[], 'relations':set()})
            group['relations'].add(claim['relation'])
            group['selections'].append({'claim_id':claim['id'], 'source_id':claim['document'],
                                        'source_title':document['title'], 'line':claim['line'],
                                        'relation':claim['relation'], 'limitation':claim['limitation'],
                                        'snapshot_age_days':round(age,3), 'review_due':age > max_age_days})
        for group in groups.values():
            relations = group.pop('relations')
            group['assessment'] = ('mixed selections; unresolved' if {'supports','challenges'} <= relations
                                   else 'challenging selections only' if 'challenges' in relations
                                   else 'supporting selections only' if 'supports' in relations else 'context only')
            group['distinct_snapshot_count'] = len({s['source_id'] for s in group['selections']})
        return {'question':book['question'], 'scope':book['scope'], 'revision':book['revision'],
                'groups':list(groups.values()), 'unavailable_claim_ids':unavailable,
                'review_age_days':max_age_days, 'observed_at':now,
                'notice':'Deterministic summary of operator labels, not fact checking or automatic synthesis. Snapshot age is time since local import, not source publication age. Distinct snapshots do not establish independent evidence.'}

    def remove(self, identity, revision, claim_id):
        self.artifacts._access(); identifier(claim_id)
        with self.policy.transaction():
            book = self._load(identity)
            check(type(revision) is int and book['revision'] == revision, 'evidence_stale_revision')
            remaining = [c for c in book['claims'] if c['id'] != claim_id]
            check(len(remaining) < len(book['claims']), 'evidence_claim_missing')
            book['claims'] = remaining; book['revision'] += 1; book['updated_at'] = self.policy.clock()
            self.policy._put('evidence_notebook', identity, book)
        return self.view(identity)

    def preview(self, identity):
        self.artifacts._access()
        book = self._load(identity)
        check(book['claims'], 'evidence_no_claims')
        guard = {'id': identity, 'digest': digest(canonical(book))}
        lines = ['JARVIS reviewed evidence map', 'Question: '+book['question'], 'Scope: '+book['scope'],
                 'Revision: '+str(book['revision']),
                 'Operator-selected claims and relations; no automated fact verification or independence assessment.',
                 'Source titles and line numbers refer to local snapshots. Source publication dates remain unverified.']
        relations = {}
        for claim in book['claims']:
            document = self.documents.result(claim['document'])
            check(document['sha256'] == claim['source_sha256'], 'evidence_source_changed')
            relations.setdefault(claim['claim'], set()).add(claim['relation'])
            lines += ['', 'Claim: '+claim['claim'], 'Relation: '+claim['relation'],
                      'Source: '+document['title']+' / '+document['id']+' / line '+str(claim['line']),
                      '--- Exact selected quotation ---', claim['quote'], '--- End quotation ---',
                      'Limitations / unresolved question: '+claim['limitation']]
        disputed = sum('supports' in r and 'challenges' in r for r in relations.values())
        lines += ['', f'Claims with both supporting and challenging labels: {disputed}.',
                  'These labels identify questions for review, not proven contradictions. No automatic conflict resolution.']
        plan = self.artifacts.preview('evidence-map', '\n'.join(lines))
        with self.policy.transaction():
            self.artifacts._sources_current({'evidence_guard': guard})
            stored = self.artifacts._load(plan['id']); stored['evidence_guard'] = guard
            self.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)


def validate_guard(artifacts, guard):
    book = artifacts.policy._get('evidence_notebook', guard['id'])
    check(book['resource'] == artifacts.fixture.resource and digest(canonical(book)) == guard['digest'],
          'evidence_changed')
    for claim in book['claims']:
        artifacts._sources_current({'document_guard': {'id': claim['document'], 'sha256': claim['source_sha256']}})
