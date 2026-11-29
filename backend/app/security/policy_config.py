"""Configured policies for individual AgentShield agents."""

from app.security.agent_policies import AgentPolicy


AGENT_POLICIES = {
    "status_agent": AgentPolicy(
        agent_id="status_agent",
        allowed_tools={"get_system_status"},
    ),
    "calculator_agent": AgentPolicy(
        agent_id="calculator_agent",
        allowed_tools={"calculate_sum"},
    ),
    "restricted_agent": AgentPolicy(
        agent_id="restricted_agent",
        allowed_tools=set(),
        denied_tools={"get_system_status", "calculate_sum"},
    ),
}