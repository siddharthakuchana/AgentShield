"""API endpoints for human approval workflow."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.security.approval_service import approval_service


router = APIRouter(prefix="/approvals", tags=["Approvals"])


class ApprovalReview(BaseModel):
    approved: bool


@router.get("/")
def list_approvals():
    """Return all approval requests."""
    return approval_service.store.list_requests()


@router.post("/")
def create_approval(
    tool_name: str,
    arguments: dict,
    agent_id: str,
):
    """Create a new approval request."""

    request = approval_service.create_request(
        tool_name=tool_name,
        arguments=arguments,
        agent_id=agent_id,
    )

    return request


@router.post("/{approval_id}/review")
def review_approval(
    approval_id: str,
    review: ApprovalReview,
):
    """Approve or reject a pending request."""

    try:
        request = approval_service.review_request(
            approval_id=approval_id,
            approved=review.approved,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    return request
