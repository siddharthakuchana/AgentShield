"""PostgreSQL-backed approval request store for AgentShield."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.models.approval_request import ApprovalRequestRecord
from app.security.approval import ApprovalRequest, ApprovalStatus


class PostgresApprovalStore:
    """Persist approval requests in PostgreSQL."""

    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    @staticmethod
    def _to_request(record: ApprovalRequestRecord) -> ApprovalRequest:
        """Convert a database record into an approval request."""

        return ApprovalRequest(
            approval_id=record.approval_id,
            tool_name=record.tool_name,
            arguments=record.arguments,
            agent_id=record.agent_id,
            action_fingerprint=record.action_fingerprint,
            status=ApprovalStatus(record.status),
            created_at=record.created_at,
            reviewed_at=record.reviewed_at,
        )

    def create(self, request: ApprovalRequest) -> ApprovalRequest:
        """Save a new approval request."""

        with self.session_factory() as session:
            record = ApprovalRequestRecord(
                approval_id=request.approval_id,
                tool_name=request.tool_name,
                arguments=request.arguments,
                agent_id=request.agent_id,
                action_fingerprint=request.action_fingerprint,
                status=request.status.value,
                created_at=request.created_at,
                reviewed_at=request.reviewed_at,
            )

            session.add(record)

            try:
                session.commit()
            except IntegrityError as exc:
                session.rollback()
                raise ValueError(
                    "Approval request already exists."
                ) from exc

        return request

    def get(self, approval_id: str) -> ApprovalRequest:
        """Retrieve an approval request by ID."""

        with self.session_factory() as session:
            record = session.get(
                ApprovalRequestRecord,
                approval_id,
            )

            if record is None:
                raise ValueError("Approval request not found.")

            return self._to_request(record)

    def list_requests(self) -> list[ApprovalRequest]:
        """Return all approval requests."""

        with self.session_factory() as session:
            statement = select(
                ApprovalRequestRecord
            ).order_by(
                ApprovalRequestRecord.created_at.asc()
            )

            records = session.scalars(statement).all()

            return [
                self._to_request(record)
                for record in records
            ]

    def save(self, request: ApprovalRequest) -> ApprovalRequest:
        """Persist changes to an existing approval request."""

        with self.session_factory() as session:
            record = session.get(
                ApprovalRequestRecord,
                request.approval_id,
            )

            if record is None:
                raise ValueError("Approval request not found.")

            record.status = request.status.value
            record.reviewed_at = request.reviewed_at

            session.commit()

        return request
