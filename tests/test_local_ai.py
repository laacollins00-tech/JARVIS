import json
from unittest.mock import patch

import unittest
import test_memory as memory_tests
from jarvis.intelligence import Conversation, Route
from jarvis.local_ai import MODEL, PROCESSING, Ollama, authorize, enable_synthetic_route
from jarvis.policy import Denied
from test_intelligence import Backend


class LocalRouteTests(unittest.TestCase):
    setUp = memory_tests.MemoryTests.setUp
    tearDown = memory_tests.MemoryTests.tearDown
    do = memory_tests.MemoryTests.do
    # Reuse the established isolated store lifecycle, not the inherited test suite.
    def engine(self):
        enable_synthetic_route(self.policy, self.fixture)
        self.backend = Backend()
        return Conversation(Route('ollama-loopback', MODEL, PROCESSING, True), self.backend,
                            lambda: self.do('memory.search', {'query':'','limit':5,'max_chars':5000}),
                            lambda *args: authorize(self.policy, self.fixture, *args))

    def test_real_policy_processing_and_delivery(self):
        self.engine().turn('Hello')
        outcomes = [r[0] for r in self.policy.db.execute('SELECT outcome FROM policy_actions')]
        self.assertIn('processing_authorized_only', outcomes)
        self.assertIn('delivery_authorized_only', outcomes)

    def test_ungranted_processing_denied(self):
        with self.assertRaises(Denied):
            authorize(self.policy, self.fixture, 'processing', Route('ollama-loopback', MODEL, PROCESSING, True), '{}')

    def test_cloud_route_denied(self):
        engine = self.engine()
        engine.route = Route('cloud', MODEL, 'cloud', True)
        with self.assertRaises(Denied):
            engine.turn('Question')
        self.assertFalse(self.backend.calls)

    def test_revocation_during_model_call_blocks_delivery(self):
        engine = self.engine()
        self.backend.effect = lambda: self.policy.revoke('grant', self.fixture.grant,
                                                       self.fixture.manager_session, self.fixture.manager_key)
        with self.assertRaises(Denied):
            engine.turn('Question')

    def test_model_pin_and_remote_rejected(self):
        backend = Ollama('a'*64)
        for responses in [[{'models':[]}], [{'models':[{'name':MODEL,'digest':'b'*64}]}],
                          [{'models':[{'name':MODEL,'digest':'a'*64}]},{'remote_host':'cloud.invalid'}]]:
            with patch('jarvis.local_ai.local_request', side_effect=responses):
                with self.assertRaises(ValueError):
                    backend.verify()

    def test_no_tools_and_bounded_adapter_request(self):
        response = {'model':MODEL,'done':True,'done_reason':'stop','message':{'role':'assistant','content':'Hi'},
                    'prompt_eval_count':2,'eval_count':1}
        with patch.object(Ollama, 'verify'), patch('jarvis.local_ai.local_request', return_value=response) as call:
            result = Ollama('a'*64).generate('Hello','{}',100,10)
            payload = call.call_args.args[1]
            self.assertNotIn('tools', payload)
            self.assertEqual(payload['options']['num_predict'],100)
            self.assertFalse(payload['stream'])
            self.assertEqual(result['text'],'Hi')

    def test_internal_revision_never_becomes_model_evidence(self):
        response = {'model':MODEL,'done':True,'done_reason':'stop','message':{'role':'assistant','content':'Hi'},
                    'prompt_eval_count':2,'eval_count':1}
        with patch.object(Ollama,'verify'), patch('jarvis.local_ai.local_request',return_value=response) as call:
            Ollama('a'*64).generate('Hello',json.dumps({'context_revision':'PRIVATE_INTERNAL_DIGEST','synthetic_memory':[]}),100,10)
            self.assertNotIn('PRIVATE_INTERNAL_DIGEST',str(call.call_args.args[1]))

    def test_ordered_message_adapter_preserves_order_and_options(self):
        response = {'model':MODEL,'done':True,'done_reason':'stop','message':{'role':'assistant','content':'Hi'},
                    'prompt_eval_count':2,'eval_count':1}
        messages = ({'role':'system','content':'Core'}, {'role':'system','content':'Truth'},
                    {'role':'user','content':'Hello'})
        with patch.object(Ollama,'verify'), patch('jarvis.local_ai.local_request',return_value=response) as call:
            result=Ollama('a'*64).generate_messages(messages,max_tokens=100,timeout=10)
            payload=call.call_args.args[1]
            self.assertEqual(payload['messages'],list(messages))
            self.assertEqual(payload['model'],MODEL)
            self.assertEqual(payload['options'],{'temperature':0,'num_ctx':4096,'num_predict':100})
            self.assertFalse(payload['think'])
            self.assertEqual(result['text'],'Hi')

    def test_ordered_message_adapter_rejects_malformed_input(self):
        backend=Ollama('a'*64)
        with patch.object(Ollama,'verify'):
            for messages in [(), ({'role':'tool','content':'x'},), ({'role':'user','content':''},),
                             ({'role':'user','content':'x','extra':True},)]:
                with self.assertRaises(ValueError):backend.generate_messages(messages)


