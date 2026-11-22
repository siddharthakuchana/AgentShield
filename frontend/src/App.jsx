import { useState } from 'react'
import './App.css'

function App() {
  const [healthStatus, setHealthStatus] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const checkBackendHealth = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await fetch('/health')
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      const data = await response.json()
      setHealthStatus(data)
    } catch (err) {
      setError('Could not connect to backend. Is the FastAPI server running on port 8000?')
      setHealthStatus(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <header className="header">
        <div className="badge">Phase 1: Foundation</div>
        <h1>AgentShield</h1>
        <p className="subtitle">
          AI Agent Security & Authorization Framework
        </p>
      </header>

      <main className="content">
        <section className="card">
          <h2>Project Scaffold Status</h2>
          <div className="grid">
            <div className="status-item">
              <span className="dot active"></span>
              <div>
                <strong>Backend:</strong> FastAPI Modular Service
              </div>
            </div>
            <div className="status-item">
              <span className="dot active"></span>
              <div>
                <strong>Frontend:</strong> React + Vite Application
              </div>
            </div>
            <div className="status-item">
              <span className="dot active"></span>
              <div>
                <strong>Infrastructure:</strong> Scaffolded for Docker
              </div>
            </div>
            <div className="status-item">
              <span className="dot active"></span>
              <div>
                <strong>Docs:</strong> Architecture & Foundation Specs
              </div>
            </div>
          </div>
        </section>

        <section className="card">
          <h2>Backend Health Check</h2>
          <p className="description">
            Test communication with the FastAPI health endpoint (<code>/health</code>):
          </p>

          <button
            onClick={checkBackendHealth}
            disabled={loading}
            className="btn"
          >
            {loading ? 'Checking...' : 'Check Backend Health'}
          </button>

          {healthStatus && (
            <div className="response success">
              <h3>Backend Status: Healthy</h3>
              <pre>{JSON.stringify(healthStatus, null, 2)}</pre>
            </div>
          )}

          {error && (
            <div className="response error">
              <h3>Connection Status</h3>
              <p>{error}</p>
              <p className="hint">
                Start backend with: <code>uvicorn app.main:app --reload --port 8000</code>
              </p>
            </div>
          )}
        </section>
      </main>

      <footer className="footer">
        <p>AgentShield &bull; Phase 1 Foundation &bull; Ready for future phases</p>
      </footer>
    </div>
  )
}

export default App
