
"""Tests for AgentShield's risk assessment engine."""

from app.security.risk import RiskLevel
from app.security.risk_engine import assess_risk


def test_system_status_is_low_risk():
    result = assess_risk(
        tool_name="get_system_status",
        provenance_trusted=True,
    )

    assert result.score == 10
    assert result.level == RiskLevel.LOW


def test_calculate_sum_is_low_risk():
    result = assess_risk(
        tool_name="calculate_sum",
        provenance_trusted=True,
    )

    assert result.score == 5
    assert result.level == RiskLevel.LOW


def test_unknown_tool_is_high_risk():
    result = assess_risk(
        tool_name="unknown_tool",
        provenance_trusted=True,
    )

    assert result.score == 80
    assert result.level == RiskLevel.HIGH
