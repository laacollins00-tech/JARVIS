"""Bounded local test conversations. Disk persistence requires explicit opt-in."""
import hashlib
import json
import secrets
import sqlite3
import time

from .contracts import canonical
from .errors import FoundationError


class Sessions:
    def __init__(self, path, clock=time.time):
        self.clock = clock
        self.temporary = {}
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA secure_delete=ON')
        self.db.execute('CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, expires REAL, body TEXT)')
        self.db.commit()

    def close(self):
        self.db.close()

    def _key(self, token):
        if type(token) is not str or not 40 <= len(token) <= 100:
            raise FoundationError('session_unavailable', 'Conversation is unavailable. Start a new chat.')
        return hashlib.sha256(token.encode()).hexdigest()

    def _purge(self):
        current = self.clock()
        self.temporary = {k:v for k,v in self.temporary.items() if v['expires'] > current}
        self.db.execute('DELETE FROM chats WHERE expires <= ?', (current,))
        self.db.commit()

    def create(self, saved=False, *, persistent=False):
        if type(saved) is not bool or type(persistent) is not bool or (persistent and not saved):
            raise FoundationError('session_input', 'Choose whether to save this test conversation.')
        self._purge()
        if len(self.temporary) + self.db.execute('SELECT COUNT(*) FROM chats').fetchone()[0] >= 100:
            raise FoundationError('session_limit', 'Local conversation limit reached. Clear a conversation first.')
        token = secrets.token_urlsafe(32)
        item = {'expires': None if persistent else self.clock()+86400, 'saved': saved, 'context': None, 'turns': []}
        self._write(self._key(token), item)
        return token

    def _write(self, key, item):
        if item['saved']:
            self.db.execute('INSERT OR REPLACE INTO chats VALUES (?,?,?)',
                            (key,item['expires'],canonical(item)))
            self.db.commit()
        else:
            self.temporary[key] = item

    def _load(self, token):
        self._purge()
        key = self._key(token)
        if key in self.temporary:
            return key, json.loads(canonical(self.temporary[key]))
        row = self.db.execute('SELECT body FROM chats WHERE id=?', (key,)).fetchone()
        if row is None:
            raise FoundationError('session_unavailable', 'Conversation expired or is unavailable. Start a new chat.')
        return key, json.loads(row[0])

    def view(self, token, context):
        key, item = self._load(token)
        fingerprint = hashlib.sha256(canonical(context).encode()).hexdigest()
        changed = item['context'] is not None and item['context'] != fingerprint
        if changed:
            item['turns'] = []
        item['context'] = fingerprint
        self._write(key, item)
        return {'turns': item['turns'], 'saved': item['saved'], 'expires': item['expires'],
                'reset_for_context_change': changed, 'fingerprint': fingerprint}

    def append(self, token, context, expected, prompt, answer):
        # Do not save an answer if policy context changed after it was generated.
        current = self.view(token, context)
        if current['fingerprint'] != expected:
            raise FoundationError('context_changed', 'Context changed; conversation output was not saved.')
        key, item = self._load(token)
        item['turns'].append({'user': prompt, 'assistant': answer})
        while len(item['turns']) > 6 or len(canonical(item['turns']).encode()) > 6000:
            item['turns'].pop(0)
        self._write(key, item)

    def clear(self, token):
        key = self._key(token)
        self.temporary.pop(key, None)
        self.db.execute('DELETE FROM chats WHERE id=?', (key,))
        self.db.commit()
        return {'cleared': True, 'disk_erasure_verified': False}

    def invalidate_history(self):
        """Correction/deletion removes old conversational derivatives immediately."""
        for item in self.temporary.values():
            item['turns']=[]
            item['context']='invalidated'
        for identity,body in self.db.execute('SELECT id,body FROM chats').fetchall():
            item=json.loads(body);item['turns']=[];item['context']='invalidated'
            self._write(identity,item)

    @staticmethod
    def _recovery_item(value):
        """Validate the content-only chat shape accepted by recovery."""
        if (type(value) is not dict or set(value) != {'turns'} or type(value['turns']) is not list
                or len(value['turns']) > 6):
            raise FoundationError('recovery_chat_format', 'Recovered chat data is invalid.')
        for turn in value['turns']:
            if (type(turn) is not dict or set(turn) != {'user','assistant'}
                    or any(type(turn[key]) is not str for key in ('user','assistant'))):
                raise FoundationError('recovery_chat_format', 'Recovered chat data is invalid.')
        if len(canonical(value['turns']).encode()) > 6000:
            raise FoundationError('recovery_chat_format', 'Recovered chat data is invalid.')
        return json.loads(canonical(value))

    def export_persistent(self):
        """Export only explicitly persistent saved chat text, never token hashes."""
        self._purge()
        exported=[]
        for body, in self.db.execute('SELECT body FROM chats WHERE expires IS NULL ORDER BY id').fetchall():
            item=json.loads(body)
            if item.get('saved') is not True or item.get('expires') is not None:
                raise FoundationError('recovery_chat_format', 'Saved chat state is invalid.')
            exported.append(self._recovery_item({'turns':item.get('turns')}))
        return exported

    def import_persistent(self, exported):
        """Create fresh local tokens for content-only chats in a fresh installation."""
        if type(exported) is not list or len(exported) > 100:
            raise FoundationError('recovery_chat_format', 'Recovered chat data is invalid.')
        if self.db.execute('SELECT COUNT(*) FROM chats').fetchone()[0]:
            raise FoundationError('recovery_requires_fresh_chats', 'Recovered chats require a fresh installation.')
        tokens=[]
        for value in exported:
            value=self._recovery_item(value)
            token=secrets.token_urlsafe(32)
            item={'expires':None,'saved':True,'context':None,'turns':value['turns']}
            self._write(self._key(token),item)
            tokens.append(token)
        return tokens
