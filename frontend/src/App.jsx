import { useEffect, useState } from "react";
import { analyze, getReport } from "./api";

const APP_NAME = "NISM"; // temporary name, change here later

const SAMPLE = {
  text: "SIMULATED EXAMPLE. Dr. Demo Person recommends our AI trading platform. Guaranteed 5% daily returns, risk-free! Limited slots: join our WhatsApp group.",
  url: "http://sebi-india-invest.xyz/vip",
  registrationNo: "",
};

const MODULES = [
  ["media", "Media authenticity", "Does the image or video show signs of manipulation?"],
  ["identity", "Endorsement", "Is the named person or institution backed by a trusted source?"],
  ["investment", "Investment claims", "Does the wording match known scam patterns?"],
  ["platform", "Platform and intermediary", "Can the website or adviser be verified?"],
];

const LABEL = {
  potentially_manipulated: "Potentially manipulated",
  no_indicators_found: "No indicators found",
  inconclusive: "Inconclusive",
  not_run: "Not checked",
  not_applicable: "Nothing to check",
  unverified: "Unverified",
  inconsistent: "Conflicts with reference",
  consistent_with_reference: "Consistent with reference",
  mentioned_only: "Mentioned only",
  suspicious: "Suspicious indicators",
  no_indicators: "No indicators found",
  not_verified: "Not verified",
  suspicious_indicators: "Suspicious indicators",
};

const TONE = {
  potentially_manipulated: "risk", inconsistent: "risk",
  suspicious: "risk", suspicious_indicators: "risk",
  unverified: "caution", not_verified: "caution", inconclusive: "caution",
  no_indicators_found: "ok", no_indicators: "ok",
  consistent_with_reference: "ok", mentioned_only: "ok",
  not_run: "idle", not_applicable: "idle",
};

const LEVELS = ["low", "moderate", "elevated", "high"];
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

export default function App() {
  const [form, setForm] = useState({ file: null, text: "", url: "", registrationNo: "" });
  const [report, setReport] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [openId, setOpenId] = useState("");

  // reopen a saved report from the address, e.g. http://localhost:5173/#a1b2c3d4e5
  useEffect(() => {
    const id = window.location.hash.slice(1);
    if (id) getReport(id).then(setReport).catch((e) => setError(e.message));
  }, []);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });
  const isEmpty = !form.file && !form.text.trim() && !form.url.trim() && !form.registrationNo.trim();

  async function run(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const r = await analyze(form);
      setReport(r);
      window.location.hash = r.id;
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function openReport(e) {
    e.preventDefault();
    setError("");
    try {
      const r = await getReport(openId.trim());
      setReport(r);
      window.location.hash = r.id;
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="shell">
      <header>
        <h1>{APP_NAME}</h1>
        <p>Add an investment promotion you received. We check the media, the endorsement
          and the platform, then show what to verify before you pay.</p>
      </header>

      <main className="layout">
        <form className="intake" onSubmit={run}>
          <h2>What did you receive?</h2>

          <label>Image or video
            <input type="file" accept="image/*,video/*"
                   onChange={(e) => setForm({ ...form, file: e.target.files[0] || null })} />
            <small>JPG, PNG, WEBP, MP4, MOV, AVI, MKV or WEBM, up to 50 MB.
              The file is deleted right after analysis.</small>
          </label>

          <label>Promotional text or message
            <textarea rows={6} value={form.text} onChange={set("text")}
                      placeholder="Paste the wording of the ad, post or message" />
          </label>

          <label>Website or link in the promotion
            <input type="text" value={form.url} onChange={set("url")} placeholder="https://" />
          </label>

          <label>SEBI registration number they quote (optional)
            <input type="text" value={form.registrationNo} onChange={set("registrationNo")}
                   placeholder="e.g. INH000000000" />
          </label>

          <div className="actions">
            <button type="submit" disabled={busy || isEmpty}>
              {busy ? "Checking..." : "Run checks"}
            </button>
            <button type="button" className="quiet" onClick={() => setForm({ ...form, ...SAMPLE })}>
              Fill in a simulated example
            </button>
          </div>

          <div className="open">
            <label>Open a saved report
              <input type="text" value={openId} onChange={(e) => setOpenId(e.target.value)}
                     placeholder="Report ID" />
            </label>
            <button type="button" className="quiet" onClick={openReport} disabled={!openId.trim()}>
              Open report
            </button>
          </div>

          {error && <p className="error" role="alert">{error}</p>}
        </form>

        <section className="report" aria-live="polite">
          {report ? <Report r={report} /> : <Empty />}
        </section>
      </main>

      <footer>Indicators only. Not a legal or regulatory finding.</footer>
    </div>
  );
}

function Empty() {
  return (
    <div className="empty">
      <h2>Your report will appear here</h2>
      <p>Add at least one item on the left. Any check you skip is listed as
        <em> not checked</em>, never counted as safe.</p>
    </div>
  );
}

function Report({ r }) {
  const o = r.overall;
  const active = LEVELS.indexOf(o.risk_level);
  return (
    <div>
      <div className={`verdict lvl-${o.risk_level}`}>
        <p className="small">Overall assessment</p>
        <h2>{o.risk_level === "insufficient_evidence"
          ? "Not enough evidence"
          : `${cap(o.risk_level)} risk indicators`}</h2>
        <div className="gauge">
          {LEVELS.map((l, i) => <span key={l} className={i <= active ? "on" : ""}>{l}</span>)}
        </div>
        <p>{o.summary}
          {o.score != null && ` Weighted indicator score: ${o.score}/100 (illustrative, not calibrated).`}</p>
        {o.rules_triggered.map((t) => <p key={t} className="small">{t}</p>)}
      </div>

      {MODULES.map(([key, title, question]) => (
        <ModuleRow key={key} title={title} question={question} m={r.modules[key]} />
      ))}

      <div className="next">
        <h3>What to do next</h3>
        <ul>{r.precautions.map((p) => <li key={p}>{p}</li>)}</ul>
      </div>
      <p className="small">{r.disclaimer}</p>
      <p className="small">Report ID: {r.id}. Bookmark this page to open it again.</p>
    </div>
  );
}

function ModuleRow({ title, question, m }) {
  const tone = TONE[m.status] || "idle";
  return (
    <article className={`mod tone-${tone}`}>
      <header>
        <div>
          <h3>{title}</h3>
          <p className="small">{question}</p>
        </div>
        <span className="chip">{LABEL[m.status] || m.status}</span>
      </header>

      {m.mock && <p className="small">Placeholder result: the real model is not connected yet.</p>}

      <ul>{m.indicators.map((i, k) => <li key={k}>{i}</li>)}</ul>

      {m.confidence != null && (
        <p className="small">Model score {m.confidence} (not a probability of fraud)</p>
      )}

      {m.verification_steps && (
        <ul>{m.verification_steps.map((s) => <li key={s}>{s}</li>)}</ul>
      )}

      {m.limitations.length > 0 && (
        <details>
          <summary>Limitations</summary>
          <ul>{m.limitations.map((l) => <li key={l}>{l}</li>)}</ul>
        </details>
      )}
    </article>
  );
}