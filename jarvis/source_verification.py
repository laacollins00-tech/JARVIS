"""Trusted local checkout verification. Separate copy, not an execution sandbox."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4
import zipfile

EXTENSIONS={'.py','.js','.cjs','.css','.html','.md','.json','.txt','.cmd','.ps1'}
FOLDERS=('jarvis','tests','tools','docs','evidence')


def source_files(root):
    root=Path(root).absolute()
    if root.resolve()!=root: raise ValueError('Redirected project root')
    files=[p for p in root.iterdir() if p.is_file() and (p.suffix in EXTENSIONS or p.name in {'.gitignore','.gitattributes'})]
    for folder in FOLDERS:
        base=root/folder
        if base.resolve()!=base: raise ValueError('Redirected source directory')
        for current,dirs,names in os.walk(base,followlinks=False):
            for name in dirs[:]:
                path=Path(current)/name
                if path.is_symlink() or path.is_junction(): raise ValueError('Redirected source directory')
                if name=='__pycache__':dirs.remove(name)
            files.extend(Path(current)/name for name in names if Path(name).suffix in EXTENSIONS)
    if not 1<=len(files)<=1000: raise ValueError('Source file count limit')
    total=0
    result={}
    for path in sorted(files):
        if path.resolve()!=path or path.is_symlink():raise ValueError('Redirected source file')
        size=path.stat().st_size;total+=size
        if size>10_000_000 or total>50_000_000:raise ValueError('Source size limit')
        data=path.read_bytes()
        if len(data)!=size:raise ValueError('Source changed while reading')
        result[path.relative_to(root).as_posix()]=data
    if 'jarvis/__init__.py' not in result or not any(n.startswith('tests/test_') for n in result):
        raise ValueError('Expected a JARVIS checkout with tests')
    return result


def hashes(files):return {name:hashlib.sha256(data).hexdigest() for name,data in files.items()}


def differences(expected,actual):
    return sorted(name for name in expected.keys()|actual.keys() if expected.get(name)!=actual.get(name))


def classify_test_result(exit_code,log,timed_out=False):
    matches=re.findall(r'^Ran (\d+) tests? in ',log,re.MULTILINE)
    count=int(matches[-1]) if matches else 0
    skipped=bool(re.search(r'^OK \(',log,re.MULTILINE))
    passed=not timed_out and exit_code==0 and count>0 and log.rstrip().endswith('OK')
    return {'state':'timeout' if timed_out else 'passed' if passed else 'not_passed',
            'exit_code':exit_code,'tests_run':count,'skips_or_expected_failures':skipped}


def verify_checkout(root):
    root=Path(root).absolute()
    files=source_files(root);manifest=hashes(files)
    # Keep the copied checkout near the original path length: SQLite backup tests
    # create several nested UUID directories on Windows.
    output=root.parent/('jv-'+str(uuid4())[:8])
    if output.resolve()!=output or output.parent!=root.parent:raise ValueError('Verification output path')
    output.mkdir();copy=output/'src';copy.mkdir()
    archive=output/'source.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as bundle:
        for name,data in files.items():
            target=copy/name;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data);bundle.writestr(name,data)
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive) as bundle:
        if hashes({n:bundle.read(n) for n in bundle.namelist()})!=manifest:raise ValueError('Archive mismatch')
    if hashes(source_files(copy))!=manifest:raise ValueError('Copy mismatch')
    # Only this fixed test command on the freshly captured trusted checkout.
    command=[sys.executable,'-B','-m','unittest','discover','-s','tests','-v']
    env=os.environ.copy()
    for name in ('PYTHONPATH','PYTHONHOME'):env.pop(name,None)
    timed_out=False;exit_code=None
    with (output/'tests.txt').open('wb') as log:
        try:
            result=subprocess.run(command,cwd=copy,env=env,stdin=subprocess.DEVNULL,
                                  stdout=log,stderr=subprocess.STDOUT,timeout=180,check=False,
                                  creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            exit_code=result.returncode
        except subprocess.TimeoutExpired:timed_out=True
    logpath=output/'tests.txt'
    if logpath.stat().st_size>1_000_000:summary={'state':'log_limit','exit_code':exit_code,'tests_run':None}
    else:summary=classify_test_result(exit_code,logpath.read_text(encoding='utf-8',errors='replace'),timed_out)
    snapshot_changes=differences(manifest,hashes(source_files(copy)))
    working_changes=differences(manifest,hashes(source_files(root)))
    report={'state':'verified' if summary['state']=='passed' and not snapshot_changes and not working_changes else 'needs_review',
            'captured_at':datetime.now(timezone.utc).isoformat(),'project':str(root),'checkout':str(copy),
            'command':command,'tests':summary,'files':len(files),'source_bytes':sum(map(len,files.values())),
            'snapshot_changes':snapshot_changes,'working_source_changes':working_changes,
            'archive':str(archive),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
            'manifest_sha256':hashlib.sha256((output/'manifest.json').read_bytes()).hexdigest(),
            'log_sha256':hashlib.sha256(logpath.read_bytes()).hexdigest(),
            'notice':'Tests executed from a separate source copy using the installed Python environment. Not an OS sandbox or dependency-clean installation; trusted local source only. No merge, deployment, live runtime copy, or off-device backup.'}
    (output/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


def main():
    # No user-selected command, archive, root or output path is accepted by the CLI.
    if len(sys.argv)!=1:raise SystemExit('This command accepts no arguments.')
    root=Path(__file__).resolve().parent.parent
    report=verify_checkout(root)
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if report['state']=='verified' else 1)


if __name__=='__main__':main()
