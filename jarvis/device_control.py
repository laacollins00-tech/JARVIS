from __future__ import annotations

from time import time

from .device_authority import DeviceAuthorityClassifier
from .device_effects import DeviceEffect, DeviceEffectKind, sanitized_mapping
from .device_receipts import DeviceReceipt, DeviceReceiptState, DeviceReceiptStore


class DeviceAuthorizationError(PermissionError):
    pass


class GovernedDeviceControl:
    """Governed dispatcher. Existing JARVIS policy supplies its authorizer."""

    def __init__(self, device_service, classifier=None, authorizer=None, receipts=None, stop_requested=None, discard_authorization=None):
        self.devices = device_service
        self.classifier = classifier or DeviceAuthorityClassifier()
        self.authorizer = authorizer
        self.receipts = receipts or DeviceReceiptStore()
        self.stop_requested = stop_requested or (lambda: False)
        self.discard_authorization = discard_authorization or (lambda value: None)

    def execute(self, effect, authorization=None):
        if not isinstance(effect, DeviceEffect):
            raise TypeError("DeviceEffect required")
        if self.stop_requested():
            raise RuntimeError("persistent Stop active")
        decision = self.classifier.classify(effect)
        if not decision.allowed:
            raise DeviceAuthorizationError(decision.reason)
        if effect.kind == DeviceEffectKind.READ_STATE:
            return self.devices.read(effect.device_id, effect.capability, effect.parameters)
        self.devices.preflight(effect.device_id, effect.capability, write=True)
        dispatch_authorization = self.authorizer(effect, decision, authorization) if self.authorizer else None
        if not dispatch_authorization:
            raise DeviceAuthorizationError("device effect not authorized")
        receipt = self.receipts.add(
            DeviceReceipt(
                effect.device_id,
                effect.capability,
                effect.id,
                DeviceReceiptState.REQUESTED,
                requested_parameters=dict(effect.parameters),
            )
        )
        try:
            result = self.devices.execute(
                effect.device_id,
                effect.capability,
                effect.parameters,
                authorization=dispatch_authorization,
            )
            receipt.provider_receipt = sanitized_mapping(result if isinstance(result, dict) else {"result": result})
            receipt.updated_at = time()
            return {"result": result, "receipt": receipt}
        except Exception as error:
            self.discard_authorization(dispatch_authorization)
            receipt.state = DeviceReceiptState.UNCERTAIN
            receipt.error = type(error).__name__
            receipt.updated_at = time()
            raise
