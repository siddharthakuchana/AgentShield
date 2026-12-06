
flowchart TB
    User["User / Reviewer"]

    subgraph Frontend["Frontend"]
        UI["React Security Dashboard"]
    end

    subgraph Backend["FastAPI Backend"]
        API["REST API Routers"]

        subgraph AgentFlow["Agent Execution"]
            Agent["ToolAgent"]
            Gateway["Enforcement Gateway"]
            Executor["Controlled Tool Executor"]
        end

        subgraph Security["Security Controls"]
            RoleAuth["Role Authorization"]
            Policy["Agent Policy"]
            Provenance["Instruction Provenance"]
            Risk["Risk Assessment"]
            Approval["Human Approval Service"]
        end

        subgraph Tools["Tool Layer"]
            Registry["Tool Registry"]
            Status["System Status Tool"]
            Calculator["Calculator Tool"]
        end

        Audit["Audit Service / In-Memory Store"]
        ApprovalStore["Approval Store - In Memory"]
    end

    subgraph Data["Database"]
        DB["PostgreSQL"]
        AgentModel["Agent Records"]
    end

    User --> UI
    UI --> API
    API --> Agent
    Agent --> Gateway
    Gateway --> Executor

    Executor --> RoleAuth
    Executor --> Policy
    Policy --> Provenance
    Policy --> Risk
    Executor --> Approval
    Approval --> ApprovalStore

    Executor --> Registry
    Registry --> Status
    Registry --> Calculator

    Executor --> Audit
    Approval --> Audit

    API --> AgentModel
    AgentModel --> DB

    API --> Audit
    API --> ApprovalStore
    Audit --> UI
    ApprovalStore --> UI
