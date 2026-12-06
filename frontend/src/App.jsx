import { useEffect, useState } from "react";
import "./App.css";
import {
  CheckCircleIcon,
  GithubIcon,
  OverviewIcon,
  PolicyIcon,
  RefreshIcon,
  ShieldIcon,
  TerminalIcon,
  UsersIcon,
} from "./Icons";
import { RingChart } from "./RingChart";

const NAV_ITEMS = [
  { id: "overview", label: "Overview", icon: OverviewIcon },
  { id: "authorization", label: "Authorization", icon: PolicyIcon },
  { id: "approvals", label: "Approvals", icon: CheckCircleIcon, badge: true },
  { id: "audit", label: "Audit Logs", icon: TerminalIcon },
  { id: "agents", label: "Agents", icon: UsersIcon },
];

async function fetchDashboardData() {
  const [agentsResponse, approvalsResponse, auditResponse] = await Promise.all(
    [
      fetch("/api/v1/agents/"),
      fetch("/api/v1/approvals/"),
      fetch("/api/v1/audit/"),
    ]
  );

  if (!agentsResponse.ok || !approvalsResponse.ok || !auditResponse.ok) {
    throw new Error("Could not load dashboard data from the backend.");
  }

  const [agentsData, approvalsData, auditData] = await Promise.all([
    agentsResponse.json(),
    approvalsResponse.json(),
    auditResponse.json(),
  ]);

  return { agentsData, approvalsData, auditData };
}

function App() {
  const [agents, setAgents] = useState([]);
  const [approvals, setApprovals] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reviewingId, setReviewingId] = useState("");
  const [activeSection, setActiveSection] = useState("overview");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const { agentsData, approvalsData, auditData } =
        await fetchDashboardData();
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
    let cancelled = false;

    fetchDashboardData()
      .then(({ agentsData, approvalsData, auditData }) => {
        if (!cancelled) {
          setAgents(agentsData);
          setApprovals(approvalsData);
          setAuditLogs(auditData);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.message || "Something went wrong while loading data.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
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

  const authEvents = auditLogs.filter(
    (event) =>
      event.event_type === "authorization" ||
      event.event_type === "action_blocked"
  );

  const breakdownTotal = Math.max(
    allowedEvents.length + blockedEvents.length + pendingApprovals.length,
    1
  );

  const breakdownData = [
    {
      label: "Allowed",
      value: allowedEvents.length,
      maxValue: breakdownTotal,
      color: "#4ade80",
    },
    {
      label: "Blocked",
      value: blockedEvents.length,
      maxValue: breakdownTotal,
      color: "#f87171",
    },
    {
      label: "Pending",
      value: pendingApprovals.length,
      maxValue: breakdownTotal,
      color: "#facc15",
    },
  ];

  function formatTime(value) {
    if (!value) return "--";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
      return String(value);
    }

    return date.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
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
          <ShieldIcon className="brand-mark" />
          <div className="brand-copy">
            <h1>AgentShield</h1>
            <span>Control Plane</span>
          </div>
        </div>

        <div className="nav-section">
          <div className="nav-label">Navigation</div>
          <nav aria-label="Dashboard sections">
            {NAV_ITEMS.map(({ id, label, icon: Icon, badge }) => (
              <a
                key={id}
                href={`#${id}`}
                className={`nav-item${activeSection === id ? " active" : ""}`}
                onClick={() => setActiveSection(id)}
              >
                <Icon className="nav-icon" />
                <span className="nav-text">{label}</span>
                {badge && (
                  <span className="nav-count">{pendingApprovals.length}</span>
                )}
              </a>
            ))}
          </nav>
        </div>

        <div className="sidebar-footer">
          <div className="gateway-line">
            <span className={`status-dot${error ? " error" : ""}`} />
            <div>
              <strong>{error ? "Gateway unreachable" : "Enforcement active"}</strong>
              <small>FastAPI policy boundary</small>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content" id="overview">
        <header className="topbar">
          <div>
            <div className="breadcrumb">
              AgentShield / <span>Overview</span>
            </div>
            <h2>Security Overview</h2>
          </div>

          <div className="topbar-actions">
            <span className={`connection-pill${error ? " offline" : ""}`}>
              <span className={`status-dot${error ? " error" : ""}`} />
              {error ? "Disconnected" : "API Connected"}
            </span>
            <button
              type="button"
              className="refresh-button"
              onClick={loadDashboard}
              disabled={loading}
            >
              <RefreshIcon className={loading ? "spin" : ""} />
              <span>{loading ? "Syncing" : "Refresh"}</span>
            </button>
          </div>
        </header>

        {error && (
          <div className="alert-banner" role="alert">
            <strong>Backend error:</strong> {error}
          </div>
        )}

        <section className="metrics-strip" aria-label="Key security metrics">
          <article className="metric-card">
            <span className="metric-label">Registered Agents</span>
            <strong className="metric-value">{agents.length}</strong>
            <span className="metric-meta">Active registry records</span>
          </article>

          <article className="metric-card">
            <span className="metric-label">Audit Events</span>
            <strong className="metric-value">{auditLogs.length}</strong>
            <span className="metric-meta">Total recorded executions</span>
          </article>

          <article className="metric-card">
            <span className="metric-label">Blocked Actions</span>
            <strong className="metric-value danger">{blockedEvents.length}</strong>
            <span className="metric-meta">Policy &amp; provenance denials</span>
          </article>

          <article className="metric-card">
            <span className="metric-label">Pending Approvals</span>
            <strong className="metric-value warn">{pendingApprovals.length}</strong>
            <span className="metric-meta">Awaiting operator review</span>
          </article>
        </section>

        <section className="primary-grid">
          <article className="panel" id="authorization">
            <div className="panel-header">
              <div>
                <h3>Authorization Decisions</h3>
                <p>Policy and provenance enforcement results</p>
              </div>
              <a className="panel-link" href="#audit">
                View all logs
              </a>
            </div>

            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Agent</th>
                    <th>Tool</th>
                    <th>Decision</th>
                    <th>Reason</th>
                    <th>Time</th>
                  </tr>
                </thead>

                <tbody>
                  {authEvents.slice(0, 8).map((event) => {
                    const allowed = event.outcome === "allowed";
                    const decision = allowed ? "Allowed" : "Blocked";

                    return (
                      <tr key={event.event_id}>
                        <td className="mono agent-cell">
                          {event.agent_id || "unknown"}
                        </td>
                        <td className="mono tool-cell">
                          {event.tool_name || "--"}
                        </td>
                        <td>
                          <span
                            className={`decision-tag ${
                              allowed ? "allowed" : "blocked"
                            }`}
                          >
                            {decision}
                          </span>
                        </td>
                        <td className="reason-cell">
                          {event.reason || "No decision explanation recorded."}
                        </td>
                        <td className="mono time-cell">
                          {formatTime(event.timestamp)}
                        </td>
                      </tr>
                    );
                  })}

                  {!loading && authEvents.length === 0 && (
                    <tr>
                      <td colSpan="5" className="empty-cell">
                        No authorization decisions recorded yet.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </article>

          <article className="panel telemetry-panel" id="risk">
            <div className="panel-header">
              <div>
                <h3>Decision Breakdown</h3>
                <p>Live event distribution</p>
              </div>
              <span className="mono muted-count">{auditLogs.length} total</span>
            </div>

            <div className="ring-wrap">
              <RingChart
                data={breakdownData}
                size={184}
                centerLabel="Audit events"
                centerValue={auditLogs.length}
              />
            </div>

            <div className="breakdown-list">
              {breakdownData.map((item) => (
                <div className="breakdown-row" key={item.label}>
                  <span
                    className="legend-swatch"
                    style={{ backgroundColor: item.color }}
                  />
                  <span className="legend-label">{item.label}</span>
                  <strong className="mono legend-value">{item.value}</strong>
                </div>
              ))}
            </div>
          </article>
        </section>

        <section className="secondary-grid">
          <article className="panel" id="approvals">
            <div className="panel-header">
              <div>
                <h3>Pending Approvals</h3>
                <p>Actions gated for human sign-off</p>
              </div>
              <span className="mono panel-count">{pendingApprovals.length}</span>
            </div>

            <div className="list-body">
              {pendingApprovals.map((item) => {
                const isBusy = reviewingId === item.approval_id;

                return (
                  <div className="list-row" key={item.approval_id}>
                    <div className="row-copy">
                      <strong className="mono">{item.tool_name}</strong>
                      <span>
                        <span className="mono">{item.agent_id}</span> · Pending review
                      </span>
                    </div>

                    <div className="approval-actions">
                      <button
                        type="button"
                        className="action-btn approve"
                        disabled={isBusy}
                        onClick={() => reviewApproval(item.approval_id, true)}
                      >
                        {isBusy ? "Saving..." : "Approve"}
                      </button>
                      <button
                        type="button"
                        className="action-btn reject"
                        disabled={isBusy}
                        onClick={() => reviewApproval(item.approval_id, false)}
                      >
                        Reject
                      </button>
                    </div>
                  </div>
                );
              })}

              {!loading && pendingApprovals.length === 0 && (
                <p className="empty-state">No pending approval requests.</p>
              )}
            </div>
          </article>

          <article className="panel" id="agents">
            <div className="panel-header">
              <div>
                <h3>Registered Agents</h3>
                <p>Configured identities in registry</p>
              </div>
              <span className="mono panel-count">{agents.length}</span>
            </div>

            <div className="list-body">
              {agents.map((agent, index) => {
                const agentName =
                  agent.name ||
                  agent.agent_id ||
                  agent.id ||
                  `agent_${index + 1}`;

                return (
                  <div className="list-row" key={agent.id || agentName}>
                    <div className="row-copy">
                      <strong className="mono">{agentName}</strong>
                      <span>
                        {agent.description ||
                          formatLabel(agent.role || "Registered agent")}
                      </span>
                    </div>

                    <span className="agent-status">
                      <span className="status-dot" />
                      {formatLabel(agent.status || "Registered")}
                    </span>
                  </div>
                );
              })}

              {!loading && agents.length === 0 && (
                <p className="empty-state">
                  No agents registered in the database.
                </p>
              )}
            </div>
          </article>
        </section>

        <section className="panel audit-panel" id="audit">
          <div className="panel-header">
            <div>
              <h3>Audit Logs</h3>
              <p>Latest security events from the backend store</p>
            </div>
            <span className="mono panel-count">{auditLogs.length} events</span>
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
                    <td className="mono agent-cell">
                      {event.agent_id || "--"}
                    </td>
                    <td className="mono tool-cell">
                      {event.tool_name || "--"}
                    </td>
                    <td>
                      <span
                        className={`outcome-text ${
                          event.outcome === "allowed" ? "allowed" : "blocked"
                        }`}
                      >
                        {formatLabel(event.outcome)}
                      </span>
                    </td>
                    <td className="mono time-cell">
                      {formatTime(event.timestamp)}
                    </td>
                  </tr>
                ))}

                {!loading && auditLogs.length === 0 && (
                  <tr>
                    <td colSpan="5" className="empty-cell">
                      No audit events recorded yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <footer className="footer">
          <span>AgentShield Security Platform</span>
          <div className="footer-right">
            <span className="mono">FastAPI · Control Plane</span>
            <a
              className="github-link"
              href="https://github.com/siddharthakuchana/AgentShield"
              target="_blank"
              rel="noopener noreferrer"
              aria-label="Open AgentShield repository on GitHub"
            >
              <GithubIcon />
              <span>siddharthakuchana/AgentShield</span>
            </a>
          </div>
        </footer>
      </main>
    </div>
  );
}

export default App;
