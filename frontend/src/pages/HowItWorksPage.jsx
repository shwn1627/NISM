import { useEffect } from 'react'
import { Link } from 'react-router-dom'

const STAGES = [
  {
    num: '1',
    title: 'Submit',
    detail:
      'Provide promotional text, a destination URL, a claimed SEBI registration number, and/or an image or video.',
  },
  {
    num: '2',
    title: 'Prepare',
    detail:
      'Inputs are validated before screening. OCR of text embedded inside images and audio deepfake analysis are not currently implemented—paste any wording from screenshots directly into the text field.',
  },
  {
    num: '3',
    title: 'Analyse',
    detail:
      'Four independent modules evaluate Media, Identity/Endorsement, Investment Claims, and Platform/Intermediary signals.',
  },
  {
    num: '4',
    title: 'Combine',
    detail:
      'The risk engine aggregates only the checks that actually ran, rescales their weights, and flags missing checks. A check that did not run is never treated as a pass.',
  },
  {
    num: '5',
    title: 'Report',
    detail:
      'Review the executive summary, individual module indicators, sources, model confidence where relevant, missing checks, limitations, and next-step precautions.',
  },
]

const FAQS = [
  {
    q: 'Does a high-risk result prove fraud?',
    a: 'No. It means suspicious indicators were found in the submitted material; it is not a legal or regulatory finding.',
  },
  {
    q: 'Does a low score mean an investment is safe?',
    a: 'No. It means the available checks produced a lower score; limited evidence or missing checks can restrict what can be concluded. In the risk engine, a low score with under 40% evidence coverage is automatically marked as insufficient evidence.',
  },
  {
    q: 'Is face recognition used to prove identity?',
    a: 'No. NiveshaQ does not use face similarity as definitive identity proof.',
  },
  {
    q: 'Is SEBI registry verification live?',
    a: 'No. Currently, only a SEBI registration format check (for example, INH000000001) is implemented. You must independently verify any intermediary on SEBI’s official intermediaries directory.',
  },
  {
    q: 'Are model confidence and risk score the same?',
    a: 'No. Confidence describes a model’s output for its specific task; the overall risk score is a separate weighted aggregate assessment. Neither is a probability of fraud.',
  },
]

export default function HowItWorksPage() {
  useEffect(() => {
    document.title = 'How It Works — NiveshaQ'
  }, [])

  return (
    <div>
      <section className="method-hero">
        <div>
          <span className="eyebrow">The five-minute guide</span>
          <h1>What happens after you add a promotion?</h1>
          <p className="lead">
            Think of NiveshaQ as a careful second pair of eyes. It separates clues, misses, and
            uncertainty instead of giving a single mysterious verdict.
          </p>
        </div>
        <div className="method-visual" aria-label="Promotion moving through five checking stages">
          {['Add', 'Prepare', 'Check', 'Combine', 'Explain'].map((label, index) => (
            <div key={label} style={{ '--stage-index': index }}>
              <span>{index + 1}</span>
              <strong>{label}</strong>
            </div>
          ))}
        </div>
      </section>

      <section className="section plain-language-cards" aria-labelledby="plain-heading">
        <div className="section-header">
          <span className="section-kicker">No finance degree needed</span>
          <h2 id="plain-heading">Three numbers, three meanings</h2>
        </div>
        <div className="plain-card-grid">
          <article>
            <span className="plain-card-value">0–100</span>
            <h3>Risk score</h3>
            <p>How strongly the available warning signs point in the suspicious direction.</p>
          </article>
          <article>
            <span className="plain-card-value">Confidence</span>
            <h3>What the model knows</h3>
            <p>How certain the task-specific model is—not the chance that a person committed fraud.</p>
          </article>
          <article>
            <span className="plain-card-value">Coverage</span>
            <h3>What was actually checked</h3>
            <p>More missing checks means more uncertainty. Missing never means “passed.”</p>
          </article>
        </div>
      </section>

      <section className="section" aria-labelledby="stages-heading">
        <div className="section-header">
          <h2 id="stages-heading">Five stages: Submit → Prepare → Analyse → Combine → Report</h2>
        </div>
        <div className="form-stack">
          {STAGES.map((stage) => (
            <div key={stage.num} className="card" style={{ display: 'flex', gap: '16px', alignItems: 'flex-start' }}>
              <span
                className="brand-mark"
                style={{ flexShrink: 0, width: '32px', height: '32px', fontSize: '14px' }}
                aria-hidden="true"
              >
                {stage.num}
              </span>
              <div>
                <h3 style={{ marginBottom: '4px' }}>{stage.title}</h3>
                <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '14.5px' }}>
                  {stage.detail}
                </p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="section" aria-labelledby="read-result-heading">
        <div className="section-header">
          <h2 id="read-result-heading">How to read a result</h2>
          <p>
            NiveshaQ keeps three distinct measurements separate so nothing is mistaken for a
            guarantee or probability of fraud.
          </p>
        </div>
        <div className="grid-2">
          <div className="card">
            <h3>Overall Risk Score (0–100)</h3>
            <p style={{ margin: 0, fontSize: '14.5px', color: 'var(--text-secondary)' }}>
              Weighted aggregate of the checks that actually ran. Uses illustrative prototype
              weights (Media 35%, Identity 25%, Investment 25%, Platform 15%) rescaled over
              available evidence.
            </p>
          </div>
          <div className="card">
            <h3>Model Confidence vs. Evidence Coverage</h3>
            <p style={{ margin: 0, fontSize: '14.5px', color: 'var(--text-secondary)' }}>
              <strong>Model confidence</strong> reflects only an individual model’s task output.{' '}
              <strong>Evidence coverage</strong> shows what share of the four weighted checks ran.
              Missing checks are never counted as safe.
            </p>
          </div>
        </div>
      </section>

      <section className="section" aria-labelledby="scoring-heading">
        <div className="section-header">
          <h2 id="scoring-heading">Illustrative prototype weights</h2>
          <p>
            Defined in <code>backend/risk.py</code>. Labelled illustrative and not calibrated.
          </p>
        </div>

        <div className="card">
          <div className="alert alert-warning" style={{ marginBottom: '18px' }}>
            <strong>Illustrative, not calibrated or validated:</strong> These prototype weights
            have not been statistically calibrated on real-world fraud datasets.
          </div>

          <div className="grid-4">
            <div className="metric-box">
              <div className="metric-label">Media</div>
              <div className="metric-value tabular-nums">35%</div>
            </div>
            <div className="metric-box">
              <div className="metric-label">Identity / Endorsement</div>
              <div className="metric-value tabular-nums">25%</div>
            </div>
            <div className="metric-box">
              <div className="metric-label">Investment Claims</div>
              <div className="metric-value tabular-nums">25%</div>
            </div>
            <div className="metric-box">
              <div className="metric-label">Platform / URL</div>
              <div className="metric-value tabular-nums">15%</div>
            </div>
          </div>
        </div>
      </section>

      <section className="section" aria-labelledby="faq-heading">
        <div className="section-header">
          <h2 id="faq-heading">Safeguards &amp; frequently asked questions</h2>
        </div>
        <div className="form-stack">
          {FAQS.map((item) => (
            <details key={item.q} className="faq-item">
              <summary>{item.q}</summary>
              <p>{item.a}</p>
            </details>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="btn-row">
          <Link to="/dashboard" className="btn btn-primary">
            Check a promotion
          </Link>
        </div>
      </section>
    </div>
  )
}
