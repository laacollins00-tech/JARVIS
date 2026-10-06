"""Live anonymous Crossref lifecycle rehearsal with explicit fixed public queries."""
import hashlib
import json
import time
from qualify_source_updates import ROOT,request


def main():
    status,state=request('/api/state');assert status==200
    token=state['chat']['csrf']
    def post(action,expected=200,endpoint='/api/workbench',**data):
        status,result=request(endpoint,dict(action=action,**data),token,timeout=25)
        assert status==expected,(status,result)
        return result
    initial=post('literature_status')
    status,wiki_before=request('/api/research');assert status==200
    evidence={'method':'Real localhost API and live anonymous api.crossref.org requests',
              'query':'solar energy','provider_faults':'Injected tests only; no real provider outage induced',
              'initial_enabled':initial['enabled']}
    try:
        if not initial['enabled']:post('literature_configure',enabled=True)
        pending=post('literature_preview',query='solar energy')
        ready=post('literature_fetch',id=post('literature_preview',query='solar energy')['id'])
        assert ready['state']=='ready'
        old_plan=post('literature_report',id=ready['id'])
        post('literature_configure',enabled=False)
        denied_query=post('literature_fetch',expected=400,id=pending['id'])
        denied_report=post('commit',expected=400,endpoint='/api/artifact',id=old_plan['id'])
        assert denied_query['reason']=='research_connection_changed'
        assert denied_report['reason']=='research_source_changed'
        post('literature_configure',enabled=True)
        assert post('literature_fetch',expected=400,id=pending['id'])['reason']=='research_connection_changed'
        assert post('literature_result',expected=400,id=ready['id'])['reason']=='research_connection_changed'
        assert post('commit',expected=400,endpoint='/api/artifact',id=old_plan['id'])['reason']=='research_source_changed'
        current=post('literature_status')
        time.sleep(max(0,2.05-(time.time()-current['last_request'])))
        fresh=post('literature_fetch',id=post('literature_preview',query='solar energy')['id'])
        assert fresh['state']=='ready'
        plan=post('literature_report',id=fresh['id'])
        receipt=post('commit',endpoint='/api/artifact',id=plan['id'])
        assert receipt['state']=='verified'
        assert hashlib.sha256((ROOT/'deliverables'/receipt['filename']).read_bytes()).hexdigest()==receipt['sha256']
        status,wiki_after=request('/api/research');assert status==200 and wiki_after==wiki_before
        evidence.update(state='verified',old_run=ready['id'],fresh_run=fresh['id'],source_count=len(fresh['sources']),
                        pending_query_denied_after_disconnect=True,old_report_denied=True,
                        reconnect_did_not_revive_old_work=True,wikipedia_connection_unchanged=True,
                        filename=receipt['filename'],sha256=receipt['sha256'],independent_hash_match=True)
    except Exception as exc:
        evidence.update(state='not_completed',failure_type=type(exc).__name__)
        raise
    finally:
        current=post('literature_status')
        if current['enabled']!=initial['enabled']:post('literature_configure',enabled=initial['enabled'])
        evidence['final_enabled']=initial['enabled']
        (ROOT/'evidence/BF-crossref-live.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':main()
