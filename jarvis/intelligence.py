"""Provider-independent conversation boundary; no live processor is enabled here.

Production adapters must supply route authorization both before processing and
before delivery. A memory retrieval permit alone is not processing permission.
"""
from dataclasses import dataclass
import time

from .contracts import canonical
from .errors import FoundationError
from .semantic_response_contract import OperationalContract, build_plan, render


def fail(code):
    raise FoundationError(code, {
        'intelligence_unavailable': 'No qualified intelligence route is configured.',
        'conversation_input': 'Conversation input exceeds the supported text contract.',
        'context_limit': 'Eligible context exceeds this request budget; nothing was sent.',
        'provider_failed': 'The intelligence provider failed; no retry was attempted.',
        'provider_output': 'The provider response was malformed or unsupported.',
        'generation_limit': 'Generation ended without a complete answer within the output limit.',
        'generation_timeout': 'The generation deadline elapsed; no answer was delivered.',
        'conversation_cancelled': 'Delivery cancelled; provider work may already have occurred.',
        'context_changed': 'Context changed during generation; the answer was withheld.',
    }[code])


@dataclass(frozen=True)
class Route:
    identity: str
    model: str
    processing: str
    qualified: bool = False


@dataclass(frozen=True)
class Limits:
    input_chars: int = 2000
    context_bytes: int = 8000
    output_chars: int = 4000
    output_tokens: int = 512
    deadline_seconds: int = 90


class Conversation:
    """One bounded turn, fresh context, no retained transcript or implicit fallback.

    backend.generate must implement a transport deadline and return normalized
    text/finish/input_tokens/output_tokens. It receives no tool definitions.
    authorize(stage, route, payload) must deny unless exact disclosure/delivery
    is permitted. Neither callback is exposed as a caller-controlled HTTP field.
    """
    def __init__(self, route, backend, context, authorize, limits=Limits(), clock=time.monotonic,
                 *, draft_content=False):
        self.route, self.backend = route, backend
        self.context, self.authorize = context, authorize
        self.limits, self.clock = limits, clock
        if type(draft_content) is not bool:
            raise TypeError('draft_content must be a trusted boolean')
        self.draft_content = draft_content

    def turn(self, prompt, cancelled=lambda: False):
        if self.route is None or not self.route.qualified or self.backend is None:
            fail('intelligence_unavailable')
        if (type(prompt) is not str or not prompt.strip() or len(prompt) > self.limits.input_chars
                or any(ord(c) < 32 and c not in '\n\t' for c in prompt)):
            fail('conversation_input')
        if cancelled():
            fail('conversation_cancelled')
        # Capture an immutable serialized snapshot; never retain old assistant text
        # that could reintroduce a corrected or excluded source on a later turn.
        context = canonical(self.context())
        if len(context.encode('utf-8')) > self.limits.context_bytes:
            fail('context_limit')
        payload = canonical({'prompt': prompt, 'context': context,
                             'max_output_tokens': self.limits.output_tokens})
        self.authorize('processing', self.route, payload)
        if cancelled():
            fail('conversation_cancelled')
        started = self.clock()
        try:
            result = self.backend.generate(prompt=prompt, context=context,
                                           max_tokens=self.limits.output_tokens,
                                           timeout=self.limits.deadline_seconds)
        except TimeoutError:
            fail('generation_timeout')
        except Exception:
            fail('provider_failed')
        if cancelled():
            fail('conversation_cancelled')
        if self.clock() - started >= self.limits.deadline_seconds:
            fail('generation_timeout')
        if (type(result) is not dict or set(result) != {'text', 'finish', 'input_tokens', 'output_tokens'}
                or type(result.get('text')) is not str or not result['text'].strip()
                or any(ord(c) < 32 and c not in '\n\t\r' for c in result['text'])
                or any(type(result.get(n)) is not int or result[n] < 0 for n in ('input_tokens', 'output_tokens'))):
            fail('provider_output')
        if (result['finish'] != 'stop' or len(result['text']) > self.limits.output_chars
                or result['output_tokens'] > self.limits.output_tokens):
            fail('generation_limit')
        # Retrieval rechecks current policy, consent, versions and source exclusion.
        if canonical(self.context()) != context:
            fail('context_changed')
        # Validate before delivery authorization and before any caller saves history.
        # The provider receives no tools and cannot supply trusted facts or receipts.
        rendered = None if self.draft_content else render(build_plan(OperationalContract()), result['text'])
        if rendered is not None:
            result = {**result, 'text': rendered.text}
        self.authorize('delivery', self.route, canonical({'request': payload, 'response': result}))
        if cancelled():
            fail('conversation_cancelled')
        return {'answer': result['text'], 'route': self.route.identity, 'model': self.route.model,
                'usage': {'input_tokens': result['input_tokens'], 'output_tokens': result['output_tokens']},
                'history': 'No previous transcript included; only current eligible context.',
                'tools_executed': False, 'automatic_retry': False,
                'semantic_response': rendered.metadata() if rendered is not None else {
                    'version': 1, 'state': 'NONE', 'validation': 'NOT_APPLICABLE',
                    'reason': 'untrusted_document_content', 'fallback_used': False, 'receipt_refs': []}}
