"""Content-only recovery into fresh controls, never control rollback or effect replay."""
import hashlib
import json
import re
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from .contracts import canonical, strict_json
from .maintenance import require_space
from .personal_memory import PersonalMemory
from .policy import check
from .projects import Projects
from .sessions import Sessions
from .version import VERSION


RECOVERY_SCOPE='supported_content_into_fresh_controls_v2'


def _continuity(app):
    return {'version':1,
            'personal_memory':app.personal_memory.export_recovery(),
            'persistent_chats':app.sessions.export_persistent(),
            'work_projects':app.projects.export_recovery()}


def create(app, destination_root=None):
    root=app.root.resolve()
    base=(root/'backups'/'recovery' if destination_root is None else Path(destination_root).absolute())
    check(base.is_absolute() and base.resolve()==base,'checkpoint_path')
    base.mkdir(parents=True,exist_ok=True)
    require_space(base)
    directory=base/str(uuid4())
    check(directory.resolve()==directory and not directory.exists(),'checkpoint_path')
    directory.mkdir()
    files={}
    with app.policy.transaction():
        plans=[strict_json(r[0]) for r in app.policy.db.execute("SELECT body FROM policy_objects WHERE kind='artifact_plan'")]
        check(not any(p['state'] in {'authorized','attempting'} for p in plans),'checkpoint_unsettled_write')
        continuity=_continuity(app)
        source=Path(app.policy.db.execute('PRAGMA database_list').fetchone()[2])
        with closing(sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)) as reader:
            with closing(sqlite3.connect(directory/'controls-for-inspection.sqlite3')) as target:
                reader.backup(target)
        files['controls-for-inspection.sqlite3']=hashlib.sha256((directory/'controls-for-inspection.sqlite3').read_bytes()).hexdigest()
        for plan in plans:
            if plan['state']!='verified':continue
            path=app.artifacts._path(plan['filename'])
            content=path.read_bytes()
            check(hashlib.sha256(content).hexdigest()==plan['sha256'],'checkpoint_file_changed')
            name='deliverables/'+path.name
            target=directory/name;target.parent.mkdir(exist_ok=True)
            target.write_bytes(content);files[name]=plan['sha256']
    encoded=canonical(continuity).encode('utf-8')
    check(len(encoded)<=2000000,'checkpoint_limit')
    (directory/'continuity.json').write_bytes(encoded)
    files['continuity.json']=hashlib.sha256(encoded).hexdigest()
    counts={'verified_files':sum(name.startswith('deliverables/') for name in files),
            'personal_memory':len(continuity['personal_memory']),
            'persistent_chats':len(continuity['persistent_chats']),
            'work_projects':len(continuity['work_projects'])}
    manifest={'version':VERSION,'files':files,'counts':counts,'recovery':RECOVERY_SCOPE,
              'notice':'Plaintext content snapshot. Fresh controls are created on recovery. Old grants, permits, schedules, pending actions and control state are never activated or replayed.'}
    (directory/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    verify(directory)
    return {'directory':str(directory),'scope':RECOVERY_SCOPE,'files':counts['verified_files'],**counts}


def _verify_continuity(path):
    body=strict_json(path.read_text(encoding='utf-8'))
    check(type(body) is dict and set(body)=={'version','personal_memory','persistent_chats','work_projects'}
          and body['version']==1,'checkpoint_format')
    memories=body['personal_memory'];chats=body['persistent_chats'];projects=body['work_projects']
    check(type(memories) is list and len(memories)<=1000 and type(chats) is list and len(chats)<=100
          and type(projects) is list and len(projects)<=100,'checkpoint_limit')
    memory_ids=set();project_ids=set()
    for row in memories:
        check(type(row) is dict and type(row.get('resource')) is str,'recovery_memory_format')
        value=PersonalMemory._validate_recovery(row,row['resource'],exporting=True)
        check(value['id'] not in memory_ids,'recovery_memory_format');memory_ids.add(value['id'])
    for row in chats:Sessions._recovery_item(row)
    for row in projects:
        check(type(row) is dict and type(row.get('resource')) is str,'recovery_project_format')
        value=Projects._validate_recovery(row,row['resource'],exporting=True)
        check(value['id'] not in project_ids,'recovery_project_format');project_ids.add(value['id'])
    return body


def verify(directory):
    directory=Path(directory).absolute()
    check(directory.resolve()==directory,'checkpoint_path')
    manifest_path=directory/'manifest.json'
    check(manifest_path.stat().st_size<=2000000,'checkpoint_limit')
    manifest=strict_json(manifest_path.read_text(encoding='utf-8'))
    check(type(manifest) is dict and set(manifest)=={'version','files','counts','recovery','notice'}
          and manifest['recovery']==RECOVERY_SCOPE,'checkpoint_format')
    check(type(manifest['files']) is dict and 2<=len(manifest['files'])<=1002,'checkpoint_limit')
    for name,digest in manifest['files'].items():
        path=directory/name
        check(name in {'controls-for-inspection.sqlite3','continuity.json'} or
              (type(name) is str and re.fullmatch(r'deliverables/[a-z0-9][a-z0-9-]{0,99}\.txt',name) is not None),'checkpoint_member')
        check('\\' not in name and ':' not in name and '..' not in name.split('/')
              and path.resolve()==path and path.is_file(),'checkpoint_member')
        check(path.stat().st_size<=50000000 and type(digest) is str and len(digest)==64,'checkpoint_limit')
        check(hashlib.sha256(path.read_bytes()).hexdigest()==digest,'checkpoint_hash')
    continuity=_verify_continuity(directory/'continuity.json')
    counts={'verified_files':sum(name.startswith('deliverables/') for name in manifest['files']),
            'personal_memory':len(continuity['personal_memory']),
            'persistent_chats':len(continuity['persistent_chats']),
            'work_projects':len(continuity['work_projects'])}
    check(manifest['counts']==counts,'checkpoint_format')
    return manifest


def recover_new(project, directory, destination):
    manifest=verify(directory)
    continuity=_verify_continuity(Path(directory).absolute()/'continuity.json')
    project=Path(project).resolve();destination=Path(destination).absolute()
    check(destination.resolve()==destination and not destination.exists(),'recovery_requires_new_directory')
    check(not destination.is_relative_to(project),'recovery_outside_live_project')
    require_space(destination.parent)
    staging=destination.parent/(destination.name+'.recovery-'+uuid4().hex)
    check(staging.resolve()==staging and not staging.exists(),'recovery_requires_new_directory')
    source_files=[]
    excluded={'.runtime','.venv','.git','__pycache__','backups','deliverables'}
    for path in project.rglob('*'):
        rel=path.relative_to(project)
        if excluded.intersection(rel.parts):continue
        check(path.resolve()==path,'recovery_source_redirect')
        if path.is_file():source_files.append((path,rel))
    try:
        staging.mkdir()
        for path,rel in source_files:
            target=staging/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
        recovered=staging/'recovered-files';recovered.mkdir()
        for name in manifest['files']:
            if name.startswith('deliverables/'):
                shutil.copyfile(Path(directory)/name,recovered/Path(name).name)
        from .dashboard import Dashboard
        app=Dashboard(staging)
        try:
            memories=app.personal_memory.import_recovery(continuity['personal_memory'])
            projects=app.projects.import_recovery(continuity['work_projects'])
            tokens=app.sessions.import_persistent(continuity['persistent_chats'])
            new_resource=app.fixture.resource
        finally:
            app.sessions.close();app.store.close()
        token_lines=['Recovered saved chat tokens. Keep private. Each token opens one recovered chat.']
        token_lines += [f'Chat {index}: {token}' for index,token in enumerate(tokens,1)]
        (staging/'RECOVERED_CHAT_TOKENS.txt').write_text('\n'.join(token_lines)+'\n',encoding='utf-8')
        (staging/'RECOVERY_NOTICE.txt').write_text(
            'Fresh local controls were created. Explicit current memory, saved persistent chats, local project planning records, and verified text files were restored as content only.\n'
            'Old identities, grants, permits, confirmations, revocations, schedules, occurrences, pending actions, and control state were not restored. No action was replayed.\n'
            'Recovered files are in recovered-files. Recovered chat access tokens are in RECOVERED_CHAT_TOKENS.txt. Review recovered content before use.\n',encoding='utf-8')
        staging.replace(destination)
    except BaseException:
        if staging.exists() and staging.resolve().parent==destination.parent.resolve():shutil.rmtree(staging)
        raise
    return {'destination':str(destination),'scope':RECOVERY_SCOPE,'new_resource':new_resource,
            'files':manifest['counts']['verified_files'],'verified_files':manifest['counts']['verified_files'],'persistent_chats':len(tokens),
            'personal_memory':memories,'work_projects':projects,
            'controls':'fresh; old authority and effect records not restored'}


def main():
    import argparse
    from .dashboard import Dashboard,ROOT
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['create','recover-new','verify'])
    parser.add_argument('--snapshot',type=Path)
    parser.add_argument('--destination',type=Path)
    parser.add_argument('--backup-root',type=Path)
    args=parser.parse_args()
    if args.action=='create':
        app=Dashboard()
        try:result=create(app,args.backup_root)
        finally:app.sessions.close();app.store.close()
    elif args.action=='verify':result=verify(args.snapshot)
    else:
        check(args.snapshot is not None and args.destination is not None,'recovery_arguments')
        result=recover_new(ROOT,args.snapshot,args.destination)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
