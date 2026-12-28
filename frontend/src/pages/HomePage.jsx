import { useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  CheckCircleIcon,
  ClaimsIcon,
  HeroLayersIllustration,
  IdentityIcon,
  MediaIcon,
  MinusCircleIcon,
  PlatformIcon,
} from '../components/Icons.jsx'

const CHECK_CARDS = [
  {
    title: 'Media authenticity',
    icon: MediaIcon,
    description:
      'Screens submitted images and videos for visual indicators associated with manipulation or synthetic media—indicative signals, not a definitive authenticity verdict.',
  },
  {
    title: 'Identity & endorsement',
    icon: IdentityIcon,
    description:
      'Checks explicit endorsement or association claims against available trusted references; a name match alone is not verification.',
  },
  {
    title: 'Investment claims',
    icon: ClaimsIcon,
    description:
      'Flags wording patterns such as guaranteed or risk-free returns, urgency, and pressure tactics while noting that pattern rules can miss context.',
  },
  {
    title: 'Platform & intermediary',
    icon: PlatformIcon,
    description:
      'Reviews offline URL signals and registration-number format, directing you to official SEBI resources rather than serving as live registry proof.',
  },
]

const JOURNEY_STEPS = [
  { step: '01', title: 'Attraction', detail: 'A persuasive ad or video catches attention.' },
  { step: '02', title: 'Impersonation', detail: 'A public figure, expert, or institution appears to endorse it.' },
  { step: '03', title: 'Redirection', detail: 'The promotion sends the investor to a site, group, form, or contact channel.' },
  { step: '04', title: 'Manipulation', detail: 'Guaranteed returns, fabricated profits, testimonials, or urgency build confidence.', prePayment: true },
  { step: '05', title: 'Payment', detail: 'The investor is persuaded to transfer money or share sensitive details.' },
  { step: '06', title: 'Loss', detail: 'Withdrawals may be restricted, further payments demanded, or contact may disappear.' },
]

export default function HomePage() {
  useEffect(() => {
    document.title = 'NiveshaQ — Pre-Investment Safety Screening'
  }, [])

  return (
    <div>
      {/* Editorial Hero */}
      <section className="hero-card">
        <div className="hero-grid">
          <div>
            <span className="eyebrow">A smarter pause before you invest</span>
            <h1>Before you trust an investment promotion, verify what’s behind it.</h1>
            <p className="lead">
              A convincing video, a familiar face, or a promise of extraordinary returns can make an
              unfamiliar investment look credible. NiveshaQ brings key checks together in one
              explainable report, so you can review the signals and decide what to verify next.
            </p>
            <div className="btn-row" style={{ marginTop: '24px' }}>
              <Link to="/dashboard" className="btn btn-primary">
                Check a promotion
              </Link>
              <Link to="/how-it-works" className="btn btn-secondary">
                See how it works
              </Link>
            </div>
            <p className="hero-trust-line">
              For pre-investment screening and awareness. Automated findings are indicators—not proof
              of fraud or safety.
            </p>
          </div>
          <div>
            <HeroLayersIllustration />
          </div>
        </div>
      </section>

      {/* Capability Strip */}
      <section className="section" aria-labelledby="combined-check-heading">
        <div className="section-header">
          <h2 id="combined-check-heading">One promotion. Several things worth checking.</h2>
          <p>
            Investment promotions can combine manipulated media, unsupported endorsements, pressure
            tactics, and links to unverified platforms. NiveshaQ keeps their findings separate.
          </p>
        </div>
        <div className="grid-4">
          {CHECK_CARDS.map((card) => {
            const Icon = card.icon
            return (
              <article key={card.title} className="card">
                <div className="icon-box">
                  <Icon size={20} />
                </div>
                <h3>{card.title}</h3>
                <p style={{ fontSize: '14px', color: 'var(--text-secondary)', margin: 0 }}>
                  {card.description}
                </p>
              </article>
            )
          })}
        </div>
      </section>

      {/* Six-Step Scam Lifecycle Timeline */}
      <section className="section" aria-labelledby="scam-journey-heading">
        <div className="section-header">
          <h2 id="scam-journey-heading">Recognise the pattern before it reaches your wallet.</h2>
          <p>
            Understanding how persuasive promotions escalate helps you spot the moment to pause and
            verify independently.
          </p>
        </div>

        <div className="journey-grid">
          {JOURNEY_STEPS.map((item) => (
            <div key={item.step} className={`journey-step${item.prePayment ? ' pre-payment' : ''}`}>
              <div className="journey-num">Step {item.step}</div>
              <h3>{item.title}</h3>
              <p>{item.detail}</p>
            </div>
          ))}
        </div>

        <div className="intervention-banner" role="note">
          <div>
            <strong>NiveshaQ check point:</strong> Pause here before Step 05 (Payment)—submit the
            promotion and review the available checks before acting.
          </div>
          <Link to="/dashboard" className="btn btn-secondary btn-sm">
            Review a promotion
          </Link>
        </div>
      </section>

      {/* Trust and Transparency */}
      <section className="section" aria-labelledby="signals-heading">
        <div className="section-header">
          <h2 id="signals-heading">Signals, not verdicts.</h2>
        </div>
        <div className="grid-2">
          <div className="card">
            <h3 className="icon-row" style={{ color: 'var(--status-emerald)' }}>
              <CheckCircleIcon size={18} />
              <span style={{ color: 'var(--text-primary)' }}>What the report shows</span>
            </h3>
            <ul className="clean-list" style={{ fontSize: '14.5px', marginTop: '8px' }}>
              <li>Available module findings kept separate by dimension</li>
              <li>Supporting indicators and matched wording patterns</li>
              <li>Source and official reference links when available</li>
              <li>Model confidence where relevant (distinct from risk score)</li>
              <li>Explicit missing and not-run checks</li>
              <li>Practical precautions and transparent limitations</li>
            </ul>
          </div>
          <div className="card">
            <h3 className="icon-row" style={{ color: 'var(--status-slate)' }}>
              <MinusCircleIcon size={18} />
              <span style={{ color: 'var(--text-primary)' }}>What it does not claim</span>
            </h3>
            <ul className="clean-list" style={{ fontSize: '14.5px', marginTop: '8px' }}>
              <li>Confirmed fraud or definitive media authenticity</li>
              <li>Definitive face-based identity verification</li>
              <li>Guaranteed protection against financial loss</li>
              <li>Live SEBI registration confirmation where no live registry lookup exists</li>
              <li>A calibrated statistical probability of fraud</li>
            </ul>
          </div>
        </div>
      </section>

      {/* Closing CTA Band */}
      <section className="section">
        <div className="card" style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '20px' }}>
          <div>
            <h2 style={{ marginBottom: '6px' }}>Take a moment to check before you act.</h2>
            <p style={{ color: 'var(--text-secondary)', margin: 0 }}>
              Review the media, claims, and destination with the evidence currently available.
            </p>
          </div>
          <Link to="/dashboard" className="btn btn-primary">
            Check a promotion
          </Link>
        </div>
      </section>
    </div>
  )
}
