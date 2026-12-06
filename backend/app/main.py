
"""Main FastAPI application entry point."""

from app.api.agents import router as agents_router
from app.api.approvals import router as approvals_router
from app.api.audit import router as audit_router
from app.api.health import router as health_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.models import Agent
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


Base.metadata.create_all(bind=engine)


def initialize_agents() -> None:
    """Register configured agents if they are not already in the database."""

    default_agents = [
        {
            "name": "status_agent",
            "description": "Checks system status using authorized tools.",
        },
        {
            "name": "calculator_agent",
            "description": "Performs calculations using authorized tools.",
        },
        {
            "name": "restricted_agent",
            "description": "Restricted agent used to demonstrate policy enforcement.",
        },
    ]

    db = SessionLocal()

    try:
        existing_names = {
            name
            for (name,) in db.query(Agent.name).all()
        }

        for agent_data in default_agents:
            if agent_data["name"] not in existing_names:
                db.add(Agent(**agent_data))

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


initialize_agents()


def create_application() -> FastAPI:
    """Factory function to initialize and configure the FastAPI app."""

    application = FastAPI(
        title=f"{settings.PROJECT_NAME} API",
        version=settings.VERSION,
        description=settings.DESCRIPTION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health_router)
    application.include_router(
        health_router,
        prefix=settings.API_PREFIX,
    )
    application.include_router(
        agents_router,
        prefix=settings.API_PREFIX,
    )
    application.include_router(
        approvals_router,
        prefix=settings.API_PREFIX,
    )
    application.include_router(audit_router)

    return application


app = create_application()
