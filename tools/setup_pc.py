"""Repeatable setup. Run with installed Python 3.13; never overwrite runtime."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request
import venv


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--core-only',action='store_true',help='Install core only; model and voice not qualified')
    parser.add_argument('--skip-voice',action='store_true',help='Explicitly exclude optional speech recognition setup')
    args=parser.parse_args()
    if sys.version_info[:2] != (3,13): raise RuntimeError('Python 3.13 required')
    root=Path(__file__).resolve().parents[1]
    python=root/'.venv/Scripts/python.exe'
    if not python.exists(): venv.EnvBuilder(with_pip=False).create(root/'.venv')
    runtime=root/'.runtime';runtime.mkdir(exist_ok=True)
    subprocess.run([str(python),'-c','from jarvis.dashboard import Dashboard; a=Dashboard(); print(a.maintenance.health()); a.sessions.close(); a.store.close()'],cwd=root,check=True)
    if args.core_only:
        print('Core ready. Model and voice were explicitly excluded.');return
    ollama=shutil.which('ollama')
    if not ollama: raise RuntimeError('Install Ollama from https://ollama.com/download/windows, then rerun setup.')
    env=os.environ.copy();env.update(OLLAMA_HOST='127.0.0.1:11435',OLLAMA_MODELS=str(runtime/'models'),OLLAMA_NO_CLOUD='1')
    def tags():
        with urllib.request.urlopen('http://127.0.0.1:11435/api/tags',timeout=3) as response:return json.load(response)
    try: current=tags()
    except OSError:
        with (runtime/'ollama-stdout.log').open('ab') as out,(runtime/'ollama-stderr.log').open('ab') as err:
            subprocess.Popen([ollama,'serve'],env=env,stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        for _ in range(20):
            time.sleep(.5)
            try: current=tags();break
            except OSError: pass
        else: raise RuntimeError('Local model service did not become ready')
    config=json.loads((root/'local_model.json').read_text())
    if not any(m.get('digest')==config['digest'] and m.get('name')==config['model'] for m in current['models']):
        subprocess.run([ollama,'pull',config['model']],env=env,check=True)
    if not any(m.get('digest')==config['digest'] and m.get('name')==config['model'] for m in tags()['models']):
        raise RuntimeError('Pinned model digest unavailable. No substitute accepted.')
    if not args.skip_voice:
        subprocess.run([str(python),str(root/'tools/setup_voice.py')],cwd=root,check=True)
    print('Setup complete. Run Start Dashboard.cmd. Voice hardware still requires operator checks on a new PC.')


if __name__=='__main__':main()
