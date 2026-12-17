"""Loopback-only, read-only dashboard over the synthetic governed memory API."""
import argparse
import json
import os
import tempfile
import secrets
from dataclasses import asdict
import select
import socket
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from uuid import UUID

from .configuration import Configuration
from .errors import FoundationError
from .storage import Store
from .policy import Policy
from .memory import Memory
from .memory_fixtures import seed_memory, candidate, perform
from .intelligence import Conversation, Route, Limits
from .local_ai import MODEL, PROCESSING, configured_backend, enable_synthetic_route, authorize
from .sessions import Sessions
from .chat_preview import ChatPreview
from .brain_diagnostic import BrainDiagnostic
from .policy_fixtures import Fixture
from .contracts import canonical, strict_json
from .relevance import select_context
from .artifacts import Artifacts, enable as enable_artifacts
from .scheduler import Scheduler
from .research import Research
from .documents import Documents
from .evidence import Evidence
from .datasets import Datasets
from .projects import Projects
from .project_transfer import ProjectTransfer
from .writing import Writing
from .development import Development
from .literature import Literature
from .synthesis import Synthesis
from .voice import Voice
from .maintenance import Maintenance
from .orchestration_models import RequestEnvelope
from .orchestrator import Orchestrator
from .unified_jarvis import UnifiedJarvis
from .windows_capabilities import WindowsCapabilities
from .evidence_registry import resolve_public_file
from .dashboard_auth import OperatorSessions

ROOT = Path(__file__).resolve().parent.parent


class LocalDashboardServer(HTTPServer):
    allow_reuse_address = False


def _publish_initial_json(path, value):
    """Publish a complete initialization file once, without replacing controls.

    Hard-link publication makes concurrent readers see either absence or the
    complete file. The temporary file lives on the same local filesystem.
    An existing invalid file must fail validation rather than be overwritten.
    """
    if path.exists():
        return
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(value, stream)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, path)
        except FileExistsError:
            pass
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class Dashboard:
    def __init__(self, root=ROOT, *, persistent=True):
        self.root = Path(root)
        runtime = self.root / '.runtime' / 'dashboard'
        runtime.mkdir(parents=True, exist_ok=True)
        config = runtime / 'config.json'
        _publish_initial_json(config, {'schema_version': 1, 'environment': 'synthetic',
                                       'database': '.runtime/foundation.sqlite3'})
        configuration = Configuration.load(config)
        self.control_marker = runtime / 'initialized.json'
        if self.control_marker.exists() and not configuration.database.exists():
            raise FoundationError('controls_missing', 'Current controls are missing; automatic reseeding is forbidden.')
        self.store = Store(configuration)
        self.policy = Policy(self.store)
        self.memory = Memory(self.policy)
        self.backend = configured_backend(self.root)
        try:
            created = self._load_demo()
            _publish_initial_json(self.control_marker, {'resource': self.fixture.resource})
            marker = strict_json(self.control_marker.read_text(encoding='utf-8'))
            if marker != {'resource':self.fixture.resource}:
                raise FoundationError('controls_changed', 'Stored control identity differs from the initialization marker.')
            if created and persistent:
                from .local_access import make_persistent
                make_persistent(self)
        except Exception:
            self.store.close()
            raise
        self.csrf = secrets.token_urlsafe(32)
        self.operator_sessions = OperatorSessions(self.root)
        self.sessions = Sessions(runtime / 'conversations.sqlite3')
        # Separate, in-memory only; no synthetic permissions or private memory.
        self.preview_sessions = Sessions(':memory:')
        self.chat_preview = ChatPreview(
            self.preview_sessions, lambda: self.backend,
            stopped=lambda: self.policy.status()['stopped'],
        )
        # An opt-in diagnostic, never a periodic/background inference loop.
        self.brain_diagnostic = BrainDiagnostic(self.root)
        from .personal_memory import PersonalMemory
        self.personal_memory = PersonalMemory(self)
        self.artifacts=Artifacts(self.root,self.policy,self.fixture)
        self.scheduler=Scheduler(self.artifacts)
        self.research=Research(self.artifacts)
        self.documents=Documents(self.artifacts,self.research)
        self.evidence=Evidence(self.documents)
        self.datasets=Datasets(self.documents)
        self.projects=Projects(self.artifacts)
        self.project_transfer=ProjectTransfer(self.projects)
        self.writing=Writing(self)
        self.development=Development(self.documents)
        self.literature=Literature(self.artifacts)
        self.synthesis=Synthesis(self)
        self.voice=Voice(self.artifacts)
        self.maintenance=Maintenance(self)
        self.windows_capabilities=WindowsCapabilities()
        self.orchestrator=Orchestrator(self)
        self.unified=UnifiedJarvis(self.orchestrator)
        from .device_authority import PolicyDeviceAuthorizer
        self.device_policy=PolicyDeviceAuthorizer(self.policy,self.fixture)
        self.unified.expansion.configure_device_control(
            self.device_policy,
            stop_requested=lambda:self.policy.status()['stopped'],
        )
        self.unified.expansion.configure_perception_stop(
            lambda: self.policy.status()['stopped']
        )
        self.orchestrator.context.bind_sessions(self.unified.sessions)
        from .monitor_registry import MonitorRegistry
        from .notification_router import NotificationRouter
        from .proactive_queue import ProactiveQueue
        from .proactive_supervisor import ProactiveSupervisor
        self.proactive_queue=ProactiveQueue()
        self.notification_router=NotificationRouter(self.unified.endpoints)
        self.proactive_supervisor=ProactiveSupervisor(
            self.unified.proactive.attention,
            self.proactive_queue,
            self.notification_router,
            self.unified.events,
        )
        self.unified.events.subscribe(self.proactive_supervisor.observe_event)
        self.monitors=MonitorRegistry(self.unified.events)
        self.scheduler.events=self.unified.events
        from .autonomous_workflows import AutonomousWorkflowEngine
        from .background_supervisor import BackgroundSupervisor
        from .workflow_checkpoint import WorkflowCheckpointStore
        from .workflow_resume import WorkflowResumeService
        self.workflow_checkpoints=WorkflowCheckpointStore(runtime/'workflows')
        self.autonomous_workflows=AutonomousWorkflowEngine(
            self.orchestrator.engine,
            self.workflow_checkpoints,
            event_bus=self.unified.events,
            stop_requested=lambda:self.policy.status()['stopped'],
            pending_work=self.unified.pending,
        )
        self.workflow_resume=WorkflowResumeService(self.workflow_checkpoints)
        self.background_workflows=BackgroundSupervisor(
            self.autonomous_workflows,
            self.orchestrator.registry,
            stop_requested=lambda:self.policy.status()['stopped'],
        )
        try:
            enable_artifacts(self.policy,self.fixture)
            self.artifact_enabled=True
        except FoundationError:
            self.artifact_enabled=False

    def _load_demo(self):
        row = self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='dashboard' AND id='bootstrap'").fetchone()
        if row:
            state = strict_json(row[0])
            if state.get('state') != 'ready':
                raise FoundationError('startup_incomplete', 'Demo setup was interrupted; automatic reseeding is disabled.')
            self.fixture = Fixture(**state['fixture'])
            self.samples = state['samples']
            return
        if self.control_marker.exists():
            raise FoundationError('controls_missing', 'Current controls are missing; automatic reseeding is forbidden.')
        # A durable marker prevents an interrupted setup from silently issuing
        # fresh authority on the next launch. Existing controls are never renewed.
        with self.policy.transaction():
            # Another process may have initialized since the earlier read.
            row = self.policy.db.execute("SELECT body FROM policy_objects WHERE kind='dashboard' AND id='bootstrap'").fetchone()
            if row:
                state = strict_json(row[0])
                if state.get('state') != 'ready':
                    raise FoundationError('startup_incomplete', 'Demo setup was interrupted or is in progress; automatic reseeding is disabled.')
                self.fixture = Fixture(**state['fixture'])
                self.samples = state['samples']
                return False
            expires = self.policy.clock()+86400
            self.policy._put('dashboard', 'bootstrap', {'state': 'initializing'})
        self.fixture = seed_memory(self.policy)
        # Initial synthetic demonstration window only. Never extended on reload.
        with self.policy.transaction():
            for kind, identity in [('session',self.fixture.session), ('session',self.fixture.manager_session),
                                   ('grant',self.fixture.parent), ('grant',self.fixture.grant)]:
                value = self.policy._get(kind,identity)
                value['expires'] = expires
                self.policy._put(kind,identity,value)
        self.samples = []
        for content, provenance, confidence in [
            ('Synthetic example: the project codename is Amber.', 'explicit', None),
            ('Synthetic inference: the demo operator may prefer short replies.', 'inferred', 0.6),
            ('Synthetic excluded example; this content must not appear in inspection.', 'explicit', None),
        ]:
            record = candidate(self.fixture, self.policy.clock(), content=content,
                               provenance=provenance, confidence=confidence)
            self.read('admit', record)
            self.samples.append(record['id'])
        self.read('exclude', {'id': self.samples[-1]})
        if self.backend:
            enable_synthetic_route(self.policy, self.fixture)
        with self.policy.transaction():
            self.policy._put('dashboard', 'bootstrap', {'state':'ready',
                             'fixture':asdict(self.fixture), 'samples':self.samples})
        return True

    def context(self):
        memories = self.read('search', {'query': '', 'limit': 5, 'max_chars': 5000})
        checkpoint = json.loads((self.root / 'project_status.json').read_text())
        selected = [{k: r[k] for k in ('id', 'version', 'content', 'provenance', 'confidence', 'decision_state')}
                    for r in memories['records']]
        return {'synthetic_memory': selected, 'personal_memory':self.personal_memory.context(), 'context_coverage': memories.get('coverage'), 'project': {
            'current': checkpoint['current'], 'scope': checkpoint['scope'],
            'milestones': [{'id': m['id'], 'state': m['state']} for m in checkpoint['milestones']],
            'blockers': checkpoint['blockers']},
            'history': 'Previous conversation is unavailable. Do not invent it.'}

    def session_context(self):
        context = self.context()
        # Include stable source identities: replacement is a context change too.
        context.pop('history', None)
        return context

    def prepare_session(self, token, saved):
        context = self.session_context()
        if type(saved) is not bool or (token is not None and type(token) is not str):
            raise FoundationError('session_input', 'Invalid conversation settings.')
        reset = False
        if token:
            try:
                view = self.sessions.view(token, context)
                return {'session':token, 'reset':False, 'saved':view['saved']}
            except FoundationError as exc:
                if exc.code != 'session_unavailable':
                    raise
                reset = True
        token = self.sessions.create(saved, persistent=saved)
        self.sessions.view(token, context)
        return {'session':token, 'reset':reset, 'saved':saved}

    def session_view(self, token):
        context = self.session_context()  # current retrieval policy before history
        result = self.sessions.view(token, context)
        route = Route('ollama-loopback', MODEL, PROCESSING, bool(self.backend))
        authorize(self.policy, self.fixture, 'delivery', route, canonical(result))
        return result

    def orchestrated_conversation(self, prompt, token=None, cancelled=lambda: False, mature_context=False):
        """Mature conversation path used by conversation.direct without recursion."""
        route = Route('ollama-loopback', MODEL, PROCESSING, bool(self.backend))
        mature_request=RequestEnvelope(prompt,session_id=token) if mature_context else None
        if token:
            base = self.session_context()
            history = self.sessions.view(token, base)
            def context():
                current = self.session_context()
                live = self.sessions.view(token, current)
                selected={**select_context(current, prompt), 'recent_conversation': live['turns'],
                          'history_limits': 'Only listed recent turns are available; older or changed context is omitted.'}
                if mature_request is not None:
                    selected['matured_context']=self.orchestrator.context.assemble(mature_request).matured_context.model_context()
                return selected
        else:
            def context():
                selected=select_context(self.context(),prompt)
                if mature_request is not None:
                    selected['matured_context']=self.orchestrator.context.assemble(mature_request).matured_context.model_context()
                return selected
        engine = Conversation(route, self.backend, context,
                              lambda *args: authorize(self.policy, self.fixture, *args),
                              limits=Limits(deadline_seconds=240))
        result = engine.turn(prompt, cancelled)
        if cancelled():
            raise FoundationError('conversation_cancelled', 'Reply cancelled; no conversation turn was saved.')
        if token:
            self.sessions.append(token, self.session_context(), history['fingerprint'], prompt, result['answer'])
            result['history'] = 'Recent eligible turns included; at most six turns and 6000 bytes retained.'
            result['reset_for_context_change'] = history['reset_for_context_change']
        return result

    def chat(self, prompt, token=None, cancelled=lambda: False, *, endpoint_id='desktop-main', interaction_source='text'):
        from .chat_tools import ChatTools
        tool_result = ChatTools(self).turn(prompt, token, cancelled)
        if tool_result is not None:
            # Persist concise receipts only, never provider passages or generated
            # content as future action instructions. A history failure must not
            # hide an already-attempted effect or encourage replay.
            try:
                current = self.session_context()
                history = self.sessions.view(token, current)
                self.sessions.append(token, current, history['fingerprint'],
                                     prompt, tool_result['answer'])
            except FoundationError:
                tool_result['history'] = 'Tool result shown; conversation history was not saved. Do not repeat the action.'
            return tool_result
        if endpoint_id not in {'desktop-main','voice-desktop'} or interaction_source not in {'text','voice'}:
            raise FoundationError('conversation_input', 'Invalid conversation endpoint or interaction source.')
        response=self.unified.handle(RequestEnvelope(prompt,session_id=token,endpoint_id=endpoint_id,
                                                     input_type='voice' if interaction_source=='voice' else 'text',
                                                     interaction_source=interaction_source),cancelled=cancelled)
        run=getattr(response,'_execution_run',None)
        if response.state!='COMPLETED':
            errors=getattr(run,'errors',[]) if run else []
            if errors and isinstance(errors[0],BaseException):raise errors[0]
            if response.state=='CANCELLED':
                raise FoundationError('conversation_cancelled','Reply cancelled; no conversation turn was saved.')
        result=dict(response.primary_object) if isinstance(response.primary_object,dict) and 'answer' in response.primary_object else {
            'answer':response.text,'model':'unified-orchestrator','usage':{'input_tokens':0,'output_tokens':0},
            'history':'Unified orchestration result; inspect run state for details.','tools_executed':False,'automatic_retry':False,
            'tool':{'state':'observed','receipt':response.primary_object} if response.primary_object is not None else None}
        result['orchestration']={'run_id':response.run_id,'state':response.state,'endpoint_id':response.target_endpoint}
        result['answer']=response.text
        return result

    def read(self, operation, payload):
        return perform(self.memory, self.fixture, 'memory.' + operation, payload)

    def state(self):
        checkpoint = json.loads((self.root / 'project_status.json').read_text())
        return {'checkpoint': checkpoint, 'observed_at': datetime.now(timezone.utc).isoformat(),
                'chat': {'configured': bool(self.backend), 'model': MODEL, 'csrf': self.csrf,
                         'text_preview': 'available_when_model_healthy',
                         'tool_mode': 'requires_existing_permissions'},
                'files': {'enabled':self.artifact_enabled,'directory':str(self.artifacts.root)},
                'access': {'expires': self.policy._get('grant',self.fixture.grant)['expires']},
                'orchestration':self.orchestration_state(),
                'notice': 'Existing local access may be persistent. Stop, revocation and action confirmations remain enforced.'}

    def orchestration_state(self, session_id=None):
        return {'events':self.unified.events.recent(25),'endpoints':self.unified.endpoints.public(),
                'session':self.unified.sessions.public(session_id) if session_id else None,
                'pending_work':self.unified.pending.public(),
                'autonomous_workflows':self.workflow_checkpoints.public(),
                'proactive_background':{
                    'items':self.proactive_queue.public(),
                    'monitors':self.monitors.public(),
                    'background_runs':self.background_workflows.public(),
                    'external_notifications':False,
                    'authority_restored':False,
                },
                'context_maturation':self.orchestrator.context.public(),
                'applications':self.windows_capabilities.list_apps()['applications'],
                'expansion':self.unified.expansion.public()}

    def records(self):
        return {'records': [self.read('status', {'id': identity}) for identity in self.samples]}


class Handler(BaseHTTPRequestHandler):
    def handle(self):
        try:
            super().handle()
        except (ConnectionError, TimeoutError):
            # A cancelled browser request is not an application crash or retry.
            pass

    def disconnected(self):
        try:
            readable, _, _ = select.select([self.connection], [], [], 0)
            return bool(readable) and self.connection.recv(1, socket.MSG_PEEK) == b''
        except OSError:
            return True
    def log_message(self, *args):
        pass

    def operator_authorized(self):
        headers = self.headers.get_all('Authorization', [])
        return len(headers) == 1 and self.server.app.operator_sessions.authorized(headers[0])

    def do_POST(self):
        if self.path not in {'/api/chat', '/api/chat-preview', '/api/chat-preview-stream', '/api/brain-diagnostic', '/api/session', '/api/artifact', '/api/schedule', '/api/research', '/api/voice', '/api/maintenance', '/api/workbench', '/api/personal-memory', '/api/operator/login', '/api/operator/logout'}:
            self.reply(501, {'error': 'unsupported_operation'})
            return
        expected = '127.0.0.1:' + str(self.server.server_port)
        if (self.headers.get('Host') != expected or self.headers.get('Origin') != 'http://' + expected
                or self.headers.get('Sec-Fetch-Site') == 'cross-site'
                or (self.path != '/api/operator/login' and self.headers.get('X-Jarvis-Token') != self.server.app.csrf)):
            self.reply(403, {'error': 'local_origin_required'})
            return
        if self.path != '/api/operator/login' and not self.operator_authorized():
            self.reply(401, {'error': 'operator_sign_in_required'})
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            limit = 2048 if self.path.startswith('/api/operator/') else 650000 if self.path == '/api/voice' else 20000 if self.path == '/api/workbench' else 12000
            if not 0 < length <= limit or self.headers.get('Content-Type') != 'application/json':
                raise ValueError()
            self.connection.settimeout(5)
            from .contracts import strict_json
            data = strict_json(self.rfile.read(length).decode('utf-8'))
            if type(data) is not dict:
                raise ValueError()
            app = self.server.app
            if self.path == '/api/operator/login':
                if set(data) != {'password'}:
                    raise ValueError()
                token = app.operator_sessions.login(data['password'])
                if token is None:
                    self.reply(401, {'error': 'operator_sign_in_unavailable'})
                else:
                    self.reply(200, {'authenticated': True, 'token': token})
                return
            if self.path == '/api/operator/logout':
                if data:
                    raise ValueError()
                app.operator_sessions.logout(self.headers.get('Authorization', ''))
                self.reply(200, {'authenticated': False})
                return
            if not self.operator_authorized():
                self.reply(401, {'error': 'operator_sign_in_required'})
                return
            if self.path == '/api/chat-preview-stream':
                if set(data) != {'session', 'prompt'}:
                    raise ValueError()
                self.stream_preview(data)
                return
            if self.path == '/api/brain-diagnostic':
                if set(data) != {'action'}:
                    raise ValueError()
                if data['action'] == 'start':
                    result = app.brain_diagnostic.start(
                        permitted=not app.policy.status()['stopped']
                    )
                elif data['action'] == 'cancel':
                    result = app.brain_diagnostic.cancel()
                else:
                    raise ValueError()
            elif self.path == '/api/personal-memory':
                if 'action' not in data:raise ValueError()
                result=app.personal_memory.execute(**data)
            elif self.path == '/api/workbench':
                from .workflows import dispatch
                result=dispatch(app,data,self.disconnected)
            elif self.path == '/api/maintenance':
                if set(data)=={'action'} and data['action']=='backup':
                    result=app.maintenance.backup()
                elif set(data)=={'action','id'} and data['action']=='restore':
                    result=app.maintenance.restore(data['id'])
                elif set(data)=={'action'} and data['action']=='stop':
                    app.policy.stop()
                    app.brain_diagnostic.cancel()
                    result={'state':'stopped','notice':'Persistent stop. Restart does not resume authority.'}
                else:
                    raise ValueError()
            elif self.path == '/api/voice':
                if set(data) != {'action','value','private_mode','audience_confirmed'}:
                    raise ValueError()
                result=app.voice.process(data['action'],data['value'],data['private_mode'],data['audience_confirmed'],self.disconnected)
            elif self.path == '/api/research':
                if set(data)=={'action'} and data['action']=='documents':
                    result=app.documents.inventory()
                elif set(data)=={'action','id'} and data['action']=='document':
                    result=app.documents.result(data['id'])
                elif set(data)=={'action','id','expected_sha256','title','content'} and data['action']=='replace_document':
                    result=app.documents.replace(data['id'],data['expected_sha256'],data['title'],data['content'])
                elif set(data)=={'action','id','max_age_days'} and data['action']=='notebook_assess':
                    result=app.evidence.assess(data['id'],data['max_age_days'])
                elif set(data)=={'action','question','scope'} and data['action']=='notebook_create':
                    result=app.evidence.create(data['question'],data['scope'])
                elif set(data)=={'action'} and data['action']=='notebooks':
                    result=app.evidence.inventory()
                elif set(data)=={'action','id'} and data['action'] in {'notebook_view','notebook_preview'}:
                    result=getattr(app.evidence,data['action'].split('_')[1])(data['id'])
                elif set(data)=={'action','id','revision','document','quote','claim','relation','limitation'} and data['action']=='claim_add':
                    result=app.evidence.add(data['id'],data['revision'],data['document'],data['quote'],data['claim'],data['relation'],data['limitation'])
                elif set(data)=={'action','id','revision','claim_id'} and data['action']=='claim_remove':
                    result=app.evidence.remove(data['id'],data['revision'],data['claim_id'])
                elif set(data)=={'action','id','column','unit'} and data['action']=='dataset_preview':
                    result=app.datasets.preview(data['id'],data['column'],data['unit'])
                elif set(data)=={'action','title','content'} and data['action']=='import_text':
                    result=app.documents.import_text(data['title'],data['content'])
                elif set(data)=={'action','id'} and data['action']=='exclude_document':
                    result=app.documents.exclude(data['id'])
                elif set(data)=={'action','id','question','research_id'} and data['action']=='document_brief':
                    result=app.documents.brief(data['id'],data['question'],data['research_id'])
                elif set(data)=={'action','enabled'} and data['action']=='configure':
                    result=app.research.configure(data['enabled'])
                elif set(data)=={'action','query'} and data['action']=='preview':
                    result=app.research.preview(data['query'])
                elif set(data)=={'action','first','second'} and data['action']=='compare':
                    result=app.research.compare(data['first'],data['second'])
                elif set(data)=={'action','id'} and data['action'] in {'fetch','result','report'}:
                    result=getattr(app.research,data['action'])(data['id'])
                else:
                    raise ValueError()
            elif self.path == '/api/schedule':
                if data.get('action')=='preview' and set(data)=={'action','name','content','delay','interval','count'}:
                    result=app.scheduler.preview(data['name'],data['content'],data['delay'],data['interval'],data['count'])
                elif set(data)=={'action','id'} and data['action'] in {'confirm','status'}:
                    result=getattr(app.scheduler,data['action'])(data['id'])
                elif set(data)=={'action','id'} and data['action'] in {'pause','resume','cancel'}:
                    result=app.scheduler.control(data['id'],data['action'])
                else:
                    raise ValueError()
            elif self.path == '/api/artifact':
                if data.get('action')=='preview' and set(data)=={'action','name','content','previous'}:
                    result=app.artifacts.preview(data['name'],data['content'],data['previous'])
                elif set(data)=={'action','id'} and data['action'] in {'commit','cancel','status','reconcile'}:
                    result=getattr(app.artifacts,data['action'])(data['id'])
                else:
                    raise ValueError()
            elif self.path == '/api/chat-preview':
                # Separate text-only route. Never dispatches the existing tool
                # router and never reads protected fixture/personal memory.
                action = data.get('action')
                if action == 'prepare' and set(data) == {'action', 'session'}:
                    result = app.chat_preview.prepare(data['session'])
                elif action == 'send' and set(data) == {'action', 'session', 'prompt'}:
                    result = app.chat_preview.send(
                        data['prompt'], data['session'], self.disconnected
                    )
                elif action == 'view' and set(data) == {'action', 'session'}:
                    result = app.chat_preview.view(data['session'])
                elif action == 'clear' and set(data) == {'action', 'session'}:
                    result = app.chat_preview.clear(data['session'])
                else:
                    raise ValueError()
            elif self.path == '/api/chat':
                allowed={'prompt','session','endpoint_id','interaction_source'}
                if 'prompt' not in data or not set(data)<=allowed:
                    raise ValueError()
                result = app.chat(data['prompt'], data.get('session'), self.disconnected,
                                  endpoint_id=data.get('endpoint_id','desktop-main'),
                                  interaction_source=data.get('interaction_source','text'))
            elif set(data) == {'action','session','saved'} and data['action'] == 'prepare':
                result = app.prepare_session(data['session'],data['saved'])
            elif set(data) == {'action','saved'} and data['action'] == 'new':
                app.session_context()  # creation requires current demo access
                result = {'session': app.sessions.create(data['saved'], persistent=data['saved'])}
            elif set(data) == {'action','session'} and data['action'] == 'view':
                result = app.session_view(data['session'])
            elif set(data) == {'action','session'} and data['action'] == 'clear':
                result = app.sessions.clear(data['session'])
            else:
                raise ValueError()
            self.reply(200, result)
        except FoundationError as exc:
            self.reply(400, exc.result())
        except (ValueError, UnicodeError, TimeoutError):
            self.reply(400, {'error': 'invalid_request'})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (sqlite3.Error, OSError):
            self.reply(503, {'error':'storage_or_service_unavailable','notice':'Do not replay uncertain actions; inspect receipts.'})

    def stream_preview(self, data):
        """One user-triggered NDJSON reply; never routed to command/tool handlers.

        This is text-only preview, not operational evidence. HTTP/1.0 closes the
        response after the final frame; no remote clients or credentials.
        """
        self.send_response(200)
        self.send_header('Content-Type', 'application/x-ndjson; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'")
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True

        def emit(frame):
            if self.disconnected() or not self.operator_authorized():
                raise ConnectionAbortedError("Browser disconnected")
            message = (canonical(frame) + '\n').encode('utf-8')
            self.wfile.write(message)
            self.wfile.flush()

        try:
            result = self.server.app.chat_preview.send_stream(
                data['prompt'], data['session'],
                lambda part: emit({'type': 'delta', 'text': part}),
                cancelled=lambda: self.disconnected() or not self.operator_authorized(),
            )
            emit({'type': 'complete', 'result': result})
        except FoundationError as error:
            try:
                emit({'type': 'error', **error.result()})
            except (BrokenPipeError, ConnectionError, OSError):
                pass
        except (BrokenPipeError, ConnectionError, OSError):
            pass
        except Exception:
            # A failed stream never returns model text or authorizes an effect.
            try:
                emit({'type': 'error', 'error': 'stream_unavailable',
                      'message': 'Stream failed. No automatic retry.',
                      'automatic_retry': False})
            except (BrokenPipeError, ConnectionError, OSError):
                pass

    def reply(self, code, body, mime='application/json'):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; media-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        expected = '127.0.0.1:' + str(self.server.server_port)
        if (self.headers.get('Host') != expected or
                self.headers.get('Origin', 'http://' + expected) != 'http://' + expected or
                self.headers.get('Sec-Fetch-Site') == 'cross-site'):
            self.reply(403, {'error': 'local_origin_required'})
            return
        url = urlsplit(self.path)
        app = self.server.app
        # Static, source-controlled UI assets and liveness only are public.
        # All runtime data and effects require the operator boundary.
        static = {'/', '/login', '/login.js', '/operator-session.js', '/app.js',
                  '/extensions.js', '/voice.js', '/research-workbench.js',
                  '/workbench.js', '/research-review.js', '/style.css',
                  '/projection.css', '/projection.js'}
        if url.path == '/api/ping':
            self.reply(200, {'service': 'jarvis', 'authentication': 'required'})
            return
        if url.path not in static and not self.operator_authorized():
            self.reply(401, {'error': 'operator_sign_in_required'})
            return
        try:
            if url.path == '/api/brain-diagnostic':
                self.reply(200, app.brain_diagnostic.status())
            elif url.path == '/api/chat-status':
                from .local_ai import local_model_health
                self.reply(200, local_model_health(app.root))
            elif url.path == '/api/state':
                self.reply(200, app.state())
            elif url.path == '/api/health':
                self.reply(200, app.maintenance.health())
            elif url.path == '/api/backups':
                self.reply(200, app.maintenance.inventory())
            elif url.path == '/api/voice':
                self.reply(200, app.voice.inventory())
            elif url.path == '/api/research':
                self.reply(200, app.research.status())
            elif url.path == '/api/schedules':
                self.reply(200, app.scheduler.inventory())
            elif url.path == '/api/orchestration':
                query=parse_qs(url.query)
                if set(query)-{'session'} or len(query.get('session',[''])[0])>256:raise ValueError()
                self.reply(200,app.orchestration_state(query.get('session',[None])[0]))
            elif url.path == '/api/memory':
                self.reply(200, app.records())
            elif url.path == '/api/inspect':
                query = parse_qs(url.query)
                identity = query.get('id', [''])[0]
                if str(UUID(identity)) != identity:
                    raise ValueError()
                self.reply(200, app.read('inspect', {'id': identity}))
            elif url.path.startswith('/evidence/'):
                try:
                    target = resolve_public_file(app.root, 'generated', url.path[10:])
                except KeyError:
                    self.reply(404, {'error': 'not_found'})
                    return
                body = target.read_bytes()
                self.reply(200, body, 'application/json')
            elif url.path.startswith('/implementation/'):
                try:
                    target = resolve_public_file(app.root, 'implementation', url.path[16:])
                except KeyError:
                    self.reply(404, {'error': 'not_found'})
                    return
                body = target.read_bytes()
                if body.startswith((b'\xff\xfe', b'\xfe\xff')):
                    body = body.decode('utf-16').encode('utf-8')
                self.reply(200, body, 'text/plain')
            elif url.path in static:
                name = {'/': 'index.html', '/login': 'login.html'}.get(url.path, url.path[1:])
                mime = 'text/html' if name.endswith('.html') else 'text/css' if name.endswith('.css') else 'text/javascript'
                self.reply(200, (ROOT / 'jarvis/ui' / name).read_bytes(), mime)
            else:
                self.reply(404, {'error': 'not_found'})
        except FoundationError as exc:
            self.reply(403, exc.result())
        except ValueError:
            self.reply(400, {'error': 'invalid_request'})
        except (OSError, KeyError, sqlite3.Error):
            self.reply(503, {'error': 'source_unavailable'})


def serve(port=8765):
    server = LocalDashboardServer(('127.0.0.1', port), Handler)
    server.app = Dashboard()
    print(f'JARVIS dashboard: http://127.0.0.1:{server.server_port} (Ctrl+C to stop)', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        server.app.store.close()
        server.app.sessions.close()
        server.app.preview_sessions.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    serve(parser.parse_args().port)
