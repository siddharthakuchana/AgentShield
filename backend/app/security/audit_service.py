
"""Audit service for AgentShield."""

from app.security.audit import (
    AuditEvent,
    AuditEventType,
    AuditOutcome,
)
from app.security.audit_store import AuditStore


class AuditService:
    """Create and retrieve audit events."""

    def __init__(self, store: AuditStore | None = None):
        self.store = store or AuditStore()

    def record_event(
        self,
        event_type: AuditEventType,
        outcome: AuditOutcome,
        agent_id: str,
        tool_name: str,
        arguments: dict | None = None,
        reason: str = "",
        approval_id: str | None = None,
        execution_result: str | None = None,
    ) -> AuditEvent:
        """Create and store one audit event."""

        event = AuditEvent(
            event_type=event_type,
            outcome=outcome,
            agent_id=agent_id,
            tool_name=tool_name,
            arguments=arguments or {},
            reason=reason,
            approval_id=approval_id,
            execution_result=execution_result,
        )

        return self.store.record(event)


# Shared audit service for the application.
audit_service = AuditService()
