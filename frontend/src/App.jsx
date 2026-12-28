<<<<<<< HEAD
import { useEffect, useState } from "react";
import { analyze, getReport } from "./api";

const APP_NAME = "NiveshaQ";
const MAX_MB = 50;
const HISTORY_KEY = "niveshaq_history";
const LEGACY_HISTORY_KEY = "niveshak_history";

const SAMPLES = [
  {
    label: "Simulated scam ad",
    text: "SIMULATED EXAMPLE. Dr. Demo Person recommends our AI trading platform. Guaranteed 5% daily returns, risk-free! Limited slots: join our WhatsApp group.",
    url: "http://sebi-india-invest.xyz/vip",
    registrationNo: "",
  },
  {
    label: "Honest fund notice",
    text: "Mutual fund investments are subject to market risks. Read all scheme documents carefully.",
    url: "https://www.sebi.gov.in",
    registrationNo: "",
  },
  {
    label: "Lookalike link only",
    text: "",
    url: "http://sebi-india-invest.xyz",
    registrationNo: "",
  },
];

const ICONS = {
  media: <><rect x="3" y="4" width="18" height="16" rx="2" /><circle cx="9" cy="10" r="1.6" /><path d="M4 18l5-5 4 4 3-3 4 4" /></>,
  identity: <><circle cx="12" cy="8" r="3.5" /><path d="M5 20c0-4 3-6 7-6s7 2 7 6" /></>,
  investment: <><path d="M6 3h9l4 4v14H6z" /><path d="M14 3v5h5" /><path d="M9 14h6M9 17h4" /></>,
  platform: <><circle cx="12" cy="12" r="9" /><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" /></>,
  upload: <><path d="M12 16V4M7 9l5-5 5 5" /><path d="M4 16v4h16v-4" /></>,
  lens: <><circle cx="11" cy="11" r="7" /><path d="M16.5 16.5L21 21" /></>,
};

function Icon({ name, size = 22 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor"
         strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {ICONS[name]}
    </svg>
  );
}

// weight = share of the overall score (illustrative, same as the backend)
const CHECKS = [
  { key: "media", title: "Media authenticity", short: "Media", weight: 35,
    ask: "Signs that the image or video was manipulated" },
  { key: "identity", title: "Endorsement", short: "Endorsement", weight: 25,
    ask: "Whether the named person or institution is backed by a trusted source" },
  { key: "investment", title: "Investment claims", short: "Claims", weight: 25,
    ask: "Wording that matches known scam patterns" },
  { key: "platform", title: "Platform and adviser", short: "Platform", weight: 15,
    ask: "Whether the link and the adviser can be verified" },
];

const LABEL = {
  potentially_manipulated: "Potentially manipulated", no_indicators_found: "No indicators found",
  inconclusive: "Inconclusive", not_run: "Not checked", not_applicable: "Nothing to check",
  unverified: "Unverified", inconsistent: "Conflicts with reference",
  consistent_with_reference: "Consistent with reference", mentioned_only: "Mentioned only",
  suspicious: "Suspicious indicators", no_indicators: "No indicators found",
  not_verified: "Not verified", suspicious_indicators: "Suspicious indicators",
};
const TONE = {
  potentially_manipulated: "risk", inconsistent: "risk", suspicious: "risk", suspicious_indicators: "risk",
  unverified: "caution", not_verified: "caution", inconclusive: "caution",
  no_indicators_found: "ok", no_indicators: "ok", consistent_with_reference: "ok", mentioned_only: "ok",
  not_run: "idle", not_applicable: "idle",
};
const HEADLINE = {
  low: "Low risk indicators", moderate: "Moderate risk indicators",
  elevated: "Elevated risk indicators", high: "High risk indicators",
  insufficient_evidence: "Not enough evidence to judge",
};

const ran = (m) => !!m && m.risk != null && !["not_run", "not_applicable"].includes(m.status);
const escapeRx = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/* ---------- history (kept in this browser only: id, level, score, time) ---------- */
function loadHistory() {
  try {
    const current = localStorage.getItem(HISTORY_KEY);
    if (current !== null) return JSON.parse(current) || [];
    const legacy = localStorage.getItem(LEGACY_HISTORY_KEY);
    if (legacy === null) return [];
    const history = JSON.parse(legacy) || [];
    try { localStorage.setItem(HISTORY_KEY, JSON.stringify(history)); } catch { /* keep loaded history available */ }
    return history;
  } catch { return []; }
}
function saveHistory(list) {
  try { localStorage.setItem(HISTORY_KEY, JSON.stringify(list)); } catch { /* storage unavailable */ }
}

/* ---------- plain-text summary for sharing ---------- */
function buildSummary(r) {
  const o = r.overall;
  const lines = [
    `${APP_NAME} report ${r.id}`,
    `Overall: ${HEADLINE[o.risk_level] || o.risk_level}${o.score != null ? ` (indicator score ${o.score}/100)` : ""}`,
    "",
  ];
  CHECKS.forEach((c) => {
    const m = r.modules[c.key];
    lines.push(`- ${c.title}: ${LABEL[m.status] || m.status}`);
    if (m.indicators && m.indicators[0]) lines.push(`    ${m.indicators[0]}`);
  });
  lines.push("", "Before you pay:", ...r.precautions.map((p) => `- ${p}`), "", r.disclaimer);
  return lines.join("\n");
}

/* ---------- dial ---------- */
const SEGMENTS = ["#2e9e7a", "#e5a100", "#e8772e", "#c23a28"];

function pt(deg, r) {
  const a = (deg * Math.PI) / 180;
  return [110 + r * Math.cos(a), 110 - r * Math.sin(a)];
}
function arc(from, to, r = 88) {
  const [x1, y1] = pt(from, r);
  const [x2, y2] = pt(to, r);
  return `M ${x1.toFixed(1)} ${y1.toFixed(1)} A ${r} ${r} 0 0 1 ${x2.toFixed(1)} ${y2.toFixed(1)}`;
}

function Dial({ score }) {
  const [shown, setShown] = useState(0);
  useEffect(() => {
    const id = requestAnimationFrame(() => setShown(score ?? 0));
    return () => cancelAnimationFrame(id);
  }, [score]);
  const hasScore = score != null;
  return (
    <svg className="dial" viewBox="0 0 220 150" role="img"
         aria-label={hasScore ? `Indicator score ${score} out of 100` : "No score available"}>
      {SEGMENTS.map((c, i) => (
        <path key={i} d={arc(178.5 - i * 45, 136.5 - i * 45)} fill="none" strokeWidth="16"
              stroke={hasScore ? c : "#d3dbe3"} />
      ))}
      {hasScore && (
        <g className="needle" style={{ transform: `rotate(${-90 + shown * 1.8}deg)` }}>
          <line x1="110" y1="110" x2="110" y2="38" stroke="#0e2238" strokeWidth="4" strokeLinecap="round" />
          <circle cx="110" cy="110" r="8" fill="#0e2238" />
        </g>
      )}
      <text x="110" y="144" textAnchor="middle" className="dial-num">{hasScore ? score : "n/a"}</text>
    </svg>
  );
}

/* ---------- app ---------- */
const EMPTY_FORM = { file: null, text: "", url: "", registrationNo: "" };

export default function App() {
  const [form, setForm] = useState(EMPTY_FORM);
  const [preview, setPreview] = useState("");
  const [dragging, setDragging] = useState(false);
  const [report, setReport] = useState(null);
  const [submitted, setSubmitted] = useState("");
  const [busy, setBusy] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState("");
  const [openId, setOpenId] = useState("");
  const [history, setHistory] = useState(loadHistory);

  function show(r, text = "") {
    setReport(r);
    setSubmitted(text);
    window.location.hash = r.id;
    const next = [
      { id: r.id, level: r.overall.risk_level, score: r.overall.score, at: r.created_at },
      ...history.filter((h) => h.id !== r.id),
    ].slice(0, 8);
    setHistory(next);
    saveHistory(next);
  }

  // reopen a saved report from the address, e.g. localhost:5173/#a1b2c3d4e5
  useEffect(() => {
    const id = window.location.hash.slice(1);
    if (id) getReport(id).then((r) => show(r)).catch((e) => setError(e.message));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // image preview for the chosen file
  useEffect(() => {
    if (form.file && form.file.type.startsWith("image/")) {
      const u = URL.createObjectURL(form.file);
      setPreview(u);
      return () => URL.revokeObjectURL(u);
    }
    setPreview("");
  }, [form.file]);

  // seconds counter while checking
  useEffect(() => {
    if (!busy) { setElapsed(0); return; }
    const t = setInterval(() => setElapsed((s) => s + 1), 1000);
    return () => clearInterval(t);
  }, [busy]);

  const set = (key) => (e) => {
    const v = e.target.value;
    setForm((p) => ({ ...p, [key]: v }));
  };
  const isEmpty = !form.file && !form.text.trim() && !form.url.trim() && !form.registrationNo.trim();

  function pickFile(f) {
    if (!f) return;
    if (f.size > MAX_MB * 1024 * 1024) {
      setError(`That file is larger than ${MAX_MB} MB. Choose a smaller one.`);
      return;
    }
    setError("");
    setForm((p) => ({ ...p, file: f }));
  }

  async function run(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const r = await analyze(form);
      show(r, form.text);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function openById(id) {
    setError("");
    try {
      show(await getReport(id.trim()));
    } catch (err) {
      setError(err.message);
    }
  }
=======
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout.jsx'
import HomePage from './pages/HomePage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'
import ReportPage from './pages/ReportPage.jsx'
import HowItWorksPage from './pages/HowItWorksPage.jsx'
import AboutPage from './pages/AboutPage.jsx'
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)

function NotFoundPage() {
  return (
<<<<<<< HEAD
    <>
      <header className="hero">
        <div className="wrap">
          <div className="bar">
            <span className="brand"><Icon name="lens" size={26} />{APP_NAME}</span>
            <form className="open" onSubmit={(e) => { e.preventDefault(); openById(openId); }}>
              <label htmlFor="rid" className="sr">Report ID</label>
              <input id="rid" type="text" value={openId} placeholder="Open a saved report by ID"
                     onChange={(e) => setOpenId(e.target.value)} />
              <button type="submit" disabled={!openId.trim()}>Open</button>
            </form>
          </div>
          <h1>Check an investment promotion before you pay</h1>
          <p className="lede">Add the ad, video or message you received. We look at the media, the
            endorsement, the claims and the link, then tell you what to verify.</p>
          <ul className="pills">
            {CHECKS.map((c) => <li key={c.key}><Icon name={c.key} size={18} />{c.short}</li>)}
          </ul>
        </div>
      </header>

      <main className="wrap layout">
        <div className="side">
          <form className="intake" onSubmit={run}>
            <h2>What did you receive?</h2>

            <div className="field">
              <label htmlFor="file">Image or video</label>
              <label htmlFor="file" className={`drop${dragging ? " over" : ""}`}
                     onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
                     onDragLeave={() => setDragging(false)}
                     onDrop={(e) => { e.preventDefault(); setDragging(false); pickFile(e.dataTransfer.files[0]); }}>
                <input id="file" type="file" accept="image/*,video/*" onChange={(e) => pickFile(e.target.files[0])} />
                {form.file ? (
                  <span className="picked">
                    {preview && <img className="thumb" src={preview} alt="Selected file preview" />}
                    <span>
                      <p>{form.file.name}</p>
                      <button type="button" className="link"
                              onClick={(e) => { e.preventDefault(); setForm((p) => ({ ...p, file: null })); }}>
                        Remove
                      </button>
                    </span>
                  </span>
                ) : (
                  <>
                    <Icon name="upload" size={28} />
                    <strong>Drop a file here or click to choose</strong>
                    <span className="hint">JPG, PNG, WEBP, MP4, MOV, AVI, MKV or WEBM. Up to {MAX_MB} MB.
                      Deleted right after analysis.</span>
                  </>
                )}
              </label>
            </div>

            <div className="field">
              <label htmlFor="text">Promotion text</label>
              <textarea id="text" rows={6} maxLength={20000} value={form.text} onChange={set("text")}
                        placeholder="Paste the wording of the ad, post or message" />
              <span className="hint counter">{form.text.length.toLocaleString()} / 20,000</span>
            </div>

            <div className="field">
              <label htmlFor="url">Website link</label>
              <input id="url" type="text" value={form.url} onChange={set("url")} placeholder="https://" />
            </div>

            <div className="field">
              <label htmlFor="reg">SEBI registration number they quote</label>
              <input id="reg" type="text" value={form.registrationNo} onChange={set("registrationNo")}
                     placeholder="Optional, e.g. INH000000000" />
            </div>

            <div className="actions">
              <button type="submit" className="btn" disabled={busy || isEmpty}>
                {busy ? "Checking..." : "Run checks"}
              </button>
              <button type="button" className="link" onClick={() => { setForm(EMPTY_FORM); setError(""); }}>
                Clear
              </button>
            </div>

            <div className="samples">
              <span className="hint">Try an example:</span>
              {SAMPLES.map((s) => (
                <button type="button" key={s.label} className="chipbtn"
                        onClick={() => setForm((p) => ({ ...p, text: s.text, url: s.url, registrationNo: s.registrationNo }))}>
                  {s.label}
                </button>
              ))}
            </div>
            {error && <p className="error" role="alert">{error}</p>}
          </form>

          {history.length > 0 && (
            <aside className="recent">
              <div className="recent-head">
                <h3>Recent checks</h3>
                <button type="button" className="link"
                        onClick={() => { setHistory([]); saveHistory([]); }}>Clear list</button>
              </div>
              <ul>
                {history.map((h) => (
                  <li key={h.id}>
                    <button type="button" className="item" onClick={() => openById(h.id)}>
                      <span className={`dot lvl-${h.level}`} aria-hidden="true" />
                      <span className="item-main">
                        {HEADLINE[h.level] || h.level}{h.score != null ? ` · ${h.score}` : ""}
                      </span>
                      <span className="hint">
                        {h.at ? new Date(h.at).toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : h.id}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
              <p className="hint">Saved in this browser only.</p>
            </aside>
          )}
        </div>

        <section className={`sheet${busy ? " busy" : ""}`} aria-live="polite">
          {busy ? (
            <p className="working">
              Checking the media, endorsement, claims and link... {elapsed}s
              {elapsed > 15 && <><br />Videos, and the first run, take longer while the model loads.</>}
            </p>
          ) : report ? <Report r={report} submitted={submitted} /> : <Blank />}
        </section>
      </main>
    </>
  );
}

function Blank() {
  return (
    <div className="blank">
      <Dial score={null} />
      <h2>Your report appears here</h2>
      <p>Add what you received on the left, or try one of the examples. Anything you leave out is
        listed as not checked, and is never counted as safe.</p>
      <ul className="legend">
        {CHECKS.map((c) => (
          <li key={c.key}><Icon name={c.key} size={20} />
            <span><strong>{c.title}.</strong> {c.ask}.</span></li>
        ))}
      </ul>
    </div>
  );
}

function Highlighted({ text, phrases }) {
  const unique = [...new Set(phrases.filter(Boolean))].sort((a, b) => b.length - a.length);
  if (!text || unique.length === 0) return null;
  const rx = new RegExp(`(${unique.map(escapeRx).join("|")})`, "gi");
  const parts = text.split(rx);          // odd positions are the matched phrases
  return (
    <div className="marked">
      <h3>Flagged wording in your text</h3>
      <p className="quote">{parts.map((p, i) => (i % 2 === 1 ? <mark key={i}>{p}</mark> : p))}</p>
    </div>
  );
}

function Report({ r, submitted }) {
  const [copied, setCopied] = useState("");
  const o = r.overall;
  const phrases = (r.modules.investment?.matches || []).map((m) => m.matched);

  function copy(kind, text) {
    navigator.clipboard.writeText(text).then(() => {
      setCopied(kind);
      setTimeout(() => setCopied(""), 1500);
    });
  }

  return (
    <div>
      <p className="print-only">{APP_NAME} report, {new Date().toLocaleDateString()}</p>

      <div className="tools">
        <button type="button" onClick={() => copy("summary", buildSummary(r))}>
          {copied === "summary" ? "Summary copied" : "Copy summary"}
        </button>
        <button type="button" onClick={() => copy("link", window.location.href)}>
          {copied === "link" ? "Link copied" : "Copy link"}
        </button>
        <button type="button" onClick={() => window.print()}>Print or save as PDF</button>
      </div>

      <div className={`verdict lvl-${o.risk_level}`}>
        <Dial score={o.score} />
        <div>
          <h2>{HEADLINE[o.risk_level] || o.risk_level}</h2>
          <p className="summary">{o.summary}
            {o.score != null && ` Score ${o.score} of 100 (illustrative, not calibrated).`}</p>
          {o.rules_triggered.map((t) => <p key={t} className="rules">{t}</p>)}

          <div className="coverage">
            <div className="strip" aria-hidden="true">
              {CHECKS.map((c) => (
                <span key={c.key} className={ran(r.modules[c.key]) ? "done" : "skipped"}
                      style={{ flex: `${c.weight} 1 0` }} />
              ))}
            </div>
            <div className="strip-labels">
              {CHECKS.map((c) => (
                <span key={c.key} style={{ flex: `${c.weight} 1 0` }}>
                  {c.short}{ran(r.modules[c.key]) ? "" : " (not checked)"}
                </span>
              ))}
            </div>
            <p className="caption">Solid sections were checked. Hatched sections were not.</p>
          </div>
        </div>
      </div>

      <Highlighted text={submitted} phrases={phrases} />

      <div className="findings">
        {CHECKS.map((c) => <Finding key={c.key} c={c} m={r.modules[c.key]} />)}
      </div>

      <div className="before">
        <h3>Before you pay</h3>
        <ul>{r.precautions.map((p) => <li key={p}>{p}</li>)}</ul>
      </div>

      <div className="foot">
        <p>{r.disclaimer}</p>
        <p>Report {r.id}</p>
      </div>
    </div>
  );
}

function Finding({ c, m }) {
  const tone = TONE[m.status] || "idle";
  return (
    <article className={`finding tone-${tone}`}>
      <span className="ico"><Icon name={c.key} /></span>
      <div className="body">
        <div className="head">
          <h3>{c.title}</h3>
          <span className="chip">{LABEL[m.status] || m.status}</span>
        </div>
        <p className="ask">{c.ask}</p>
        <ul>{m.indicators.map((i, k) => <li key={k}>{i}</li>)}</ul>
        {m.mock && <p className="note">Placeholder result. The real model is not connected yet.</p>}
        {m.confidence != null && (
          <p className="note">Model score {m.confidence}. This is not a probability of fraud.</p>
        )}
        {m.verification_steps && <ul>{m.verification_steps.map((s) => <li key={s}>{s}</li>)}</ul>}
        {m.limitations.length > 0 && (
          <details>
            <summary>What this check cannot tell you</summary>
            <ul>{m.limitations.map((l) => <li key={l}>{l}</li>)}</ul>
          </details>
        )}
      </div>
    </article>
  );
}
=======
    <div className="card">
      <span className="eyebrow">Page not found</span>
      <h1>We couldn’t find that page</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '20px' }}>
        The link may be outdated or mistyped. You can return to the home page or open the
        screening dashboard.
      </p>
      <div className="btn-row">
        <Link to="/" className="btn btn-primary">
          Go to Home
        </Link>
        <Link to="/dashboard" className="btn btn-secondary">
          Open Dashboard
        </Link>
      </div>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/reports/:id" element={<ReportPage />} />
          <Route path="/how-it-works" element={<HowItWorksPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
