
"""Tests for risk-aware policy enforcement."""

from app.security.policy_evaluator import evaluate_agent_policy
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)
from app.security.risk import (
    RiskAssessment,
    RiskFactors,
    RiskLevel,
)


def test_policy_rejects_high_risk_action(monkeypatch):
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

    provenance = InstructionProvenance(
        source=InstructionSource.USER,
        trusted=True,
        description="Direct user request",
    )

    allowed, reason = evaluate_agent_policy(
        agent_id="status_agent",
        tool_name="get_system_status",
        provenance=provenance,
    )

    assert allowed is False
    assert "High-risk action requires approval" in reason
