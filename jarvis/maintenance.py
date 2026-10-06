"""Bounded diagnostics and content-only recovery. Never replaces live controls."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sqlite3
import time
from uuid import uuid4
import zipfile

from .contracts import canonical, identifier, strict_json
from .errors import FoundationError
from .policy import check, digest
from .version import VERSION

MIN_FREE_BYTES = 64 * 1024 * 1024


def require_space(path):
    check(shutil.disk_usage(path).free >= MIN_FREE_BYTES, 'storage_pressure')


def inspect_release(archive, manifest_path):
    """Read only. Integrity is checked against a separately trusted manifest."""
    manifest_file = Path(manifest_path)
    check(manifest_file.stat().st_size <= 2000000, 'release_manifest_limit')
    manifest = strict_json(manifest_file.read_text(encoding='utf-8'))
    check(type(manifest) is dict and 0 < len(manifest) <= 1000, 'release_manifest')
    with zipfile.ZipFile(archive) as bundle:
        names = bundle.namelist()
        check(len(names) == len(set(names)) and set(names) == set(manifest), 'release_members')
        total = 0
        for member in bundle.infolist():
            name = member.filename
            check(not name.startswith(('/', '\\')) and '\\' not in name and ':' not in name
                  and all(part not in {'','..','.'} for part in name.split('/'))
                  and not {'.runtime','.venv','.git','deliverables','backups'}.intersection(name.split('/')),
                  'release_path')
            total += member.file_size
            check(member.file_size <= 10000000 and total <= 50000000, 'release_size')
            check(hashlib.sha256(bundle.read(name)).hexdigest() == manifest[name], 'release_hash')
    return {'state':'integrity_verified', 'files':len(names), 'bytes':total,
            'installed':False, 'notice':'No signature or publisher authentication. Nothing extracted or run.'}


class Maintenance:
    def __init__(self, app):
        self.app = app
        self.root = app.root.absolute() / 'backups'

    def _path(self, identity):
        identifier(identity)
        check(self.root.resolve() == self.root and not self.root.is_junction(), 'backup_path')
        path = self.root / (identity + '.json')
        check(path.resolve() == path and not path.is_symlink(), 'backup_path')
        return path

    def health(self):
        app = self.app
        control = app.policy.status()
        database = app.policy.db.execute('PRAGMA quick_check').fetchone()[0]
        free = shutil.disk_usage(app.root).free
        authority = 'eligible'
        try:
            with app.policy.transaction():
                now, _ = app.policy._time_and_control()
                app.policy._evaluate(app.fixture.request(), app.fixture.key, now)
        except FoundationError as exc:
            authority = getattr(exc, 'reason', exc.code)
        return {'version':VERSION, 'python':platform.python_version(),
                'sqlite':sqlite3.sqlite_version, 'platform':platform.system(),
                'database':database, 'free_bytes':free, 'minimum_free_bytes':MIN_FREE_BYTES,
                'authority':authority, 'control':control,
                'ready':database == 'ok' and free >= MIN_FREE_BYTES and authority == 'eligible',
                'model':'configured; not probed' if app.backend else 'not configured',
                'voice':app.voice.acceptance(),
                'alexa':'not connected', 'observed_at':time.time()}

    def backup(self):
        # This uses the governed eligible snapshot, not a raw database copy.
        snapshot = self.app.read('snapshot', {})
        require_space(self.app.root)
        self.root.mkdir(exist_ok=True)
        identity = str(uuid4())
        path = self._path(identity)
        check(len(list(self.root.glob('*.json'))) < 20, 'backup_capacity')
        body = {'version':1, 'id':identity, 'created':time.time(), 'snapshot':snapshot,
                'sha256':digest(canonical(snapshot)), 'scope':'eligible memory content only'}
        encoded = canonical(body).encode('utf-8')
        with path.open('xb') as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        check(path.read_bytes() == encoded, 'backup_verification')
        return {k:v for k,v in body.items() if k != 'snapshot'}

    def inventory(self):
        self.app.artifacts._access()
        result = []
        if self.root.exists():
            check(self.root.resolve() == self.root, 'backup_path')
            for path in sorted(self.root.glob('*.json')):
                try:
                    identity = path.stem
                    check(path == self._path(identity) and path.stat().st_size <= 650000, 'backup_limit')
                    body = strict_json(path.read_text(encoding='utf-8'))
                    result.append({'id':identity, 'created':body['created'], 'scope':body['scope']})
                except (OSError, ValueError, KeyError, FoundationError):
                    continue
        return {'backups':result, 'notice':'Local plaintext copies of eligible test memory. Separate source checkpoint required. Current controls are never restored from backup.'}

    def restore(self, identity):
        self.app.artifacts._access()
        path = self._path(identity)
        check(path.stat().st_size <= 650000, 'backup_limit')
        body = strict_json(path.read_text(encoding='utf-8'))
        check(type(body) is dict and set(body)=={'version','id','created','snapshot','sha256','scope'}, 'backup_format')
        check(body['version'] == 1 and body['id'] == identity
              and body['sha256'] == digest(canonical(body['snapshot'])), 'backup_hash')
        # Memory.restore preserves current exclusions, versions, grants and consent.
        return self.app.read('restore', body['snapshot'])


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['health','backup','list','restore','check-release','stop'])
    parser.add_argument('--id')
    parser.add_argument('--archive')
    parser.add_argument('--manifest')
    args = parser.parse_args()
    if args.action == 'check-release':
        print(json.dumps(inspect_release(args.archive,args.manifest),indent=2))
        return
    from .dashboard import Dashboard
    app = Dashboard()
    try:
        action = {'health':app.maintenance.health,'backup':app.maintenance.backup,
                  'stop':lambda:(app.policy.stop(),app.policy.status())[1],
                  'list':app.maintenance.inventory,'restore':lambda:app.maintenance.restore(args.id)}[args.action]
        print(json.dumps(action(),indent=2))
    finally:
        app.sessions.close()
        app.store.close()


if __name__ == '__main__':main()
