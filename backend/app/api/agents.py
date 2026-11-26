"""Agent API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Agent

router = APIRouter(prefix="/agents", tags=["Agents"])


@router.get("/")
def list_agents(db: Session = Depends(get_db)):
    """Return all registered agents."""
    return db.query(Agent).all()