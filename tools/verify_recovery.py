"""Read-only verification of a content recovery rehearsal."""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

from jarvis.checkpoint import verify
from jarvis.contracts import canonical,strict_json
from jarvis.policy import check
from jarvis.sessions import Sessions


def rows(db,kind):
    return [strict_json(body) for body, in db.execute('SELECT body FROM policy_objects WHERE kind=? ORDER BY id',(kind,))]


def inspect(snapshot,destination):
    snapshot=Path(snapshot).absolute();destination=Path(destination).absolute()
    manifest=verify(snapshot)
    continuity=strict_json((snapshot/'continuity.json').read_text(encoding='utf-8'))
    marker=strict_json((destination/'.runtime/dashboard/initialized.json').read_text(encoding='utf-8'))
    new_resource=marker['resource']
    target=sqlite3.connect(destination/'.runtime/dashboard/.runtime/foundation.sqlite3')
    old=sqlite3.connect(snapshot/'controls-for-inspection.sqlite3')
    try:
        expected_memory=[{**row,'resource':new_resource} for row in continuity['personal_memory']]
        expected_projects=[{**row,'resource':new_resource} for row in continuity['work_projects']]
        check(sorted(map(canonical,rows(target,'personal_memory')))==sorted(map(canonical,expected_memory)),'recovery_memory_mismatch')
        check(sorted(map(canonical,rows(target,'work_project')))==sorted(map(canonical,expected_projects)),'recovery_project_mismatch')
        sessions=Sessions(destination/'.runtime/dashboard/conversations.sqlite3')
        try:recovered_chats=sessions.export_persistent()
        finally:sessions.close()
        check(sorted(map(canonical,recovered_chats))==sorted(map(canonical,continuity['persistent_chats'])),'recovery_chat_mismatch')
        for name,digest in manifest['files'].items():
            if name.startswith('deliverables/'):
                recovered=destination/'recovered-files'/Path(name).name
                check(recovered.is_file() and hashlib.sha256(recovered.read_bytes()).hexdigest()==digest,'recovery_file_mismatch')
        old_authority={(kind,identity) for kind in ('grant','session','principal','resource')
                       for identity, in old.execute('SELECT id FROM policy_objects WHERE kind=?',(kind,))}
        revived=[(kind,identity) for kind,identity in old_authority
                 if target.execute('SELECT 1 FROM policy_objects WHERE kind=? AND id=?',(kind,identity)).fetchone()]
        check(not revived,'recovery_old_authority')
        forbidden=('schedule','occurrence','artifact_plan','confirmation','revocation_event')
        effect_records={kind:target.execute('SELECT COUNT(*) FROM policy_objects WHERE kind=?',(kind,)).fetchone()[0] for kind in forbidden}
        check(not any(effect_records.values()),'recovery_effect_record')
        old_actions={row[0] for row in old.execute('SELECT id FROM policy_actions')}
        replayed=target.execute('SELECT COUNT(*) FROM policy_actions WHERE id IN (%s)'%(','.join('?' for _ in old_actions)),tuple(old_actions)).fetchone()[0] if old_actions else 0
        check(replayed==0,'recovery_action_replay')
        control=target.execute('SELECT epoch,stopped FROM policy_control WHERE id=1').fetchone()
        check(control is not None and control[1]==0,'recovery_control_state')
        return {'state':'verified','scope':manifest['recovery'],'counts':manifest['counts'],
                'new_resource':new_resource,'old_authority_ids_restored':len(revived),
                'effect_records':effect_records,'old_actions_replayed':replayed,
                'control_stopped':bool(control[1]),
                'notice':'Content matched the checkpoint under fresh controls. No old authority or effect record was activated.'}
    finally:old.close();target.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--snapshot',required=True)
    parser.add_argument('--destination',required=True)
    parser.add_argument('--output')
    args=parser.parse_args();result=inspect(args.snapshot,args.destination)
    encoded=json.dumps(result,indent=2)
    if args.output:Path(args.output).write_text(encoded+'\n',encoding='utf-8')
    print(encoded)


if __name__=='__main__':main()
