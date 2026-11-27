"""Controlled tool execution interface."""

from typing import Any

from app.tools import registry
from app.tools.schemas import (
    CalculateSumArguments,
    GetSystemStatusArguments,
)


TOOL_SCHEMAS = {
    "calculate_sum": CalculateSumArguments,
    "get_system_status": GetSystemStatusArguments,
}


def execute_tool(name: str, arguments: dict[str, Any]) -> Any:
    """Validate arguments and execute a registered tool."""
    tool = registry.get(name)

    schema = TOOL_SCHEMAS.get(name)
    if schema is None:
        raise ValueError(f"No argument schema defined for tool '{name}'.")

    validated_arguments = schema.model_validate(arguments)

    return tool(**validated_arguments.model_dump())