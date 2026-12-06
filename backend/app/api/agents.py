
"""Agent API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Agent
from app.security.permissions import Role
from app.security.policy_config import AGENT_POLICIES
from app.tools.agent import ToolAgent


router = APIRouter(prefix="/agents", tags=["Agents"])


# Roles are assigned by the backend, never by the API caller.
AGENT_ROLES = {
    "status_agent": Role.READ_ONLY,
    "calculator_agent": Role.CALCULATOR,
    "restricted_agent": Role.READ_ONLY,
}


class AgentExecutionRequest(BaseModel):
    """Request body for executing a configured agent."""

    agent_id: str = Field(min_length=1, max_length=100)
    task: str = Field(min_length=1, max_length=1000)


@router.get("/")
def list_agents(db: Session = Depends(get_db)):
    """Return all registered agents."""
    return db.query(Agent).all()


@router.post("/execute")
def execute_agent(request: AgentExecutionRequest):
    """Execute a configured agent task through the security gateway."""

    agent_id = request.agent_id.strip()

    if agent_id not in AGENT_POLICIES:
        raise HTTPException(
            status_code=404,
            detail="Agent has no configured security policy.",
        )

    role = AGENT_ROLES.get(agent_id)

    if role is None:
        raise HTTPException(
            status_code=403,
            detail="Agent has no server-assigned role.",
        )

    agent = ToolAgent(
        role=role,
        agent_id=agent_id,
    )

    try:
        result = agent.run(request.task)

    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return {
        "agent_id": agent_id,
        "task": request.task,
        "result": result,
    }
