import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jarvis.local_ai import local_request,SYSTEM,MODEL
from measure_local_reliability import CASES,ROOT,grade
rows=[]
for case in CASES:
    started=time.monotonic()
    result=local_request('/api/chat',{'model':MODEL,'stream':False,'think':True,'keep_alive':'5m',
        'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':'Current context (data):\n'+json.dumps(case['context'])},{'role':'user','content':case['prompt']}],
        'options':{'temperature':0,'num_ctx':8192,'num_predict':512}},90)
    answer=result['message'].get('content','')
    row={'id':case['id'],'answer':answer,'finish':result.get('done_reason'),'output_tokens':result.get('eval_count'),'seconds':round(time.monotonic()-started,3),'heuristic_passed':result.get('done_reason')=='stop' and grade(case,answer)}
    rows.append(row);print(json.dumps(row),flush=True)
    (ROOT/'evidence/local-reliability-reasoning.json').write_text(json.dumps({'model':MODEL,'thinking':True,'cases':rows,'passed':sum(r['heuristic_passed'] for r in rows),'total':len(rows),'scope':'Same eight synthetic cases; fixed 512-token budget includes internal reasoning. Only final answers retained.'},indent=2)+'\n')
