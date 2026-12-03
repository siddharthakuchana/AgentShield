
"""Provenance metadata for AgentShield instructions."""

from enum import Enum

from pydantic import BaseModel, Field


class InstructionSource(str, Enum):
    """Identify where an instruction or content originated."""

    USER = "user"
    AGENT = "agent"
    TOOL_OUTPUT = "tool_output"
    EXTERNAL_CONTENT = "external_content"


class InstructionProvenance(BaseModel):
    """Record the origin and trust level of instruction content."""

    source: InstructionSource
    trusted: bool
    description: str = Field(
        default="",
        description="Brief explanation of where the content came from.",
    )
