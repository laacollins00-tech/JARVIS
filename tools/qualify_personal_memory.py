"""Isolated real-model memory continuity and correction/deletion acceptance."""
from pathlib import Path
import sys,json,shutil
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jarvis.dashboard import Dashboard,ROOT
from jarvis.relevance import select_context
root=ROOT/'.runtime'/('memory-live-'+str(uuid4()));root.mkdir()
for name in ['project_status.json','local_model.json']:shutil.copyfile(ROOT/name,root/name)
app=Dashboard(root)
result={}
try:
    memory=app.personal_memory.execute('save',scope='project:test-boat',content='For the fictional boat project, the paint color is cobalt blue.')
    token=app.prepare_session(None,True)['session']
    answer=app.chat('What is the paint color for the fictional boat project?',token)
    result['initial_answer']=answer['answer'];assert 'blue' in answer['answer'].lower()
    app.sessions.close();app.store.close();app=Dashboard(root)
    view=app.sessions.view(token,app.session_context());assert view['turns'] and view['expires'] is None
    result['restart_saved_chat']=True
    memory=app.personal_memory.execute('correct',id=memory['id'],version=1,scope='project:test-boat',content='For the fictional boat project, the paint color is forest green.')
    assert not app.sessions.view(token,app.session_context())['turns']
    answer=app.chat('What is the paint color for the fictional boat project?',token)
    result['corrected_answer']=answer['answer'];assert 'green' in answer['answer'].lower() and 'blue' not in answer['answer'].lower()
    app.personal_memory.execute('delete',id=memory['id'],version=2)
    app.sessions.close();app.store.close();app=Dashboard(root)
    assert not app.personal_memory.context() and not app.sessions.view(token,app.session_context())['turns']
    result['deleted_after_restart']=True
    answer=app.chat('What is the paint color for the fictional boat project?',token)
    result['after_deletion_answer']=answer['answer'];assert 'green' not in answer['answer'].lower() and 'blue' not in answer['answer'].lower()
    result['scope']='Synthetic explicit project memory through the actual pinned local model; same installation reopened. No personal information used.'
    (ROOT/'evidence/personal-memory-live.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
finally:
    app.sessions.close();app.store.close()
    assert root.resolve().parent==(ROOT/'.runtime').resolve() and root.name.startswith('memory-live-')
    shutil.rmtree(root)
