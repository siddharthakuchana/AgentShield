"""Role-aware and policy-controlled tool-using agent."""

from app.tools.executor import execute_tool
from app.security.permissions import Role


class ToolAgent:
    """Simple agent that selects tools based on its role and policy."""

    def __init__(self, role: Role, agent_id: str):
        self.role = role
        self.agent_id = agent_id

    def run(self, task: str):
        """Interpret a task and invoke an authorized tool."""
        task = task.lower().strip()

        if "status" in task:
            return execute_tool(
                "get_system_status",
                {},
                self.role,
                self.agent_id,
            )

        raise ValueError("Agent could not determine an appropriate tool.")