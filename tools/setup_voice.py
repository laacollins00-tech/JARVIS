"""Explicit optional install of the pinned free offline recognizer."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import urllib.request
import zipfile
import argparse

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--models-only',action='store_true',help='Use already installed pinned packages; verify/extract the model')
args=parser.parse_args()
if not args.models_only:
    subprocess.run([sys.executable,'-m','ensurepip'],check=True)
    subprocess.run([sys.executable,'-m','pip','install','-r',str(root/'requirements-voice.txt')],check=True)
models=root/'.runtime'/'voice-engines'
models.mkdir(parents=True,exist_ok=True)
if models.resolve()!=models:raise RuntimeError('Model directory redirected')
archive=models/'vosk-model-small-en-us-0.15.zip'
if not archive.exists():
    with urllib.request.urlopen('https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip',timeout=60) as source,archive.open('xb') as target:
        total=0
        while block:=source.read(1048576):
            total+=len(block)
            if total>50000000:raise RuntimeError('Download exceeds limit')
            target.write(block)
if hashlib.sha256(archive.read_bytes()).hexdigest()!='30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498':
    raise RuntimeError('Model download hash mismatch; nothing extracted')
manifest=json.loads((root/'voice_models.json').read_text())
with zipfile.ZipFile(archive) as bundle:
    for name,expected in manifest['files'].items():
        target=models/name
        if not target.resolve().is_relative_to(models.resolve()):raise RuntimeError('Model path invalid')
        data=bundle.read(name)
        if hashlib.sha256(data).hexdigest()!=expected:raise RuntimeError('Model member hash mismatch')
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
print('Offline recognition installed. Microphone/speaker acceptance still requires the operator.')
