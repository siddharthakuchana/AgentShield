
"""Evaluate agent policies with provenance checks."""

from app.security.policy_config import AGENT_POLICIES
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)


def evaluate_agent_policy(
    agent_id: str,
    tool_name: str,
    provenance: InstructionProvenance,
) -> tuple[bool, str]:
    """Evaluate agent policy and instruction provenance."""

    # Reject untrusted content before considering tool permissions.
    if not provenance.trusted:
        return False, (
            f"Untrusted content from '{provenance.source.value}' "
            "cannot authorize tool execution."
        )

    if provenance.source in {
        InstructionSource.TOOL_OUTPUT,
        InstructionSource.EXTERNAL_CONTENT,
    }:
        return False, (
            f"Instructions originating from '{provenance.source.value}' "
            "cannot authorize tool execution."
        )

    policy = AGENT_POLICIES.get(agent_id)

    if policy is None:
        return False, f"No policy found for agent '{agent_id}'."

    if tool_name in policy.denied_tools:
        return False, f"Tool '{tool_name}' is explicitly denied."

    if tool_name not in policy.allowed_tools:
        return False, f"Tool '{tool_name}' is not in the allowed tools list."

    return True, "Policy and provenance allow this tool."
