from __future__ import annotations

from time import time

from .device_effects import sanitized_mapping
from .device_receipts import DeviceReceiptState


class DeviceReconciler:
    """Verifies effects by authoritative provider readback. Never retries."""

    def __init__(self, device_service):
        self.devices = device_service

    def reconcile(self, receipt, expected=None):
        try:
            observed = self.devices.read(receipt.device_id, "state", {})
        except Exception as error:
            receipt.state = DeviceReceiptState.UNCERTAIN
            receipt.error = type(error).__name__
            receipt.updated_at = time()
            return receipt
        receipt.observed_state = sanitized_mapping(observed or {})
        receipt.updated_at = time()
        if expected is None:
            receipt.state = DeviceReceiptState.VERIFIED
        else:
            receipt.state = (
                DeviceReceiptState.VERIFIED
                if all(receipt.observed_state.get(key) == value for key, value in expected.items())
                else DeviceReceiptState.FAILED
            )
        return receipt
