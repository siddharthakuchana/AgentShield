
"""Audit event models for AgentShield."""

from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


class AuditEventType(str, Enum):
    AUTHORIZATION = "authorization"
    ACTION_BLOCKED = "action_blocked"
    APPROVAL = "approval"
    TOOL_EXECUTION = "tool_execution"
    EXECUTION_RESULT = "execution_result"


class AuditOutcome(str, Enum):
    ALLOWED = "allowed"
    DENIED = "denied"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUCCESS = "success"
    FAILURE = "failure"


class AuditEvent(BaseModel):
    """Structured record of a security or execution event."""

    event_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    event_type: AuditEventType
    outcome: AuditOutcome

    agent_id: str
    tool_name: str

    arguments: dict = Field(default_factory=dict)

    reason: str = ""

    approval_id: str | None = None

    execution_result: str | None = None
