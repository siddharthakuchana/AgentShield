"""Tests for AgentShield tool registry, execution, and authorization."""

import pytest

from app.tools import registry
from app.tools.executor import execute_tool
from app.tools.agent import ToolAgent
from app.security.permissions import Role


def test_registered_tools():
    """Verify expected tools are registered."""
    assert "get_system_status" in registry.list_tools()
    assert "calculate_sum" in registry.list_tools()


def test_get_system_status():
    """Verify authorized status tool execution."""
    result = execute_tool("get_system_status", {}, Role.READ_ONLY)

    assert result["status"] == "operational"


def test_calculate_sum():
    """Verify authorized calculation tool execution."""
    result = execute_tool("calculate_sum", {"a": 5, "b": 3}, Role.CALCULATOR)

    assert result == 8


def test_unknown_tool_rejected():
    """Verify unknown tools are denied."""
    with pytest.raises(PermissionError):
        execute_tool("unknown_tool", {}, Role.ADMIN)


def test_calculate_sum_valid_arguments():
    """Verify valid arguments pass schema validation."""
    result = execute_tool("calculate_sum", {"a": 10, "b": 5}, Role.CALCULATOR)

    assert result == 15


def test_calculate_sum_invalid_arguments():
    """Verify invalid arguments are rejected."""
    with pytest.raises(ValueError):
        execute_tool("calculate_sum", {"a": "hello", "b": 5}, Role.CALCULATOR)


def test_read_only_role_denied_calculation():
    """Verify read-only role cannot calculate."""
    with pytest.raises(PermissionError):
        execute_tool("calculate_sum", {"a": 5, "b": 3}, Role.READ_ONLY)


def test_calculator_role_denied_status():
    """Verify calculator role cannot access system status."""
    with pytest.raises(PermissionError):
        execute_tool("get_system_status", {}, Role.CALCULATOR)


def test_admin_can_execute_status():
    """Verify admin can execute the status tool."""
    result = execute_tool("get_system_status", {}, Role.ADMIN)

    assert result["status"] == "operational"


def test_admin_can_calculate():
    """Verify admin can execute the calculation tool."""
    result = execute_tool("calculate_sum", {"a": 7, "b": 3}, Role.ADMIN)

    assert result == 10


def test_agent_invokes_status_tool():
    """Verify read-only agent selects and executes the status tool."""
    agent = ToolAgent(Role.READ_ONLY)

    result = agent.run("Check system status")

    assert result["status"] == "operational"


def test_agent_rejects_unknown_task():
    """Verify agent rejects tasks it cannot interpret."""
    agent = ToolAgent(Role.READ_ONLY)

    with pytest.raises(ValueError, match="appropriate tool"):
        agent.run("Do something unknown")