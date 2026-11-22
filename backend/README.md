# AgentShield Backend

FastAPI backend providing the API services for the AgentShield AI Agent Security & Authorization Framework.

## Directory Structure

```text
backend/
├── app/
│   ├── api/            # API routers & endpoints
│   │   ├── __init__.py
│   │   └── health.py   # Health check route
│   ├── core/           # Core settings and configuration
│   │   ├── __init__.py
│   │   └── config.py
│   ├── __init__.py
│   └── main.py         # App factory, middlewares, and router wiring
├── tests/              # Test suite
│   ├── __init__.py
│   └── test_health.py
├── requirements.txt    # Python dependencies
└── README.md           # This document
```

## Running the Application

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Development Server
```bash
uvicorn app.main:app --reload --port 8000
```

### 3. Endpoints
- Root Health Check: `GET http://localhost:8000/health`
- Versioned Health Check: `GET http://localhost:8000/api/v1/health`
- Interactive Swagger UI: `http://localhost:8000/docs`
- ReDoc UI: `http://localhost:8000/redoc`

## Running Tests
```bash
pytest
```
