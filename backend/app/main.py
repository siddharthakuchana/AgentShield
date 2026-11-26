"""Main FastAPI application entry point."""
from app.api.agents import router as agents_router
from app.core.database import Base, engine
from app.models import Agent
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.core.config import settings

Base.metadata.create_all(bind=engine)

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

    # Enable CORS for frontend integration
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    # Health endpoint is exposed at root (/health) and under api prefix for convenience
    application.include_router(health_router)
    application.include_router(health_router, prefix=settings.API_PREFIX)
    application.include_router(agents_router, prefix=settings.API_PREFIX)

    return application


app = create_application()
