
"""Tests for AgentShield's enforcement gateway."""

from app.security.gateway import EnforcementGateway
from app.security.permissions import Role
from app.tools.agent import ToolAgent


def test_agent_routes_tool_execution_through_gateway(monkeypatch):
    captured_request = {}

    def fake_gateway_execute(self, **kwargs):
        captured_request.update(kwargs)
        return {"result": "gateway used"}

    monkeypatch.setattr(
        EnforcementGateway,
        "execute",
        fake_gateway_execute,
    )

    agent = ToolAgent(
        role=Role.ADMIN,
        agent_id="status_agent",
    )

    result = agent.run("check system status")

    assert result == {"result": "gateway used"}
    assert captured_request["tool_name"] == "get_system_status"
    assert captured_request["role"] == Role.ADMIN
    assert captured_request["agent_id"] == "status_agent"
    assert "provenance" in captured_request


def test_gateway_blocks_unauthorized_tool_call():
    from app.security.provenance import (
        InstructionProvenance,
        InstructionSource,
    )

    gateway = EnforcementGateway()

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    try:
        gateway.execute(
            tool_name="get_system_status",
            arguments={},
            role=Role.CALCULATOR,
            agent_id="status_agent",
            provenance=provenance,
        )
    except PermissionError:
        pass
    else:
        raise AssertionError(
            "Gateway should reject unauthorized tool execution."
        )


def test_agent_cannot_request_unregistered_action_directly(monkeypatch):
    def gateway_should_not_execute(self, **kwargs):
        raise AssertionError(
            "Gateway should not be called for an unsupported task."
        )

    monkeypatch.setattr(
        EnforcementGateway,
        "execute",
        gateway_should_not_execute,
    )

    agent = ToolAgent(
        role=Role.ADMIN,
        agent_id="status_agent",
    )

    try:
        agent.run("delete everything")
    except ValueError as exc:
        assert "could not determine" in str(exc).lower()
    else:
        raise AssertionError(
            "Agent should reject unsupported actions."
        )
