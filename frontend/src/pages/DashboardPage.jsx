import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { analyze, getHistory } from '../api.js'
import { UploadCloudIcon } from '../components/Icons.jsx'
import { RiskLevelBadge } from '../components/StatusBadge.jsx'

const SAMPLE_SCENARIOS = [
  {
    id: 'simulated-high-risk',
    label: 'Simulated: High-pressure WhatsApp pitch',
    text: 'Urgent last chance! Join our VIP WhatsApp group today only for guaranteed returns of 25% weekly—100% risk-free stock tips.',
    url: 'http://sebi-profit-vip.xyz/join',
    registrationNo: 'INVALID123',
    mockMediaOn: true,
  },
  {
    id: 'simulated-official',
    label: 'Simulated: Official portal check',
    text: 'Reviewing intermediary registration details before investing in a mutual fund.',
    url: 'https://www.sebi.gov.in/intermediaries.html',
    registrationNo: 'INH000000001',
    mockMediaOn: false,
  },
]

const MAX_FILE_BYTES = 50 * 1024 * 1024 // 50 MB
const ALLOWED_MIME_PREFIXES = ['image/', 'video/']

export default function DashboardPage() {
  const navigate = useNavigate()
  const [file, setFile] = useState(null)
  const [isDragOver, setIsDragOver] = useState(false)
  const [fileInvalid, setFileInvalid] = useState(false)
  const [text, setText] = useState('')
  const [url, setUrl] = useState('')
  const [registrationNo, setRegistrationNo] = useState('')
  const [mockMediaOn, setMockMediaOn] = useState(false)
  const [validationError, setValidationError] = useState('')
  const [serverError, setServerError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [progressStage, setProgressStage] = useState('')
  const [recentHistory] = useState(() => getHistory().slice(0, 4))

  useEffect(() => {
    document.title = 'Dashboard — NiveshaQ'
  }, [])

  function validateAndSetFile(selected) {
    setValidationError('')
    setFileInvalid(false)
    if (!selected) {
      setFile(null)
      return
    }
    const isAllowedType = ALLOWED_MIME_PREFIXES.some((prefix) =>
      (selected.type || '').startsWith(prefix)
    )
    if (!isAllowedType) {
      setFile(null)
      setFileInvalid(true)
      setValidationError(
        'Unsupported file type. Please select an image (JPEG, PNG, WebP, GIF) or video (MP4, WebM, MOV).'
      )
      return
    }
    if (selected.size > MAX_FILE_BYTES) {
      setFile(null)
      setFileInvalid(true)
      setValidationError('File exceeds the 50 MB size limit. Please choose a smaller image or video.')
      return
    }
    setFile(selected)
  }

  function handleFileChange(e) {
    validateAndSetFile(e.target.files?.[0] || null)
  }

  function handleDrop(e) {
    e.preventDefault()
    setIsDragOver(false)
    if (submitting) return
    const dropped = e.dataTransfer?.files?.[0] || null
    validateAndSetFile(dropped)
  }

  function applySample(sample) {
    setFile(null)
    setFileInvalid(false)
    setText(sample.text)
    setUrl(sample.url)
    setRegistrationNo(sample.registrationNo)
    setMockMediaOn(sample.mockMediaOn)
    setValidationError('')
    setServerError('')
  }

  function handleReset() {
    setFile(null)
    setFileInvalid(false)
    setText('')
    setUrl('')
    setRegistrationNo('')
    setMockMediaOn(false)
    setValidationError('')
    setServerError('')
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setValidationError('')
    setServerError('')

    const hasAnyInput = Boolean(
      file || text.trim() || url.trim() || registrationNo.trim() || mockMediaOn
    )
    if (!hasAnyInput) {
      setValidationError(
        'Please upload an image or video, or provide promotional text, a URL, or a registration number before running a check.'
      )
      return
    }

    setSubmitting(true)
    setProgressStage('Submitting your material…')

    const t1 = setTimeout(() => setProgressStage('Running available checks…'), 400)
    const t2 = setTimeout(() => setProgressStage('Preparing your report…'), 900)

    try {
      const report = await analyze({
        file,
        text: text.trim(),
        url: url.trim(),
        registrationNo: registrationNo.trim(),
        mockMediaOn,
      })
      navigate(`/reports/${encodeURIComponent(report.id)}`)
    } catch (err) {
      setServerError(
        err instanceof Error
          ? err.message
          : 'An unexpected error occurred while analysing the promotion.'
      )
    } finally {
      clearTimeout(t1)
      clearTimeout(t2)
      setSubmitting(false)
      setProgressStage('')
    }
  }

  const dropClass = [
    'file-drop',
    isDragOver ? 'drag-over' : '',
    file ? 'has-file' : '',
    fileInvalid ? 'invalid' : '',
  ]
    .filter(Boolean)
    .join(' ')

  return (
    <div>
      <section className="section-header" style={{ marginBottom: '28px' }}>
        <span className="eyebrow">Pre-investment screening</span>
        <h1>Check an investment promotion</h1>
        <p className="lead">
          Submit the media, wording, or link you received. NiveshaQ will run the relevant available
          checks and explain what they found—and what they could not check.
        </p>
      </section>

      <div className="dashboard-layout">
        {/* Main Submission Form */}
        <div className="card">
          <div style={{ marginBottom: '20px', paddingBottom: '16px', borderBottom: '1px solid var(--border)' }}>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
              Simulated / Educational Examples (no real public figures):
            </div>
            <div className="btn-row">
              {SAMPLE_SCENARIOS.map((sample) => (
                <button
                  key={sample.id}
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={() => applySample(sample)}
                  disabled={submitting}
                >
                  {sample.label}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleSubmit} className="form-stack" noValidate>
            <div className="field-group">
              <label htmlFor="promo-media" className="field-label">
                Image or video (optional)
              </label>
              <div
                className={dropClass}
                onDragOver={(e) => {
                  e.preventDefault()
                  if (!submitting) setIsDragOver(true)
                }}
                onDragLeave={() => setIsDragOver(false)}
                onDrop={handleDrop}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                  <span style={{ color: 'var(--brand-accent)' }}>
                    <UploadCloudIcon size={22} />
                  </span>
                  <div style={{ fontSize: '14px', fontWeight: 500 }}>
                    Drag &amp; drop an image or video here, or choose a file
                  </div>
                </div>
                <input
                  id="promo-media"
                  type="file"
                  accept="image/*,video/*"
                  onChange={handleFileChange}
                  disabled={submitting}
                  style={{ width: '100%' }}
                />
                {file ? (
                  <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '8px', marginTop: '10px', paddingTop: '10px', borderTop: '1px solid var(--status-emerald-border)' }}>
                    <span style={{ fontSize: '13.5px', color: 'var(--text-primary)' }}>
                      Selected: <strong>{file.name}</strong> ({(file.size / (1024 * 1024)).toFixed(2)} MB)
                    </span>
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => {
                        setFile(null)
                        setFileInvalid(false)
                      }}
                      disabled={submitting}
                    >
                      Remove file
                    </button>
                  </div>
                ) : (
                  <p className="field-hint" style={{ margin: '8px 0 0' }}>
                    Images (JPEG, PNG, WebP, GIF) and videos (MP4, WebM, MOV) up to 50 MB. Visible
                    text in uploaded media is extracted via OCR and analysed alongside any text you
                    paste below.
                  </p>
                )}
              </div>
            </div>

            <div className="field-group">
              <label htmlFor="promo-text" className="field-label">
                Promotional text or message
              </label>
              <textarea
                id="promo-text"
                className="textarea"
                placeholder="Paste the ad copy, WhatsApp/Telegram message, or return promises here…"
                value={text}
                onChange={(e) => setText(e.target.value)}
                disabled={submitting}
              />
              <span className="field-hint">
                Identity/endorsement findings depend on available claims in text and trusted
                references.
              </span>
            </div>

            <div className="grid-2">
              <div className="field-group">
                <label htmlFor="promo-url" className="field-label">
                  Website or invite link (URL)
                </label>
                <input
                  id="promo-url"
                  type="url"
                  className="input"
                  placeholder="https://example.com or t.me/..."
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  disabled={submitting}
                />
                <span className="field-hint">
                  Checked using offline URL heuristics (not a live domain reputation lookup).
                </span>
              </div>

              <div className="field-group">
                <label htmlFor="reg-no" className="field-label">
                  Claimed SEBI registration number
                </label>
                <input
                  id="reg-no"
                  type="text"
                  className="input"
                  placeholder="e.g. INH000000001"
                  value={registrationNo}
                  onChange={(e) => setRegistrationNo(e.target.value)}
                  disabled={submitting}
                />
                <span className="field-hint">
                  Format check only—not a live SEBI registry verification.
                </span>
              </div>
            </div>

            <div className="card-subtle">
              <label style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={mockMediaOn}
                  onChange={(e) => setMockMediaOn(e.target.checked)}
                  disabled={submitting}
                  style={{ marginTop: '4px' }}
                />
                <span>
                  <strong style={{ display: 'block', fontSize: '14px' }}>
                    Include simulated media screening output (Prototype Demo)
                  </strong>
                  <span className="field-hint">
                    The current backend uses a mock stand-in for media screening while the
                    pretrained media model is being integrated.
                  </span>
                </span>
              </label>
            </div>

            {validationError && (
              <div className="alert alert-warning" role="alert">
                {validationError}
              </div>
            )}

            {serverError && (
              <div className="alert alert-error" role="alert">
                <strong>Analysis error:</strong> {serverError}
              </div>
            )}

            {submitting && (
              <div className="alert alert-info" role="status" aria-live="polite">
                {progressStage || 'Running available checks…'}
              </div>
            )}

            <div className="btn-row">
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                {submitting ? 'Analysing…' : 'Check this promotion'}
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={handleReset}
                disabled={submitting}
              >
                Clear form
              </button>
            </div>
          </form>

          <p className="field-hint" style={{ marginTop: '18px', paddingTop: '14px', borderTop: '1px solid var(--border)' }}>
            <strong>Privacy note:</strong> The current backend does not persist uploaded media or
            raw pasted text. Saved browser history stores only report metadata (report ID,
            timestamp, input types, and summary risk).
          </p>
        </div>

        {/* Sidebar */}
        <aside className="form-stack">
          <div className="card">
            <h3>What happens when you submit</h3>
            <ul className="clean-list" style={{ fontSize: '14px' }}>
              <li>Each dimension (Media, Identity, Investment, Platform) is reported separately.</li>
              <li>Unprovided fields are marked <strong>Not checked</strong> and never treated as safe.</li>
              <li>You will receive official verification steps and transparent limitations.</li>
            </ul>
          </div>

          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
              <h3 style={{ margin: 0 }}>Recent checks</h3>
              <Link to="/history" style={{ fontSize: '13px', fontWeight: 600 }}>
                View history
              </Link>
            </div>

            {recentHistory.length === 0 ? (
              <p style={{ fontSize: '13.5px', color: 'var(--text-muted)', margin: 0 }}>
                No checks in this browser yet. Recent report links will appear here after you run a
                check.
              </p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {recentHistory.map((item) => (
                  <Link
                    key={item.id}
                    to={`/reports/${encodeURIComponent(item.id)}`}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      gap: '8px',
                      padding: '10px 12px',
                      border: '1px solid var(--border)',
                      borderRadius: 'var(--radius-sm)',
                      color: 'var(--text-primary)',
                      textDecoration: 'none',
                    }}
                  >
                    <div>
                      <div style={{ fontSize: '13px', fontWeight: 600 }}>
                        {item.inputTypes?.length ? item.inputTypes.join(' + ') : 'Check'}
                      </div>
                      <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                        {new Date(item.created_at).toLocaleString()}
                      </div>
                    </div>
                    <RiskLevelBadge level={item.risk_level} />
                  </Link>
                ))}
              </div>
            )}
          </div>
        </aside>
      </div>
    </div>
  )
}
