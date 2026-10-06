from dataclasses import replace
import unittest

from jarvis.errors import FoundationError
from jarvis.intelligence import Conversation, Route, Limits


class Backend:
    def __init__(self):
        self.calls = []
        self.result = dict(text='Synthetic test answer', finish='stop', input_tokens=10, output_tokens=4)
        self.effect = lambda: None

    def generate(self, **kwargs):
        self.calls.append(kwargs)
        self.effect()
        return self.result


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.backend = Backend()
        self.records = [{'id': 'test', 'version': 1, 'content': 'Amber'}]
        self.permissions = []
        self.engine = Conversation(Route('test-only', 'fake-for-tests', 'test-only', True),
                                   self.backend, lambda: self.records,
                                   lambda *args: self.permissions.append(args))

    def denied(self, code, prompt='Question'):
        with self.assertRaises(FoundationError) as caught:
            self.engine.turn(prompt)
        self.assertEqual(caught.exception.code, code)

    def test_no_qualified_route_no_processing(self):
        self.engine.route = replace(self.engine.route, qualified=False)
        self.denied('intelligence_unavailable')
        self.assertEqual(self.backend.calls, [])

    def test_input_bounds_before_provider(self):
        for prompt in ['', ' '*5, 'a'*2001, None, 'hello\x00']:
            self.denied('conversation_input', prompt)
        self.assertFalse(self.backend.calls)

    def test_context_budget_no_silent_truncation(self):
        self.records[0]['content'] = 'x'*8001
        self.denied('context_limit')
        self.assertFalse(self.backend.calls)

    def test_processing_denial_prevents_disclosure(self):
        def deny(*args):
            raise FoundationError('denied', 'Not permitted')
        self.engine.authorize = deny
        self.denied('denied')
        self.assertFalse(self.backend.calls)

    def test_output_permission_separate_from_processing(self):
        def authorize(stage, *args):
            if stage == 'delivery':
                raise FoundationError('denied', 'Output denied')
        self.engine.authorize = authorize
        self.denied('denied')
        self.assertEqual(len(self.backend.calls), 1)

    def test_correction_during_generation_withholds_answer(self):
        self.backend.effect = lambda: self.records[0].update(version=2, content='Indigo')
        self.denied('context_changed')
        self.assertEqual(len(self.permissions), 1)

    def test_exclusion_during_generation_withholds_answer(self):
        self.backend.effect = self.records.clear
        self.denied('context_changed')

    def test_provider_failure_sanitized_no_retry(self):
        def crash():
            raise OSError('secret provider details')
        self.backend.effect = crash
        self.denied('provider_failed')
        self.assertEqual(len(self.backend.calls), 1)

    def test_malformed_output(self):
        for result in [None, {}, {'text': 'bad'}, dict(text='ok', finish='stop', input_tokens=True, output_tokens=1)]:
            self.backend.result = result
            self.denied('provider_output')

    def test_output_limit_and_incomplete_generation(self):
        for change in [dict(finish='length'), dict(text='x'*4001), dict(output_tokens=513)]:
            self.backend.result = dict(text='answer', finish='stop', input_tokens=1, output_tokens=2, **{})
            self.backend.result.update(change)
            self.denied('generation_limit')

    def test_timeout_withholds_output(self):
        clock = iter([0, 91])
        self.engine.clock = lambda: next(clock)
        self.denied('generation_timeout')

    def test_cancel_after_provider_does_not_deliver(self):
        cancelled = [False]
        self.backend.effect = lambda: cancelled.__setitem__(0, True)
        with self.assertRaises(FoundationError) as caught:
            self.engine.turn('Question', lambda: cancelled[0])
        self.assertEqual(caught.exception.code, 'conversation_cancelled')
        self.assertEqual(len(self.permissions), 1)

    def test_fresh_context_without_previous_answer(self):
        result = self.engine.turn('First question')
        self.assertFalse(result['tools_executed'])
        self.records[0].update(version=2, content='Indigo')
        self.engine.turn('Second question')
        self.assertNotIn('Amber', self.backend.calls[-1]['context'])
        self.assertNotIn('Synthetic test answer', self.backend.calls[-1]['context'])
        self.assertEqual([x[0] for x in self.permissions], ['processing','delivery']*2)


if __name__ == '__main__':
    unittest.main()
