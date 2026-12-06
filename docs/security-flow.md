
# AgentShield Security Flow

```mermaid
flowchart TD
    A["User submits task"] --> B["Agent execution API"]
    B --> C{"Known agent ID and configured policy?"}

    C -- No --> D["Reject request"]
    C -- Yes --> E["Assign server-side role"]

    E --> F["ToolAgent selects tool"]
    F --> G["Enforcement Gateway"]
    G --> H["Controlled Executor"]

    H --> I{"Role authorized?"}
    I -- No --> X["Deny action"]
    I -- Yes --> J["Evaluate agent policy"]

    J --> K{"Policy and provenance allow?"}
    K -- No --> L{"Approval required?"}
    L -- No --> X
    L -- Yes --> M{"Valid approval for exact action?"}
    M -- No --> X
    M -- Yes --> N["Validate tool arguments"]

    K -- Yes --> N
    N --> O{"Arguments valid?"}
    O -- No --> X
    O -- Yes --> P["Final policy check"]

    P --> Q{"Execution allowed?"}
    Q -- No --> X
    Q -- Yes --> R["Execute registered tool"]

    R --> S{"Tool succeeded?"}
    S -- Yes --> T["Record successful outcome"]
    S -- No --> U["Record failed outcome"]

    X --> V["Record denied / blocked event"]
    T --> W["Return result"]
    U --> Y["Return execution error"]
    V --> Z["Return rejection"]
```

## Security principles

- Least privilege: each agent receives only the permissions it needs.
- Policy enforcement: agent-specific policies can explicitly deny tools.
- Provenance awareness: instruction origin influences policy evaluation.
- Risk-adaptive access: high-risk actions can require human approval.
- Approval integrity: approval is bound to the exact tool, arguments, and agent.
- Auditability: authorization and execution outcomes are recorded.

