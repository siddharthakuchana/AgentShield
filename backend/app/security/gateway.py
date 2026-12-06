
"""Independent enforcement gateway for AgentShield."""

from typing import Any

from app.security.permissions import Role
from app.security.provenance import InstructionProvenance
from app.tools.executor import execute_tool


class EnforcementGateway:
    """Security boundary for all agent tool executions."""

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        role: Role,
        agent_id: str,
        provenance: InstructionProvenance,
        approval_id: str | None = None,
    ) -> Any:
        """Request execution through the controlled executor."""

        return execute_tool(
            name=tool_name,
            arguments=arguments,
            role=role,
            agent_id=agent_id,
            provenance=provenance,
            approval_id=approval_id,
        )
