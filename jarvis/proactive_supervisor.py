from __future__ import annotations

from time import time

from .proactive_models import ProactiveItem, ProactiveKind, ProactiveState


class ProactiveSupervisor:
    """Surfaces observed facts; never authorizes or executes capabilities."""

    EVENT_MAP = {
        "run.completed": (ProactiveKind.WORKFLOW, 0.2, 0.6, False),
        "run.failed": (ProactiveKind.FAILED_RUN, 0.65, 0.75, False),
        "run.uncertain": (ProactiveKind.FAILED_RUN, 0.9, 0.9, True),
        "confirmation.required": (ProactiveKind.PENDING_CONFIRMATION, 0.75, 0.9, True),
        "workflow.paused": (ProactiveKind.WORKFLOW, 0.65, 0.75, True),
        "scheduled.due": (ProactiveKind.SCHEDULED, 0.2, 0.55, False),
        "scheduled.completed": (ProactiveKind.SCHEDULED, 0.2, 0.6, False),
        "scheduled.failed": (ProactiveKind.SCHEDULED, 0.7, 0.8, False),
        "scheduled.missed": (ProactiveKind.SCHEDULED, 0.7, 0.8, False),
        "project.deadline": (ProactiveKind.PROJECT, 0.6, 0.75, False),
        "project.state_changed": (ProactiveKind.PROJECT, 0.3, 0.6, False),
        "monitor.completed": (ProactiveKind.MONITOR, 0.2, 0.6, False),
        "monitor.failed": (ProactiveKind.MONITOR, 0.65, 0.75, False),
    }

    def __init__(self, attention_policy, queue, notifications, event_bus=None):
        self.attention = attention_policy
        self.queue = queue
        self.notifications = notifications
        self.events = event_bus

    def consider(self, item):
        if not isinstance(item, ProactiveItem):
            raise TypeError("ProactiveItem required")
        if item.expires_at is not None and item.expires_at <= time():
            item.state = ProactiveState.EXPIRED
            return {"surface": False, "reason": "expired"}
        event_type = item.metadata.get("event_type", "proactive")
        uncertain = event_type == "run.uncertain" or bool(item.metadata.get("uncertain"))
        state = item.metadata.get("state")
        level = self.attention.classify(event_type, state=state, requires_user=item.requires_user, uncertain=uncertain)
        surface = item.relevance >= 0.55 or item.urgency >= 0.7 or item.requires_user
        if not surface:
            item.state = ProactiveState.SUPPRESSED
            return {"surface": False, "level": level.name}
        self.queue.add(item)
        result = self.notifications.notify(item)
        item.state = ProactiveState.SURFACED if result.get("state") != "unavailable" else ProactiveState.QUEUED
        if self.events:
            self.events.emit(
                "proactive.surfaced",
                "proactive",
                run_id=item.run_id,
                endpoint_id=result.get("endpoint_id") or item.endpoint_id or "desktop-main",
                payload={"item_id": item.id, "kind": item.kind.value},
            )
        return {"surface": True, "level": level.name, "notification": result}

    def observe_event(self, event):
        mapping = self.EVENT_MAP.get(getattr(event, "type", None))
        if mapping is None:
            return None
        kind, urgency, relevance, requires_user = mapping
        payload = dict(getattr(event, "payload", None) or {})
        event_type = event.type
        subject = getattr(event, "subject", None) or payload.get("subject") or event_type.replace(".", " ")
        summary = payload.get("summary") or subject
        metadata = {"event_type": event_type, "state": getattr(event, "state", None)}
        if payload.get("execution_run_id"):
            metadata["result_id"] = payload["execution_run_id"]
        if event_type == "run.uncertain":
            metadata["uncertain"] = True
        item = ProactiveItem(
            kind,
            str(subject)[:200],
            str(summary)[:1000],
            getattr(event, "id"),
            urgency=urgency,
            relevance=relevance,
            requires_user=requires_user,
            endpoint_id=getattr(event, "endpoint_id", None),
            run_id=getattr(event, "run_id", None),
            project_id=payload.get("project_id"),
            metadata=metadata,
        )
        return self.consider(item)
