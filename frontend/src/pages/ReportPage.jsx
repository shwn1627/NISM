import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getReport } from '../services/api.js'
import ModuleCard from '../components/ModuleCard.jsx'
import { RiskLevelBadge } from '../components/StatusBadge.jsx'

const MODULE_ORDER = ['media', 'identity', 'investment', 'platform']

export default function ReportPage() {
  const { id } = useParams()
  const [state, setState] = useState({ loadedKey: null, report: null, error: '' })
  const [retryCount, setRetryCount] = useState(0)

  const requestKey = `${id || ''}:${retryCount}`
  const loading = state.loadedKey !== requestKey
  const report = state.loadedKey === requestKey ? state.report : null
  const error = state.loadedKey === requestKey ? state.error : ''

  useEffect(() => {
    document.title = id ? `Report ${id} — NiveshaQ` : 'Report — NiveshaQ'
  }, [id])

  useEffect(() => {
    let active = true

    getReport(id)
      .then((data) => {
        if (active) {
          setState({ loadedKey: requestKey, report: data, error: '' })
        }
      })
      .catch((err) => {
        if (active) {
          setState({
            loadedKey: requestKey,
            report: null,
            error: err instanceof Error ? err.message : 'Could not load report.',
          })
        }
      })

    return () => {
      active = false
    }
  }, [id, requestKey])

  if (loading) {
    return (
      <div className="card" role="status" aria-live="polite" aria-label="Loading report">
        <div className="skeleton-line" style={{ width: '32%', height: '20px' }} />
        <div className="skeleton-line" style={{ width: '58%' }} />
        <div className="skeleton-line" style={{ width: '85%' }} />
        <p style={{ color: 'var(--text-muted)', fontSize: '13.5px', margin: '14px 0 0' }}>
          Retrieving findings for report <code>{id}</code>…
        </p>
      </div>
    )
  }

  if (error || !report) {
    return (
      <div className="card">
        <span className="eyebrow">Report unavailable</span>
        <h1 style={{ fontSize: '1.65rem' }}>Could not open this report</h1>
        <div className="alert alert-error" role="alert" style={{ marginBottom: '20px' }}>
          {error || 'Report data is unavailable.'}
        </div>
        <div className="btn-row">
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => setRetryCount((c) => c + 1)}
          >
            Retry
          </button>
          <Link to="/dashboard" className="btn btn-secondary">
            Back to Dashboard
          </Link>
          <Link to="/history" className="btn btn-secondary">
            View History
          </Link>
        </div>
      </div>
    )
  }

  const overall = report.overall || {}
  const modules = report.modules || {}
  const missingChecks = Array.isArray(overall.missing_checks) ? overall.missing_checks : []
  const rulesTriggered = Array.isArray(overall.rules_triggered) ? overall.rules_triggered : []
  const precautions = Array.isArray(report.precautions) ? report.precautions : []
  const investmentMatches = Array.isArray(modules.investment?.matches)
    ? modules.investment.matches
    : []

  const runModules = MODULE_ORDER.filter((key) => {
    const m = modules[key]
    return (
      m &&
      m.status !== 'not_run' &&
      m.status !== 'not_applicable' &&
      (key === 'media' || (m.risk !== null && m.risk !== undefined))
    )
  })

  const notRunModules = MODULE_ORDER.filter((key) => !runModules.includes(key))
  const runRiskChecks = runModules.filter((key) => key !== 'media').length

  const coverageValue =
    typeof overall.evidence_coverage === 'number'
      ? Math.round(overall.evidence_coverage * 100)
      : null

  return (
    <div>
      {/* Header & Actions */}
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-start', gap: '16px', marginBottom: '24px' }}>
        <div>
          <span className="eyebrow">Pre-investment screening report</span>
          <h1 style={{ marginBottom: '6px' }}>Assessment Report</h1>
          <div style={{ fontSize: '13.5px', color: 'var(--text-muted)', display: 'flex', flexWrap: 'wrap', gap: '14px' }}>
            <span>
              Report ID: <code>{report.id || id}</code>
            </span>
            {report.created_at && (
              <span>Generated: {new Date(report.created_at).toLocaleString()}</span>
            )}
          </div>
        </div>

        <div className="btn-row no-print">
          <Link to="/history" className="btn btn-secondary btn-sm">
            Back to History
          </Link>
          <Link to="/dashboard" className="btn btn-secondary btn-sm">
            Check another promotion
          </Link>
          <button
            type="button"
            className="btn btn-primary btn-sm"
            onClick={() => window.print()}
          >
            Print / Save as PDF
          </button>
        </div>
      </div>

      {/* Executive Summary */}
      <section className="card" style={{ marginBottom: '24px' }} aria-labelledby="overall-heading">
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '12px', marginBottom: '18px' }}>
          <h2 id="overall-heading" style={{ margin: 0 }}>Executive Summary</h2>
          <RiskLevelBadge level={overall.risk_level} />
        </div>

        <div className="report-summary-grid">
          <div className="metric-box">
            <div className="metric-label">Overall Risk Score (Illustrative)</div>
            <div className="metric-value tabular-nums">
              {overall.score !== null && overall.score !== undefined ? `${overall.score} / 100` : 'N/A'}
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>
              Separate from model confidence; not a probability of fraud.
            </div>
          </div>

          <div className="metric-box">
            <div className="metric-label">Evidence Coverage</div>
            <div className="metric-value tabular-nums">
              {coverageValue !== null ? `${coverageValue}%` : '—'}
            </div>
            {coverageValue !== null && (
              <div className="coverage-track" aria-hidden="true">
                <div className="coverage-fill" style={{ width: `${coverageValue}%` }} />
              </div>
            )}
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '6px' }}>
              {runRiskChecks} of 3 fraud-risk checks ran
            </div>
          </div>

          <div className="metric-box">
            <div className="metric-label">Not Checked</div>
            <div className="metric-value tabular-nums">{missingChecks.length}</div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>
              Missing checks are never counted as safe.
            </div>
          </div>
        </div>

        {overall.summary && (
          <p style={{ margin: '0 0 12px', fontSize: '14.5px', color: 'var(--text-secondary)' }}>
            {overall.summary}
          </p>
        )}

        {rulesTriggered.length > 0 && (
          <div className="alert alert-warning" style={{ marginTop: '12px' }}>
            <strong>Aggregation notes:</strong>
            <ul className="clean-list" style={{ marginTop: '6px' }}>
              {rulesTriggered.map((rule, idx) => (
                <li key={idx}>{rule}</li>
              ))}
            </ul>
          </div>
        )}

        {investmentMatches.length > 0 && (
          <div style={{ marginTop: '16px', paddingTop: '14px', borderTop: '1px solid var(--border)' }}>
            <div style={{ fontSize: '12.5px', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--text-muted)', marginBottom: '8px' }}>
              Flagged wording patterns matched
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {investmentMatches.map((m, idx) => (
                <span key={idx} className="highlight-chip" title={m.explanation || m.description}>
                  “{m.matched}”
                </span>
              ))}
            </div>
          </div>
        )}
      </section>

      <section className="report-plain-card" aria-label="Plain-English reading of this report">
        <div>
          <span>Plain-English takeaway</span>
          <h2>
            {overall.risk_level === 'high'
              ? 'Several warning signs deserve caution.'
              : overall.risk_level === 'elevated'
                ? 'Strong signals warrant independent verification.'
                : overall.risk_level === 'insufficient_evidence'
                  ? 'There is not enough evidence to judge confidently.'
                  : 'The available evidence is limited—do not treat this as a pass.'}
          </h2>
        </div>
        <ul>
          <li>Risk describes the strength of available indicators.</li>
          <li>Missing checks do not become safe checks.</li>
          <li>Use official sources before transferring money.</li>
        </ul>
      </section>

      {/* Extracted Promotional Text (OCR) - Optional Collapsible Dropdown */}
      {report.ocr && report.ocr.status !== 'not_run' && (
        <details className="card" style={{ marginBottom: '24px' }}>
          <summary
            style={{
              cursor: 'pointer',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: '10px',
              listStyle: 'none',
            }}
          >
            <span style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              Extracted Promotional Text (OCR) <span style={{ fontSize: '13px', fontWeight: 500, color: 'var(--text-muted)' }}>(Click to expand)</span>
            </span>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
              {typeof report.ocr.confidence === 'number' && (
                <span className="badge badge-slate tabular-nums">
                  OCR confidence: {report.ocr.confidence}%
                </span>
              )}
              <span
                className={`badge ${
                  report.ocr.status === 'extracted'
                    ? 'badge-emerald'
                    : report.ocr.status === 'error'
                      ? 'badge-crimson'
                      : 'badge-slate'
                }`}
              >
                {report.ocr.status === 'extracted'
                  ? `Text extracted (${report.ocr.regions_detected || 0} line${report.ocr.regions_detected === 1 ? '' : 's'})`
                  : report.ocr.status === 'error'
                    ? 'OCR error'
                    : 'No text detected'}
              </span>
            </div>
          </summary>
          <div style={{ marginTop: '14px' }}>

          {report.ocr.status === 'extracted' && report.ocr.text ? (
            <>
              <div style={{ fontSize: '12.5px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px' }}>
                Original extracted text
              </div>
              <pre
                style={{
                  margin: '0 0 12px',
                  padding: '14px',
                  background: 'var(--bg-page)',
                  border: '1px solid var(--border)',
                  borderRadius: 'var(--radius-sm)',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '13px',
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                  color: 'var(--text-primary)',
                }}
              >
                {report.ocr.text}
              </pre>

              {report.ocr.normalized_text && report.ocr.normalized_text !== report.ocr.text && (
                <div style={{ marginBottom: '12px' }}>
                  <div style={{ fontSize: '12.5px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px' }}>
                    Normalised text (used for downstream checks)
                  </div>
                  <pre
                    style={{
                      margin: '0 0 8px',
                      padding: '14px',
                      background: 'var(--bg-subtle)',
                      border: '1px solid var(--border)',
                      borderRadius: 'var(--radius-sm)',
                      fontFamily: 'var(--font-mono)',
                      fontSize: '13px',
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                      color: 'var(--text-primary)',
                    }}
                  >
                    {report.ocr.normalized_text}
                  </pre>
                  {Array.isArray(report.ocr.normalizations_applied) &&
                    report.ocr.normalizations_applied.length > 0 && (
                      <ul className="clean-list" style={{ fontSize: '12.5px', color: 'var(--text-secondary)' }}>
                        {report.ocr.normalizations_applied.map((note, idx) => (
                          <li key={idx}>{note}</li>
                        ))}
                      </ul>
                    )}
                </div>
              )}
            </>
          ) : (
            <p style={{ margin: '0 0 12px', color: 'var(--text-secondary)', fontSize: '14px' }}>
              {report.ocr.error || 'No visible text was detected in the uploaded image or video frames.'}
            </p>
          )}

          {report.extracted_entities &&
            (report.extracted_entities.urls?.length > 0 ||
              report.extracted_entities.registration_numbers?.length > 0) && (
              <div style={{ fontSize: '13.5px', color: 'var(--text-secondary)', marginBottom: '10px' }}>
                {report.extracted_entities.urls?.length > 0 && (
                  <div>
                    <strong>Extracted URLs:</strong> {report.extracted_entities.urls.join(', ')}
                  </div>
                )}
                {report.extracted_entities.registration_numbers?.length > 0 && (
                  <div>
                    <strong>Extracted SEBI Registration Numbers:</strong>{' '}
                    {report.extracted_entities.registration_numbers.join(', ')}
                  </div>
                )}
              </div>
            )}

          {Array.isArray(report.ocr.limitations) && report.ocr.limitations.length > 0 && (
            <ul className="clean-list" style={{ fontSize: '12.5px', color: 'var(--text-muted)' }}>
              {report.ocr.limitations.map((lim, idx) => (
                <li key={idx}>{lim}</li>
              ))}
            </ul>
          )}
          </div>
        </details>
      )}

      {/* Checks That Ran */}
      <section className="section" style={{ marginTop: '32px' }} aria-labelledby="ran-heading">
        <div className="section-header">
          <h2 id="ran-heading">Checks run ({runModules.length})</h2>
        </div>
        {runModules.length === 0 ? (
          <div className="card-subtle">
            <p style={{ margin: 0, color: 'var(--text-secondary)' }}>
              No checks could run from the submitted inputs. Submit promotional text, a URL, or a
              registration number to see module findings.
            </p>
          </div>
        ) : (
          <div className="grid-2">
            {runModules.map((key) => (
              <ModuleCard key={key} moduleKey={key} data={modules[key]} />
            ))}
          </div>
        )}
      </section>

      {/* Checks Not Run */}
      {notRunModules.length > 0 && (
        <section className="section" style={{ marginTop: '32px' }} aria-labelledby="not-run-heading">
          <div className="section-header">
            <h2 id="not-run-heading">Not checked ({notRunModules.length})</h2>
            <p>
              These checks did not run or lacked input. They are excluded from the weighted score
              and are never treated as a pass.
            </p>
          </div>
          <div className="grid-2">
            {notRunModules.map((key) => (
              <ModuleCard key={key} moduleKey={key} data={modules[key] || { status: 'not_run' }} />
            ))}
          </div>
        </section>
      )}

      {/* Before You Act */}
      <section className="section" style={{ marginTop: '32px' }} aria-labelledby="precautions-heading">
        <div className="card">
          <h2 id="precautions-heading">Before you act</h2>
          <ul className="clean-list" style={{ fontSize: '14.5px', marginBottom: '16px' }}>
            {precautions.length > 0 ? (
              precautions.map((item, idx) => <li key={idx}>{item}</li>)
            ) : (
              <>
                <li>Independently visit official websites instead of using links in the promotion.</li>
                <li>Verify any intermediary on SEBI’s official intermediaries directory.</li>
                <li>Do not rely on contact details or screenshots supplied in the promotion.</li>
                <li>Do not transfer money solely on the basis of promotional claims.</li>
              </>
            )}
          </ul>
          {report.disclaimer && (
            <div className="card-subtle" style={{ fontSize: '13.5px', color: 'var(--text-secondary)' }}>
              <strong>Disclaimer:</strong> {report.disclaimer}
            </div>
          )}
        </div>
      </section>
    </div>
  )
}
