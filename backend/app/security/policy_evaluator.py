"""Evaluate individual agent policies."""

from app.security.agent_policies import AgentPolicy
from app.security.policy_config import AGENT_POLICIES


def evaluate_agent_policy(agent_id: str, tool_name: str) -> tuple[bool, str]:
    """Evaluate whether an agent is allowed to use a specific tool."""

    policy = AGENT_POLICIES.get(agent_id)

    if policy is None:
        return False, f"No policy found for agent '{agent_id}'."

    if tool_name in policy.denied_tools:
        return False, f"Tool '{tool_name}' is explicitly denied."

    if tool_name not in policy.allowed_tools:
        return False, f"Tool '{tool_name}' is not in the allowed tools list."

    return True, "Policy allows this tool."