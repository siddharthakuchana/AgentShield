# AgentShield — AI Agent Security & Authorization Framework

AgentShield is a security-focused prototype designed to control how AI agents access and execute tools. It demonstrates role-based authorization, agent-specific policies, instruction provenance checks, risk assessment, human approval workflows, and audit logging.

The project includes a FastAPI backend, a React dashboard, and a PostgreSQL database.

## Project Goals

- Enforce least-privilege access for AI agents
- Prevent unauthorized tool execution
- Reject instructions originating from untrusted external content
- Evaluate tool actions using security policies and risk levels
- Require approval for high-risk actions
- Bind approvals to the exact tool, arguments, and agent
- Record authorization decisions and execution outcomes
- Provide a dashboard for monitoring security activity

## Architecture

```text
                    User / Dashboard
                           |
                           v
                    React Frontend
                           |
                           v
                    FastAPI Backend
                           |
                           v
                     Tool-Using Agent
                           |
                           v
                  Enforcement Gateway
                           |
              +------------+------------+
              |            |            |
              v            v            v
        Role-Based     Agent Policy   Provenance
        Authorization  Evaluation     Validation
              |            |            |
              +------------+------------+
                           |
                           v
                    Risk Assessment
                           |
                           v
                  Approval Verification
                           |
                           v
                    Tool Execution
                           |
                           v
                    Audit Logging
                           |
                           v
                  PostgreSQL / API
```

The enforcement gateway is the central control point for tool execution. The agent requests an action, but the gateway and security services evaluate whether the action should be permitted.

## Security Features

### Role-Based Authorization

AgentShield defines roles with different permissions. A role must have permission to use a tool before execution can proceed.

### Agent-Specific Policies

Each configured agent has an allowlist and optional denylist of tools. Explicitly denied tools cannot be used even if they are otherwise available.

### Instruction Provenance

Instructions are represented with provenance information, such as:

- User instructions
- Agent instructions
- Tool output
- External content

Untrusted instructions and instructions originating from tool output or external content are rejected by the policy evaluator.

### Risk Assessment

Tool actions are assigned risk scores and classified as:

- LOW
- MEDIUM
- HIGH

High-risk actions require verified approval before execution.

### Human Approval Workflow

Approval requests are associated with a specific tool, argument set, and agent identity.

The approval service verifies that the requested action matches the approved action and prevents reuse after the approval has been consumed.

### Audit Logging

The audit system records security-related events, including:

- Authorization decisions
- Blocked actions
- Approval and rejection decisions
- Tool execution
- Execution results

The audit API allows events to be retrieved for monitoring and debugging.

## Technology Stack

| Component | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Data validation | Pydantic |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Frontend | React, Vite |
| Infrastructure | Docker Compose |
| Testing | pytest |

## Project Structure

```text
AgentShield/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── security/
│   │   ├── tools/
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   └── src/
├── infrastructure/
│   └── docker-compose.yml
└── docs/
```

## Setup Instructions

### 1. Start PostgreSQL

From the project root:

```powershell
docker compose -f infrastructure/docker-compose.yml up -d
```

Check the container status:

```powershell
docker ps
```

### 2. Configure the Backend

Open a PowerShell terminal:

```powershell
cd F:\Project\AgentShield\backend
```

Create and activate the virtual environment if it does not already exist:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Configure the environment variables using the backend `.env.example` file:

```powershell
Copy-Item .env.example .env
```

Update the database connection string in `.env` if required for your local PostgreSQL configuration.

### 3. Run the Backend

From the backend directory, with the virtual environment activated:

```powershell
uvicorn app.main:app --reload --port 8000
```

The API will be available at:

`http://localhost:8000`

### 4. Run the Frontend

Open a second PowerShell terminal:

```powershell
cd F:\Project\AgentShield\frontend
npm install
npm run dev
```

Open the local Vite URL displayed in the terminal.

The frontend uses the configured Vite proxy to communicate with the backend API.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Root health check |
| GET | `/api/v1/health` | Versioned health check |
| GET | `/api/v1/agents/` | List agents |
| GET | `/api/v1/approvals/` | List approval requests |
| POST | `/api/v1/approvals/` | Create an approval request |
| POST | `/api/v1/approvals/{approval_id}/review` | Review an approval request |
| GET | `/api/v1/audit/` | List audit events |
| GET | `/api/v1/audit/{event_id}` | Retrieve an audit event |

Interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Running Tests

From the backend directory, activate the virtual environment and run:

```powershell
python -m pytest -v
```

The project currently has **63 passing backend tests**, including security tests for:

- External-content prompt injection
- Privilege escalation attempts
- Unexpected tool arguments
- Approval action mismatch
- Approval replay
- Missing agent policies

## Current Limitations

AgentShield is a prototype intended for demonstration, learning, and further development.

Current limitations include:

- The enforcement gateway runs in the same Python process as the application.
- Agent identity, role, and provenance are not yet cryptographically authenticated.
- Approval and audit stores are currently in-memory.
- Audit data may be lost when the backend restarts.
- Persistent approval and audit storage, authenticated reviewers, and stronger concurrency controls are still needed.
- The current agent uses rule-based tool selection rather than a fully integrated LLM agent.
- The current provenance model demonstrates the security decision logic but does not provide complete prompt-injection protection for arbitrary LLM workflows.

These limitations are documented intentionally so the prototype's security guarantees are not overstated.

## Future Improvements

- Persistent approval and audit storage
- Authentication and reviewer identity verification
- Stronger agent identity and provenance attestation
- Independent enforcement service
- Database migrations
- More comprehensive risk analysis
- LLM and agent framework integration
- Deployment and monitoring improvements

## Project Summary

AgentShield demonstrates how tool-using AI agents can be protected through a centralized enforcement gateway, least-privilege authorization, provenance-aware policy evaluation, risk-based approval, and audit logging.

The project emphasizes that an AI agent should not be trusted to enforce its own security boundaries. Tool execution must pass through an independent security decision process.