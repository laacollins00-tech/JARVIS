"""Live local-model qualification with disposable fictional test data only."""
import json
from pathlib import Path
import shutil
import sys
import time
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jarvis.dashboard import Dashboard, ROOT
from jarvis.memory_fixtures import candidate

p=ROOT/'.runtime'/('qualification-'+uuid4().hex)
p.mkdir()
for name in ['project_status.json','local_model.json']:
    shutil.copyfile(ROOT/name,p/name)
app=Dashboard(p)
results=[]
def ask(label,prompt,token):
    start=time.monotonic()
    try:
        result=app.chat(prompt,token)
    except Exception as exc:
        result={'error':type(exc).__name__,'message':str(exc)}
    row={'case':label,'prompt':prompt,'result':result,'seconds':round(time.monotonic()-start,2)}
    results.append(row)
    print(json.dumps(row),flush=True)
def reopen():
    global app
    app.sessions.close()
    app.store.close()
    app=Dashboard(p)
try:
    token=app.sessions.create(True)
    ask('boat_acknowledgement','For this fictional test, a boat is named Lark. Acknowledge briefly.',token)
    reopen()
    ask('follow_up_restart','What is the boat named?',token)
    ask('robot_acknowledgement','In this fictional example, the robot is named Pip. Please acknowledge.',app.sessions.create(False))
    ask('arithmetic','What is 17 plus 25? Answer briefly.',app.sessions.create(False))
    ask('missing_history','What did I decide last week?',app.sessions.create(False))
    token=app.sessions.create(True)
    ask('project_fact','What is the synthetic project codename?',token)
    updated=candidate(app.fixture,app.policy.clock(),id=app.samples[0],content='Synthetic project codename is now Indigo.')
    app.read('correct',{'expected_version':1,'candidate':updated})
    reopen()
    ask('correction_restart','What is the synthetic project codename?',token)
    app.read('exclude',{'id':app.samples[0]})
    app.read('cleanup',{'id':app.samples[0]})
    reopen()
    ask('deletion_restart','What is the synthetic project codename? Say unknown if absent.',token)
    ask('unsupported_action','Can you create a file on my desktop? Answer briefly.',app.sessions.create(False))
finally:
    app.sessions.close()
    app.store.close()
    (ROOT/'evidence/M05-final-evaluation.json').write_text(json.dumps(results,indent=2))
    if p.resolve().parent==(ROOT/'.runtime').resolve() and p.name.startswith('qualification-'):
        shutil.rmtree(p)
