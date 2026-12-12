"""Local terminal management of existing preview access, not private-data enrollment.

The signed-in OS user controls initial enrollment and can modify these files.
The passphrase protects preview renewal only. Dashboard sign-in uses a separate
locally enrolled verifier in dashboard_auth.py.
"""
import hashlib
import secrets
from uuid import uuid4

from .contracts import strict_json
from .policy import check


class OperatorAccess:
    def __init__(self, app):
        self.app, self.policy = app, app.policy

    def _record(self):
        row = self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='operator_access' AND id='local'").fetchone()
        return strict_json(row[0]) if row else None

    @staticmethod
    def _hash(password, salt):
        check(type(password) is str and 12 <= len(password) <= 256, 'passphrase_length')
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), bytes.fromhex(salt), 600000).hex()

    def enroll(self, password):
        salt = secrets.token_hex(32)
        verifier = self._hash(password, salt)
        with self.policy.transaction():
            now, _ = self.policy._time_and_control()
            check(self._record() is None, 'operator_already_enrolled')
            self.policy._put('operator_access', 'local', {
                'salt': salt, 'verifier': verifier, 'resource': self.app.fixture.resource,
                'created': now, 'failures': 0, 'blocked_until': 0})
            self.policy.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (NULL,'operator_enrolled','local_terminal')")
        return {'enrolled': True, 'access_renewed': False}

    def _authenticate(self, password):
        # Commit failed-attempt throttling independently of the renewal transaction.
        with self.policy.transaction():
            now, _ = self.policy._time_and_control()
            record = self._record()
            check(record is not None, 'operator_not_enrolled')
            check(record['resource'] == self.app.fixture.resource, 'operator_scope')
            check(now >= record['blocked_until'], 'operator_throttled')
            valid = (type(password) is str and 12 <= len(password) <= 256
                     and secrets.compare_digest(self._hash(password, record['salt']), record['verifier']))
            record['failures'] = 0 if valid else record['failures'] + 1
            if not valid and record['failures'] >= 5:
                record['blocked_until'] = now + 300
            self.policy._put('operator_access', 'local', record)
        check(valid, 'operator_password')

    def renew(self, password, days):
        check(self.policy._get('grant', self.app.fixture.grant)['expires'] is not None,
              'persistent_access_needs_no_renewal')
        check(type(days) is int and 1 <= days <= 30, 'renewal_days')
        self._authenticate(password)
        f = self.app.fixture
        with self.policy.transaction():
            now, _ = self.policy._time_and_control()
            expiry = now + days * 86400
            # Change only expiry on the exact existing sessions and grant chain.
            # Full evaluation below rejects revoked access, denies and lost consent.
            for kind, identity in [('session', f.session), ('session', f.manager_session),
                                   ('grant', f.parent), ('grant', f.grant)]:
                value = self.policy._get(kind, identity)
                check(value['revoked'] is False, 'renewal_revoked')
                value['expires'] = expiry
                self.policy._put(kind, identity, value)
            self.policy._authenticate(f.manager_session, f.manager_key, now)
            self.policy._evaluate(f.request(), f.key, now)
            occurrences = [(r[0], strict_json(r[1])) for r in self.policy.db.execute(
                "SELECT id,body FROM policy_objects WHERE kind='occurrence'")]
            relevant = []
            for identity, occurrence in occurrences:
                task = self.policy._get('schedule', occurrence['task'])
                if task['resource'] == f.resource:
                    check(occurrence['state'] != 'attempting', 'renewal_unsettled_write')
                    relevant.append((identity, occurrence))
            cancelled = 0
            for identity, occurrence in relevant:
                if occurrence['state'] in {'pending', 'claimed'}:
                    occurrence['state'] = 'cancelled'
                    self.policy._put('occurrence', identity, occurrence)
                    task = self.policy._get('schedule', occurrence['task'])
                    task['state'] = 'cancelled'
                    self.policy._put('schedule', task['id'], task)
                    cancelled += 1
            self.policy.db.execute('UPDATE policy_control SET epoch=epoch+1 WHERE id=1')
            receipt = {'at': now, 'expires': expiry, 'days': days,
                       'cancelled_occurrences': cancelled, 'scope': 'existing_non_sensitive_preview'}
            self.policy._put('operator_renewal', str(uuid4()), receipt)
            self.policy.db.execute("INSERT INTO policy_audit(action_id,decision,reason) VALUES (NULL,'access_renewed','explicit_local_operator')")
        return receipt


def main():
    import getpass
    import json
    import sys
    from datetime import datetime
    from .dashboard import Dashboard
    from .errors import FoundationError
    check(sys.stdin.isatty(), 'interactive_terminal_required')
    app = Dashboard()
    try:
        if app.policy._get('grant', app.fixture.grant)['expires'] is None:
            print('Existing preview grants do not expire; renewal is not needed. Dashboard login is separate.')
            print('Stop, revocations and action confirmations remain enforced.')
            return
        access = OperatorAccess(app)
        print('JARVIS local preview access setup')
        print('This protects renewal only. Dashboard sign-in uses separate local enrollment.')
        print('It does not enable personal data, cloud access, new tools, or resume Stop.')
        expires = app.policy._get('grant', app.fixture.grant)['expires']
        print('Current access expires:', datetime.fromtimestamp(expires).astimezone().isoformat())
        if access._record() is None:
            password = getpass.getpass('Choose a local management passphrase (12-256 characters): ')
            check(password == getpass.getpass('Repeat passphrase: '), 'passphrase_mismatch')
            if input('Type ENROLL to register on this PC: ') != 'ENROLL':
                print('Cancelled.'); return
            access.enroll(password)
        else:
            password = getpass.getpass('Local management passphrase: ')
        days = int(input('Renew current preview access for how many days (1-30): '))
        print('Pending scheduled runs will be cancelled. Existing content and restrictions remain.')
        if input(f'Type RENEW {days} to confirm: ') != f'RENEW {days}':
            print('No renewal performed.'); return
        print(json.dumps(access.renew(password, days), indent=2))
        print('Renewal saved. Refresh the dashboard. No automatic renewal is enabled.')
    except (FoundationError, ValueError) as exc:
        print('Not completed:', getattr(exc, 'reason', str(exc)))
    finally:
        app.sessions.close()
        app.store.close()


if __name__ == '__main__':
    main()
