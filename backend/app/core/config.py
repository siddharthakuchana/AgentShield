"""Application settings and environment configuration."""

import os
from typing import List

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings class."""

    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "AgentShield")
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "AI Agent Security & Authorization Framework"
    API_PREFIX: str = os.getenv("API_PREFIX", "/api/v1")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # Allowed CORS origins
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",  # Vite Dev Server
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]


settings = Settings()