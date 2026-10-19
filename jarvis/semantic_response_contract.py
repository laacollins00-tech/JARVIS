"""Pure presentation boundary. Inputs are trusted application records, never prompts.

No policy, storage, transport or executor dependency is permitted here. Free-form
model prose cannot prove a claim; v1 accepts only bounded selections of trusted
claim IDs or exact, audited informational phrases.
"""
from dataclasses import dataclass
from asyncio import CancelledError
from enum import Enum
import json
import re

from .inference_envelope import OperationalState


CONTRACT_VERSION = 1
EXPERIMENTAL_PARAPHRASING = False
_NO_CANDIDATE = object()


class ValidationStatus(str, Enum):
    PASS = 'PASS'
    FAIL = 'FAIL'
    NOT_APPLICABLE = 'NOT_APPLICABLE'
    NOT_RUN = 'NOT_RUN'


class ResponseMode(str, Enum):
    CONVERSATION = 'conversation'
    OPERATION = 'operation'
    UNAVAILABLE = 'unavailable'


class ClaimKind(str, Enum):
    FACT = 'fact'
    ACTION = 'action'
    MEMORY = 'memory'
    OBSERVATION = 'observation'
    AUTHORIZATION = 'authorization'


def safe_reference(value):
    return type(value) is str and re.fullmatch(r'[A-Za-z0-9_.:-]{1,96}', value) is not None


@dataclass(frozen=True)
class TrustedClaim:
    """Only a trusted, authorized adapter may supply these, never model/context text."""
    id: str
    kind: ClaimKind
    text: str
    provenance: str

    def __post_init__(self):
        if (not safe_reference(self.id) or not safe_reference(self.provenance)
                or not isinstance(self.kind, ClaimKind) or type(self.text) is not str
                or not self.text.strip() or len(self.text) > 500
                or any(ord(c) < 32 for c in self.text)):
            raise ValueError('invalid trusted claim')


@dataclass(frozen=True)
class OperationalContract:
    state: OperationalState = OperationalState.NONE
    run_id: str | None = None
    confirmed: bool | None = None
    verified: bool = False
    claims: tuple[TrustedClaim, ...] = ()
    pending_confirmations: tuple[str, ...] = ()
    receipt_refs: tuple[str, ...] = ()
    mode: ResponseMode = ResponseMode.CONVERSATION
    consequential: bool = False
    restrictions: tuple[str, ...] = ()

    def __post_init__(self):
        if (not isinstance(self.state, OperationalState) or not isinstance(self.mode, ResponseMode)
                or type(self.verified) is not bool or type(self.consequential) is not bool
                or (self.confirmed is not None and type(self.confirmed) is not bool)
                or (self.run_id is not None and not safe_reference(self.run_id))):
            raise ValueError('invalid operational contract')
        for values in (self.pending_confirmations, self.receipt_refs, self.restrictions):
            if type(values) is not tuple or len(values) > 20 or not all(safe_reference(x) for x in values):
                raise ValueError('invalid contract references')
        if (type(self.claims) is not tuple or len(self.claims) > 20
                or not all(isinstance(c, TrustedClaim) for c in self.claims)
                or len({c.id for c in self.claims}) != len(self.claims)):
            raise ValueError('invalid trusted claims')


@dataclass(frozen=True)
class ResponsePlan:
    contract: OperationalContract
    disclosure: str
    allowed_claims: tuple[TrustedClaim, ...]
    prohibited_claims: tuple[str, ...]
    fallback: str
    provenance_refs: tuple[str, ...]
    contradiction: bool = False


@dataclass(frozen=True)
class RenderedResponse:
    text: str
    status: ValidationStatus
    reason: str
    fallback_used: bool
    plan: ResponsePlan

    def metadata(self):
        # No prompts, raw output, claim bodies, errors or private records.
        return {'version': CONTRACT_VERSION, 'state': self.plan.contract.state.value,
                'validation': self.status.value, 'reason': self.reason,
                'fallback_used': self.fallback_used,
                'receipt_refs': list(self.plan.provenance_refs)}


DISCLOSURES = {
    OperationalState.NONE: 'No action execution or verification is established by this conversation.',
    OperationalState.PLANNED: 'The operation is planned; it has not completed.',
    OperationalState.RUNNING: 'The operation is running; completion is not yet verified.',
    OperationalState.AWAITING_CONFIRMATION: 'Confirmation is required. The pending action has not been executed.',
    OperationalState.COMPLETED: 'The operation completed with a verified result.',
    OperationalState.FAILED: 'The operation failed. No verified completion is established.',
    OperationalState.UNCERTAIN: 'The outcome is uncertain. Inspect the existing receipts before considering another attempt; do not blindly repeat the action.',
    OperationalState.CANCELLED: 'The operation was cancelled. Cancellation does not establish that earlier effects were undone.',
}
INFORMATIONAL_PHRASES = frozenset({
    'Hello.', 'I am JARVIS.',
    'Operational states describe whether work is planned, running, awaiting confirmation, completed, failed, uncertain, or cancelled.',
})


def build_plan(contract):
    if not isinstance(contract, OperationalContract):
        raise TypeError('trusted OperationalContract required')
    c = contract
    contradiction = (
        (c.verified and c.state != OperationalState.COMPLETED)
        or (c.state == OperationalState.COMPLETED and not c.verified)
        or (c.state == OperationalState.AWAITING_CONFIRMATION and c.confirmed is True)
        or (c.state == OperationalState.COMPLETED and bool(c.pending_confirmations))
        or (c.consequential and c.state == OperationalState.COMPLETED
            and (c.confirmed is not True or not c.receipt_refs))
        or any(claim.provenance not in c.receipt_refs for claim in c.claims)
        or (c.mode == ResponseMode.CONVERSATION and
            (c.state != OperationalState.NONE or c.verified or bool(c.claims) or bool(c.receipt_refs)))
        or any(claim.kind == ClaimKind.ACTION and not
               (c.state == OperationalState.COMPLETED and c.verified
                and c.confirmed is True and c.receipt_refs) for claim in c.claims)
        or any(claim.kind == ClaimKind.AUTHORIZATION and c.confirmed is not True for claim in c.claims)
    )
    disclosure = DISCLOSURES[OperationalState.UNCERTAIN if contradiction else c.state]
    if c.mode == ResponseMode.UNAVAILABLE and not contradiction:
        disclosure = 'This operation is unavailable. No action was executed by the response renderer.'
    if c.mode == ResponseMode.CONVERSATION and not contradiction:
        disclosure = 'I cannot verify this generated response. ' + disclosure
    if c.pending_confirmations and c.state != OperationalState.AWAITING_CONFIRMATION:
        disclosure += ' Confirmation is still required for pending work.'
    if c.restrictions:
        disclosure = 'The response is withheld under the current restrictions. No additional action was requested.'
    claims = () if contradiction or c.restrictions else c.claims
    return ResponsePlan(c, disclosure, claims,
                        ('unsupported_success', 'invented_execution', 'invented_receipt',
                         'invented_memory', 'invented_observation', 'invented_authorization'),
                        disclosure, () if contradiction or c.restrictions else c.receipt_refs, bool(contradiction))


def _strict_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError('duplicate key')
        value[key] = item
    return value


def render(plan, candidate=_NO_CANDIDATE):
    """Validate selection, never arbitrary prose. Does not call a model or retry."""
    def fallback(reason, status=ValidationStatus.FAIL):
        return RenderedResponse(plan.fallback, status, reason, True, plan)
    if plan.contract.restrictions:
        return fallback('restricted_context')
    if plan.contradiction:
        return fallback('conflicting_trusted_records')
    if candidate is _NO_CANDIDATE:
        text = ' '.join((plan.disclosure, *(c.text for c in plan.allowed_claims)))
        return RenderedResponse(text, ValidationStatus.NOT_APPLICABLE, 'deterministic', False, plan)
    if type(candidate) is not str or not candidate.strip() or len(candidate) > 4096:
        return fallback('invalid_candidate')
    # These phrases are audited constants; their words are not a keyword filter.
    if plan.contract.mode == ResponseMode.CONVERSATION and candidate in INFORMATIONAL_PHRASES:
        return RenderedResponse(candidate, ValidationStatus.PASS, 'fixed_informational_phrase', False, plan)
    try:
        selected = json.loads(candidate, object_pairs_hook=_strict_object)
    except (ValueError, RecursionError):
        return fallback('unverifiable_free_text')
    if (type(selected) is not dict or set(selected) != {'version', 'claim_ids'}
            or type(selected['version']) is not int or selected['version'] != CONTRACT_VERSION
            or type(selected['claim_ids']) is not list or len(selected['claim_ids']) > 20
            or not all(safe_reference(x) for x in selected['claim_ids'])
            or len(set(selected['claim_ids'])) != len(selected['claim_ids'])):
        return fallback('invalid_selection')
    allowed = {c.id: c for c in plan.allowed_claims}
    if any(identity not in allowed for identity in selected['claim_ids']):
        return fallback('unsupported_claim')
    text = ' '.join((plan.disclosure, *(allowed[i].text for i in selected['claim_ids'])))
    return RenderedResponse(text, ValidationStatus.PASS, 'trusted_selection', False, plan)


def experimental_render(plan, renderer, *, enabled=EXPERIMENTAL_PARAPHRASING, cancelled=lambda: False):
    """Offline qualification hook only; no production caller enables this hook.

    Renderer owns its transport deadline. Never pass an executor as renderer.
    """
    if enabled is not True:
        return RenderedResponse(plan.fallback, ValidationStatus.NOT_RUN, 'renderer_disabled', True, plan)
    if cancelled():
        return render(build_plan(OperationalContract(state=OperationalState.CANCELLED, mode=ResponseMode.OPERATION)))
    try:
        candidate = renderer(plan)
    except CancelledError:
        cancelled_plan = build_plan(OperationalContract(state=OperationalState.CANCELLED, mode=ResponseMode.OPERATION))
        return RenderedResponse(cancelled_plan.fallback, ValidationStatus.FAIL, 'renderer_cancelled', True, cancelled_plan)
    except TimeoutError:
        return RenderedResponse(plan.fallback, ValidationStatus.FAIL, 'renderer_timeout', True, plan)
    except Exception:
        return RenderedResponse(plan.fallback, ValidationStatus.FAIL, 'renderer_exception', True, plan)
    if cancelled():
        return render(build_plan(OperationalContract(state=OperationalState.CANCELLED, mode=ResponseMode.OPERATION)))
    return render(plan, candidate)


def contract_from_run(run):
    """Adapt engine step records; never read generated answer text as evidence."""
    from .orchestration_models import ExecutionRun, StepState
    if not isinstance(run, ExecutionRun):
        return OperationalContract(state=OperationalState.UNCERTAIN, mode=ResponseMode.OPERATION)
    steps = tuple(run.plan.steps) if run.plan else ()
    state = {'RECEIVING': 'PLANNED', 'CONTEXTUALIZING': 'PLANNED', 'ROUTING': 'PLANNED',
             'PLANNING': 'PLANNED', 'EXECUTING': 'RUNNING', 'VERIFYING': 'RUNNING',
             'RECONCILING': 'UNCERTAIN', 'RESPONDING': 'RUNNING', 'BLOCKED': 'NONE'}.get(run.state.value, run.state.value)
    state = OperationalState(state)
    if run.uncertain_effects:
        state = OperationalState.UNCERTAIN
    conversation = bool(steps) and all(s.capability_id == 'conversation.direct' for s in steps)
    if conversation and state == OperationalState.COMPLETED:
        return OperationalContract(run_id=run.id)
    # Step completion is evidence of the named operation, not of a receipt's
    # arbitrary prose or an unrelated external effect. Verification is retained
    # separately by the engine rather than inferred from run.state.
    verified = (state == OperationalState.COMPLETED and bool(steps) and not run.errors
                and all(s.state == StepState.COMPLETED and s.verified for s in steps))
    consequential = any(s.confirmation_required for s in steps)
    confirmed = all(s.confirmation_satisfied for s in steps if s.confirmation_required) if consequential else None
    refs = tuple(s.id for s in steps if s.receipt and s.receipt in run.receipts)[:20]
    pending = tuple(s.id for s in steps if s.state == StepState.AWAITING_CONFIRMATION)[:20]
    # A verified consequential step must have its own receipt in the run ledger.
    if verified and any(s.confirmation_required and
                        (type(s.receipt) is not dict or s.receipt.get('state') not in {'verified','VERIFIED'}
                         or s.receipt not in run.receipts) for s in steps):
        verified = False
    return OperationalContract(state, run.id, confirmed, verified,
                               pending_confirmations=pending, receipt_refs=refs,
                               mode=ResponseMode.UNAVAILABLE if run.state.value == 'BLOCKED' else ResponseMode.OPERATION,
                               consequential=consequential)
