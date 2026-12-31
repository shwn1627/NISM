const RISK_LEVEL_MAP = {
  low: { label: 'Lower Risk Indicators', tone: 'emerald' },
  moderate: { label: 'Moderate Risk Indicators', tone: 'amber' },
  elevated: { label: 'Elevated Risk Indicators', tone: 'amber' },
  high: { label: 'High Risk Indicators', tone: 'crimson' },
  insufficient_evidence: { label: 'Insufficient Evidence', tone: 'slate' },
}

const MODULE_STATUS_MAP = {
  not_run: { label: 'Not checked', tone: 'slate' },
  not_applicable: { label: 'Not applicable', tone: 'slate' },
  no_indicators: { label: 'No suspicious indicators matched', tone: 'emerald' },
  verified: { label: 'Reference matched', tone: 'emerald' },
  not_verified: { label: 'Unverified', tone: 'amber' },
  unverified: { label: 'Unverified', tone: 'amber' },
  suspicious: { label: 'Suspicious indicators detected', tone: 'crimson' },
  suspicious_indicators: { label: 'Suspicious indicators detected', tone: 'crimson' },
  potentially_manipulated: { label: 'Potentially manipulated', tone: 'crimson' },
}

export function RiskLevelBadge({ level }) {
  const info = RISK_LEVEL_MAP[level] || {
    label: level ? String(level).replace(/_/g, ' ') : 'Unavailable',
    tone: 'slate',
  }
  return <span className={`badge badge-${info.tone}`}>{info.label}</span>
}

export function ModuleStatusBadge({ status }) {
  const info = MODULE_STATUS_MAP[status] || {
    label: status ? String(status).replace(/_/g, ' ') : 'Unknown',
    tone: 'slate',
  }
  return <span className={`badge badge-${info.tone}`}>{info.label}</span>
}
