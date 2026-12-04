
import { useEffect, useState } from 'react'

const API = 'http://127.0.0.1:5000'

export default function App() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  async function loadAnalytics() {
    try {
      const response = await fetch(`${API}/api/analytics`)
      if (!response.ok) throw new Error(`API returned ${response.status}`)

      const result = await response.json()
      setData(result)
      setError(result.error || '')
    } catch (err) {
      setError('Backend not connected. Please start Flask API.')
    }
  }

  async function startDetection() {
    setLoading(true)
    setMessage('')

    try {
      const response = await fetch(`${API}/api/start`, {
        method: 'POST'
      })

      const result = await response.json()
      setMessage(result.message || 'Detection started')
      await loadAnalytics()
    } catch (err) {
      setError('Unable to start detection. Check Flask backend.')
    } finally {
      setLoading(false)
    }
  }

  async function stopDetection() {
    setLoading(true)
    setMessage('')

    try {
      const response = await fetch(`${API}/api/stop`, {
        method: 'POST'
      })

      const result = await response.json()
      setMessage(result.message || 'Stop request sent')
      await loadAnalytics()
    } catch (err) {
      setError('Unable to stop detection.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAnalytics()

    const timer = setInterval(loadAnalytics, 1000)
    return () => clearInterval(timer)
  }, [])

  const counts = data?.vehicle_counts ?? {}
  const isRunning = data?.is_running ?? false

  return (
    <main className="page">
      <header>
        <div>
          <p className="eyebrow">COMPUTER VISION • TRAFFIC MONITORING</p>
          <h1>Vehicle Analytics</h1>
          <p className="muted">
            Live vehicle detection and traffic insights
          </p>
        </div>

        <span className={`status ${isRunning ? 'online' : 'offline'}`}>
          {isRunning ? '● Detection Running' : '● Detection Stopped'}
        </span>
      </header>

      {error && <div className="notice">{error}</div>}
      {message && <div className="message">{message}</div>}

      <section className="controls">
        <div>
          <h2>Detection Controls</h2>
          <p className="muted">Start or stop vehicle detection</p>
        </div>

        <div className="button-group">
          <button
            className="start-btn"
            onClick={startDetection}
            disabled={loading || isRunning}
          >
            {loading ? 'Please wait...' : '▶ Start Detection'}
          </button>

          <button
            className="stop-btn"
            onClick={stopDetection}
            disabled={loading || !isRunning}
          >
            ■ Stop Detection
          </button>
        </div>
      </section>

      <section className="panel video-panel">
        <h2>Live Camera Feed</h2>

        {isRunning ? (
          <img
            className="video-feed"
            src={`${API}/video_feed`}
            alt="Live vehicle detection feed"
          />
        ) : (
          <div className="video-placeholder">
            <p>Live video is currently stopped.</p>
            <span>Click Start Detection to begin.</span>
          </div>
        )}
      </section>

      <section className="cards">
        <article className="card total">
          <span>Total vehicle detections</span>
          <strong>{data?.total_vehicles ?? 0}</strong>
        </article>

        {['car', 'bus', 'truck', 'motorcycle'].map(type => (
          <article className="card" key={type}>
            <span>{type[0].toUpperCase() + type.slice(1)}</span>
            <strong>{counts[type] ?? 0}</strong>
          </article>
        ))}
      </section>

      <section className="panel">
        <h2>Vehicle Colour Breakdown</h2>
        <div className="chips">
          {Object.entries(data?.color_counts ?? {}).map(([color, count]) => (
            <span className="chip" key={color}>
              {color}: {count}
            </span>
          ))}

          {(!data || Object.keys(data.color_counts ?? {}).length === 0) && (
            <span className="muted">Colour detection not implemented yet.</span>
          )}
        </div>
      </section>

      <section className="panel">
        <h2>Recent Detections</h2>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Vehicle ID</th>
                <th>Type</th>
                <th>Colour</th>
                <th>Timestamp</th>
                <th>Direction</th>
              </tr>
            </thead>

            <tbody>
              {(data?.events ?? []).map(event => (
                <tr key={event.id}>
                  <td>{event.id}</td>
                  <td>{event.vehicle_id ?? '—'}</td>
                  <td>{event.vehicle_type}</td>
                  <td>{event.color ?? 'Unknown'}</td>
                  <td>{new Date(event.timestamp).toLocaleString()}</td>
                  <td>{event.direction ?? '—'}</td>
                </tr>
              ))}

              {data && data.events.length === 0 && (
                <tr>
                  <td colSpan="6">No detections yet.</td>
                </tr>
              )}

              {!data && (
                <tr>
                  <td colSpan="6">Waiting for backend...</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      <footer>Vehicle Analytics System • Development Project</footer>
    </main>
  )
}
