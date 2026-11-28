"""Basic role-aware tool-using agent for AgentShield."""

from app.tools.executor import execute_tool
from app.security.permissions import Role


class ToolAgent:
    """Simple agent that selects tools based on its role and task."""

    def __init__(self, role: Role):
        self.role = role

    def run(self, task: str):
        """Interpret a task and invoke an authorized tool."""
        task = task.lower().strip()

        if "status" in task:
            return execute_tool("get_system_status", {}, self.role)

        raise ValueError("Agent could not determine an appropriate tool.")