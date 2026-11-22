# AgentShield

> **AI Agent Security & Authorization Framework**

AgentShield is an enterprise-ready security, guardrail, and authorization layer designed specifically for autonomous AI agents and multi-agent workflows.

---

## Project Structure

```text
AgentShield/
├── backend/                # Python FastAPI backend application
│   ├── app/
│   │   ├── api/            # API endpoints & route handlers
│   │   │   └── health.py   # Health check endpoint (/health)
│   │   ├── core/           # Configuration and application settings
│   │   │   └── config.py   # Environment and core settings
│   │   └── main.py         # FastAPI application entrypoint & middleware
│   ├── tests/              # Backend test suite
│   │   └── test_health.py  # Health endpoint unit tests
│   ├── requirements.txt    # Python dependencies
│   └── README.md           # Backend setup & development guide
├── frontend/               # React application scaffolded with Vite
│   ├── src/                # React source components & styles
│   ├── public/             # Static assets
│   ├── package.json        # Frontend dependencies & scripts
│   ├── vite.config.js      # Vite build & proxy configuration
│   └── README.md           # Frontend setup & development guide
├── infrastructure/         # Docker, orchestration, and deployment configurations
│   └── README.md           # Deployment overview & infrastructure roadmap
├── docs/                   # Architecture, design, and roadmap documentation
│   ├── architecture.md     # High-level architecture overview
│   ├── phase-1-foundation.md # Phase 1 scaffold details
│   └── README.md           # Documentation index
├── .gitignore              # Multi-stack gitignore (Python, Node, IDE, OS)
└── README.md               # Root project documentation (this file)
```

---

## Phase 1: Foundation Overview

Phase 1 establishes the foundational project scaffolding:
- **Backend:** Modular FastAPI service with CORS and health-monitoring endpoint (`/health`).
- **Frontend:** Lightweight React application using Vite with proxy configuration for local backend integration.
- **Infrastructure:** Scaffolded structure prepared for future Dockerization and environment automation.
- **Documentation:** Architectural outlines and developer guides.

*Note: In accordance with Phase 1 scope, security policies, agent logic, database connections, and authorization rules are intentionally not yet implemented.*

---

## Getting Started

### Prerequisites
- **Python:** 3.10+ (tested on Python 3.14)
- **Node.js:** v18+ (tested on Node v24)
- **npm:** v9+

---

### Backend Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **(Recommended) Create and activate a virtual environment:**
   ```bash
   # Windows (PowerShell):
   python -m venv .venv
   .venv\Scripts\Activate.ps1

   # Linux / macOS:
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the backend development server:**
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   The backend will be available at: [http://localhost:8000](http://localhost:8000)
   - Interactive Swagger API docs: [http://localhost:8000/docs](http://localhost:8000/docs)
   - Health Check: [http://localhost:8000/health](http://localhost:8000/health)

5. **Run tests:**
   ```bash
   pytest
   ```

---

### Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run the frontend development server:**
   ```bash
   npm run dev
   ```
   The frontend will be available at: [http://localhost:5173](http://localhost:5173)

---

## Verification & Status

- **Health Endpoint:** `GET /health` returns `{ "status": "healthy", "service": "AgentShield Backend", "version": "0.1.0" }`.
- **Frontend Connectivity:** Configured with Vite proxy to seamlessly route `/health` and `/api` to the backend.
