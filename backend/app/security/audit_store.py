
"""In-memory audit event store for AgentShield."""

from app.security.audit import AuditEvent


class AuditStore:
    """Store and retrieve audit events."""

    def __init__(self):
        self._events: list[AuditEvent] = []

    def record(self, event: AuditEvent) -> AuditEvent:
        """Record an audit event."""
        self._events.append(event)
        return event

    def list_events(self) -> list[AuditEvent]:
        """Return all recorded events."""
        return list(self._events)

    def get_event(self, event_id: str) -> AuditEvent:
        """Retrieve one event by its ID."""
        for event in self._events:
            if event.event_id == event_id:
                return event

        raise ValueError("Audit event not found.")
