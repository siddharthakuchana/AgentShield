"""Approval workflow service for AgentShield."""

import hmac
from datetime import datetime, timezone

from app.security.approval import (
    ApprovalRequest,
    ApprovalStatus,
    calculate_action_fingerprint,
)
from app.security.approval_store import ApprovalStore
from app.security.postgres_approval_store import PostgresApprovalStore
from app.security.audit import AuditEventType, AuditOutcome
from app.security.audit_service import audit_service


class ApprovalService:
    """Manage human approval requests."""

    def __init__(self, store: ApprovalStore | None = None):
        self.store = store or ApprovalStore()

    def create_request(
        self,
        tool_name: str,
        arguments: dict,
        agent_id: str,
    ) -> ApprovalRequest:
        """Create a pending approval request."""

        request = ApprovalRequest(
            tool_name=tool_name,
            arguments=arguments,
            agent_id=agent_id,
        )

        return self.store.create(request)

    def review_request(
        self,
        approval_id: str,
        approved: bool,
    ) -> ApprovalRequest:
        """Approve or reject a pending request."""

        request = self.store.get(approval_id)

        if request.status != ApprovalStatus.PENDING:
            raise ValueError(
                "Only pending approval requests can be reviewed."
            )

        request.status = (
            ApprovalStatus.APPROVED
            if approved
            else ApprovalStatus.REJECTED
        )

        request.reviewed_at = datetime.now(timezone.utc)

        # Persist the review decision.
        self.store.save(request)

        # Record the human approval decision in the audit log.
        audit_service.record_event(
            event_type=AuditEventType.APPROVAL,
            outcome=(
                AuditOutcome.APPROVED
                if approved
                else AuditOutcome.REJECTED
            ),
            agent_id=request.agent_id,
            tool_name=request.tool_name,
            arguments=request.arguments,
            reason=(
                "Approval request approved."
                if approved
                else "Approval request rejected."
            ),
            approval_id=request.approval_id,
        )

        return request

    def consume_approval(
        self,
        approval_id: str,
        tool_name: str,
        arguments: dict,
        agent_id: str,
    ) -> ApprovalRequest:
        """Verify and consume an approval for one exact action."""

        request = self.store.get(approval_id)

        if request.status != ApprovalStatus.APPROVED:
            raise PermissionError(
                "Approval is not approved or has already been used."
            )

        # Recalculate the fingerprint from the stored action.
        stored_fingerprint = calculate_action_fingerprint(
            tool_name=request.tool_name,
            arguments=request.arguments,
            agent_id=request.agent_id,
        )

        if not hmac.compare_digest(
            stored_fingerprint,
            request.action_fingerprint,
        ):
            raise PermissionError(
                "Stored approval action was modified."
            )

        # Calculate the fingerprint for the action being requested.
        requested_fingerprint = calculate_action_fingerprint(
            tool_name=tool_name,
            arguments=arguments,
            agent_id=agent_id,
        )

        if not hmac.compare_digest(
            requested_fingerprint,
            request.action_fingerprint,
        ):
            raise PermissionError(
                "Requested action does not match the approved action."
            )

        # Persist consumption after all checks pass.
        request.status = ApprovalStatus.CONSUMED
        self.store.save(request)

        return request


# Shared approval service used by the API and gateway.
# Default ApprovalService() instances remain in-memory for isolated tests.
approval_service = ApprovalService(
    store=PostgresApprovalStore()
)
