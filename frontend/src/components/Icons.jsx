export function SearchIcon({ size = 20, className = '' }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.9"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      <circle cx="11" cy="11" r="7" />
      <path d="M20 20l-3.5-3.5" />
    </svg>
  )
}

export function ShieldCheckIcon({ size = 20, className = '' }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      <path d="M12 3l7 3v5c0 5-3.5 8.5-7 10-3.5-1.5-7-5-7-10V6l7-3z" />
      <path d="M9.5 12l1.75 1.75L15 10" />
    </svg>
  )
}

export function MediaIcon({ size = 20 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="3" y="5" width="18" height="14" rx="2" />
      <circle cx="8.5" cy="10.5" r="1.5" />
      <path d="M21 16l-5-5-4 4-2-2-7 6" />
    </svg>
  )
}

export function IdentityIcon({ size = 20 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="8" r="4" />
      <path d="M4 20c0-3.5 3.5-6 8-6s8 2.5 8 6" />
    </svg>
  )
}

export function ClaimsIcon({ size = 20 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
      <path d="M14 2v6h6" />
      <path d="M8 13h8" />
      <path d="M8 17h5" />
    </svg>
  )
}

export function PlatformIcon({ size = 20 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="M3.6 9h16.8" />
      <path d="M3.6 15h16.8" />
      <path d="M12 3a14 14 0 0 1 0 18" />
      <path d="M12 3a14 14 0 0 0 0 18" />
    </svg>
  )
}

export function CheckCircleIcon({ size = 18 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="M9 12l2 2 4-4" />
    </svg>
  )
}

export function MinusCircleIcon({ size = 18 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="M8.5 12h7" />
    </svg>
  )
}

export function UploadCloudIcon({ size = 24 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M12 16V7" />
      <path d="M8.5 10.5L12 7l3.5 3.5" />
      <path d="M4 16.5v1.5A2 2 0 0 0 6 20h12a2 2 0 0 0 2-2v-1.5" />
    </svg>
  )
}

export function HeroLayersIllustration() {
  return (
    <svg
      viewBox="0 0 360 270"
      fill="none"
      className="hero-illustration"
      role="img"
      aria-label="Abstract diagram showing an investment promotion screened across four independent evidence layers"
    >
      <rect className="illustration-frame" x="16" y="16" width="328" height="238" rx="14" fill="#F8FAFC" stroke="#E2E8F0" />
      {/* Source promotion box */}
      <rect className="illustration-source" x="36" y="40" width="108" height="190" rx="10" fill="#FFFFFF" stroke="#CBD5E1" />
      <rect className="illustration-line-strong" x="50" y="58" width="52" height="8" rx="4" fill="#0F172A" opacity="0.85" />
      <rect className="illustration-line" x="50" y="74" width="80" height="6" rx="3" fill="#94A3B8" opacity="0.6" />
      <rect className="illustration-line" x="50" y="86" width="68" height="6" rx="3" fill="#94A3B8" opacity="0.6" />
      <rect className="illustration-media" x="50" y="108" width="80" height="54" rx="6" fill="#EFF6FF" stroke="#BFDBFE" />
      <path d="M74 144l12-12 9 9 8-8 13 11" stroke="#1D4ED8" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" />
      <rect className="illustration-line" x="50" y="176" width="80" height="8" rx="4" fill="#E2E8F0" />
      <rect className="illustration-line" x="50" y="192" width="58" height="8" rx="4" fill="#E2E8F0" />

      {/* Connecting lines */}
      <path d="M144 76h34M144 114h34M144 152h34M144 190h34" stroke="#CBD5E1" strokeWidth="1.5" strokeDasharray="3 3" />

      {/* Four evidence layers */}
      <g>
        <rect className="illustration-evidence" x="178" y="56" width="146" height="34" rx="8" fill="#FFFFFF" stroke="#E2E8F0" />
        <circle cx="196" cy="73" r="6" fill="#EFF6FF" stroke="#1D4ED8" strokeWidth="1.5" />
        <text className="illustration-label" x="210" y="77" fill="#0F172A" fontSize="11.5" fontWeight="600" fontFamily="system-ui, sans-serif">Media Signals</text>
      </g>
      <g>
        <rect className="illustration-evidence" x="178" y="96" width="146" height="34" rx="8" fill="#FFFFFF" stroke="#E2E8F0" />
        <circle cx="196" cy="113" r="6" fill="#FFFBEB" stroke="#D97706" strokeWidth="1.5" />
        <text className="illustration-label" x="210" y="117" fill="#0F172A" fontSize="11.5" fontWeight="600" fontFamily="system-ui, sans-serif">Identity &amp; Claims</text>
      </g>
      <g>
        <rect className="illustration-evidence" x="178" y="136" width="146" height="34" rx="8" fill="#FFFFFF" stroke="#E2E8F0" />
        <circle cx="196" cy="153" r="6" fill="#FEF2F2" stroke="#DC2626" strokeWidth="1.5" />
        <text className="illustration-label" x="210" y="157" fill="#0F172A" fontSize="11.5" fontWeight="600" fontFamily="system-ui, sans-serif">Return Wording</text>
      </g>
      <g>
        <rect className="illustration-evidence" x="178" y="176" width="146" height="34" rx="8" fill="#FFFFFF" stroke="#E2E8F0" />
        <circle cx="196" cy="193" r="6" fill="#ECFDF5" stroke="#059669" strokeWidth="1.5" />
        <text className="illustration-label" x="210" y="197" fill="#0F172A" fontSize="11.5" fontWeight="600" fontFamily="system-ui, sans-serif">Platform &amp; SEBI</text>
      </g>
    </svg>
  )
}
