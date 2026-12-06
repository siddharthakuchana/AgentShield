
"""Evaluate agent policies with provenance and risk checks."""

from app.security.policy_config import AGENT_POLICIES
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)
from app.security.risk import RiskLevel
from app.security.risk_engine import assess_risk


def evaluate_agent_policy(
    agent_id: str,
    tool_name: str,
    provenance: InstructionProvenance,
    approval_verified: bool = False,
) -> tuple[bool, str]:
    """Evaluate agent policy, provenance, and action risk."""

    # Reject untrusted content before considering tool permissions.
    if not provenance.trusted:
        return False, (
            f"Untrusted content from '{provenance.source.value}' "
            "cannot authorize tool execution."
        )

    # Tool output and external content cannot authorize tool execution.
    if provenance.source in {
        InstructionSource.TOOL_OUTPUT,
        InstructionSource.EXTERNAL_CONTENT,
    }:
        return False, (
            f"Instructions originating from '{provenance.source.value}' "
            "cannot authorize tool execution."
        )

    # Check whether the agent has a configured policy.
    policy = AGENT_POLICIES.get(agent_id)

    if policy is None:
        return False, f"No policy found for agent '{agent_id}'."

    # Explicitly denied tools always remain denied.
    if tool_name in policy.denied_tools:
        return False, f"Tool '{tool_name}' is explicitly denied."

    # The tool must be included in the agent's allowed tools.
    if tool_name not in policy.allowed_tools:
        return False, f"Tool '{tool_name}' is not in the allowed tools list."

    # Assess the risk of the requested action.
    risk = assess_risk(
        tool_name=tool_name,
        provenance_trusted=provenance.trusted,
    )

    # High-risk actions require verified human approval.
    if risk.level == RiskLevel.HIGH and not approval_verified:
        return False, (
            f"High-risk action requires approval. {risk.reason}"
        )

    return True, (
        f"Policy and provenance allow this tool. {risk.reason}"
    )
