
"""Human approval models for AgentShield."""

import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CONSUMED = "consumed"


def calculate_action_fingerprint(
    tool_name: str,
    arguments: dict,
    agent_id: str,
) -> str:
    """Create a deterministic fingerprint for an approved action."""

    action_data = {
        "tool_name": tool_name,
        "arguments": arguments,
        "agent_id": agent_id,
    }

    canonical_json = json.dumps(
        action_data,
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        canonical_json.encode("utf-8")
    ).hexdigest()


class ApprovalRequest(BaseModel):
    """Approval request bound to a specific tool action."""

    approval_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    tool_name: str
    arguments: dict
    agent_id: str

    action_fingerprint: str = ""

    status: ApprovalStatus = ApprovalStatus.PENDING

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    reviewed_at: datetime | None = None

    @model_validator(mode="after")
    def bind_action_fingerprint(self):
        """Bind this request to its exact action."""

        if not self.action_fingerprint:
            self.action_fingerprint = calculate_action_fingerprint(
                tool_name=self.tool_name,
                arguments=self.arguments,
                agent_id=self.agent_id,
            )

        return self
