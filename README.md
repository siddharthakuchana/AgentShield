# AgentShield

> **Zero-Trust Security, Provenance, Risk-Adaptive Authorization & Audit Framework for AI Agents**

AgentShield is a defense-in-depth security control plane for autonomous AI agents. Instead of trusting an agent or LLM runtime to police its own tool calls, AgentShield places an **out-of-band enforcement boundary (`EnforcementGateway`)** between the agent and every tool execution—enforcing server-assigned RBAC, per-agent allow/deny policies, instruction provenance checks, dynamic risk scoring, cryptographically bound human-in-the-loop (HITL) approvals, and immutable audit logging in PostgreSQL.

---

## Table of Contents

- [Why AgentShield? (Threat Model)](#why-agentshield-threat-model)
- [System Architecture](#system-architecture)
- [Defense-in-Depth Execution Pipeline](#defense-in-depth-execution-pipeline)
- [Cryptographic Human-in-the-Loop Approval Lifecycle](#cryptographic-human-in-the-loop-approval-lifecycle)
- [Database Schema](#database-schema)
- [Core Security Design Decisions (Interview Deep Dive)](#core-security-design-decisions-interview-deep-dive)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Local Development Setup](#local-development-setup)
- [Testing & Security Attack Suite](#testing--security-attack-suite)
- [Current Limitations & Production Hardening Roadmap](#current-limitations--production-hardening-roadmap)

---

## Why AgentShield? (Threat Model)

Autonomous agents bridge untrusted inputs (web pages, tool outputs, user prompts) with privileged actions. AgentShield mitigates five primary failure modes:

| Threat Vector | Description | AgentShield Mitigation |
|---|---|---|
| **Indirect Prompt Injection** | External documents or tool outputs embed instructions attempting to trigger tools. | `InstructionProvenance` blocks `TOOL_OUTPUT`, `EXTERNAL_CONTENT`, and any `trusted=False` context before tool execution. |
| **Privilege Escalation / Confused Deputy** | Caller claims an elevated role or borrows another agent's identity. | Roles are assigned strictly server-side (`AGENT_ROLES`); unknown `agent_id`s fail closed; per-agent `AgentPolicy` overrides role privileges. |
| **Schema Smuggling / Argument Injection** | Extra or malformed parameters passed to tools. | Strict Pydantic schemas (`ConfigDict(extra="forbid")`) reject unexpected keys and invalid types prior to execution. |
| **Approval Replay & TOCTOU Tampering** | Reusing a one-time approval or swapping arguments after human sign-off. | Approvals bind a SHA-256 `action_fingerprint` over `{tool_name, arguments, agent_id}`, verified with `hmac.compare_digest` and transitioned atomically to `CONSUMED`. |
| **Unobservable Execution** | Lack of forensic visibility into why an action ran or was denied. | Every authorization, block, approval review, tool start, and execution outcome is persisted in PostgreSQL (`audit_events`). |

---

## System Architecture

```mermaid
flowchart TB
    Operator["Human Operator / Reviewer"]
    Client["API Caller / Agent Client"]

    subgraph Frontend["Frontend Control Plane (React 19 + Vite)"]
        UI["Security Dashboard (Overview, Authorization, Approvals, Audit Logs, Agents)"]
    end

    subgraph Backend["FastAPI Backend (Control & Enforcement Plane)"]
        API["REST Routers (/health, /api/v1/agents, /api/v1/approvals, /api/v1/audit)"]

        subgraph AgentBoundary["Agent & Enforcement Boundary"]
            Agent["ToolAgent (Selects tool + attaches USER provenance)"]
            Gateway["EnforcementGateway (Mandatory security boundary)"]
            Executor["Controlled Executor - execute_tool() (10-step enforcement pipeline)"]
        end

        subgraph SecurityEngine["Security & Policy Controls"]
            RBAC["Role Authorization (Role -> Permission)"]
            PolicyEval["Agent Policy Evaluator (AGENT_POLICIES + Provenance)"]
            RiskEngine["Risk Scoring Engine (tool + provenance + argument risk)"]
            ApprovalSvc["ApprovalService (SHA-256 Action Fingerprinting)"]
            AuditSvc["AuditService (Structured Event Logger)"]
        end

        subgraph ToolLayer["Tool Layer"]
            Registry["ToolRegistry"]
            Schemas["Pydantic Schemas (extra='forbid')"]
            Tools["Registered Safe Tools (get_system_status, calculate_sum)"]
        end
    end

    subgraph Data["PostgreSQL 17 (Docker)"]
        AgentsTbl[("agents")]
        ApprovalsTbl[("approval_requests")]
        AuditTbl[("audit_events")]
    end

    Operator --> UI
    UI -- "/api/v1/*" --> API
    Client -- "POST /api/v1/agents/execute" --> API

    API --> Agent
    Agent --> Gateway
    Gateway --> Executor

    Executor --> RBAC
    Executor --> PolicyEval
    PolicyEval --> RiskEngine
    Executor --> ApprovalSvc
    Executor --> Schemas
    Executor --> Registry
    Registry --> Tools

    Executor --> AuditSvc
    ApprovalSvc --> AuditSvc

    API --> AgentsTbl
    ApprovalSvc --> ApprovalsTbl
    AuditSvc --> AuditTbl
```

---

## Defense-in-Depth Execution Pipeline

Every tool execution routed through `EnforcementGateway.execute(...)` -> `execute_tool(...)` passes through a deterministic, fail-closed sequence:

```mermaid
sequenceDiagram
    autonumber
    actor Caller as Client / ToolAgent
    participant API as /api/v1/agents/execute
    participant GW as EnforcementGateway
    participant Exec as execute_tool()
    participant RBAC as policy.authorize()
    participant Pol as evaluate_agent_policy()
    participant Risk as assess_risk()
    participant App as ApprovalService
    participant Tool as ToolRegistry & Schema
    participant Audit as AuditService (PostgreSQL)

    Caller->>API: POST {agent_id, task}
    Note over API: Server assigns Role from AGENT_ROLES<br/>(Caller cannot supply role or trust)
    API->>GW: ToolAgent.run() -> execute(tool, args, role, agent_id, provenance)
    GW->>Exec: Forward execution request

    Exec->>RBAC: 1. authorize(role, tool_name)
    alt Role lacks required Permission
        RBAC-->>Exec: False
        Exec->>Audit: Record AUTHORIZATION(DENIED) + ACTION_BLOCKED(DENIED)
        Exec-->>Caller: Raise PermissionError (403)
    end

    Exec->>Pol: 2. evaluate_agent_policy(agent_id, tool_name, provenance)
    Note over Pol: Rejects trusted=False,<br/>TOOL_OUTPUT, EXTERNAL_CONTENT,<br/>unknown agent_id, denied_tools, non-allowed tools
    Pol->>Risk: 3. assess_risk(tool_name, provenance_trusted)
    Risk-->>Pol: RiskAssessment(score, level, factors)

    alt Rejected (Policy / Provenance / High Risk without approval_id)
        Pol-->>Exec: (False, reason)
        Exec->>Audit: Record AUTHORIZATION(DENIED) + ACTION_BLOCKED(DENIED)
        Exec-->>Caller: Raise PermissionError
    else High-Risk & approval_id provided
        Pol-->>Exec: (False, "High-risk action requires approval...")
    end

    Exec->>Tool: 4. Lookup tool & validate args (extra='forbid')
    alt Invalid or extra arguments
        Tool-->>Exec: ValidationError
        Exec-->>Caller: Reject before consuming approval
    end

    opt High-risk approval path
        Exec->>App: 5. consume_approval(approval_id, tool, clean_args, agent_id)
        Note over App: Verify status==APPROVED + constant-time<br/>SHA-256 fingerprint match -> mark CONSUMED
        Exec->>Pol: 6. Re-evaluate policy (approval_verified=True)
    end

    Exec->>Audit: 7. Record AUTHORIZATION(ALLOWED) + TOOL_EXECUTION
    Exec->>Tool: 8. Execute tool(**clean_arguments)
    Exec->>Audit: 9. Record EXECUTION_RESULT(SUCCESS / FAILURE)
    Exec-->>Caller: Return tool output
```

---

## Cryptographic Human-in-the-Loop Approval Lifecycle

High-risk actions (`score >= 70`, i.e., `RiskLevel.HIGH`) cannot execute without an operator-approved token bound to the exact invocation payload.

```mermaid
stateDiagram-v2
    [*] --> PENDING: ApprovalService.create_request() - Computes SHA-256 fingerprint
    PENDING --> APPROVED: POST /api/v1/approvals/{id}/review (approved=true)
    PENDING --> REJECTED: POST /api/v1/approvals/{id}/review (approved=false)
    APPROVED --> CONSUMED: ApprovalService.consume_approval() - Verifies status + hmac.compare_digest
    REJECTED --> [*]: Cannot be consumed (PermissionError)
    CONSUMED --> [*]: Single-use enforced (Replay raises PermissionError)
```

---

## Database Schema

PostgreSQL 17 persists registered agent identities, approval requests, and audit events via SQLAlchemy 2.0 ORM models (`backend/app/models/`):

```mermaid
erDiagram
    AGENTS {
        int id PK
        varchar(100) name
        varchar(500) description
        timestamptz created_at
    }

    APPROVAL_REQUESTS {
        varchar(36) approval_id PK
        varchar(100) tool_name
        json arguments
        varchar(100) agent_id
        varchar(64) action_fingerprint
        varchar(20) status
        timestamptz created_at
        timestamptz reviewed_at
    }

    AUDIT_EVENTS {
        varchar(36) event_id PK
        timestamptz timestamp
        varchar(50) event_type
        varchar(50) outcome
        varchar(100) agent_id
        varchar(100) tool_name
        json arguments
        text reason
        varchar(36) approval_id
        text execution_result
    }

    APPROVAL_REQUESTS ||--o{ AUDIT_EVENTS : "referenced by approval_id"
```

---

## Core Security Design Decisions (Interview Deep Dive)

1. **Separating RBAC (`permissions.py`) from Per-Agent Policy (`agent_policies.py`):**
   - **RBAC** answers *"What can a role do in general?"* (`Role.READ_ONLY`, `Role.CALCULATOR`, `Role.ADMIN`).
   - **AgentPolicy** answers *"What is this specific agent identity permitted or explicitly forbidden from doing?"*
   - Even if an action is invoked with `Role.ADMIN`, `restricted_agent` (`denied_tools={"get_system_status", "calculate_sum"}`) or an unconfigured `unknown_agent` is denied. Explicit `denied_tools` always take precedence over `allowed_tools`.

2. **Fail-Closed Provenance Enforcement (`provenance.py`):**
   - `InstructionProvenance` tracks `source` (`USER`, `AGENT`, `TOOL_OUTPUT`, `EXTERNAL_CONTENT`) and `trusted: bool`.
   - `evaluate_agent_policy` rejects **both** `not provenance.trusted` **and** `source in {TOOL_OUTPUT, EXTERNAL_CONTENT}` regardless of the `trusted` boolean—preventing accidental trust propagation from fetched web content or prior tool outputs.

3. **Argument Validation *Before* Approval Consumption (`executor.py`):**
   - In `execute_tool()`, Pydantic validation (`TOOL_SCHEMAS[name].model_validate(arguments)`) runs **before** `approval_service.consume_approval(...)`.
   - This guarantees: (a) malformed inputs never burn a one-time approval, and (b) the approval fingerprint is verified against normalized `clean_arguments` (`model_dump()`).

4. **Canonical JSON + Constant-Time Fingerprint Verification (`approval.py`, `approval_service.py`):**
   - `calculate_action_fingerprint()` serializes `{tool_name, arguments, agent_id}` with `json.dumps(..., sort_keys=True, separators=(",", ":"))` and hashes with SHA-256.
   - `consume_approval()` checks **two** digests via `hmac.compare_digest`: the stored record against its stored fingerprint (integrity check) and the live request against the stored fingerprint (anti-substitution check).

5. **Server-Side Role Resolution (`api/agents.py`):**
   - `AgentExecutionRequest` accepts only `agent_id` and `task`. The API looks up `AGENT_POLICIES` and `AGENT_ROLES` on the server so clients cannot spoof roles.

6. **Composable Risk Scoring (`risk_engine.py`):**
   - Computes `score = min(tool_risk + provenance_risk + argument_risk, 100)`:
     - Known low-risk tools: `calculate_sum` (`5`), `get_system_status` (`10`); unknown tools default to `80`.
     - Untrusted provenance adds `+50`.
     - Thresholds: `< 30` (`LOW`), `30–69` (`MEDIUM`), `>= 70` (`HIGH`, requiring human approval).

---

## Project Structure

```text
AgentShield/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── agents.py                  # GET /api/v1/agents/, POST /api/v1/agents/execute
│   │   │   ├── approvals.py               # GET/POST /api/v1/approvals/, POST /{id}/review
│   │   │   ├── audit.py                   # GET /api/v1/audit/, GET /api/v1/audit/{event_id}
│   │   │   └── health.py                  # GET /health, GET /api/v1/health
│   │   ├── core/
│   │   │   ├── config.py                  # Env configuration & CORS origins
│   │   │   └── database.py                # SQLAlchemy engine, SessionLocal, Base, get_db
│   │   ├── models/
│   │   │   ├── agent.py                   # Agent ORM model (agents)
│   │   │   ├── approval_request.py        # ApprovalRequestRecord ORM model (approval_requests)
│   │   │   └── audit_event.py             # AuditEventRecord ORM model (audit_events)
│   │   ├── security/
│   │   │   ├── agent_policies.py          # AgentPolicy schema (allowed_tools, denied_tools)
│   │   │   ├── approval.py                # ApprovalStatus & SHA-256 action fingerprinting
│   │   │   ├── approval_service.py        # ApprovalService lifecycle & consume_approval()
│   │   │   ├── approval_store.py          # In-memory ApprovalStore (used in isolated unit tests)
│   │   │   ├── postgres_approval_store.py # PostgreSQL-backed approval persistence
│   │   │   ├── audit.py                   # AuditEvent, AuditEventType, AuditOutcome schemas
│   │   │   ├── audit_service.py           # Shared AuditService
│   │   │   ├── audit_store.py             # PostgreSQL-backed AuditStore
│   │   │   ├── gateway.py                 # EnforcementGateway security boundary
│   │   │   ├── permissions.py             # Role, Permission, ROLE_PERMISSIONS
│   │   │   ├── policy.py                  # Role-to-tool RBAC authorize()
│   │   │   ├── policy_config.py           # Static AGENT_POLICIES registry
│   │   │   ├── policy_evaluator.py        # Provenance + policy + risk evaluation
│   │   │   ├── provenance.py              # InstructionSource & InstructionProvenance
│   │   │   ├── risk.py                    # RiskLevel, RiskFactors, RiskAssessment
│   │   │   └── risk_engine.py             # assess_risk() scoring engine
│   │   ├── tools/
│   │   │   ├── agent.py                   # ToolAgent (routes tasks via EnforcementGateway)
│   │   │   ├── executor.py                # 10-step execute_tool() pipeline
│   │   │   ├── registry.py                # ToolRegistry
│   │   │   ├── safe_tools.py              # get_system_status, calculate_sum
│   │   │   └── schemas.py                 # Strict Pydantic arg schemas (extra="forbid")
│   │   └── main.py                        # FastAPI app factory, DB init, seed agents, routers
│   ├── tests/                             # Unit, workflow, API, and attack simulation tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx                        # Dark security dashboard (Agents, Auth, Approvals, Audit)
│   │   ├── App.css                        # Carbon & Obsidian dark UI theme
│   │   ├── Icons.jsx                      # Monochrome SVG icons + GitHub mark
│   │   ├── RingChart.jsx                  # Interactive SVG decision-breakdown ring chart
│   │   └── index.css                      # Global dark base styles
│   └── vite.config.js                     # Vite dev server (:5173) + proxy (/api, /health -> :8000)
├── infrastructure/
│   └── docker-compose.yml                 # PostgreSQL 17 container + healthcheck + volume
└── docs/
    ├── architecture.md
    ├── security-flow.md
    ├── deployment.md
    └── phase-1-foundation.md
```

---

## API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` & `/api/v1/health` | Service health and metadata |
| `GET` | `/api/v1/agents/` | List registered agents from PostgreSQL |
| `POST` | `/api/v1/agents/execute` | Execute a task (`{agent_id, task}`) via server-assigned role & `EnforcementGateway` |
| `GET` | `/api/v1/approvals/` | List all approval requests |
| `POST` | `/api/v1/approvals/` | Create a pending approval request (`tool_name`, `arguments`, `agent_id`) |
| `POST` | `/api/v1/approvals/{approval_id}/review` | Approve or reject a pending request (`{approved: bool}`) |
| `GET` | `/api/v1/audit/` | List chronological audit events |
| `GET` | `/api/v1/audit/{event_id}` | Retrieve a single audit event by ID |

---

## Local Development Setup

### Prerequisites
- **Docker** (for PostgreSQL 17)
- **Python 3.10+**
- **Node.js 18+ & npm**

### 1. Start PostgreSQL
```powershell
docker compose -f infrastructure/docker-compose.yml up -d
```

### 2. Configure & Run Backend
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```
- Swagger UI: `http://localhost:8000/docs`

### 3. Run Frontend Dashboard
```powershell
cd frontend
npm install
npm run dev
```
- Dashboard UI: `http://localhost:5173` (Vite proxies `/api` and `/health` to `http://localhost:8000`).

---

## Testing & Security Attack Suite

Run the backend test suite (with PostgreSQL running for API/audit/approval DB tests):

```powershell
cd backend
pytest tests/
```

| Test Module | Coverage |
|---|---|
| `test_health.py` | Health check endpoints |
| `test_agents.py` | Agent listing & execution API |
| `test_tools.py` | Tool registry, schemas, RBAC, and external prompt injection blocking |
| `test_policies.py` | Per-agent allow/deny policies & provenance source rejections |
| `test_risk.py` | Risk scoring math, provenance penalties, and score capping |
| `test_risk_policy.py` | High-risk action gating in `evaluate_agent_policy` |
| `test_gateway.py` | `EnforcementGateway` boundary routing & unauthorized call blocking |
| `test_approval_workflow.py` | Pending/Approved/Rejected/Consumed transitions & argument/tool/agent tampering tests |
| `test_audit_api.py` | Audit persistence across allowed, blocked, and reviewed actions |
| `test_security_attacks.py` | Prompt injection, identity spoofing, parameter smuggling, and approval replay attacks |

Frontend verification:
```powershell
cd frontend
npm run lint
npm run build
```

---

## Current Limitations & Production Hardening Roadmap

- **Operator Authentication:** Add JWT/OIDC authentication & RBAC on `/api/v1/approvals/*`, `/api/v1/audit/*`, and `/api/v1/agents/execute`.
- **Dynamic Policy Storage:** Move `AGENT_POLICIES` and `AGENT_ROLES` from static Python dictionaries into versioned DB/OPA policy stores.
- **Database Migrations:** Introduce Alembic migrations instead of `Base.metadata.create_all()` at app startup.
- **Secret Management & Containerization:** Externalize DB credentials via secret managers and add Dockerfiles for backend and frontend.
- **LLM & Sandboxed Tool Adapters:** Connect `ToolAgent` to real LLM tool-calling loops with isolated execution sandboxes for high-risk tools.
