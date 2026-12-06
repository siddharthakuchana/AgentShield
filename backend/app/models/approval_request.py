"""Database model for persistent approval requests."""

from datetime import datetime

from sqlalchemy import DateTime, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ApprovalRequestRecord(Base):
    """Persist approval requests and their lifecycle status."""

    __tablename__ = "approval_requests"

    approval_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    tool_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    arguments: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    agent_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    action_fingerprint: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
