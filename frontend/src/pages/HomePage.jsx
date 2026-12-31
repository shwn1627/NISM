import { useEffect, useRef, useState } from 'react'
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
  const [quizIndex, setQuizIndex] = useState(0)
  const [quizAnswer, setQuizAnswer] = useState(null)
  const [promotionText, setPromotionText] = useState('')
  const [storyStep, setStoryStep] = useState(0)
  const [checklist, setChecklist] = useState([false, false, false, false, false])
  const [readingMode, setReadingMode] = useState('Standard')
  const [activeJourneyStep, setActiveJourneyStep] = useState(0)
  const [journeyVisible, setJourneyVisible] = useState(false)
  const journeyRef = useRef(null)

  useEffect(() => {
    document.title = 'NiveshaQ — Pre-Investment Safety Screening'
  }, [])

  useEffect(() => {
    const section = journeyRef.current
    if (!section) return
    if (typeof IntersectionObserver === 'undefined') return

    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setJourneyVisible(true)
        observer.disconnect()
      }
    }, { threshold: 0.2 })
    observer.observe(section)
    return () => observer.disconnect()
  }, [])

  const quiz = [
    {
      prompt: '“Guaranteed profit of 25% in 30 days—join before the timer ends.”',
      options: ['Likely safe', 'A pressure tactic'],
      answer: 1,
      explanation: 'Guaranteed returns and countdown pressure are both warning signs. Real opportunities disclose risks and do not force instant decisions.',
    },
    {
      prompt: 'A familiar actor appears in a video recommending an investment app.',
      options: ['Verified endorsement', 'Pause and verify independently'],
      answer: 1,
      explanation: 'A video can be edited or falsely associated with the person. Verify the same claim through an official profile or organisation.',
    },
    {
      prompt: 'The promoter sends a screenshot of a government registration.',
      options: ['Sufficient proof', 'Find the official registry yourself'],
      answer: 1,
      explanation: 'Screenshots can be copied or altered. Registration details should be checked through the official source.',
    },
  ]

  const decoderPatterns = [
    { pattern: /\bguarantee(?:d)?\b/i, label: 'Promise' },
    { pattern: /\brisk[\s-]*free\b/i, label: 'Red flag' },
    { pattern: /\blimited[\s-]+time\b/i, label: 'Urgency' },
    { pattern: /\bsecret\b/i, label: 'Secrecy' },
    { pattern: /\bonly\s+(?:\d+\s+)?(?:spots?|places?|slots?)\b/i, label: 'Pressure' },
  ]
  const detectedPatterns = decoderPatterns
    .map((pattern) => ({ ...pattern, match: promotionText.match(pattern.pattern)?.[0] }))
    .filter(({ match }) => match)
  const readingModeDescription = {
    Simple: 'Simple mode uses everyday words and focuses on the next safe action.',
    Standard: 'Standard mode explains the evidence, its limitations, and suggested next steps.',
    Research: 'Research mode adds scoring weights and methodology; the weights are not calibrated against real-world outcomes.',
  }[readingMode]

  return (
    <div>
      {/* Editorial Hero */}
      <section className="hero-card">
        <div className="hero-grid">
          <div>
            <span className="eyebrow">Pre-investment investor intelligence</span>
            <h1>Before you invest, know what you're trusting.</h1>
            <p className="lead">
              Analyse promotional media, celebrity endorsements, investment claims and suspicious
              platforms before making your next financial decision.
            </p>
            <div className="btn-row" style={{ marginTop: '24px' }}>
              <Link to="/dashboard" className="btn btn-primary">
                Analyse an Investment Promotion
              </Link>
              <Link to="/how-it-works" className="btn btn-secondary">
                Explore How It Works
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

      <section className="section investigator-board" aria-labelledby="board-heading">
        <div className="investigator-copy">
          <span className="section-kicker">The investigation board</span>
          <h2 id="board-heading">One promotion. Four evidence trails.</h2>
          <p>Watch how a promotion is separated into checkable dimensions instead of buried inside one unexplained score.</p>
          <Link to="/dashboard" className="btn btn-primary">Start an investigation</Link>
        </div>
        <div className="board-visual" aria-label="Promotion evidence investigation diagram">
          <div className="board-source">
            <span>Received promotion</span>
            <strong>Video + message</strong>
          </div>
          <div className="board-lines" aria-hidden="true"><i /><i /><i /><i /></div>
          <div className="board-trails">
            {[
              ['Media', 'Visual indicators'],
              ['Identity', 'Endorsement claim'],
              ['Claims', 'Promise wording'],
              ['Platform', 'Link & registration'],
            ].map(([title, detail], index) => (
              <div key={title} className={`board-trail board-trail-${index}`}>
                <span>{title}</span>
                <small>{detail}</small>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="section experience-grid" aria-label="Interactive investor safety tools">
        <article className="spot-challenge" aria-labelledby="quiz-heading">
          <div className="experience-heading">
            <span className="section-kicker">2-minute challenge</span>
            <span className="quiz-count">{quizIndex + 1} / {quiz.length}</span>
          </div>
          <h2 id="quiz-heading">Spot the warning sign</h2>
          <div className="quiz-scenario">“{quiz[quizIndex].prompt}”</div>
          <div className="quiz-options">
            {quiz[quizIndex].options.map((option, index) => (
              <button
                key={option}
                type="button"
                className={quizAnswer === index ? (index === quiz[quizIndex].answer ? 'correct' : 'incorrect') : ''}
                onClick={() => setQuizAnswer(index)}
              >
                {option}
              </button>
            ))}
          </div>
          {quizAnswer !== null && (
            <div className="quiz-feedback" role="status">
              <strong>{quizAnswer === quiz[quizIndex].answer ? 'Correct.' : 'Look closer.'}</strong>
              <p>{quiz[quizIndex].explanation}</p>
              <button
                type="button"
                className="text-action"
                onClick={() => {
                  setQuizIndex((quizIndex + 1) % quiz.length)
                  setQuizAnswer(null)
                }}
              >
                Next scenario →
              </button>
            </div>
          )}
        </article>

        <article className="decoder-card" aria-labelledby="decoder-heading">
          <span className="section-kicker">Promotion decoder</span>
          <h2 id="decoder-heading">Does the message contain pressure language?</h2>
          <textarea
            value={promotionText}
            onChange={(event) => setPromotionText(event.target.value)}
            placeholder="Try: Guaranteed risk-free profits, but only for a limited-time..."
            aria-label="Paste promotional wording to decode"
          />
          <div className="decoder-result" aria-live="polite">
            {promotionText.trim() ? (
              detectedPatterns.length > 0 ? (
                <>
                  <strong>{detectedPatterns.length} warning pattern{detectedPatterns.length === 1 ? '' : 's'} detected</strong>
                  <div>
                    {detectedPatterns.map((pattern) => (
                      <span key={pattern.label}>{pattern.label}: “{pattern.match}”</span>
                    ))}
                  </div>
                </>
              ) : (
                <strong>No common sample phrase detected. This is not verification.</strong>
              )
            ) : (
              <span>Paste a sentence to see the plain-language warning labels.</span>
            )}
          </div>
        </article>
      </section>

      <section className="section story-checklist-grid" aria-label="Fictional scam story and safety checklist">
        <article className="safety-story" aria-labelledby="story-heading">
          <span className="section-kicker">Fictional learning story</span>
          <h2 id="story-heading">Rohan pauses before he pays</h2>
          <div className="story-progress" aria-label={`Story step ${storyStep + 1} of 4`}>
            {[0, 1, 2, 3].map((step) => (
              <button
                key={step}
                type="button"
                className={storyStep === step ? 'active' : ''}
                aria-label={`Go to story step ${step + 1}`}
                onClick={() => setStoryStep(step)}
              />
            ))}
          </div>
          {[
            ['A familiar face', 'Rohan receives a short video claiming an actor supports a trading app.'],
            ['The countdown starts', 'The chat says a “secret” investment place closes in ten minutes.'],
            ['The pause', 'Rohan closes the chat and opens NiveshaQ instead of using the sent link.'],
            ['Independent verification', 'He checks the official registry and never transfers the advance fee.'],
          ].map(([title, detail], index) => (
            storyStep === index && (
              <div className="story-slide" key={title}>
                <span>0{index + 1}</span>
                <div><h3>{title}</h3><p>{detail}</p></div>
              </div>
            )
          ))}
          <button
            type="button"
            className="text-action"
            onClick={() => setStoryStep((storyStep + 1) % 4)}
          >
            {storyStep === 3 ? 'Restart story' : 'Next part'} →
          </button>
        </article>

        <article className="safety-checklist" aria-labelledby="checklist-heading">
          <div className="checklist-heading">
            <div>
              <span className="section-kicker">Before you pay</span>
              <h2 id="checklist-heading">My 60-second check</h2>
            </div>
            <div className="checklist-score">{checklist.filter(Boolean).length}/5</div>
          </div>
          {[
            'I found the official website myself',
            'I verified the person or organisation',
            'I checked the intermediary separately',
            'I have not shared banking passwords',
            'I am not acting under pressure',
          ].map((item, index) => (
            <label key={item}>
              <input
                type="checkbox"
                checked={checklist[index]}
                onChange={() => setChecklist((current) => current.map((value, i) => i === index ? !value : value))}
              />
              <span>{item}</span>
            </label>
          ))}
          <p className={checklist.every(Boolean) ? 'checklist-ready' : ''}>
            {checklist.every(Boolean)
              ? 'Strong pause complete. Keep independent verification as your final step.'
              : 'Complete the checklist before making a financial decision.'}
          </p>
        </article>
      </section>

      <section className="section" aria-labelledby="tools-heading">
        <div className="section-header">
          <span className="section-kicker">Research tools</span>
          <h2 id="tools-heading">Featured analysis tools</h2>
          <p>Choose a real workflow and add the evidence you have available.</p>
        </div>
        <div className="tool-grid">
          {[
            ['Media Scanner', 'Image or video', 'media'],
            ['Celebrity Endorsement Checker', 'Message or claim', 'identity'],
            ['Investment Claims Analyzer', 'Promotional text', 'claims'],
            ['Platform Safety Checker', 'URL or registration', 'platform'],
          ].map(([title, detail, type]) => (
            <Link key={title} to="/dashboard" className="tool-card">
              <span className="tool-card-label">{detail}</span>
              <strong>{title}</strong>
              <span className="tool-card-action">Open tool <span aria-hidden="true">→</span></span>
              <span className={`tool-accent tool-accent-${type}`} aria-hidden="true" />
            </Link>
          ))}
          <Link to="/dashboard" className="tool-card">
            <span className="tool-card-label">Demonstration</span>
            <strong>Sample Report Explorer</strong>
            <span className="tool-card-action">View sample <span aria-hidden="true">→</span></span>
            <span className="tool-accent tool-accent-claims" aria-hidden="true" />
          </Link>
        </div>
      </section>

      <section className="section playcards-section" aria-labelledby="playcards-heading">
        <div className="section-header">
          <span className="section-kicker">Learn by spotting</span>
          <h2 id="playcards-heading">Three red flags in English and Hindi</h2>
          <p>
            Tap or hover each card. These fictional Hindi examples reflect common scam wording;
            a phrase alone does not prove fraud.
          </p>
        </div>
        <div className="playcard-grid">
          <article className="playcard playcard-guarantee" tabIndex="0">
            <div className="playcard-top">
              <span className="playcard-number">01</span>
              <span className="playcard-tag">Promise</span>
            </div>
            <h3>“Guaranteed 10% every month”</h3>
            <p className="playcard-hindi" lang="hi">
              <span>हिंदी उदाहरण</span>
              “हर महीने 10% पक्का मुनाफ़ा—बिना किसी जोखिम के”
            </p>
            <p className="playcard-answer">Pause: no legitimate investment can guarantee returns every month.</p>
            <div className="playcard-reveal">
              <strong>What to ask</strong>
              <span>Can the offer explain risks, show a real registration and let you verify it independently?</span>
            </div>
          </article>
          <article className="playcard playcard-face" tabIndex="0">
            <div className="playcard-top">
              <span className="playcard-number">02</span>
              <span className="playcard-tag">Familiar face</span>
            </div>
            <h3>“A celebrity is recommending this”</h3>
            <p className="playcard-hindi" lang="hi">
              <span>हिंदी उदाहरण</span>
              “यह मशहूर अभिनेता भी हमारे ऐप से कमाते हैं”
            </p>
            <p className="playcard-answer">Pause: a familiar face may be edited or falsely associated with the ad.</p>
            <div className="playcard-reveal">
              <strong>What to check</strong>
              <span>Look for the same statement on the person’s official profile or organisation.</span>
            </div>
          </article>
          <article className="playcard playcard-link" tabIndex="0">
            <div className="playcard-top">
              <span className="playcard-number">03</span>
              <span className="playcard-tag">Urgency</span>
            </div>
            <h3>“Pay in 10 minutes or lose this deal”</h3>
            <p className="playcard-hindi" lang="hi">
              <span>हिंदी उदाहरण</span>
              “आज ही पैसे भेजें—ऑफ़र सिर्फ़ 10 मिनट के लिए है”
            </p>
            <p className="playcard-answer">Pause: pressure to act quickly makes independent checking harder.</p>
            <div className="playcard-reveal">
              <strong>What to do</strong>
              <span>Close the chat, find the official website yourself and verify before sending money.</span>
            </div>
          </article>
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
      <section ref={journeyRef} className="section" aria-labelledby="scam-journey-heading">
        <div className="section-header">
          <h2 id="scam-journey-heading">Recognise the pattern before it reaches your wallet.</h2>
          <p>
            Understanding how persuasive promotions escalate helps you spot the moment to pause and
            verify independently.
          </p>
        </div>

        <div
          className="journey-progress"
          role="progressbar"
          aria-label="Selected scam journey step"
          aria-valuemin={1}
          aria-valuemax={JOURNEY_STEPS.length}
          aria-valuenow={activeJourneyStep + 1}
        >
          <div
            className="journey-progress-fill"
            style={{ width: `${((activeJourneyStep + 1) / JOURNEY_STEPS.length) * 100}%` }}
          />
        </div>
        <div className="journey-grid" data-visible={journeyVisible}>
          {JOURNEY_STEPS.map((item, index) => (
            <button
              key={item.step}
              type="button"
              className={`journey-step${item.prePayment ? ' pre-payment' : ''}`}
              style={{ '--step-index': index }}
              aria-pressed={activeJourneyStep === index}
              aria-label={`Step ${item.step}: ${item.title}. ${item.detail}`}
              onClick={() => setActiveJourneyStep(index)}
            >
              <span className="journey-num" aria-hidden="true">Step {item.step}</span>
              <span className="journey-step-title" aria-hidden="true">{item.title}</span>
              <span className="journey-step-detail" aria-hidden="true">{item.detail}</span>
            </button>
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

      <section className="section" aria-labelledby="insights-heading">
        <div className="section-header">
          <span className="section-kicker">Investor education</span>
          <h2 id="insights-heading">Safety insights</h2>
          <p>Concise explanations of the warning signs behind common investment scams.</p>
        </div>
        <div className="insight-grid">
          {[
            ['Media', 'How investment deepfakes deceive retail investors', '5 min'],
            ['Identity', 'How to identify fake celebrity endorsements', '4 min'],
            ['Claims', 'Why guaranteed returns are a warning sign', '3 min'],
            ['Platform', 'How to verify financial intermediaries', '6 min'],
          ].map(([category, title, time], index) => (
            <article key={title} className="editorial-card">
              <span className="editorial-index">0{index + 1}</span>
              <div>
                <span className="editorial-category">{category} · {time} read</span>
                <h3>{title}</h3>
                <p>{index === 0
                  ? 'Learn how synthetic audio and altered visuals can add false credibility to a promotion.'
                  : index === 1
                    ? 'Check whether an appearance or endorsement is independently documented.'
                    : index === 2
                      ? 'Recognise urgency, certainty and unusually high-return language.'
                      : 'Use official sources instead of screenshots or links supplied by promoters.'}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="section trust-calibration" aria-labelledby="calibration-heading">
        <div className="section-header">
          <span className="section-kicker">How to read the evidence</span>
          <h2 id="calibration-heading">Risk, confidence and coverage are not the same thing</h2>
        </div>
        <div className="calibration-grid">
          <article>
            <div className="calibration-symbol risk">78</div>
            <h3>Overall risk</h3>
            <p>How strongly the available warning indicators point toward caution.</p>
            <strong>It is not fraud proof.</strong>
          </article>
          <article>
            <div className="calibration-symbol confidence">84%</div>
            <h3>Model confidence</h3>
            <p>How certain one specific task is about its own result.</p>
            <strong>It is not a chance of fraud.</strong>
          </article>
          <article>
            <div className="calibration-symbol coverage">50%</div>
            <h3>Evidence coverage</h3>
            <p>How much of the four weighted checks could actually run.</p>
            <strong>Missing is never treated as safe.</strong>
          </article>
        </div>
      </section>

      <section className="section reading-mode" aria-labelledby="mode-heading">
        <div>
          <span className="section-kicker">Choose a reading level</span>
          <h2 id="mode-heading">Same evidence, explained for you</h2>
        </div>
        <div className="reading-mode-options" role="group" aria-label="Report explanation level">
          {[
            ['Simple', 'Icons and everyday explanations'],
            ['Standard', 'Evidence, limitations and next steps'],
            ['Research', 'Weights, model context and methodology'],
          ].map(([title, detail]) => (
            <button
              type="button"
              className={readingMode === title ? 'active' : ''}
              aria-pressed={readingMode === title}
              onClick={() => setReadingMode(title)}
              key={title}
            >
              <strong>{title}</strong>
              <span>{detail}</span>
            </button>
          ))}
        </div>
        <p className="reading-mode-note" aria-live="polite">{readingModeDescription}</p>
      </section>

      <section className="section" aria-labelledby="sample-heading">
        <div className="sample-report-panel">
          <div className="sample-report-copy">
            <span className="eyebrow">Sample report walkthrough</span>
            <h2 id="sample-heading">See how the evidence becomes a report</h2>
            <p>
              A report keeps risk, confidence and missing checks separate—and shows exactly what
              would need independent verification. This example is for illustration, not an
              assessment of a real promotion.
            </p>
            <Link to="/dashboard" className="btn btn-secondary">Check a promotion</Link>
          </div>
          <div className="sample-report-preview" aria-label="Example report preview">
            <div className="sample-preview-top">
              <span>Assessment preview</span>
              <span className="badge badge-crimson">High risk indicators</span>
            </div>
            <div className="sample-score-row">
              <div className="sample-score-ring">78</div>
              <div>
                <strong>Overall risk score</strong>
                <p>Example score · not a real assessment</p>
              </div>
            </div>
            <div className="sample-module-list">
              {['Media authenticity', 'Identity & endorsement', 'Investment claims', 'Platform verification'].map((item, index) => (
                <div key={item}>
                  <span>{item}</span>
                  <span className={index === 2 ? 'sample-status-warning' : 'sample-status-muted'}>
                    {index === 2 ? 'Suspicious indicators' : index === 3 ? 'Unverified' : 'Review evidence'}
                  </span>
                </div>
              ))}
            </div>
          </div>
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
