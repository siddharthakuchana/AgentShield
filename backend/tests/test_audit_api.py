
"""Tests for the AgentShield audit API."""

from fastapi.testclient import TestClient

import pytest

from app.main import app
from app.security.audit import AuditEventType, AuditOutcome
from app.security.audit_service import audit_service

from app.security.permissions import Role
from app.security.gateway import EnforcementGateway
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)

from app.security.approval_service import ApprovalService
from app.security.approval_store import ApprovalStore

client = TestClient(app)


def test_list_audit_events():
    """Audit API should return a list of events."""

    response = client.get("/api/v1/audit/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_existing_audit_event():
    """Audit API should return an event by its ID."""

    event = audit_service.record_event(
        event_type=AuditEventType.AUTHORIZATION,
        outcome=AuditOutcome.ALLOWED,
        agent_id="test_agent",
        tool_name="get_system_status",
        reason="Test audit event",
    )

    response = client.get(
        f"/api/v1/audit/{event.event_id}"
    )

    assert response.status_code == 200
    assert response.json()["event_id"] == event.event_id
    assert response.json()["agent_id"] == "test_agent"


def test_get_missing_audit_event_returns_404():
    """Unknown audit event IDs should return 404."""

    response = client.get(
        "/api/v1/audit/nonexistent-event-id"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Audit event not found."


def test_successful_gateway_execution_records_audit_events():
    """Successful execution should record authorization and result."""

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Audit consistency test",
    )

    result = gateway.execute(
        tool_name="get_system_status",
        arguments={},
        role=Role.ADMIN,
        agent_id="status_agent",
        provenance=provenance,
    )

    assert result is not None

    events = audit_service.store.list_events()

    matching_events = [
        event
        for event in events
        if event.agent_id == "status_agent"
        and event.tool_name == "get_system_status"
        and event.reason != "Test audit event"
    ]

    assert any(
        event.event_type == AuditEventType.AUTHORIZATION
        and event.outcome == AuditOutcome.ALLOWED
        for event in matching_events
    )

    assert any(
        event.event_type == AuditEventType.EXECUTION_RESULT
        and event.outcome == AuditOutcome.SUCCESS
        for event in matching_events
    )

def test_blocked_action_records_denial_and_blocked_events():
    """Unauthorized tool execution should be recorded as blocked."""

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Audit blocked-action test",
    )

    with pytest.raises(PermissionError):
        gateway.execute(
            tool_name="get_system_status",
            arguments={},
            role=Role.CALCULATOR,
            agent_id="blocked_audit_test_agent",
            provenance=provenance,
        )

    events = audit_service.store.list_events()

    matching_events = [
        event
        for event in events
        if event.agent_id == "blocked_audit_test_agent"
    ]

    assert any(
        event.event_type == AuditEventType.AUTHORIZATION
        and event.outcome == AuditOutcome.DENIED
        for event in matching_events
    )

    assert any(
        event.event_type == AuditEventType.ACTION_BLOCKED
        and event.outcome == AuditOutcome.DENIED
        for event in matching_events
    )


def test_approval_decisions_are_recorded_in_audit_log():
    """Approved and rejected requests should be audited."""

    service = ApprovalService(store=ApprovalStore())

    approved_request = service.create_request(
        tool_name="calculate_sum",
        arguments={"a": 10, "b": 20},
        agent_id="approval_audit_test_agent",
    )

    service.review_request(
        approval_id=approved_request.approval_id,
        approved=True,
    )

    rejected_request = service.create_request(
        tool_name="calculate_sum",
        arguments={"a": 30, "b": 40},
        agent_id="approval_audit_test_agent",
    )

    service.review_request(
        approval_id=rejected_request.approval_id,
        approved=False,
    )

    events = audit_service.store.list_events()

    approved_event = next(
        event
        for event in events
        if event.approval_id == approved_request.approval_id
    )

    rejected_event = next(
        event
        for event in events
        if event.approval_id == rejected_request.approval_id
    )

    assert approved_event.event_type == AuditEventType.APPROVAL
    assert approved_event.outcome == AuditOutcome.APPROVED

    assert rejected_event.event_type == AuditEventType.APPROVAL
    assert rejected_event.outcome == AuditOutcome.REJECTED
