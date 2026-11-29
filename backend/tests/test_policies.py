"""Tests for AgentShield agent policies."""

from app.security.policy_evaluator import evaluate_agent_policy


def test_status_agent_allowed_status():
    allowed, reason = evaluate_agent_policy(
        "status_agent", "get_system_status"
    )

    assert allowed is True
    assert "allows" in reason


def test_status_agent_denied_calculation():
    allowed, reason = evaluate_agent_policy(
        "status_agent", "calculate_sum"
    )

    assert allowed is False
    assert "not in the allowed tools list" in reason


def test_calculator_agent_allowed_calculation():
    allowed, reason = evaluate_agent_policy(
        "calculator_agent", "calculate_sum"
    )

    assert allowed is True
    assert "allows" in reason


def test_calculator_agent_denied_status():
    allowed, reason = evaluate_agent_policy(
        "calculator_agent", "get_system_status"
    )

    assert allowed is False
    assert "not in the allowed tools list" in reason


def test_restricted_agent_denied_status():
    allowed, reason = evaluate_agent_policy(
        "restricted_agent", "get_system_status"
    )

    assert allowed is False
    assert "explicitly denied" in reason


def test_unknown_agent_denied():
    allowed, reason = evaluate_agent_policy(
        "unknown_agent", "get_system_status"
    )

    assert allowed is False
    assert "No policy found" in reason


def test_unknown_tool_denied():
    allowed, reason = evaluate_agent_policy(
        "status_agent", "delete_everything"
    )

    assert allowed is False
    assert "not in the allowed tools list" in reason