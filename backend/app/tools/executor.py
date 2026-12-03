
"""Controlled, role-authorized, and provenance-aware tool execution."""

from typing import Any

from app.tools import registry
from app.tools.schemas import (
    CalculateSumArguments,
    GetSystemStatusArguments,
)
from app.security.permissions import Role
from app.security.policy import authorize
from app.security.policy_evaluator import evaluate_agent_policy
from app.security.provenance import (
    InstructionProvenance,
    InstructionSource,
)


TOOL_SCHEMAS = {
    "calculate_sum": CalculateSumArguments,
    "get_system_status": GetSystemStatusArguments,
}


def execute_tool(
    name: str,
    arguments: dict[str, Any],
    role: Role,
    agent_id: str,
    provenance: InstructionProvenance | None = None,
) -> Any:
    """Authorize, evaluate provenance, validate, and execute."""

    if not authorize(role, name):
        raise PermissionError(
            f"Role '{role.value}' is not authorized to execute '{name}'."
        )

    # Default to a direct user instruction if provenance is omitted.
    if provenance is None:
        provenance = InstructionProvenance(
            source=InstructionSource.USER,
            trusted=True,
            description="Direct user request",
        )

    allowed, reason = evaluate_agent_policy(
        agent_id,
        name,
        provenance,
    )

    if not allowed:
        raise PermissionError(
            f"Agent '{agent_id}' policy rejected tool '{name}': {reason}"
        )

    tool = registry.get(name)

    schema = TOOL_SCHEMAS.get(name)
    if schema is None:
        raise ValueError(f"No argument schema defined for tool '{name}'.")

    validated_arguments = schema.model_validate(arguments)

    return tool(**validated_arguments.model_dump())
