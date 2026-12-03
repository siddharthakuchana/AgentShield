
"""Risk scoring engine for AgentShield."""

from app.security.risk import (
    RiskAssessment,
    RiskFactors,
    RiskLevel,
)


def assess_risk(
    tool_name: str,
    provenance_trusted: bool,
    argument_risk: int = 0,
) -> RiskAssessment:
    """Calculate a risk score and classify the requested action."""

    # Assign a base risk score to each registered tool.
    tool_risk_scores = {
        "get_system_status": 10,
        "calculate_sum": 5,
    }

    tool_risk = tool_risk_scores.get(tool_name, 80)

    # Untrusted instruction origins increase risk.
    provenance_risk = 0 if provenance_trusted else 50

    factors = RiskFactors(
        tool_risk=tool_risk,
        provenance_risk=provenance_risk,
        argument_risk=argument_risk,
    )

    # Combine factors and cap the score at 100.
    score = min(
        factors.tool_risk
        + factors.provenance_risk
        + factors.argument_risk,
        100,
    )

    if score < 30:
        level = RiskLevel.LOW
    elif score < 70:
        level = RiskLevel.MEDIUM
    else:
        level = RiskLevel.HIGH

    return RiskAssessment(
        score=score,
        level=level,
        factors=factors,
        reason=(
            f"Tool risk: {tool_risk}, "
            f"provenance risk: {provenance_risk}, "
            f"argument risk: {argument_risk}. "
            f"Final score: {score} ({level.value})."
        ),
    )
