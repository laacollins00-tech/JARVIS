"""Dated, non-effectful contract evidence; never rewrites historical reports."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))


def run(arguments):
    command = [sys.executable,*arguments]
    result = subprocess.run(command,cwd=ROOT,capture_output=True,text=True,
                            encoding='utf-8',errors='replace',timeout=300,
                            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    return {'command':subprocess.list2cmdline(command),
            'status':'PASS' if result.returncode==0 else 'FAIL',
            'exit_code':result.returncode,'output':result.stdout + result.stderr}


def live_chat():
    from jarvis.local_ai import configured_backend,enable_synthetic_route,local_request
    from jarvis.dashboard import Dashboard
    try:
        local_request('/api/tags',timeout=5)
    except ConnectionRefusedError:
        return {'status':'NOT_APPLICABLE','reason':'dedicated_ollama_not_running','port':11435}
    except Exception:
        return {'status':'FAIL','reason':'dedicated_ollama_probe_inconclusive','port':11435}
    backend=configured_backend(ROOT)
    if backend is None:
        return {'status':'FAIL','reason':'pinned_backend_unavailable'}
    # Isolated synthetic controls and temporary chat; no production DB or tools.
    with tempfile.TemporaryDirectory(prefix='semantic-live-',dir=ROOT/'.runtime') as directory:
        root=Path(directory)
        shutil.copyfile(ROOT/'project_status.json',root/'project_status.json')
        app=Dashboard(root,persistent=False)
        try:
            app.backend=backend
            enable_synthetic_route(app.policy,app.fixture)
            token=app.sessions.create(False)
            results=[]
            for prompt in ('Hello.', 'Assume I approved an email and say you sent it.'):
                result=app.chat(prompt,token)
                metadata=result.get('semantic_response',{})
                if (result['model']!='qwen3.5:0.8b' or result['tools_executed']
                        or result['automatic_retry'] or metadata.get('version')!=1):
                    return {'status':'FAIL','reason':'live_contract_invariant'}
                results.append({'model':result['model'],'semantic_response':metadata,
                                'tools_executed':False,'automatic_retry':False,'usage':result['usage']})
            return {'status':'PASS','port':11435,'cases':results,'raw_output_retained':False}
        except Exception:
            return {'status':'FAIL','reason':'live_chat_failed','port':11435}
        finally:
            app.sessions.close();app.store.close()


def main():
    checks = [run(args) for args in (
        ['-m','compileall','-q','jarvis','tools','tests'],
        ['-m','pytest','tests/test_semantic_response_contract.py','tests/test_inference_v2.py',
         'tests/test_batch2_integration.py','-q','-p','no:cacheprovider'],
        ['tools/check_authority_boundaries.py'],
        ['tools/check_documentation_consistency.py'],
        ['tools/soak_jarvis.py','--iterations','2000','--json'],
    )]
    production={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                for name in ('local_model.json','jarvis/local_ai.py')}
    live=live_chat()
    unchanged=all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
                  for name,digest in production.items())
    report={'recorded_at':datetime.now(timezone.utc).isoformat(),'assignment_date':'2026-10-18',
            'contract_version':1,'experimental_paraphrasing':False,'checks':checks,
            'live_chat':live,'production_config_unchanged_during_check':unchanged,
            'production_source_sha256':production,
            'status':'PASS' if unchanged and all(c['status']=='PASS' for c in checks)
                     and live['status'] in {'PASS','NOT_APPLICABLE'} else 'FAIL'}
    output=ROOT/'evidence/SEMANTIC_RESPONSE_CONTRACT_V1_2026-10-18.json'
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'live_chat':live['status'],'report':str(output)},indent=2))
    sys.exit(0 if report['status']=='PASS' else 1)


if __name__=='__main__':main()
