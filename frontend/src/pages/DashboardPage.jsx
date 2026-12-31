import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { analyze, getHistory } from '../services/api.js'
import {
  ClaimsIcon,
  IdentityIcon,
  MediaIcon,
  PlatformIcon,
  ShieldCheckIcon,
  UploadCloudIcon,
} from '../components/Icons.jsx'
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

const CHECK_DETAILS = [
  {
    id: 'media',
    label: 'Media',
    Icon: MediaIcon,
    title: 'Look beyond the image',
    description:
      'Image and video checks can surface visual signals. They are indicators—not proof that media is real or manipulated.',
  },
  {
    id: 'identity',
    label: 'Identity',
    Icon: IdentityIcon,
    title: 'Check the endorsement claim',
    description:
      'Explicit claims are compared with available trusted references. A familiar name or face alone never counts as verification.',
  },
  {
    id: 'claims',
    label: 'Investment claims',
    Icon: ClaimsIcon,
    title: 'Spot pressure and promises',
    description:
      'Transparent wording rules flag patterns like guaranteed returns and urgency, while keeping the matched wording visible.',
  },
  {
    id: 'platform',
    label: 'Platform',
    Icon: PlatformIcon,
    title: 'Review links and registration format',
    description:
      'Offline URL signals and number-format checks help you know what to verify. They are not a live SEBI registry lookup.',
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
  const [activeCheck, setActiveCheck] = useState(CHECK_DETAILS[0].id)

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
  const inputSignals = [
    { id: 'media', label: 'Media', ready: Boolean(file) },
    { id: 'text', label: 'Message', ready: Boolean(text.trim()) },
    { id: 'url', label: 'Link', ready: Boolean(url.trim()) },
    { id: 'registration', label: 'Registration', ready: Boolean(registrationNo.trim()) },
  ]
  const inputCount = inputSignals.filter((signal) => signal.ready).length
  const selectedCheck = CHECK_DETAILS.find((check) => check.id === activeCheck) ?? CHECK_DETAILS[0]
  const SelectedCheckIcon = selectedCheck.Icon

  return (
    <div className="dashboard-page">
      <section className="dashboard-hero">
        <div className="dashboard-hero-copy">
          <span className="eyebrow">Pre-investment screening</span>
          <h1>Pause. Check. Then decide.</h1>
          <p className="lead">
            Share the promotion you received. NiveshaQ reviews the available signals and explains
            what it found—and what it could not verify.
          </p>
          <div className="dashboard-trust-line">
            <ShieldCheckIcon size={18} />
            <span>Private by design · Findings are signals, never verdicts</span>
          </div>
        </div>
        <div className="dashboard-hero-visual" aria-hidden="true">
          <div className="hero-orbit hero-orbit-outer" />
          <div className="hero-orbit hero-orbit-inner" />
          <div className="hero-shield"><ShieldCheckIcon size={38} /></div>
          <span className="hero-signal hero-signal-media">Media</span>
          <span className="hero-signal hero-signal-claims">Claims</span>
          <span className="hero-signal hero-signal-identity">Identity</span>
          <span className="hero-signal hero-signal-platform">Platform</span>
        </div>
      </section>

      <section className="usp-explorer" aria-labelledby="usp-heading">
        <div className="usp-heading">
          <div>
            <span className="section-kicker">The NiveshaQ difference</span>
            <h2 id="usp-heading">One promotion. Four independent checks.</h2>
            <p>Explore what each check can—and cannot—tell you.</p>
          </div>
          <span className="usp-badge"><ShieldCheckIcon size={16} /> Explainable by design</span>
        </div>
        <div className="usp-tabs" role="group" aria-label="Explore the four checks">
          {CHECK_DETAILS.map(({ id, label, Icon }) => (
            <button
              key={id}
              type="button"
              className={`usp-tab${activeCheck === id ? ' active' : ''}`}
              aria-pressed={activeCheck === id}
              onClick={() => setActiveCheck(id)}
            >
              <Icon size={18} />
              <span>{label}</span>
            </button>
          ))}
        </div>
        <div className="usp-detail" key={selectedCheck.id} aria-live="polite">
          <span className="usp-detail-icon"><SelectedCheckIcon size={21} /></span>
          <div>
            <h3>{selectedCheck.title}</h3>
            <p>{selectedCheck.description}</p>
          </div>
          <span className="usp-note">Signals, not verdicts</span>
        </div>
      </section>

      <section className="quick-lesson" aria-labelledby="quick-lesson-heading">
        <div className="quick-lesson-copy">
          <span className="section-kicker">Before you paste</span>
          <h2 id="quick-lesson-heading">The 30-second safety check</h2>
        </div>
        <div className="quick-lesson-steps">
          <div><span>1</span><strong>Did it arrive from a stranger?</strong><p>Strangers can copy trusted names and logos.</p></div>
          <div><span>2</span><strong>Is it asking you to hurry?</strong><p>Urgency is designed to stop you from checking.</p></div>
          <div><span>3</span><strong>Can you verify elsewhere?</strong><p>Use official websites, not links inside the promotion.</p></div>
        </div>
      </section>

      <ol className="dashboard-stepper" aria-label="Screening steps">
        <li className="step-active"><span>01</span><strong>Add what you received</strong></li>
        <li><span>02</span><strong>Review available checks</strong></li>
        <li><span>03</span><strong>Decide what to verify</strong></li>
      </ol>

      <div className="dashboard-layout">
        {/* Main Submission Form */}
        <div className="card analysis-card">
          <div className="analysis-card-heading">
            <div>
              <span className="section-kicker">Your submission</span>
              <h2>What would you like to check?</h2>
              <p>Start with any detail you have. You can leave the other fields blank.</p>
            </div>
            <span className="input-count-badge">{inputCount} of 4 added</span>
          </div>
          <div className="input-progress" aria-label={`${inputCount} of 4 input types added`}>
            <div className="input-progress-track">
              <span style={{ width: `${(inputCount / inputSignals.length) * 100}%` }} />
            </div>
            <div className="input-signal-list" aria-live="polite">
              {inputSignals.map((signal) => (
                <span key={signal.id} className={signal.ready ? 'signal-added' : ''}>
                  <i aria-hidden="true">{signal.ready ? '✓' : '+'}</i>
                  {signal.label}
                </span>
              ))}
            </div>
          </div>

          <div className="sample-scenarios">
            <div className="sample-heading">
              <span>New here?</span>
              <span>Try a simulated example</span>
            </div>
            <div className="btn-row">
              {SAMPLE_SCENARIOS.map((sample) => (
                <button
                  key={sample.id}
                  type="button"
                  className="btn btn-secondary btn-sm scenario-button"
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
                <div className="upload-prompt">
                  <span className="upload-icon">
                    <UploadCloudIcon size={22} />
                  </span>
                  <div>
                    <strong>Drop your image or video here</strong>
                    <span>or choose a file from your device</span>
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
                  <div className="selected-file">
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
                  <p className="field-hint upload-hint">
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

            <div className="card-subtle demo-toggle">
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
                    This option shows clearly labelled demo output only when no media file is
                    uploaded. Uploaded media is always sent to the pretrained detector.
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

            <div className="form-actions">
              <button type="submit" className="btn btn-primary submit-button" disabled={submitting}>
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

          <p className="field-hint privacy-note">
            <strong>Privacy note:</strong> The current backend does not persist uploaded media or
            raw pasted text. Saved browser history stores only report metadata (report ID,
            timestamp, input types, and summary risk).
          </p>
        </div>

        {/* Sidebar */}
        <aside className="form-stack dashboard-sidebar">
          <div className="card insight-card">
            <span className="section-kicker">A transparent process</span>
            <h3>What happens next</h3>
            <ul className="clean-list" style={{ fontSize: '14px' }}>
              <li>Each dimension (Media, Identity, Investment, Platform) is reported separately.</li>
              <li>Unprovided fields are marked <strong>Not checked</strong> and never treated as safe.</li>
              <li>You will receive official verification steps and transparent limitations.</li>
            </ul>
          </div>

          <div className="card history-card">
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
