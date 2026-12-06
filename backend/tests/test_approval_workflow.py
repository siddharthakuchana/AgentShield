
"""Tests for AgentShield's human approval workflow."""

import pytest

from app.security.approval import ApprovalStatus
from app.security.approval_service import ApprovalService
from app.security.approval_store import ApprovalStore

from app.security.gateway import EnforcementGateway
from app.security.permissions import Role
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)
from app.security.risk import RiskAssessment, RiskFactors, RiskLevel

from app.security.approval_service import approval_service


def test_approval_request_starts_pending():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    assert request.status == ApprovalStatus.PENDING
    assert request.tool_name == "get_system_status"
    assert request.arguments == {}
    assert request.agent_id == "status_agent"
    assert request.action_fingerprint


def test_approval_request_can_be_approved():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    reviewed = service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    assert reviewed.status == ApprovalStatus.APPROVED
    assert reviewed.reviewed_at is not None


def test_approval_request_can_be_rejected():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    reviewed = service.review_request(
        approval_id=request.approval_id,
        approved=False,
    )

    assert reviewed.status == ApprovalStatus.REJECTED
    assert reviewed.reviewed_at is not None


def test_rejected_approval_cannot_be_consumed():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=False,
    )

    with pytest.raises(PermissionError, match="not approved"):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="get_system_status",
            arguments={},
            agent_id="status_agent",
        )

def test_approved_action_can_be_consumed_once():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    consumed = service.consume_approval(
        approval_id=request.approval_id,
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    assert consumed.status == ApprovalStatus.CONSUMED


def test_consumed_approval_cannot_be_reused():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    service.consume_approval(
        approval_id=request.approval_id,
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    with pytest.raises(
        PermissionError,
        match="already been used",
    ):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="get_system_status",
            arguments={},
            agent_id="status_agent",
        )

def test_approval_cannot_be_used_for_different_arguments():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="calculate_sum",
        arguments={"a": 10, "b": 20},
        agent_id="calculator_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    with pytest.raises(
        PermissionError,
        match="does not match the approved action",
    ):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="calculate_sum",
            arguments={"a": 100, "b": 200},
            agent_id="calculator_agent",
        )

def test_approval_cannot_be_used_for_different_tool():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    with pytest.raises(
        PermissionError,
        match="does not match the approved action",
    ):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="calculate_sum",
            arguments={},
            agent_id="status_agent",
        )

def test_approval_cannot_be_used_by_different_agent():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    with pytest.raises(
        PermissionError,
        match="does not match the approved action",
    ):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="get_system_status",
            arguments={},
            agent_id="calculator_agent",
        )

def test_pending_approval_cannot_be_consumed():
    service = ApprovalService(store=ApprovalStore())

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    with pytest.raises(PermissionError, match="not approved"):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="get_system_status",
            arguments={},
            agent_id="status_agent",
        )

def test_gateway_blocks_high_risk_action_without_approval(monkeypatch):
    high_risk_assessment = RiskAssessment(
        score=80,
        level=RiskLevel.HIGH,
        factors=RiskFactors(
            tool_risk=80,
            provenance_risk=0,
            argument_risk=0,
        ),
        reason="Simulated high-risk action.",
    )

    monkeypatch.setattr(
        "app.security.policy_evaluator.assess_risk",
        lambda **kwargs: high_risk_assessment,
    )

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    with pytest.raises(
        PermissionError,
        match="High-risk action requires approval",
    ):
        gateway.execute(
            tool_name="get_system_status",
            arguments={},
            role=Role.ADMIN,
            agent_id="status_agent",
            provenance=provenance,
        )

def test_gateway_executes_high_risk_action_with_approval(
    monkeypatch,
):
    high_risk_assessment = RiskAssessment(
        score=80,
        level=RiskLevel.HIGH,
        factors=RiskFactors(
            tool_risk=80,
            provenance_risk=0,
            argument_risk=0,
        ),
        reason="Simulated high-risk action.",
    )

    monkeypatch.setattr(
        "app.security.policy_evaluator.assess_risk",
        lambda **kwargs: high_risk_assessment,
    )

    request = approval_service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    approval_service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    result = gateway.execute(
        tool_name="get_system_status",
        arguments={},
        role=Role.ADMIN,
        agent_id="status_agent",
        provenance=provenance,
        approval_id=request.approval_id,
    )

    assert result is not None

    consumed_request = approval_service.store.get(
        request.approval_id
    )
    assert consumed_request.status == ApprovalStatus.CONSUMED



def test_gateway_rejects_mismatched_approved_arguments(
    monkeypatch,
):
    high_risk_assessment = RiskAssessment(
        score=80,
        level=RiskLevel.HIGH,
        factors=RiskFactors(
            tool_risk=80,
            provenance_risk=0,
            argument_risk=0,
        ),
        reason="Simulated high-risk action.",
    )

    monkeypatch.setattr(
        "app.security.policy_evaluator.assess_risk",
        lambda **kwargs: high_risk_assessment,
    )

    request = approval_service.create_request(
        tool_name="calculate_sum",
        arguments={"a": 10, "b": 20},
        agent_id="calculator_agent",
    )

    approval_service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    with pytest.raises(
        PermissionError,
        match="does not match the approved action",
    ):
        gateway.execute(
            tool_name="calculate_sum",
            arguments={"a": 100, "b": 200},
            role=Role.ADMIN,
            agent_id="calculator_agent",
            provenance=provenance,
            approval_id=request.approval_id,
        )


