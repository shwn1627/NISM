import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { clearHistory, getHistory } from '../services/api.js'
import { RiskLevelBadge } from '../components/StatusBadge.jsx'

export default function HistoryPage() {
  const [items, setItems] = useState(() => getHistory())
  const [filterLevel, setFilterLevel] = useState('all')
  const [searchTerm, setSearchTerm] = useState('')
  const [sortNewest, setSortNewest] = useState(true)
  const [dateFrom, setDateFrom] = useState('')
  const [dateTo, setDateTo] = useState('')

  useEffect(() => {
    document.title = 'Recent Checks — NiveshaQ'
  }, [])

  const filtered = useMemo(() => {
    return items.filter((item) => {
      if (filterLevel !== 'all' && item.risk_level !== filterLevel) {
        return false
      }
      const created = new Date(item.created_at).getTime()
      if (dateFrom && created < new Date(`${dateFrom}T00:00:00`).getTime()) return false
      if (dateTo && created > new Date(`${dateTo}T23:59:59`).getTime()) return false
      if (searchTerm.trim()) {
        const q = searchTerm.trim().toLowerCase()
        const idMatch = (item.id || '').toLowerCase().includes(q)
        const typeMatch = (item.inputTypes || []).join(' ').toLowerCase().includes(q)
        if (!idMatch && !typeMatch) return false
      }
      return true
    }).sort((a, b) => {
      const diff = new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
      return sortNewest ? -diff : diff
    })
  }, [items, filterLevel, searchTerm, dateFrom, dateTo, sortNewest])

  function handleClear() {
    clearHistory()
    setItems([])
  }

  return (
    <div>
      <section className="section-header" style={{ marginBottom: '24px' }}>
        <span className="eyebrow">Browser-local history</span>
        <h1>Your recent checks</h1>
        <p className="lead">
          Recent checks are saved in this browser. They are not synced across devices. Only safe
          report metadata (report ID, timestamp, input types, and summary risk) is stored—never
          uploaded files or raw submitted text.
        </p>
      </section>

      {items.length > 0 && (
        <section className="history-bento" aria-label="History overview">
          <article className="history-stat-main">
            <span>Total checks</span>
            <strong>{items.length}</strong>
            <p>Saved locally in this browser</p>
          </article>
          <article>
            <span>High-risk reviews</span>
            <strong>{items.filter((item) => item.risk_level === 'high').length}</strong>
          </article>
          <article>
            <span>Latest result</span>
            <strong>{items[0]?.score != null ? `${items[0].score}/100` : 'Not available'}</strong>
          </article>
        </section>
      )}

      {items.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '44px 24px' }}>
          <h2 style={{ marginBottom: '8px' }}>No checks yet</h2>
          <p style={{ color: 'var(--text-secondary)', maxWidth: '46ch', margin: '0 auto 20px' }}>
            No checks yet. When you analyse a promotion, your recent report links will appear here.
          </p>
          <Link to="/dashboard" className="btn btn-primary">
            Check a promotion
          </Link>
        </div>
      ) : (
        <>
          <div className="card" style={{ marginBottom: '20px', padding: '16px 20px' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', flex: 1 }}>
                <input
                  type="search"
                  className="input"
                  style={{ maxWidth: '280px' }}
                  placeholder="Filter by report ID or input type…"
                  aria-label="Filter recent checks"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
                <select
                  className="select"
                  style={{ maxWidth: '220px' }}
                  aria-label="Filter by risk level"
                  value={filterLevel}
                  onChange={(e) => setFilterLevel(e.target.value)}
                >
                  <option value="all">All assessment levels</option>
                  <option value="high">High Risk Indicators</option>
                  <option value="elevated">Elevated Risk Indicators</option>
                  <option value="moderate">Moderate Risk Indicators</option>
                  <option value="low">Lower Risk Indicators</option>
                  <option value="insufficient_evidence">Insufficient Evidence</option>
                </select>
                <input
                  type="date"
                  className="input"
                  aria-label="From date"
                  value={dateFrom}
                  onChange={(e) => setDateFrom(e.target.value)}
                />
                <input
                  type="date"
                  className="input"
                  aria-label="To date"
                  value={dateTo}
                  onChange={(e) => setDateTo(e.target.value)}
                />
                <select
                  className="select"
                  aria-label="Sort recent checks"
                  value={sortNewest ? 'newest' : 'oldest'}
                  onChange={(e) => setSortNewest(e.target.value === 'newest')}
                >
                  <option value="newest">Newest first</option>
                  <option value="oldest">Oldest first</option>
                </select>
              </div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={handleClear}
              >
                Clear browser history
              </button>
            </div>
          </div>

          {filtered.length === 0 ? (
            <div className="card-subtle">
              <p style={{ margin: 0, color: 'var(--text-secondary)' }}>
                No recent checks match the current filter.
              </p>
            </div>
          ) : (
            <>
              {/* Desktop Table */}
              <div className="history-table-wrap">
                <table className="history-table">
                  <thead>
                    <tr>
                      <th>Report ID</th>
                      <th>Date</th>
                      <th>Inputs</th>
                      <th>Checks Run</th>
                      <th>Assessment</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((item) => (
                      <tr key={item.id}>
                        <td><code>{item.id}</code></td>
                        <td style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>
                          {new Date(item.created_at).toLocaleString()}
                        </td>
                        <td>{item.inputTypes?.length ? item.inputTypes.join(', ') : 'None'}</td>
                        <td className="tabular-nums">{item.checksRun?.length || 0} / 4</td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <RiskLevelBadge level={item.risk_level} />
                            {item.score !== null && item.score !== undefined && (
                              <span className="tabular-nums" style={{ fontSize: '13px', fontWeight: 600 }}>
                                {item.score}/100
                              </span>
                            )}
                          </div>
                        </td>
                        <td>
                          <Link
                            to={`/reports/${encodeURIComponent(item.id)}`}
                            className="btn btn-secondary btn-sm"
                          >
                            Open report
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Mobile Stacked Cards */}
              <div className="history-cards-mobile">
                {filtered.map((item) => (
                  <div key={item.id} className="history-item">
                    <div>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', marginBottom: '4px' }}>
                        <code>{item.id}</code>
                        <RiskLevelBadge level={item.risk_level} />
                        {item.score !== null && item.score !== undefined && (
                          <span className="tabular-nums" style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-secondary)' }}>
                            Score: {item.score}/100
                          </span>
                        )}
                      </div>
                      <div style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
                        Inputs: {item.inputTypes?.length ? item.inputTypes.join(', ') : 'None'} ·{' '}
                        Checks run: {item.checksRun?.length || 0} of 4 ·{' '}
                        {new Date(item.created_at).toLocaleString()}
                      </div>
                    </div>
                    <Link
                      to={`/reports/${encodeURIComponent(item.id)}`}
                      className="btn btn-secondary btn-sm"
                    >
                      Open report
                    </Link>
                  </div>
                ))}
              </div>
            </>
          )}
        </>
      )}
    </div>
  )
}
