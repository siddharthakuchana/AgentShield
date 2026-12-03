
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
    ) -> Any:
        """Authorize and execute a tool through the security boundary."""

        return execute_tool(
            name=tool_name,
            arguments=arguments,
            role=role,
            agent_id=agent_id,
            provenance=provenance,
        )
