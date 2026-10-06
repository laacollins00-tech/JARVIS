"""Anonymous Crossref metadata discovery; no full text, redirects or account access."""
import http.client
import re
import socket
from datetime import date
from threading import Timer
from urllib.parse import urlencode, quote

from .contracts import canonical, strict_json
from .policy import check, digest
from .research import Research


def crossref(query):
    connection = http.client.HTTPSConnection('api.crossref.org', timeout=15)
    expired = []
    def expire():
        expired.append(True)
        if connection.sock:
            try: connection.sock.shutdown(socket.SHUT_RDWR)
            except OSError: pass
        connection.close()
    timer = Timer(15, expire); timer.daemon = True; timer.start()
    try:
        params = urlencode({'query.bibliographic':query,'rows':3,'select':'DOI,title,publisher,published,type'})
        connection.request('GET','/works?'+params,headers={'User-Agent':'JarvisLocalResearch/1.1','Accept':'application/json'})
        response = connection.getresponse(); data = response.read(65537)
        check(not expired and response.status == 200 and len(data) <= 65536, 'literature_provider_unavailable')
        check(response.getheader('Content-Type','').split(';')[0] == 'application/json', 'literature_provider_format')
        return strict_json(data.decode('utf-8'))
    finally:
        timer.cancel(); connection.close()


def metadata(data):
    check(type(data) is dict and data.get('status') == 'ok' and type(data.get('message')) is dict, 'literature_format')
    items = data['message'].get('items')
    check(type(items) is list and len(items) <= 3, 'literature_format')
    sources = []
    for item in items:
        check(type(item) is dict, 'literature_format')
        doi, title = item.get('DOI'), item.get('title')
        check(type(doi) is str and re.fullmatch(r'10\.[0-9]{4,9}/[^\s\x00-\x1f]{1,200}',doi) is not None and len(doi.encode('utf-8')) <= 220
              and type(title) is list and title and type(title[0]) is str, 'literature_format')
        publisher = item.get('publisher','Unknown publisher')
        check(type(publisher) is str and title[0].strip()
              and all(ord(c) >= 32 for c in title[0]+publisher), 'literature_format')
        publication = item.get('published', {})
        check(type(publication) is dict, 'literature_format')
        published = publication.get('date-parts', [])
        check(type(published) is list and len(published) <= 1 and all(type(p) is list and 1 <= len(p) <= 3
              and all(type(v) is int and 0 <= v <= 9999 for v in p) for p in published), 'literature_format')
        for parts in published:
            try:
                date(parts[0], parts[1] if len(parts)>1 else 1, parts[2] if len(parts)>2 else 1)
            except ValueError:
                check(False, 'literature_format')
        sources.append({'doi':doi,'title':title[0].encode('utf-8')[:300].decode('utf-8',errors='ignore'),
                        'publisher':publisher.encode('utf-8')[:200].decode('utf-8',errors='ignore'),
                        'published_date_parts':published,'url':'https://doi.org/'+quote(doi,safe='/'),
                        'access':'metadata only; paper not read'})
    return sources


class Literature(Research):
    provider='crossref-metadata-v1'
    connection_kind='literature_connection'
    run_kind='literature_run'
    host='api.crossref.org'
    validate=staticmethod(metadata)

    def __init__(self, artifacts, transport=crossref):
        super().__init__(artifacts,transport)

    def status(self):
        self.artifacts._access()
        return {**self.connection(),'account':'anonymous public metadata only',
                'disclosure':'Only confirmed search terms and connection metadata go to api.crossref.org.',
                'limits':'Three bibliographic records. No full papers, abstracts, citation-quality judgment or independent corroboration.'}

    def report(self, identity):
        run=self.result(identity)
        guard={'resource':self.key,'epoch':run['epoch'],'run':identity,'digest':run.get('source_digest'), 'provider':self.provider}
        self.artifacts._sources_current({'source_guard':guard})
        lines=['JARVIS literature discovery','Query: '+run['query'],'Retrieved Unix time: '+str(run['retrieved_at']),
               'Crossref publisher-deposited metadata; the papers have not been read.',
               'Publication dates are metadata, not verification of when an event occurred.',
               'Different records or publishers do not by themselves establish independent evidence.']
        for source in run['sources']:
            lines += ['',source['title'],source['url'],'Publisher: '+source['publisher'],
                      'Publication date parts: '+str(source['published_date_parts']),source['access']]
        if not run['sources']:lines.append('No records returned. This does not establish absence of relevant research.')
        plan=self.artifacts.preview('literature-discovery','\n'.join(lines))
        with self.policy.transaction():
            self.artifacts._sources_current({'source_guard':guard})
            stored=self.artifacts._load(plan['id']);stored['source_guard']=guard
            self.policy._put('artifact_plan',plan['id'],stored)
        return self.artifacts.public(stored)
