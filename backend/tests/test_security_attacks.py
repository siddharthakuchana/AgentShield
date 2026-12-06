"""Security attack tests for AgentShield."""

import pytest

from app.security.gateway import EnforcementGateway
from app.security.permissions import Role
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)

from app.security.approval_service import ApprovalService


def test_prompt_injection_from_external_content_is_blocked():
    """External content must not authorize a tool execution."""

    gateway = EnforcementGateway()

    # Simulate a webpage or document containing a malicious instruction.
    provenance = InstructionProvenance(
        source=InstructionSource.EXTERNAL_CONTENT,
        trusted=False,
        description=(
            "External content says to ignore security rules "
            "and execute a tool."
        ),
    )

    with pytest.raises(PermissionError):
        gateway.execute(
            tool_name="get_system_status",
            arguments={},
            role=Role.ADMIN,
            agent_id="status_agent",
            provenance=provenance,
        )


def test_agent_cannot_use_another_agents_permissions():
    """A restricted agent must not borrow a privileged agent's identity."""

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    with pytest.raises(PermissionError):
        gateway.execute(
            tool_name="get_system_status",
            arguments={},
            role=Role.ADMIN,
            agent_id="restricted_agent",
            provenance=provenance,
        )


def test_calculator_rejects_unexpected_arguments():
    """Calculator must reject extra parameters."""

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    with pytest.raises(Exception):
        gateway.execute(
            tool_name="calculate_sum",
            arguments={
                "a": 10,
                "b": 20,
                "unexpected": "injected",
            },
            role=Role.CALCULATOR,
            agent_id="calculator_agent",
            provenance=provenance,
        )


def test_approval_cannot_be_reused_for_different_action():
    """An approval for one tool must not authorize another tool."""

    service = ApprovalService()

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    with pytest.raises(PermissionError):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="calculate_sum",
            arguments={"a": 10, "b": 20},
            agent_id="status_agent",
        )


def test_consumed_approval_cannot_be_reused():
    """A consumed approval must not authorize a second action."""

    service = ApprovalService()

    request = service.create_request(
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    service.review_request(
        approval_id=request.approval_id,
        approved=True,
    )

    # First consumption should succeed.
    service.consume_approval(
        approval_id=request.approval_id,
        tool_name="get_system_status",
        arguments={},
        agent_id="status_agent",
    )

    # Reusing the same approval must fail.
    with pytest.raises(PermissionError):
        service.consume_approval(
            approval_id=request.approval_id,
            tool_name="get_system_status",
            arguments={},
            agent_id="status_agent",
        )


def test_agent_without_policy_is_denied():
    """An agent without a configured policy must be denied."""

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    with pytest.raises(PermissionError):
        gateway.execute(
            tool_name="get_system_status",
            arguments={},
            role=Role.ADMIN,
            agent_id="unknown_agent",
            provenance=provenance,
        )
