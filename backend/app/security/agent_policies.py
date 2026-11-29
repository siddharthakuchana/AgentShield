"""Policy definitions for individual AgentShield agents."""

from pydantic import BaseModel, Field


class AgentPolicy(BaseModel):
    """Define which tools an individual agent is allowed to use."""

    agent_id: str
    allowed_tools: set[str] = Field(default_factory=set)
    denied_tools: set[str] = Field(default_factory=set)