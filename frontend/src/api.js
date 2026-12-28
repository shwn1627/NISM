<<<<<<< HEAD
const BASE = "http://localhost:8000";

export async function analyze({ file, text, url, registrationNo }) {
  const body = new FormData();
  if (file) body.append("file", file);
  body.append("text", text || "");
  body.append("url", url || "");
  body.append("registration_no", registrationNo || "");

  let res;
  try {
    res = await fetch(`${BASE}/analyze/combined`, { method: "POST", body });
  } catch {
    throw new Error("Cannot reach the server. Start the backend on port 8000 and try again.");
  }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Server returned error ${res.status}.`);
  }
  return res.json();
}

export async function getReport(id) {
  let res;
  try {
    res = await fetch(`${BASE}/reports/${encodeURIComponent(id)}`);
  } catch {
    throw new Error("Cannot reach the server. Start the backend on port 8000 and try again.");
  }
  if (!res.ok) throw new Error("That report was not found.");
  return res.json();
}
=======
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const REPORTS_STORAGE_KEY = 'niveshaq_reports_v1'
const HISTORY_STORAGE_KEY = 'niveshaq_history_v1'

function generateReportId() {
  const timePart = Date.now().toString(36)
  const randPart = Math.random().toString(36).slice(2, 6)
  return `nq-${timePart}-${randPart}`
}

function readJsonStorage(key, fallback) {
  try {
    const raw = localStorage.getItem(key)
    return raw ? JSON.parse(raw) : fallback
  } catch {
    return fallback
  }
}

function writeJsonStorage(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch {
    // Ignore storage quota or private browsing errors gracefully
  }
}

/**
 * Save only safe report findings (never raw uploaded files or raw pasted text)
 * so reports can be reopened on refresh or from browser history.
 */
function saveLocalReport(report) {
  if (!report || !report.id) return
  const reports = readJsonStorage(REPORTS_STORAGE_KEY, {})
  reports[report.id] = report
  // Keep at most 25 cached reports in localStorage
  const keys = Object.keys(reports)
  if (keys.length > 25) {
    keys
      .sort((a, b) => (reports[a]?.created_at || '').localeCompare(reports[b]?.created_at || ''))
      .slice(0, keys.length - 25)
      .forEach((oldKey) => delete reports[oldKey])
  }
  writeJsonStorage(REPORTS_STORAGE_KEY, reports)
}

export function getHistory() {
  const items = readJsonStorage(HISTORY_STORAGE_KEY, [])
  return Array.isArray(items) ? items : []
}

export function clearHistory() {
  try {
    localStorage.removeItem(HISTORY_STORAGE_KEY)
    localStorage.removeItem(REPORTS_STORAGE_KEY)
  } catch {
    // Ignore
  }
}

function saveHistoryEntry({ id, created_at, inputSummary, overall, modules }) {
  const existing = getHistory().filter((item) => item.id !== id)
  const checksRun = Object.entries(modules || {})
    .filter(([, m]) => m && m.status !== 'not_run' && m.status !== 'not_applicable')
    .map(([key]) => key)
  const checksMissing = (overall?.missing_checks || []).map((m) => m.module)

  const entry = {
    id,
    created_at,
    inputTypes: inputSummary,
    risk_level: overall?.risk_level || 'insufficient_evidence',
    score: overall?.score ?? null,
    evidence_coverage: overall?.evidence_coverage ?? 0,
    checksRun,
    checksMissing,
  }

  const next = [entry, ...existing].slice(0, 30)
  writeJsonStorage(HISTORY_STORAGE_KEY, next)
}

export async function checkHealth() {
  const res = await fetch(`${API_BASE}/health`)
  if (!res.ok) {
    throw new Error(`Backend health check failed (${res.status})`)
  }
  return res.json()
}

/**
 * Submit an investment promotion for combined analysis.
 * Matches backend/main.py POST /analyze/combined contract.
 */
export async function analyze({ file = null, text = '', url = '', registrationNo = '', mockMediaOn = false } = {}) {
  const formData = new FormData()
  formData.append('text', text || '')
  formData.append('url', url || '')
  formData.append('registration_no', registrationNo || '')
  formData.append('mock_media_on', mockMediaOn ? 'true' : 'false')
  if (file) {
    formData.append('file', file)
  }

  let response
  try {
    response = await fetch(`${API_BASE}/analyze/combined`, {
      method: 'POST',
      body: formData,
    })
  } catch {
    throw new Error('Unable to reach the NiveshaQ analysis server. Please verify the backend is running on port 8000.')
  }

  if (!response.ok) {
    let detail = `Analysis failed (${response.status})`
    try {
      const errBody = await response.json()
      if (errBody?.detail) {
        detail = typeof errBody.detail === 'string' ? errBody.detail : JSON.stringify(errBody.detail)
      }
    } catch {
      // ignore parse error
    }
    throw new Error(detail)
  }

  const data = await response.json()
  const reportId = data.id || data.report_id || generateReportId()
  const createdAt = data.created_at || new Date().toISOString()

  const report = {
    ...data,
    id: reportId,
    created_at: createdAt,
  }

  const inputSummary = []
  if (file || mockMediaOn) inputSummary.push('Media')
  if ((text || '').trim()) inputSummary.push('Text')
  if ((url || '').trim()) inputSummary.push('URL')
  if ((registrationNo || '').trim()) inputSummary.push('Registration No.')

  saveLocalReport(report)
  saveHistoryEntry({
    id: reportId,
    created_at: createdAt,
    inputSummary,
    overall: data.overall,
    modules: data.modules,
  })

  return report
}

/**
 * Fetch a saved report by ID.
 * Checks backend GET /reports/{id} if available, falling back to browser-local saved reports.
 */
export async function getReport(id) {
  if (!id) {
    throw new Error('No report ID provided.')
  }

  const localReports = readJsonStorage(REPORTS_STORAGE_KEY, {})
  const localMatch = localReports[id]

  // If it's a client-generated ID (nq-...) and present locally, return it directly
  if (localMatch && id.startsWith('nq-')) {
    return localMatch
  }

  try {
    const response = await fetch(`${API_BASE}/reports/${encodeURIComponent(id)}`)
    if (response.ok) {
      const data = await response.json()
      const normalized = { ...data, id: data.id || id }
      saveLocalReport(normalized)
      return normalized
    }
    if (response.status === 404 && localMatch) {
      return localMatch
    }
    if (response.status === 404) {
      throw new Error('Report not found. It may have expired or was only stored in another browser.')
    }
  } catch (err) {
    if (localMatch) {
      return localMatch
    }
    if (err instanceof Error && err.message.includes('Report not found')) {
      throw err
    }
    throw new Error(
      'Unable to load report. The analysis server may be unavailable or this report is not in local browser storage.',
      { cause: err }
    )
  }

  throw new Error('Report not found.')
}
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
