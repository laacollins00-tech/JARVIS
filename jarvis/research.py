"""Fixed public Wikipedia reader. No credentials, arbitrary URLs or model tools."""
import http.client
import socket
from threading import Timer
from urllib.parse import urlencode
from uuid import uuid4

from .contracts import canonical, identifier, strict_json
from .errors import FoundationError
from .policy import check, digest

PROVIDER = 'wikipedia-en-v1'
HOST = 'en.wikipedia.org'


def wikipedia(query):
    params = dict(action='query', format='json', formatversion=2, generator='search',
                  gsrsearch=query, gsrnamespace=0, gsrlimit=3, prop='extracts|info',
                  exintro=1, explaintext=1, exchars=900, exlimit=3)
    connection = http.client.HTTPSConnection(HOST, timeout=15)
    expired = []
    def expire():
        expired.append(True)
        if connection.sock:
            try:
                connection.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        connection.close()
    timer = Timer(15, expire)
    timer.daemon = True
    timer.start()
    try:
        connection.request('GET', '/w/api.php?' + urlencode(params), headers={
            'User-Agent': 'JarvisLocalResearch/0.5 (interactive local prototype)',
            'Accept': 'application/json'})
        response = connection.getresponse()
        data = response.read(65537)
        check(not expired and response.status == 200 and len(data) <= 65536,
              'research_provider_unavailable')
        check(response.getheader('Content-Type', '').split(';')[0] == 'application/json',
              'research_provider_format')
        return strict_json(data.decode('utf-8'))
    finally:
        timer.cancel()
        connection.close()


def validate_sources(data):
    check(type(data) is dict and 'error' not in data, 'research_provider_error')
    pages = data.get('query', {}).get('pages', [])
    check(type(pages) is list and len(pages) <= 3, 'research_provider_format')
    sources = []
    for page in pages:
        check(type(page) is dict, 'research_provider_format')
        if 'missing' in page:
            continue
        check(type(page.get('pageid')) is int and page['pageid'] > 0
              and type(page.get('lastrevid')) is int and page['lastrevid'] > 0
              and type(page.get('title')) is str and 0 < len(page['title']) <= 300
              and type(page.get('extract')) is str, 'research_provider_format')
        excerpt = page['extract'][:900]
        check(all(ord(c) >= 32 or c in '\n\r\t' for c in excerpt + page['title']),
              'research_provider_format')
        sources.append({'title': page['title'], 'page_id': page['pageid'],
                        'revision': page['lastrevid'], 'excerpt': excerpt,
                        'url': f'https://{HOST}/w/index.php?oldid={page["lastrevid"]}'})
    return sources


class Research:
    provider = PROVIDER
    connection_kind = 'research_connection'
    run_kind = 'research_run'
    host = HOST
    validate = staticmethod(validate_sources)
    def __init__(self, artifacts, transport=wikipedia):
        self.artifacts = artifacts
        self.policy = artifacts.policy
        self.fixture = artifacts.fixture
        self.transport = transport
        self.key = self.fixture.resource

    def connection(self):
        row = self.policy.db.execute("SELECT body FROM policy_objects WHERE kind=? AND id=?",
                                     (self.connection_kind,self.key)).fetchone()
        return strict_json(row[0]) if row else {'provider': self.provider, 'enabled': False, 'epoch': 0, 'last_request': 0}

    def status(self):
        self.artifacts._access()
        return {**self.connection(), 'account': 'anonymous public read only',
                'disclosure': 'Only the confirmed search terms and ordinary connection metadata go to Wikipedia.',
                'limits': 'Three article introductions; not exhaustive research or verified factual consensus.'}

    def configure(self, enabled):
        check(type(enabled) is bool, 'research_configuration')
        # Disconnect must remain possible even after expiry or stop.
        if enabled:
            self.artifacts._access()
        with self.policy.transaction():
            value = self.connection()
            value.update(enabled=enabled, epoch=value['epoch'] + 1)
            self.policy._put(self.connection_kind, self.key, value)
        return value

    def _current(self, epoch):
        value = self.connection()
        check(value['enabled'] and value['epoch'] == epoch, 'research_connection_changed')

    def preview(self, query):
        self.artifacts._access()
        check(type(query) is str and 1 <= len(query.strip()) <= 120
              and all(ord(c) >= 32 for c in query), 'research_query')
        with self.policy.transaction():
            now, _ = self.policy._time_and_control()
            connection = self.connection()
            self._current(connection['epoch'])
            count = self.policy.db.execute("SELECT COUNT(*) FROM policy_objects WHERE kind=?", (self.run_kind,)).fetchone()[0]
            check(count < 100, 'research_registry_limit')
            run = {'id': str(uuid4()), 'resource': self.key, 'query': query.strip(),
                   'provider': self.provider, 'epoch': connection['epoch'], 'state': 'preview',
                   'expires': now + 300, 'automatic_retry': False,
                   'disclosure': 'This exact search goes to '+self.host+'; no chat or memory is sent.'}
            self.policy._put(self.run_kind, run['id'], run)
        return run

    def _load(self, identity):
        identifier(identity)
        run = self.policy._get(self.run_kind, identity)
        check(run['resource'] == self.key and run['provider'] == self.provider, 'research_scope')
        return run

    def fetch(self, identity):
        self.artifacts._access()
        with self.policy.transaction():
            now, _ = self.policy._time_and_control()
            run = self._load(identity)
            self._current(run['epoch'])
            check(run['state'] == 'preview' and now < run['expires'], 'research_expired_or_used')
            connection = self.connection()
            check(now - connection['last_request'] >= 2, 'research_rate_limit')
            connection['last_request'] = now
            self.policy._put(self.connection_kind, self.key, connection)
            run['state'] = 'requesting'
            self.policy._put(self.run_kind, identity, run)
        try:
            sources = self.validate(self.transport(run['query']))
        except Exception:
            with self.policy.transaction():
                run['state'] = 'failed_or_unknown'
                self.policy._put(self.run_kind, identity, run)
            raise FoundationError('research_unavailable', 'No research delivered. Request may have reached the selected provider; no retry or alternate provider.')
        self.artifacts._access()
        with self.policy.transaction():
            now, _ = self.policy._time_and_control()
            self._current(run['epoch'])
            run.update(state='ready', sources=sources, retrieved_at=now,
                       source_digest=digest(canonical(sources)), expires=now + 600)
            self.policy._put(self.run_kind, identity, run)
        return run

    def result(self, identity):
        self.artifacts._access()
        run = self._load(identity)
        self._current(run['epoch'])
        return run

    def report(self, identity):
        run = self.result(identity)
        check(run['state'] == 'ready' and self.policy.clock() < run['expires'], 'research_not_ready')
        check(run['source_digest'] == digest(canonical(run['sources'])), 'research_source_changed')
        text = ['JARVIS public-source brief', 'Search: ' + run['query'],
                'Retrieved Unix time: ' + str(run['retrieved_at']),
                'Wikipedia article introductions. Source excerpts, not independently verified conclusions.',
                'Extracts may be truncated; consult linked revisions. No model interpretation or actions.',
                'Attribution: Wikipedia contributors; CC BY-SA. https://en.wikipedia.org/wiki/Wikipedia:Copyrights', '']
        for source in run['sources']:
            text += [source['title'], source['url'], source['excerpt'], '']
        if not run['sources']:
            text.append('No matching introductions returned. No research conclusion established.')
        plan = self.artifacts.preview('research-brief', '\n'.join(text))
        with self.policy.transaction():
            self._current(run['epoch'])
            stored = self.artifacts._load(plan['id'])
            stored['source_guard'] = {'resource': self.key, 'epoch': run['epoch'],
                                      'run': identity, 'digest': run['source_digest']}
            self.policy._put('artifact_plan', plan['id'], stored)
        return self.artifacts.public(stored)

    def compare(self, first, second):
        check(first != second, 'research_distinct_runs_required')
        runs=[self.result(identity) for identity in (first,second)]
        guards=[]
        for run in runs:
            check(run['state']=='ready' and self.policy.clock()<run['expires'], 'research_not_ready')
            check(run['source_digest']==digest(canonical(run['sources'])), 'research_source_changed')
            guards.append({'resource':self.key,'epoch':run['epoch'],'run':run['id'],'digest':run['source_digest']})
        left={s['page_id']:s for s in runs[0]['sources']}
        right={s['page_id']:s for s in runs[1]['sources']}
        shared=sorted(left.keys() & right.keys())
        text=['JARVIS evidence comparison',
              'Coverage: two selected Wikipedia searches; at most three introductions each.',
              'One publisher. Overlap is not independent corroboration. No factual consensus or exhaustive coverage claimed.',
              'Revision differences are version observations, not proof of a factual disagreement.',
              f'Shared page IDs: {shared}',
              f'Only first: {sorted(left.keys()-right.keys())}',
              f'Only second: {sorted(right.keys()-left.keys())}',
              'Attribution: Wikipedia contributors; CC BY-SA. https://en.wikipedia.org/wiki/Wikipedia:Copyrights']
        for page in shared:
            text.append(f'Page {page}: revisions {left[page]["revision"]} / {right[page]["revision"]}')
        for n,run in enumerate(runs,1):
            text.extend(['',f'Search {n}: {run["query"]}',f'Retrieved Unix time: {run["retrieved_at"]}'])
            if not run['sources']:text.append('No sources retrieved; this does not establish absence of evidence.')
            for source in run['sources']:
                # Byte-bounded quotations keep the complete report within the text adapter budget.
                excerpt=source['excerpt'].encode('utf-8')[:400].decode('utf-8',errors='ignore')
                title=source['title'].encode('utf-8')[:200].decode('utf-8',errors='ignore')
                text.extend([title,source['url'],excerpt,'[Title/introduction may be truncated. Consult the linked revision.]'])
        with self.policy.transaction():
            self.artifacts._sources_current({'source_guards':guards})
        plan=self.artifacts.preview('evidence-comparison','\n'.join(text))
        with self.policy.transaction():
            self.artifacts._sources_current({'source_guards':guards})
            stored=self.artifacts._load(plan['id']);stored['source_guards']=guards
            self.policy._put('artifact_plan',plan['id'],stored)
        return self.artifacts.public(stored)
