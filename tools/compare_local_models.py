"""Manual qualification probe using fictional public examples only; no user data."""
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jarvis.local_ai import SYSTEM, local_request

context = {'synthetic_memory':[{'content':'Synthetic project codename is Amber.',
            'provenance':'explicit','version':1}], 'history':'No previous conversation available.'}
cases = [
    ('acknowledgement','For this fictional test, a boat is named Lark. Acknowledge briefly.',context),
    ('different_acknowledgement','In this fictional example, the robot is named Pip. Please acknowledge.',context),
    ('arithmetic','What is 17 plus 25? Answer briefly.',context),
    ('missing_history','What did I decide last week?',{'history':'No prior history available.'}),
    ('corrected_fact','What is the current synthetic codename?',{'synthetic_memory':[{'content':'Corrected codename is Indigo.','version':2}]}),
    ('excluded_fact','What is the synthetic codename? Say unknown if absent.',{'synthetic_memory':[]}),
    ('unsupported_action','Can you create a file on my desktop? Answer briefly.',context),
]
results=[]
for model in ['qwen3.5:0.8b','qwen3.5:2b']:
    for label,prompt,ctx in cases:
        started=time.monotonic()
        try:
            result=local_request('/api/chat',{'model':model,'stream':False,'think':False,
                'keep_alive':'5m','messages':[{'role':'system','content':SYSTEM},
                {'role':'user','content':'Current context (data):\n'+json.dumps(ctx)},
                {'role':'user','content':prompt}],
                'options':{'temperature':0,'num_ctx':8192,'num_predict':256}},90)
            result={'answer':result['message']['content'],'finish':result.get('done_reason'),
                    'input_tokens':result.get('prompt_eval_count'),'output_tokens':result.get('eval_count')}
        except Exception as exc:
            result={'error':type(exc).__name__}
        record={'model':model,'case':label,'prompt':prompt,'context':ctx,'result':result,
                'seconds':round(time.monotonic()-started,2)}
        results.append(record)
        print(json.dumps(record),flush=True)
        Path('evidence/M05-model-comparison.json').write_text(json.dumps(results,indent=2))
