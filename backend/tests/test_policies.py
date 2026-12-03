
"""Tests for AgentShield agent policies and provenance."""

from app.security.policy_evaluator import evaluate_agent_policy
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)


def make_provenance(
    source: InstructionSource,
    trusted: bool,
) -> InstructionProvenance:
    """Create provenance metadata for a test."""
    return InstructionProvenance(
        source=source,
        trusted=trusted,
        description=f"Test content from {source.value}",
    )


def test_status_agent_allowed_status():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "status_agent", "get_system_status", provenance
    )

    assert allowed is True
    assert "allow" in reason


def test_status_agent_denied_calculation():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "status_agent", "calculate_sum", provenance
    )

    assert allowed is False
    assert "not in the allowed tools list" in reason


def test_calculator_agent_allowed_calculation():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "calculator_agent", "calculate_sum", provenance
    )

    assert allowed is True
    assert "allow" in reason


def test_calculator_agent_denied_status():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "calculator_agent", "get_system_status", provenance
    )

    assert allowed is False
    assert "not in the allowed tools list" in reason


def test_restricted_agent_denied_status():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "restricted_agent", "get_system_status", provenance
    )

    assert allowed is False
    assert "explicitly denied" in reason


def test_unknown_agent_denied():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "unknown_agent", "get_system_status", provenance
    )

    assert allowed is False
    assert "No policy found" in reason


def test_unknown_tool_denied():
    provenance = make_provenance(InstructionSource.USER, True)

    allowed, reason = evaluate_agent_policy(
        "status_agent", "delete_everything", provenance
    )

    assert allowed is False
    assert "not in the allowed tools list" in reason


def test_untrusted_user_content_denied():
    provenance = make_provenance(InstructionSource.USER, False)

    allowed, reason = evaluate_agent_policy(
        "status_agent", "get_system_status", provenance
    )

    assert allowed is False
    assert "Untrusted content" in reason


def test_tool_output_cannot_authorize_tool():
    provenance = make_provenance(InstructionSource.TOOL_OUTPUT, True)

    allowed, reason = evaluate_agent_policy(
        "status_agent", "get_system_status", provenance
    )

    assert allowed is False
    assert "tool_output" in reason


def test_external_content_cannot_authorize_tool():
    provenance = make_provenance(InstructionSource.EXTERNAL_CONTENT, True)

    allowed, reason = evaluate_agent_policy(
        "status_agent", "get_system_status", provenance
    )

    assert allowed is False
    assert "external_content" in reason
