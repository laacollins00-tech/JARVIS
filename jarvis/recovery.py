"""Local operator recovery; no automatic replay or grant reinstatement."""
import json
import math
import time
from .contracts import strict_json
from .policy import check


def resume(app):
    p = app.policy
    with p.transaction():
        control = p.db.execute('SELECT stopped,last_time FROM policy_control WHERE id=1').fetchone()
        now = p.clock()
        check(math.isfinite(now) and now >= control[1], 'clock_or_policy_unavailable')
        check(control[0] == 1, 'not_stopped')
        cancelled = 0
        review = 0
        for identity, encoded in p.db.execute("SELECT id,body FROM policy_objects WHERE kind='occurrence'").fetchall():
            item = strict_json(encoded)
            task = p._get('schedule', item['task'])
            if task['resource'] != app.fixture.resource:
                continue
            if item['state'] in {'pending','claimed','attempting'}:
                uncertain = item['state'] == 'attempting'
                item['state'] = 'needs_review' if uncertain else 'cancelled'
                item['owner'] = None
                p._put('occurrence', identity, item)
                task['state'] = 'cancelled'
                p._put('schedule', task['id'], task)
                cancelled += not uncertain
                review += uncertain
        p.db.execute('UPDATE policy_control SET stopped=0,epoch=epoch+1,last_time=? WHERE id=1',(now,))
        p.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (NULL,'resumed','explicit_local_operator_no_replay')")
    return {'resumed':True,'cancelled_occurrences':cancelled,'needs_review':review,
            'grants_changed':False,'notice':'Revocations remain. Create new schedules for wanted work.'}


def main():
    import sys
    from .dashboard import Dashboard
    from .errors import FoundationError
    check(sys.stdin.isatty(), 'interactive_terminal_required')
    print('Resume JARVIS after Stop. Revocations remain; pending runs are cancelled.')
    print('Uncertain writes remain for inspection. No previous work is replayed.')
    if input('Type RESUME to continue: ') != 'RESUME':
        print('Cancelled.'); return
    app = Dashboard()
    try:
        print(json.dumps(resume(app),indent=2))
        print('Restart the worker if wanted. Refresh or restart the dashboard.')
    except FoundationError as exc:
        print('Not resumed:',getattr(exc,'reason',exc.code))
    finally:
        app.sessions.close(); app.store.close()


if __name__ == '__main__':
    main()
