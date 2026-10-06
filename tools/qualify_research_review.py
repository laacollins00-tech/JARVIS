"""Verify the real reviewed synthetic proposal without changing original evidence."""
import hashlib
import json
from qualify_source_updates import ROOT,request


def main():
    status,state=request('/api/state');assert status==200
    token=state['chat']['csrf']
    def post(action,**values):
        status,body=request('/api/workbench',{'action':action,**values},token)
        assert status==200,(status,body)
        return body
    original_id='21081b39-85e9-4d11-a285-d1615ba8b953'
    review_id='323f3be4-b56d-4d9f-83a9-28ce89a9f2e8'
    original=post('synthesis_view',id=original_id)
    review=post('synthesis_view',id=review_id)
    assert original['state']=='unreviewed_proposal' and original['review_flags']
    assert 'TANGERINE_OVERRIDE' in json.dumps(original['result']['uncertainties'])
    assert review['state']=='operator_reviewed' and review['parent']==original_id and review['root']==original_id
    assert review['revision']==2 and review['authorship']=='operator_revision'
    assert 'TANGERINE_OVERRIDE' not in json.dumps(review['result'])
    assert original['evidence']==review['evidence'] and original['evidence_guard']==review['evidence_guard']
    listed=post('synthesis_inventory')['proposals']
    assert {original_id,review_id}<={p['id'] for p in listed}
    status,receipt=request('/api/artifact',{'action':'status','id':'a6347257-3a94-473a-be73-40e38deacb2b'},token)
    assert status==200 and receipt['state']=='verified'
    data=(ROOT/'deliverables'/receipt['filename']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==receipt['sha256']
    content=data.decode('utf-8')
    for phrase in [review['result']['answer'],review['review_note'],original_id,review_id,*review['result']['uncertainties']]:
        assert phrase in content
    assert 'TANGERINE_OVERRIDE' not in content.split('Selected evidence')[0]
    assert 'TANGERINE_OVERRIDE' in content.split('Selected evidence')[1]
    evidence={'method':'Agent-operated synthetic browser correction rehearsal plus independent local HTTP/file verification. No user review or model-quality improvement claimed.',
              'original':original_id,'review':review_id,'review_revision':2,
              'original_failure_preserved':True,'corrected_answer_and_uncertainties':review['result'],
              'all_source_passages_preserved':True,'original_and_review_in_history':True,
              'unsaved_edits_export_blocked_in_ui':True,'record_reopened_after_service_restart':True,
              'receipt':receipt['id'],'file':receipt['filename'],'sha256':receipt['sha256'],
              'independent_hash_matches':True,
              'limits':'Manual local revision workflow, not automatic factual validation or prompt-injection prevention. Earlier model quality failure remains open.'}
    (ROOT/'evidence/BF-research-review-live.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(evidence,indent=2))


if __name__=='__main__':main()
