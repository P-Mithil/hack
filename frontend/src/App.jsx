import { useState } from 'react'
import './App.css'

const API_BASE = '/api'

function App() {
  const [countriesInput, setCountriesInput] = useState('India, Germany, Canada')
  const [riskTolerance, setRiskTolerance] = useState('Moderate')
  const [duration, setDuration] = useState('Long-term')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (loading) return

    const countries = countriesInput
      .split(',')
      .map((c) => c.trim())
      .filter(Boolean)

    if (!countries.length) {
      setError('Enter at least one country')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const res = await fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          countries,
          riskTolerance,
          duration,
        }),
      })

      const data = await res.json()

      if (!res.ok) {
        setError(data.detail || 'Request failed')
        return
      }

      setResult(data)
    } catch (err) {
      setError(err.message || 'Network error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header>
        <h1>Global Relocation & Travel Decision Intelligence Engine</h1>
        <p>Analyze countries by travel risk, healthcare, and environmental stability</p>
      </header>

      <form onSubmit={handleSubmit} className="form">
        <div className="field">
          <label htmlFor="countries">Countries (comma-separated)</label>
          <input
            id="countries"
            type="text"
            value={countriesInput}
            onChange={(e) => setCountriesInput(e.target.value)}
            placeholder="India, Germany, Canada"
            disabled={loading}
          />
        </div>

        <div className="row">
          <div className="field">
            <label htmlFor="risk">Risk Tolerance</label>
            <select
              id="risk"
              value={riskTolerance}
              onChange={(e) => setRiskTolerance(e.target.value)}
              disabled={loading}
            >
              <option value="Low">Low</option>
              <option value="Moderate">Moderate</option>
              <option value="High">High</option>
            </select>
          </div>

          <div className="field">
            <label htmlFor="duration">Duration</label>
            <select
              id="duration"
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
              disabled={loading}
            >
              <option value="Short-term">Short-term</option>
              <option value="Long-term">Long-term</option>
            </select>
          </div>
        </div>

        <button type="submit" disabled={loading} className="submit">
          {loading ? (
            <>
              <span className="spinner" aria-hidden />
              Analyzing...
            </>
          ) : (
            'Analyze'
          )}
        </button>
      </form>

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      {result && (
        <section className="results">
          <h2>Ranking</h2>
          <div className="metadata">
            <span>Processing: {result.metadata.processingTimeMs}ms</span>
            <span>Cache hits: {result.metadata.cacheHits}</span>
            <span>Cache misses: {result.metadata.cacheMisses}</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>#</th>
                <th>Country</th>
                <th>Final</th>
                <th>Travel</th>
                <th>Health</th>
                <th>Environment</th>
                <th>Reasoning</th>
                <th>Cache</th>
              </tr>
            </thead>
            <tbody>
              {result.ranking.map((row, i) => (
                <tr key={row.country}>
                  <td>{i + 1}</td>
                  <td>{row.country}</td>
                  <td>{row.finalScore}</td>
                  <td>{row.travelRiskScore}</td>
                  <td>{row.healthScore}</td>
                  <td>{row.environmentScore}</td>
                  <td>
                    <span className="reasoning">{row.reasoning}</span>
                    {row.warnings?.length > 0 && (
                      <ul className="warnings">
                        {row.warnings.map((w, j) => (
                          <li key={j}>{w}</li>
                        ))}
                      </ul>
                    )}
                  </td>
                  <td>
                    <span className={`cache-badge ${row.cacheStatus.toLowerCase()}`}>
                      {row.cacheStatus}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </div>
  )
}

export default App
