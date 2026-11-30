import { useEffect, useState } from 'react'
import { API_BASE_URL, apiGet } from './api/client'
import './App.css'

type HealthResponse = {
  status: string
}

function App() {
  const [connection, setConnection] = useState<
    'checking' | 'online' | 'offline'
  >('checking')
  const [detail, setDetail] = useState('Contacting the FastAPI service.')
  const [lastChecked, setLastChecked] = useState<string | null>(null)
  const [checkNumber, setCheckNumber] = useState(0)

  useEffect(() => {
    let isCurrent = true

    apiGet<HealthResponse>('/health')
      .then(({ status }) => {
        if (!isCurrent) return
        if (status === 'ok') {
          setConnection('online')
          setDetail('The API returned a healthy response.')
        } else {
          setConnection('offline')
          setDetail(`Unexpected health status: ${status}`)
        }
      })
      .catch((error: unknown) => {
        if (!isCurrent) return
        setConnection('offline')
        setDetail(
          error instanceof Error ? error.message : 'The API could not be reached.',
        )
      })
      .finally(() => {
        if (isCurrent) setLastChecked(new Date().toLocaleTimeString())
      })

    return () => {
      isCurrent = false
    }
  }, [checkNumber])

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="wordmark" href="/" aria-label="NetPulse home">
          NetPulse<span> / API</span>
        </a>
        <p className="topbar-note">LOCAL SERVICE MONITOR</p>
      </header>

      <section className="overview" aria-labelledby="page-title">
        <div className="intro">
          <p className="eyebrow">
            SYSTEM CHECK <span>01</span>
          </p>
          <h1 id="page-title">
            Backend
            <br />
            <em>connection</em>
          </h1>
          <p className="intro-copy">
            A live health check against the NetPulse FastAPI service.
          </p>
        </div>

        <section
          className={`status-panel ${connection}`}
          aria-label="Backend connection status"
          aria-live="polite"
        >
          <p className="panel-label">SERVICE STATUS</p>
          <div className="status-readout">
            <span className="status-mark" aria-hidden="true" />
            <h2>
              {connection === 'checking'
                ? 'Checking'
                : connection === 'online'
                  ? 'Connected'
                  : 'Unavailable'}
            </h2>
          </div>
          <p className="status-detail">{detail}</p>

          <dl className="service-details">
            <div>
              <dt>HEALTH ENDPOINT</dt>
              <dd>
                <code>{API_BASE_URL}/health</code>
              </dd>
            </div>
            <div>
              <dt>LAST CHECKED</dt>
              <dd>{lastChecked ?? 'Waiting for response'}</dd>
            </div>
          </dl>

          <button
            className="check-button"
            type="button"
            disabled={connection === 'checking'}
            onClick={() => {
              setConnection('checking')
              setDetail('Contacting the FastAPI service.')
              setCheckNumber((previous) => previous + 1)
            }}
          >
            Check again
          </button>
        </section>
      </section>

      <footer className="footer">
        <span>NETPULSE / DEVELOPMENT</span>
        <span>FASTAPI / REACT</span>
      </footer>
    </main>
  )
}

export default App
