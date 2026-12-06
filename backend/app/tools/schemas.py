
"""Argument schemas for AgentShield tools."""

from pydantic import BaseModel, ConfigDict, Field


class CalculateSumArguments(BaseModel):
    """Validate arguments for the calculate_sum tool."""

    model_config = ConfigDict(extra="forbid")

    a: float = Field(description="First number")
    b: float = Field(description="Second number")


class GetSystemStatusArguments(BaseModel):
    """Validate arguments for the get_system_status tool."""

    model_config = ConfigDict(extra="forbid")
