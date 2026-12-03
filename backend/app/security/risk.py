
"""Risk levels and risk factors for AgentShield."""

from enum import Enum

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """Risk categories for tool execution."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RiskFactors(BaseModel):
    """Factors that contribute to a tool execution risk score."""

    tool_risk: int = Field(default=0, ge=0, le=100)
    provenance_risk: int = Field(default=0, ge=0, le=100)
    argument_risk: int = Field(default=0, ge=0, le=100)


class RiskAssessment(BaseModel):
    """Result of assessing the risk of a tool execution."""

    score: int = Field(ge=0, le=100)
    level: RiskLevel
    factors: RiskFactors
    reason: str
