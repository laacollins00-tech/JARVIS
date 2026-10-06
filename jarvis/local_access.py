"""One-time, explicitly authorized migration of this PC's existing access.

No browser endpoint or automatic startup renewal. Scope and revocation remain
unchanged; the local Windows account remains the access boundary.
"""
from .policy import check


def make_persistent(app):
    p, f = app.policy, app.fixture
    with p.transaction():
        now, _ = p._time_and_control()
        binding = {'resource': f.resource, 'session': [f.session, f.manager_session],
                   'grant': [f.parent, f.grant]}
        row = p.db.execute("SELECT 1 FROM policy_objects WHERE kind='local_access' AND id='persistent'").fetchone()
        if row:
            check(p._get('local_access', 'persistent') == binding, 'persistent_binding_changed')
        p._put('local_access', 'persistent', binding)
        for kind in ('session', 'grant'):
            for identity in binding[kind]:
                value = p._get(kind, identity)
                check(value['revoked'] is False, 'persistent_access_revoked')
                value['expires'] = None
                p._put(kind, identity, value)
        p._authenticate(f.manager_session, f.manager_key, now)
        p._evaluate(f.request(), f.key, now)
        p.db.execute('UPDATE policy_control SET epoch=epoch+1 WHERE id=1')
        p.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (NULL,'persistent_local_access','explicit_owner_request')")
    return {'access': 'persistent_on_this_pc', 'expires': None, 'scope_changed': False}
