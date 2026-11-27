"""Tests for AgentShield tool registry and execution."""

import pytest

from app.tools import registry
from app.tools.executor import execute_tool


def test_registered_tools():
    """Verify expected tools are registered."""
    assert "get_system_status" in registry.list_tools()
    assert "calculate_sum" in registry.list_tools()


def test_get_system_status():
    """Verify status tool execution."""
    result = execute_tool("get_system_status", {})

    assert result["status"] == "operational"


def test_calculate_sum():
    """Verify calculation tool execution."""
    result = execute_tool("calculate_sum", {"a": 5, "b": 3})

    assert result == 8


def test_unknown_tool_rejected():
    """Verify unknown tools cannot be executed."""
    with pytest.raises(ValueError, match="not registered"):
        execute_tool("unknown_tool", {})

def test_calculate_sum_valid_arguments():
    """Verify valid arguments pass schema validation."""
    result = execute_tool("calculate_sum", {"a": 10, "b": 5})

    assert result == 15


def test_calculate_sum_invalid_arguments():
    """Verify invalid arguments are rejected."""
    with pytest.raises(ValueError):
        execute_tool("calculate_sum", {"a": "hello", "b": 5})

from app.tools.agent import ToolAgent


def test_agent_invokes_status_tool():
    """Verify agent selects and executes the status tool."""
    agent = ToolAgent()

    result = agent.run("Check system status")

    assert result["status"] == "operational"


def test_agent_rejects_unknown_task():
    """Verify agent rejects tasks it cannot interpret."""
    agent = ToolAgent()

    with pytest.raises(ValueError, match="appropriate tool"):
        agent.run("Send an email")