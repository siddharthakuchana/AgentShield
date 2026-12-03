
"""Provenance-aware tool-using agent."""

from app.security.gateway import EnforcementGateway
from app.security.permissions import Role
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)


class ToolAgent:
    """Select tools and request execution through the security gateway."""

    def __init__(self, role: Role, agent_id: str):
        self.role = role
        self.agent_id = agent_id
        self.gateway = EnforcementGateway()

    def run(self, task: str):
        """Interpret a user task and request authorized tool execution."""

        task = task.lower().strip()

        provenance = InstructionProvenance(
            source=InstructionSource.USER,
            trusted=True,
            description="Task supplied directly by the user",
        )

        if "status" in task:
            return self.gateway.execute(
                tool_name="get_system_status",
                arguments={},
                role=self.role,
                agent_id=self.agent_id,
                provenance=provenance,
            )

        raise ValueError(
            "Agent could not determine an appropriate tool."
        )
