# AgentShield Backend

FastAPI backend providing the API services for the AgentShield AI Agent Security & Authorization Framework.

## Directory Structure

```text
backend/
├── app/
│   ├── api/            # API routers & endpoints
│   │   ├── __init__.py
│   │   ├── health.py   # Health check route
│   │   └── agents.py   # Agent management routes
│   ├── core/           # Core settings and configuration
│   │   ├── __init__.py
│   │   ├── config.py   # Environment & app settings
│   │   └── database.py # SQLAlchemy connection & sessionmaker
│   ├── models/         # SQLAlchemy database models
│   │   ├── __init__.py
│   │   └── agent.py    # Agent model definition
│   ├── __init__.py
│   └── main.py         # App factory, middlewares, and router wiring
├── tests/              # Test suite
│   ├── __init__.py
│   ├── test_health.py
│   └── test_agents.py
├── .env.example        # Sample environment variables
├── requirements.txt    # Python dependencies
└── README.md           # This document
```

## Running the Application

### 1. Start the Database (Docker)
From the project root:
```bash
docker compose -f infrastructure/docker-compose.yml up -d
```

### 2. Configure Environment
Copy `.env.example` to `.env` in the `backend/` directory:
```bash
cp .env.example .env
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Development Server
```bash
uvicorn app.main:app --reload --port 8000
```

### 5. Endpoints
- Root Health Check: `GET http://localhost:8000/health`
- Versioned Health Check: `GET http://localhost:8000/api/v1/health`
- List Agents: `GET http://localhost:8000/api/v1/agents/`
- Interactive Swagger UI: `http://localhost:8000/docs`
- ReDoc UI: `http://localhost:8000/redoc`

## Running Tests
```bash
pytest
```
