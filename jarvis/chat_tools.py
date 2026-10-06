"""Explicit chat requests to existing adapters; model output is never executed."""
import re
from uuid import uuid4

from .policy import check
from .errors import FoundationError

UUID = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
HELP = '''Supported chat actions (replace the example values):
Save file my-note: Exact text to save
Revise file FILE-RECEIPT-ID: Replacement text
Research solar energy
Save research report RESEARCH-ID
Schedule file my-note in 60 seconds every 10 seconds count 2: Exact text
Show tasks
Pause task TASK-ID / Resume task TASK-ID / Cancel task TASK-ID
Inspect file FILE-RECEIPT-ID
Confirm ACTION-ID / Cancel action ACTION-ID / Check action ACTION-ID
File writes, searches and schedules first show an exact preview. Confirm that action ID to proceed. Research must already be enabled in Public research. No other tools are available through chat.'''


class ChatTools:
    def __init__(self, app):
        self.app = app
        self.policy = app.policy

    def response(self, answer, tool=None):
        return {'answer': answer, 'model': 'existing-tool-router',
                'usage': {'input_tokens': 0, 'output_tokens': 0},
                'history': 'Explicit request routed to existing tools; no model interpretation.',
                'tools_executed': bool(tool) and tool['state'] not in {'preview','cancelled'},
                'automatic_retry': False, 'tool': tool}

    def _owned(self, identity, token):
        row = self.policy._get('chat_action', identity)
        check(row['session'] == self.app.sessions._key(token), 'chat_action_scope')
        check(row['resource'] == self.app.fixture.resource, 'chat_action_scope')
        return row

    def _receipt(self, row):
        kind, identity = row['kind'], row['target']
        if kind == 'file':
            result = self.app.artifacts.status(identity)
            if result['state'] in {'authorized', 'attempting', 'unverified', 'verified'}:
                result = self.app.artifacts.reconcile(identity)
            return result
        if kind == 'research':
            return self.app.research.result(identity)
        return self.app.scheduler.status(identity)

    def _preview(self, kind, result, token):
        row = {'id': str(uuid4()), 'session': self.app.sessions._key(token),
               'resource': self.app.fixture.resource, 'kind': kind,
               'target': result['id'], 'state': 'preview',
               'expires': self.policy.clock() + 300}
        with self.policy.transaction():
            self.policy._put('chat_action', row['id'], row)
        return self.response('Review the exact '+kind+' preview below. Nothing has been executed.\n'
                             'Confirm '+row['id']+' to proceed, or Cancel action '+row['id']+'.',
                             {'id': row['id'], 'state': 'preview', 'kind': kind, 'receipt': result})

    def turn(self, prompt, token, cancelled=lambda: False):
        if type(prompt) is not str:
            return None
        text = prompt.strip()
        # Only top-level, anchored user requests enter this router. Quoted source
        # passages and model responses are never reparsed as tool requests.
        match = re.fullmatch(r'(confirm|cancel action|check action) ('+UUID+r')', text, re.I)
        file = re.fullmatch(r'(?:save|create) (?:text )?file ([a-z][a-z0-9-]{0,39}):\s*(.+)', text, re.I | re.S)
        revise = re.fullmatch(r'revise file ('+UUID+r'):\s*(.+)', text, re.I | re.S)
        research = re.fullmatch(r'(?:research|search wikipedia for) (.+)', text, re.I)
        report = re.fullmatch(r'save research report ('+UUID+r')', text, re.I)
        schedule = re.fullmatch(r'schedule file ([a-z][a-z0-9-]{0,39}) in (\d+) seconds every (\d+) seconds count (\d+):\s*(.+)', text, re.I | re.S)
        task = re.fullmatch(r'(pause|resume|cancel) task ('+UUID+r')', text, re.I)
        inspect = re.fullmatch(r'inspect file ('+UUID+r')', text, re.I)
        help_request = text.lower() in {'tool help', 'help with tools', 'what tools can you use?'}
        listing = text.lower() in {'show tasks', 'list tasks'}
        malformed = re.match(r'^(?:confirm\b|cancel action\b|check action\b|(?:save|create|revise) (?:text )?file\b|schedule\b|research\b|search wikipedia\b|save research report\b|(?:pause|resume|cancel) task\b|inspect file\b)', text, re.I)
        if not any((match,file,revise,research,report,schedule,task,inspect,help_request,listing,malformed)):
            return None
        check(len(prompt) <= 2000 and all(ord(c) >= 32 or c in '\n\r\t' for c in prompt), 'conversation_input')
        check(not cancelled(), 'conversation_cancelled')
        self.app.artifacts._access()
        check(token is not None, 'chat_session_required')
        self.app.sessions.view(token, self.app.session_context())
        if match:
            action, identity = match[1].lower(), match[2].lower()
            row = self._owned(identity, token)
            if action == 'check action':
                receipt = self._receipt(row)
                return self.response('Action '+identity+': '+row['state']+'. Current receipt shown; no replay.',
                                     {'id':identity,'state':row['state'],'kind':row['kind'],'receipt':receipt})
            with self.policy.transaction():
                check(row['state'] == 'preview', 'chat_action_already_used')
                check(self.policy.clock() < row['expires'], 'chat_action_expired')
                check(not cancelled(), 'conversation_cancelled')
                row['state'] = 'cancelled' if action == 'cancel action' else 'attempting'
                self.policy._put('chat_action', identity, row)
            if action == 'cancel action':
                if row['kind'] == 'file':
                    self.app.artifacts.cancel(row['target'])
                return self.response('Action cancelled. No tool effect was requested.',
                                     {'id':identity,'state':'cancelled','kind':row['kind']})
            # Durable attempting marker prevents retries after lost responses.
            try:
                if row['kind'] == 'file':
                    receipt = self.app.artifacts.commit(row['target'])
                elif row['kind'] == 'research':
                    receipt = self.app.research.fetch(row['target'])
                else:
                    receipt = self.app.scheduler.confirm(row['target'])
                row['state'] = 'completed' if receipt['state'] in {'verified','ready','active'} else 'needs_review'
            except Exception:
                row['state'] = 'needs_review'
                with self.policy.transaction():
                    self.policy._put('chat_action',identity,row)
                raise FoundationError('chat_action_needs_review', 'Action failed or its outcome is uncertain. Check action '+identity+'. Do not retry the confirmation.')
            with self.policy.transaction():
                self.policy._put('chat_action', identity, row)
            return self.response('Tool receipt: '+receipt['state']+'. '+
                                 ('Schedule accepted; worker results must be checked separately.' if row['kind']=='schedule' else 'Inspect the receipt below.'),
                                 {'id':identity,'state':row['state'],'kind':row['kind'],'receipt':receipt})
        if file:
            return self._preview('file', self.app.artifacts.preview(file[1].lower(),file[2]), token)
        if revise:
            prior = self.app.artifacts.status(revise[1].lower())
            return self._preview('file', self.app.artifacts.preview(prior['name'],revise[2],prior['id']), token)
        if research:
            return self._preview('research', self.app.research.preview(research[1]), token)
        if report:
            return self._preview('file', self.app.research.report(report[1].lower()), token)
        if schedule:
            return self._preview('schedule', self.app.scheduler.preview(schedule[1].lower(),schedule[5],int(schedule[2]),int(schedule[3]),int(schedule[4])), token)
        if listing:
            return self.response('Current scheduled tasks. Completion requires verified worker receipts.',
                                 {'state':'observed','receipt':self.app.scheduler.inventory()})
        if task:
            result = self.app.scheduler.control(task[2].lower(),task[1].lower())
            return self.response('Task is '+result['state']+'. Completed effects are not undone.',
                                 {'state':'observed','receipt':result})
        if inspect:
            result = self.app.artifacts.status(inspect[1].lower())
            if result['state'] in {'authorized','attempting','unverified','verified'}:
                result = self.app.artifacts.reconcile(result['id'])
            return self.response('Current file receipt; no writes performed.', {'state':'observed','receipt':result})
        return self.response(HELP if help_request else 'I could not identify an exact supported action. Nothing was executed.\n\n'+HELP)
