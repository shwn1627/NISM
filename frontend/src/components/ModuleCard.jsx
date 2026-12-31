import { ClaimsIcon, IdentityIcon, MediaIcon, PlatformIcon } from './Icons.jsx'
import { ModuleStatusBadge } from './StatusBadge.jsx'

const MODULE_META = {
  media: {
    title: 'Media Authenticity',
    subtitle: 'Visual indicators associated with manipulation or synthetic media',
    icon: MediaIcon,
  },
  identity: {
    title: 'Identity & Endorsement',
    subtitle: 'Explicit endorsement or association claims against trusted references',
    icon: IdentityIcon,
  },
  investment: {
    title: 'Investment Claims',
    subtitle: 'Wording patterns such as guaranteed returns, urgency, or private groups',
    icon: ClaimsIcon,
  },
  platform: {
    title: 'Platform & Intermediary',
    subtitle: 'Offline URL heuristics and SEBI registration format signals',
    icon: PlatformIcon,
  },
}

export default function ModuleCard({ moduleKey, data }) {
  const meta = MODULE_META[moduleKey] || { title: moduleKey, subtitle: '', icon: null }
  const Icon = meta.icon
  const status = data?.status || 'not_run'
  const isMedia = moduleKey === 'media'
  const isNotRun =
    status === 'not_run' ||
    status === 'not_applicable' ||
    (!isMedia && (data?.risk === null || data?.risk === undefined))
  const indicators = Array.isArray(data?.indicators) ? data.indicators : []
  const sources = Array.isArray(data?.sources) ? data.sources : []
  const limitations = Array.isArray(data?.limitations) ? data.limitations : []
  const verificationSteps = Array.isArray(data?.verification_steps) ? data.verification_steps : []
  const matches = Array.isArray(data?.matches) ? data.matches : []
  const people = Array.isArray(data?.identified_people) ? data.identified_people : []
  const designations = Array.isArray(data?.identified_designations) ? data.identified_designations : []
  const orgs = Array.isArray(data?.identified_organisations) ? data.identified_organisations : []
  const institutions = Array.isArray(data?.institutions_mentioned) ? data.institutions_mentioned : []
  const associations = Array.isArray(data?.claimed_associations) ? data.claimed_associations : []
  const relationships = Array.isArray(data?.claimed_relationships) ? data.claimed_relationships : []

  return (
    <article className="card" aria-labelledby={`module-title-${moduleKey}`}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-start', gap: '10px', marginBottom: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
          {Icon && (
            <span className="icon-box" style={{ marginBottom: 0, width: '34px', height: '34px', flexShrink: 0 }}>
              <Icon size={18} />
            </span>
          )}
          <div>
            <h3 id={`module-title-${moduleKey}`} style={{ marginBottom: '2px' }}>{meta.title}</h3>
            {meta.subtitle && (
              <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>{meta.subtitle}</p>
            )}
          </div>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center' }}>
          {data?.mock && <span className="badge badge-amber">Prototype / Simulated</span>}
          <ModuleStatusBadge status={status} />
        </div>
      </div>

      {data?.filename && (
        <div style={{ fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '12px' }}>
          Uploaded file: <code>{data.filename}</code>
          {data.media_type === 'video' && data.frames_sampled ? ` (${data.frames_sampled} frames sampled)` : ''}
        </div>
      )}

      {isMedia && !isNotRun && (
        <div className="card-subtle" style={{ marginBottom: '14px', fontSize: '13.5px' }}>
          {data?.assessment && (
            <p>
              <strong>Assessment:</strong> {data.assessment}
            </p>
          )}
          {data?.model_id && (
            <p>
              <strong>Model:</strong> {data.model_id}
            </p>
          )}
          {typeof data?.score === 'number' && (
            <p>
              <strong>Model output:</strong> {data.score.toFixed(4)} (not a calibrated probability)
            </p>
          )}
          {data?.frames_sampled != null && (
            <p>
              <strong>Frames analysed:</strong> {data.frames_processed ?? 0} of {data.frames_sampled} sampled
            </p>
          )}
          {data?.face_detection && (
            <p>
              <strong>Face detection:</strong> {data.face_detection.status};{' '}
              {data.face_detection.faces_detected ?? 0} faces across{' '}
              {data.face_detection.frames_with_faces ?? 0} frames with detections. Cropping{' '}
              {data.face_detection.cropping_applied ? 'was applied' : 'was not applied'}.
            </p>
          )}
          {data?.processing_duration_ms != null && (
            <p>
              <strong>Processing time:</strong> {data.processing_duration_ms} ms
            </p>
          )}
          <p style={{ marginBottom: 0 }}>
            This experimental media result is separate from and does not affect the overall
            investment fraud risk score.
          </p>
        </div>
      )}

      {!isNotRun && !isMedia && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', padding: '10px 12px', background: 'var(--bg-page)', border: '1px solid var(--border)', borderRadius: 'var(--radius-sm)', marginBottom: '14px' }}>
          <div>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block' }}>Risk Contribution</span>
            <strong className="tabular-nums" style={{ fontSize: '16px' }}>{data.risk} / 100</strong>
          </div>
          {typeof data?.confidence === 'number' && (
            <div style={{ borderLeft: '1px solid var(--border)', paddingLeft: '16px' }}>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block' }}>
                Model Confidence <span title="Not a probability of fraud">(task output only)</span>
              </span>
              <strong className="tabular-nums" style={{ fontSize: '16px' }}>
                {Math.round(data.confidence * 100)}%
              </strong>
            </div>
          )}
        </div>
      )}

      {(people.length > 0 || designations.length > 0 || orgs.length > 0 || institutions.length > 0 || associations.length > 0 || relationships.length > 0) && (
        <div style={{ marginBottom: '12px', fontSize: '13.5px', color: 'var(--text-secondary)' }}>
          {people.length > 0 && (
            <div style={{ marginBottom: '4px' }}>
              <strong>Person:</strong> {people.join(', ')}
            </div>
          )}
          {designations.length > 0 && (
            <div style={{ marginBottom: '4px' }}>
              <strong>Designation:</strong> {designations.join(', ')}
            </div>
          )}
          {orgs.length > 0 && (
            <div style={{ marginBottom: '4px' }}>
              <strong>Organisation:</strong> {orgs.join(', ')}
            </div>
          )}
          {institutions.length > 0 && (
            <div style={{ marginBottom: '4px' }}>
              <strong>Institution mentioned:</strong> {institutions.join(', ')}
            </div>
          )}
          {relationships.length > 0 ? (
            <div style={{ marginTop: '8px' }}>
              <strong>Claimed relationships:</strong>
              <ul className="clean-list" style={{ marginTop: '4px' }}>
                {relationships.map((rel, idx) => (
                  <li key={idx}>
                    <strong>[{(rel.relationship_type || 'association').replace(/_/g, ' ')}]</strong>{' '}
                    {rel.claim} — <em>{rel.status || 'unverified'}</em>
                    {rel.date_checked ? ` (checked ${rel.date_checked})` : ''}
                    {rel.explanation ? `: ${rel.explanation}` : ''}
                    {rel.supporting_source?.url && (
                      <>
                        {' '}
                        (
                        <a href={rel.supporting_source.url} target="_blank" rel="noopener noreferrer">
                          {rel.supporting_source.name || 'Source'}
                        </a>
                        )
                      </>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            associations.length > 0 && (
              <div>
                <strong>Claimed associations:</strong> {associations.join('; ')}
              </div>
            )
          )}
        </div>
      )}

      {matches.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          <h4 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--text-muted)', marginBottom: '6px' }}>
            Detailed Claim Findings
          </h4>
          <ul className="clean-list" style={{ fontSize: '13.5px' }}>
            {matches.map((m, idx) => (
              <li key={idx}>
                <strong>{m.category || m.rule}:</strong> {m.explanation || m.description}{' '}
                <span className="highlight-chip">“{m.matched}”</span>
                {typeof m.risk_contribution === 'number' && (
                  <span style={{ color: 'var(--text-muted)', fontSize: '12px' }}>
                    {' '}
                    (weight {m.risk_contribution}/100)
                  </span>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}

      {indicators.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          <h4 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--text-muted)', marginBottom: '6px' }}>
            {isNotRun ? 'Status Note' : 'Indicators'}
          </h4>
          <ul className="clean-list" style={{ fontSize: '14px' }}>
            {indicators.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      {verificationSteps.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          <h4 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--text-muted)', marginBottom: '6px' }}>
            Independent Verification Steps
          </h4>
          <ul className="clean-list" style={{ fontSize: '14px' }}>
            {verificationSteps.map((step, idx) => (
              <li key={idx}>{step}</li>
            ))}
          </ul>
        </div>
      )}

      {sources.length > 0 && (
        <div style={{ marginBottom: '12px' }}>
          <h4 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--text-muted)', marginBottom: '6px' }}>
            Sources &amp; Official References
          </h4>
          <ul className="clean-list" style={{ fontSize: '14px' }}>
            {sources.map((src, idx) => (
              <li key={idx}>
                {typeof src === 'string' ? (
                  src
                ) : src?.url ? (
                  <a href={src.url} target="_blank" rel="noopener noreferrer">
                    {src.name || src.url}
                  </a>
                ) : (
                  src?.name || JSON.stringify(src)
                )}
              </li>
            ))}
          </ul>
        </div>
      )}

      {limitations.length > 0 && (
        <div style={{ borderTop: '1px solid var(--border)', paddingTop: '10px', marginTop: '12px' }}>
          <h4 style={{ fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--text-muted)', marginBottom: '4px' }}>
            Limitations
          </h4>
          <ul className="clean-list" style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
            {limitations.map((lim, idx) => (
              <li key={idx}>{lim}</li>
            ))}
          </ul>
        </div>
      )}
    </article>
  )
}
