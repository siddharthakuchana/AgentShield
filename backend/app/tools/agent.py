"""Basic tool-using agent for AgentShield."""

from app.tools.executor import execute_tool


class ToolAgent:
    """Simple agent that selects tools based on a task."""

    def run(self, task: str):
        """Interpret a task and invoke an appropriate tool."""
        task = task.lower().strip()

        if "status" in task:
            return execute_tool("get_system_status", {})

        raise ValueError("Agent could not determine an appropriate tool.")