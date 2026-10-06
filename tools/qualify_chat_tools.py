"""Live localhost acceptance of the existing chat tool workflows."""
from pathlib import Path
import hashlib, json, time, urllib.request

ROOT=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:8765'
def get(path):
    with urllib.request.urlopen(BASE+path,timeout=10) as r:return json.load(r)
state=get('/api/state')
def post(path,data):
    req=urllib.request.Request(BASE+path,json.dumps(data).encode(),headers={
        'Content-Type':'application/json','Origin':BASE,'X-Jarvis-Token':state['chat']['csrf']})
    with urllib.request.urlopen(req,timeout=30) as r:return json.load(r)
session=post('/api/session',{'action':'new','saved':False})['session']
def chat(prompt):return post('/api/chat',{'prompt':prompt,'session':session})
def confirm(preview):return chat('Confirm '+preview['tool']['id'])['tool']['receipt']
def verify(receipt):
    data=(ROOT/'deliverables'/receipt['filename']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==receipt['sha256']
    return {'id':receipt['id'],'filename':receipt['filename'],'sha256':receipt['sha256'],'independent_hash_verified':True}
result={}
f=confirm(chat('Save file chat-live-check: Non-sensitive live chat verification.'))
result['file']=verify(f)
r=confirm(chat('Revise file '+f['id']+': Revised live verification.'))
result['revision']=verify(r)
before=(ROOT/'deliverables'/f['filename']).read_text()
assert before=='Non-sensitive live chat verification.'
run=confirm(chat('Research solar energy'))
assert run['state']=='ready' and run['sources']
result['research']={'id':run['id'],'provider':run['provider'],'sources':len(run['sources'])}
result['report']=verify(confirm(chat('Save research report '+run['id'])))
task=confirm(chat('Schedule file chat-worker-check in 5 seconds every 10 seconds count 1: Live worker check.'))
deadline=time.monotonic()+20
while time.monotonic()<deadline:
    current=next(t for t in get('/api/schedules')['tasks'] if t['id']==task['id'])
    if current['state']=='complete':break
    time.sleep(1)
assert current['state']=='complete',current
result['worker']={'task':task['id'],'state':current['state'],'files':[]}
for occurrence in current['occurrences']:
    receipt=chat('Inspect file '+occurrence['plan'])['tool']['receipt']
    assert receipt['observed_now']=='matching_content'
    result['worker']['files'].append(verify(receipt))
result['browser_file']=verify({'id':'2a77028b-573e-49be-9815-3c5eaf830408','filename':'chat-ui-check-v1-2a77028b.txt','sha256':'3ab0abe292fba3565b7262975237ee8f60a8bee61ac4ee48d55ed34d9b553da2'})
result['observed_at']=time.time()
(ROOT/'evidence/chat-tools-live.json').write_text(json.dumps(result,indent=2)+'\n')
post('/api/session',{'action':'clear','session':session})
print(json.dumps(result,indent=2))
