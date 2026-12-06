"""PostgreSQL-backed audit event store for AgentShield."""

from sqlalchemy.orm import sessionmaker

from app.core.database import SessionLocal
from app.models.audit_event import AuditEventRecord
from app.security.audit import (
    AuditEvent,
    AuditEventType,
    AuditOutcome,
)


class AuditStore:
    """Store and retrieve audit events from PostgreSQL."""

    def __init__(
        self,
        session_factory: sessionmaker = SessionLocal,
    ):
        self.session_factory = session_factory

    @staticmethod
    def _to_event(record: AuditEventRecord) -> AuditEvent:
        """Convert a database record into an audit event."""

        return AuditEvent(
            event_id=record.event_id,
            timestamp=record.timestamp,
            event_type=AuditEventType(record.event_type),
            outcome=AuditOutcome(record.outcome),
            agent_id=record.agent_id,
            tool_name=record.tool_name,
            arguments=record.arguments or {},
            reason=record.reason or "",
            approval_id=record.approval_id,
            execution_result=record.execution_result,
        )

    def record(self, event: AuditEvent) -> AuditEvent:
        """Persist one audit event."""

        db = self.session_factory()

        try:
            record = AuditEventRecord(
                event_id=event.event_id,
                timestamp=event.timestamp,
                event_type=event.event_type.value,
                outcome=event.outcome.value,
                agent_id=event.agent_id,
                tool_name=event.tool_name,
                arguments=event.arguments,
                reason=event.reason,
                approval_id=event.approval_id,
                execution_result=event.execution_result,
            )

            db.add(record)
            db.commit()

            return event

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def list_events(self) -> list[AuditEvent]:
        """Return all audit events in chronological order."""

        db = self.session_factory()

        try:
            records = (
                db.query(AuditEventRecord)
                .order_by(AuditEventRecord.timestamp.asc())
                .all()
            )

            return [self._to_event(record) for record in records]

        finally:
            db.close()

    def get_event(self, event_id: str) -> AuditEvent:
        """Retrieve one audit event by its ID."""

        db = self.session_factory()

        try:
            record = db.get(AuditEventRecord, event_id)

            if record is None:
                raise ValueError("Audit event not found.")

            return self._to_event(record)

        finally:
            db.close()