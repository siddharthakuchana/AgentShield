import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [agents, setAgents] = useState([]);
  const [approvals, setApprovals] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reviewingId, setReviewingId] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [agentsResponse, approvalsResponse, auditResponse] =
        await Promise.all([
          fetch("/api/v1/agents/"),
          fetch("/api/v1/approvals/"),
          fetch("/api/v1/audit/"),
        ]);

      if (
        !agentsResponse.ok ||
        !approvalsResponse.ok ||
        !auditResponse.ok
      ) {
        throw new Error("Could not load dashboard data from the backend.");
      }

      const agentsData = await agentsResponse.json();
      const approvalsData = await approvalsResponse.json();
      const auditData = await auditResponse.json();

      setAgents(agentsData);
      setApprovals(approvalsData);
      setAuditLogs(auditData);
    } catch (err) {
      setError(err.message || "Something went wrong while loading data.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  async function reviewApproval(approvalId, approved) {
    setReviewingId(approvalId);
    setError("");

    try {
      const response = await fetch(
        `/api/v1/approvals/${approvalId}/review`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ approved }),
        }
      );

      if (!response.ok) {
        const responseData = await response.json();
        throw new Error(
          responseData.detail || "Approval review failed."
        );
      }

      await loadDashboard();
    } catch (err) {
      setError(err.message || "Could not submit approval decision.");
    } finally {
      setReviewingId("");
    }
  }

  const pendingApprovals = approvals.filter(
    (item) => item.status === "pending"
  );

  const allowedEvents = auditLogs.filter(
    (event) => event.outcome === "allowed"
  );

  const blockedEvents = auditLogs.filter(
    (event) =>
      event.outcome === "denied" ||
      event.event_type === "action_blocked"
  );

  function formatTime(value) {
    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
      return String(value);
    }

    return date.toLocaleTimeString();
  }

  function formatLabel(value) {
    if (!value) return "Unknown";

    return String(value)
      .replaceAll("_", " ")
      .replace(/\b\w/g, (letter) => letter.toUpperCase());
  }

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">A</div>
          <div>
            <h1>AgentShield</h1>
            <span>Agent Security Platform</span>
          </div>
        </div>

        <div className="nav-label">PLATFORM</div>

        <nav>
          <a className="nav-item active" href="#overview">
            ▦ <span>Overview</span>
          </a>
          <a className="nav-item" href="#authorization">
            ◇ <span>Authorization</span>
          </a>
          <a className="nav-item" href="#approvals">
            ✓ <span>Approvals</span>
            <b>{pendingApprovals.length}</b>
          </a>
          <a className="nav-item" href="#audit">
            ≡ <span>Audit Logs</span>
          </a>
          <a className="nav-item" href="#agents">
            ◉ <span>Agents</span>
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot" />
            <div>
              <strong>Enforcement active</strong>
              <small>Security gateway online</small>
            </div>
          </div>

          <div className="user-profile">
            <div className="avatar">AD</div>
            <div>
              <strong>Administrator</strong>
              <small>Security operator</small>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content" id="overview">
        <header className="topbar">
          <div>
            <div className="breadcrumb">
              Workspace / <strong>Security overview</strong>
            </div>
            <h2>Security overview</h2>
          </div>

          <div className="topbar-right">
            <span className="live-indicator">
              <span className="status-dot" /> Live backend data
            </span>
            <button
              className="icon-button"
              aria-label="Refresh dashboard"
              onClick={loadDashboard}
            >
              ↻
            </button>
          </div>
        </header>

        <section className="welcome">
          <div>
            <p className="eyebrow">AGENTSHIELD CONTROL CENTER</p>
            <h3>Security at a glance</h3>
            <p>
              Monitor agent behavior, authorization decisions, and security events.
            </p>
          </div>
          <div className="date-chip">● Live monitoring</div>
        </section>

        {loading && (
          <div className="panel">
            Loading dashboard data from AgentShield API...
          </div>
        )}

        {error && (
          <div className="panel" role="alert">
            <strong>Backend error:</strong> {error}
          </div>
        )}

        <section className="overview-grid">
          <article className="metric-card">
            <div className="metric-top">
              <span>Registered agents</span>
              <span className="metric-indicator green" />
            </div>
            <strong className="metric-value">{agents.length}</strong>
            <p>From backend database</p>
          </article>

          <article className="metric-card">
            <div className="metric-top">
              <span>Audit events</span>
              <span className="metric-indicator blue" />
            </div>
            <strong className="metric-value">{auditLogs.length}</strong>
            <p>Recorded security events</p>
          </article>

          <article className="metric-card">
            <div className="metric-top">
              <span>Blocked actions</span>
              <span className="metric-indicator red" />
            </div>
            <strong className="metric-value">{blockedEvents.length}</strong>
            <p>Denied or blocked events</p>
          </article>

          <article className="metric-card">
            <div className="metric-top">
              <span>Pending approvals</span>
              <span className="metric-indicator amber" />
            </div>
            <strong className="metric-value">
              {pendingApprovals.length}
            </strong>
            <p>Waiting for review</p>
          </article>
        </section>

        <section className="content-grid">
          
          <article className="panel authorization-panel" id="authorization">
  <div className="panel-header">
    <div>
      <h3>Authorization decisions</h3>
      <p>Why AgentShield allowed or blocked an action</p>
    </div>
    <a href="#audit">View audit logs →</a>
  </div>

  <div className="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Agent</th>
          <th>Action</th>
          <th>Decision</th>
          <th>Security explanation</th>
          <th>Time</th>
        </tr>
      </thead>

      <tbody>
        {auditLogs
          .filter(
            (event) =>
              event.event_type === "authorization" ||
              event.event_type === "action_blocked"
          )
          .slice(0, 8)
          .map((event) => {
            const allowed = event.outcome === "allowed";
            const decision = allowed ? "Allowed" : "Blocked";

            return (
              <tr key={event.event_id}>
                <td className="agent-name">
                  {event.agent_id || "Unknown"}
                </td>

                <td>{event.tool_name || "—"}</td>

                <td>
                  <span
                    className={`decision ${decision.toLowerCase()}`}
                  >
                    {decision}
                  </span>
                </td>

                <td>
                  {event.reason || "No decision explanation recorded."}
                </td>

                <td className="time">
                  {formatTime(event.timestamp)}
                </td>
              </tr>
            );
          })}

        {!loading &&
          auditLogs.filter(
            (event) =>
              event.event_type === "authorization" ||
              event.event_type === "action_blocked"
          ).length === 0 && (
            <tr>
              <td colSpan="5">
                No authorization decisions recorded yet.
              </td>
            </tr>
          )}
      </tbody>
    </table>
  </div>
          </article>


          <article className="panel risk-panel" id="risk">
            <div className="panel-header">
              <div>
                <h3>Risk assessment</h3>
                <p>Risk engine status</p>
              </div>
            </div>

            <div className="risk-score">
              <div className="risk-ring">
                <strong>—</strong>
                <span>NOT CONNECTED</span>
              </div>
            </div>

            <div className="risk-legend">
              <p>
                Risk assessments are currently calculated inside the backend.
              </p>
              <p>
                A dedicated risk API endpoint is needed to display live risk
                scores here.
              </p>
            </div>
          </article>
        </section>

        <section className="content-grid lower-grid">
          <article className="panel" id="approvals">
            <div className="panel-header">
              <div>
                <h3>Pending approvals</h3>
                <p>Actions waiting for human review</p>
              </div>
              <span className="count-badge">{pendingApprovals.length}</span>
            </div>

            <div className="approval-list">
              {pendingApprovals.map((item) => (
                <div className="approval-item" key={item.approval_id}>
                  <div className="approval-icon">!</div>

                  <div className="approval-info">
                    <strong>{item.tool_name}</strong>
                    <span>
                      {item.agent_id} · Pending review
                    </span>
                  </div>

                  <div>
                    <button
                      className="review-button"
                      disabled={reviewingId === item.approval_id}
                      onClick={() =>
                        reviewApproval(item.approval_id, true)
                      }
                    >
                      {reviewingId === item.approval_id
                        ? "Working..."
                        : "Approve"}
                    </button>

                    <button
                      className="review-button"
                      disabled={reviewingId === item.approval_id}
                      onClick={() =>
                        reviewApproval(item.approval_id, false)
                      }
                    >
                      Reject
                    </button>
                  </div>
                </div>
              ))}

              {!loading && pendingApprovals.length === 0 && (
                <p>No pending approval requests.</p>
              )}
            </div>
          </article>

          <article className="panel" id="agents">
            <div className="panel-header">
              <div>
                <h3>Agent activity</h3>
                <p>Registered agent records</p>
              </div>
              <span>{agents.length} agents</span>
            </div>

            <div className="agent-list">
              {agents.map((agent, index) => {
                const agentName =
                  agent.name ||
                  agent.agent_id ||
                  agent.id ||
                  `Agent ${index + 1}`;

                return (
                  <div className="agent-item" key={agent.id || agentName}>
                    <div className="agent-avatar">AI</div>

                    <div className="agent-info">
                      <strong>{agentName}</strong>
                      <span>{formatLabel(agent.role || "Registered agent")}</span>
                    </div>

                    <div className="agent-status">
                      <span className="status-dot" />
                      {formatLabel(agent.status || "Registered")}
                    </div>
                  </div>
                );
              })}

              {!loading && agents.length === 0 && (
                <p>No agents registered in the database.</p>
              )}
            </div>
          </article>
        </section>

        <section className="panel" id="audit">
          <div className="panel-header">
            <div>
              <h3>Audit logs</h3>
              <p>Latest security events from the backend</p>
            </div>
            <span>{auditLogs.length} events</span>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Event</th>
                  <th>Agent</th>
                  <th>Tool</th>
                  <th>Outcome</th>
                  <th>Time</th>
                </tr>
              </thead>

              <tbody>
                {auditLogs.slice(0, 10).map((event) => (
                  <tr key={event.event_id}>
                    <td>{formatLabel(event.event_type)}</td>
                    <td className="agent-name">
                      {event.agent_id || "—"}
                    </td>
                    <td>{event.tool_name || "—"}</td>
                    <td>{formatLabel(event.outcome)}</td>
                    <td className="time">
                      {formatTime(event.timestamp)}
                    </td>
                  </tr>
                ))}

                {!loading && auditLogs.length === 0 && (
                  <tr>
                    <td colSpan="5">No audit events recorded yet.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <footer className="footer">
          <span>AgentShield Security Platform</span>
          <span>Connected to FastAPI · Live API data</span>
        </footer>
      </main>
    </div>
  );
}

export default App;