"""Explicit live localhost rehearsal using non-sensitive synthetic source records."""
import hashlib
import http.client
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent


def request(path, data=None, token=None, timeout=10):
    connection=http.client.HTTPConnection('127.0.0.1',8765,timeout=timeout)
    headers={'Origin':'http://127.0.0.1:8765'}
    if data is not None:
        headers.update({'Content-Type':'application/json','X-Jarvis-Token':token})
    connection.request('GET' if data is None else 'POST',path,
                       None if data is None else json.dumps(data),headers)
    response=connection.getresponse();status=response.status;body=json.loads(response.read())
    connection.close()
    return status,body


def main():
    status,state=request('/api/state');assert status==200
    token=state['chat']['csrf']
    def post(data, expected=200, endpoint='/api/research'):
        status,result=request(endpoint,data,token)
        assert status==expected,(status,result.get('error'))
        return result
    doc=post({'action':'import_text','title':'Synthetic source-update rehearsal v1','content':'The test reading was 12 units.'})
    book=post({'action':'notebook_create','question':'What reading does the synthetic source report?',
               'scope':'Synthetic API rehearsal only; no physical sensor or real-world inference.'})
    book=post({'action':'claim_add','id':book['id'],'revision':1,'document':doc['id'],
               'quote':doc['content'],'claim':'The test reading was 12 units.','relation':'supports',
               'limitation':'One synthetic source; no independent measurement.'})
    old_plan=post({'action':'notebook_preview','id':book['id']})
    updated=post({'action':'replace_document','id':doc['id'],'expected_sha256':doc['sha256'],
                  'title':'Synthetic source-update rehearsal v2','content':'Correction: the test reading was 21 units.'})
    denied=post({'action':'commit','id':old_plan['id']},400,'/api/artifact')
    assert denied['error']=='denied' and denied['reason']=='document_changed_or_excluded'
    assessment=post({'action':'notebook_assess','id':book['id'],'max_age_days':30})
    assert assessment['groups']==[] and len(assessment['unavailable_claim_ids'])==1
    post({'action':'document','id':doc['id']},400)
    book=post({'action':'claim_remove','id':book['id'],'revision':book['revision'],'claim_id':book['claims'][0]['id']})
    book=post({'action':'claim_add','id':book['id'],'revision':book['revision'],'document':updated['id'],
               'quote':updated['content'],'claim':'The corrected test reading was 21 units.','relation':'supports',
               'limitation':'Synthetic correction; not an independently verified measurement.'})
    assessment=post({'action':'notebook_assess','id':book['id'],'max_age_days':30})
    assert len(assessment['groups'])==1
    plan=post({'action':'notebook_preview','id':book['id']})
    result=post({'action':'commit','id':plan['id']},endpoint='/api/artifact')
    assert result['state']=='verified'
    assert hashlib.sha256((ROOT/'deliverables'/result['filename']).read_bytes()).hexdigest()==result['sha256']
    evidence={'method':'Live localhost HTTP API; no mocks or external calls','notebook':book['id'],
              'old_document':doc['id'],'replacement':updated['id'],'old_save_error':denied['reason'],
              'old_claim_withheld':True,'reviewed_replacement_state':result['state'],
              'filename':result['filename'],'sha256':result['sha256'],
              'file_hash_independently_matched':True,'scope':'Source correction and invalidation; no automated factual synthesis claimed'}
    (ROOT/'evidence/BF-source-update-live.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':main()
