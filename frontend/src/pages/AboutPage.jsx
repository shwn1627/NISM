import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircleIcon } from '../components/Icons.jsx'

const PRINCIPLES = [
  {
    title: '1. Evidence before conclusions',
    detail: 'Reports show supporting indicators and their origins when available.',
  },
  {
    title: '2. Uncertainty stays visible',
    detail: 'Unverified and not-run states are explicit; missing checks are never presented as passes.',
  },
  {
    title: '3. Confidence is not certainty',
    detail: 'Model confidence is separated from the overall risk score and is not a probability of fraud.',
  },
  {
    title: '4. No definitive face-based identity claims',
    detail: 'Media similarity is not treated as proof of who a person is.',
  },
  {
    title: '5. Data minimisation',
    detail:
      'Submitted text and URLs are analysed to produce indicator findings; browser history stores only safe report metadata (ID, timestamp, input types, and summary risk) rather than raw submitted text or files.',
  },
  {
    title: '6. Official sources matter',
    detail:
      'Users are directed to independently verify intermediaries and claims through trusted official sources such as SEBI.',
  },
]

export default function AboutPage() {
  useEffect(() => {
    document.title = 'About — NiveshaQ'
  }, [])

  return (
    <div>
      <section className="hero-card">
        <span className="eyebrow">NISM Ideathon · Digital Safety and Responsible AI</span>
        <h1>Helping investors pause, question, and verify.</h1>
        <p className="lead">
          NiveshaQ is an investor-safety prototype designed to bring media screening, endorsement
          checks, investment-claim analysis, and platform signals into one explainable
          pre-investment workflow. It is built around a simple idea: before acting on a persuasive
          investment promotion, take a moment to examine the evidence behind it.
        </p>
      </section>

      <section className="section" aria-labelledby="problem-heading">
        <div className="card">
          <h2 id="problem-heading">The problem we are addressing</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: 0 }}>
            Investment promotions can borrow trust from familiar faces, well-known institutions,
            polished videos, and confident financial claims. A promotion may use manipulated media,
            a fabricated endorsement, pressure tactics, or a link to a platform that has not been
            independently verified. The checks needed to assess these signals are often scattered
            across different tools and official sources. NiveshaQ brings the available checks
            together so a retail investor can see what was examined and what still needs
            independent verification.
          </p>
        </div>
      </section>

      <section className="section" aria-labelledby="approach-heading">
        <div className="section-header">
          <h2 id="approach-heading">Our approach</h2>
        </div>
        <div className="grid-4" style={{ marginBottom: '16px' }}>
          <div className="card">
            <h3>Media authenticity</h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Screen submitted images/videos for potential manipulation indicators.
            </p>
          </div>
          <div className="card">
            <h3>Identity and endorsement</h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Assess explicit public-figure or organisation association claims against trusted
              references where available.
            </p>
          </div>
          <div className="card">
            <h3>Investment claims</h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Flag suspicious wording patterns such as guaranteed returns, risk-free claims,
              urgency, or pressure tactics.
            </p>
          </div>
          <div className="card">
            <h3>Platform and intermediary</h3>
            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
              Inspect URL signals and registration-number format, while directing users to official
              sources for verification.
            </p>
          </div>
        </div>
        <div className="card-subtle">
          <p style={{ margin: 0, fontSize: '14.5px', color: 'var(--text-secondary)' }}>
            These dimensions are related, but not interchangeable. A manipulated video does not by
            itself prove that an investment is fraudulent; an unverified endorsement is not proof
            that the named person was involved.
          </p>
        </div>
      </section>

      <section className="section" aria-labelledby="rai-heading">
        <div className="section-header">
          <h2 id="rai-heading">Built for responsible AI</h2>
        </div>
        <div className="grid-2">
          {PRINCIPLES.map((p) => (
            <div key={p.title} className="card">
              <h3 className="icon-row" style={{ fontSize: '16px', color: 'var(--brand-accent)' }}>
                <CheckCircleIcon size={18} />
                <span style={{ color: 'var(--text-primary)' }}>{p.title}</span>
              </h3>
              <p style={{ margin: '6px 0 0', fontSize: '14.5px', color: 'var(--text-secondary)' }}>
                {p.detail}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="section">
        <div className="card">
          <h2>Project context</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '20px' }}>
            NiveshaQ was developed for the NISM Ideathon under the Digital Safety and Responsible AI
            track. The prototype explores how responsible AI and explainable checks can support
            retail-investor awareness before payment or engagement.
          </p>
          <div className="btn-row">
            <Link to="/how-it-works" className="btn btn-primary">
              Explore the workflow
            </Link>
            <Link to="/dashboard" className="btn btn-secondary">
              Try a check
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}
