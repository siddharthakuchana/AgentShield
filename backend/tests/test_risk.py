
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


def test_untrusted_provenance_increases_risk():
    result = assess_risk(
        tool_name="get_system_status",
        provenance_trusted=False,
    )

    assert result.score == 60
    assert result.level == RiskLevel.MEDIUM


def test_argument_risk_changes_risk_level():
    result = assess_risk(
        tool_name="get_system_status",
        provenance_trusted=True,
        argument_risk=20,
    )

    assert result.score == 30
    assert result.level == RiskLevel.MEDIUM


def test_risk_score_is_capped_at_100():
    result = assess_risk(
        tool_name="unknown_tool",
        provenance_trusted=False,
        argument_risk=100,
    )

    assert result.score == 100
    assert result.level == RiskLevel.HIGH
