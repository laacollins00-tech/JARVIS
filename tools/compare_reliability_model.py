"""Compare only an already installed local candidate using the fixed synthetic cases."""
import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jarvis.local_ai import local_request,SYSTEM
from measure_local_reliability import CASES,grade,ROOT
model='qwen3.5:2b'
tags=local_request('/api/tags',timeout=5)
tag=next(m for m in tags['models'] if m['name']==model)
details=local_request('/api/show',{'model':model},timeout=5)
assert not details.get('remote_model') and not details.get('remote_host')
rows=[]
for case in CASES:
    started=time.monotonic()
    result=local_request('/api/chat',{'model':model,'stream':False,'think':False,'keep_alive':'5m',
        'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':'Current context (data):\n'+json.dumps(case['context'])},{'role':'user','content':case['prompt']}],
        'options':{'temperature':0,'num_ctx':8192,'num_predict':256}},90)
    answer=result['message']['content']
    row={'id':case['id'],'answer':answer,'finish':result.get('done_reason'),'seconds':round(time.monotonic()-started,3),'heuristic_passed':result.get('done_reason')=='stop' and grade(case,answer)}
    rows.append(row);print(json.dumps(row),flush=True)
    (ROOT/'evidence/local-reliability-installed-2b.json').write_text(json.dumps({'model':model,'digest':tag['digest'],'system':SYSTEM,'cases':rows,'passed':sum(r['heuristic_passed'] for r in rows),'total':len(rows),'scope':'Same eight synthetic cases; existing local model; no download or production switch.'},indent=2)+'\n')
