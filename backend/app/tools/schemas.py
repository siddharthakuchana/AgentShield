"""Argument schemas for AgentShield tools."""

from pydantic import BaseModel, Field


class CalculateSumArguments(BaseModel):
    """Validate arguments for the calculate_sum tool."""

    a: float = Field(description="First number")
    b: float = Field(description="Second number")


class GetSystemStatusArguments(BaseModel):
    """Validate arguments for the get_system_status tool."""

    pass