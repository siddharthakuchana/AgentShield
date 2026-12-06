
"""Audit log retrieval API for AgentShield."""

from fastapi import APIRouter, HTTPException

from app.security.audit import AuditEvent
from app.security.audit_service import audit_service

router = APIRouter(
    prefix="/api/v1/audit",
    tags=["Audit"],
)


@router.get("/", response_model=list[AuditEvent])
def list_audit_events():
    """Retrieve all recorded audit events."""

    return audit_service.store.list_events()


@router.get("/{event_id}", response_model=AuditEvent)
def get_audit_event(event_id: str):
    """Retrieve one audit event by its ID."""

    try:
        return audit_service.store.get_event(event_id)
    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Audit event not found.",
        )
