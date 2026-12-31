<p align="center">
  <img src="docs/banner.svg" alt="NiveshaQ: verify the identity, validate the opportunity, protect the investor" width="100%">
</p>

<h3 align="center">Check an investment promotion before you pay.</h3>

<p align="center">
  One explainable report across experimental media indicators, endorsement, scam wording and platform credibility.<br>
  <em>NiveshaQ helps investors check promotions before they pay.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/NISM-Ideathon-0E2238" alt="NISM Ideathon">
  <img src="https://img.shields.io/badge/Track-Digital%20Safety%20%26%20Responsible%20AI-2D5BFF" alt="Track">
  <img src="https://img.shields.io/badge/Stage-MVP-17805F" alt="Stage: MVP">
  <br>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB" alt="React">
  <img src="https://img.shields.io/badge/Vite-646CFF?logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch">
  <img src="https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white" alt="OpenCV">
</p>

<p align="center">
  <a href="#the-problem">Problem</a> ·
  <a href="#what-niveshaq-does">Solution</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#designed-to-be-trusted">Responsible AI</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

---

## The problem

Investment scams rarely rely on one trick. A convincing promotion appears to feature a well-known personality or institution, the media may be manipulated, the endorsement fabricated, and the link leads to a platform nobody has verified.

| Stage | What the investor experiences |
|---|---|
| **Attraction** | A persuasive advertisement or video appears |
| **Impersonation** | A public figure, expert or institution seems to endorse it |
| **Redirection** | The promotion points to a website, group, form or chat |
| **Manipulation** | Fabricated profits, testimonials and "guaranteed" returns build confidence |
| **Payment** | The investor transfers money or shares sensitive details |
| **Loss** | Withdrawals are blocked, more payments are demanded, contact disappears |

Today, checking this means juggling separate tools for media authenticity, endorsement claims, scam wording and intermediary registration. Most people never do it, and the moment to check is *before* paying.

## What NiveshaQ does

NiveshaQ brings those checks into **one pre-investment workflow**. The investor submits what they received (image, video, text, link, a quoted SEBI registration number) and gets a single report that explains *why* something looks risky and *what to verify next*.

It keeps media observations, endorsement evidence, investment wording, and platform checks separate, because they are related but not interchangeable:

| Question | Check | What it looks at | Status |
|---|---|---|---|
| Did experimental media analysis observe indicators? | Experimental media analysis | Sampled full frames scored by a pretrained image classifier | Informational only; excluded from overall fraud risk |
| Is the **endorsement** real? | Identity verification | Explicit association claims about named people or organisations, compared with curated, dated, sourced references | Local reference database |
| Is the **offer** credible? | Investment claims | Guaranteed returns, risk-free claims, urgency, pressure tactics, tip-group invitations | Live (transparent rules) |
| Is the **platform** verifiable? | Platform and adviser | Lookalike and throwaway domains, shortened links, chat redirects, SEBI number format | Live (registry lookup is a manual step) |

> **Positioning.** NiveshaQ is an investor-safety tool, not a generic deepfake detector. It does not claim to prove fraud or identity from media alone.

## Product tour

<p align="center">
  <img src="docs/screenshots/home.png" alt="NiveshaQ submission screen" width="48%">
  <img src="docs/screenshots/report.png" alt="NiveshaQ report with risk dial and findings" width="48%">
</p>

- **Risk dial and evidence strip:** see the overall level and exactly which checks ran (solid) and which did not (hatched).
- **Findings per check:** status, the specific indicators, and a "what this check cannot tell you" section.
- **Flagged wording highlighted** in the text the user pasted.
- **Next steps:** concrete precautions before any payment.
- **Reports you can reopen and share:** every report gets an ID, plus copy-summary, copy-link and print or save as PDF.

## How it works

```mermaid
flowchart LR
    A["Investor receives a promotion"] --> B["Submit image or video, text, link, SEBI number"]
    B --> C1["Experimental media analysis"]
    B --> C2["Endorsement check"]
    B --> C3["Investment claims"]
    B --> C4["Platform and adviser"]
    C1 --> F["Separate informational media observations"]
    C2 --> D
    C3 --> D
    C4 --> D
    D --> E["Explainable report: indicators, sources, limits, next steps"]
```

### The risk engine

Identity, investment-language, and platform checks return risk contributions from 0 to 100. Experimental media analysis is reported separately and has zero weight in the overall fraud-risk score.

| Dimension | Configured weight |
|---|---|
| Experimental media analysis | 0% (excluded) |
| Endorsement | 25% |
| Investment claims | 25% |
| Platform and adviser | 15% |

The three fraud-risk coefficients are illustrative and normalized over checks that ran. The media model is not a fraud-risk check. Three safeguards keep the output honest:

1. **A check that did not run is never counted as safe.** Its weight is removed, the rest are rescaled, and the report shows how much evidence was actually available.
2. **A low score built on little evidence** is reported as "not enough evidence", not "low risk".
3. **One very strong signal escalates the overall level**, so other checks cannot dilute it.

## Designed to be trusted

| NiveshaQ says | NiveshaQ never says |
|---|---|
| "Potentially manipulated" | "Confirmed fake" |
| "Unverified" or "not verified" | "Confirmed fraud" |
| "Suspicious indicators detected" | "Safe" or "verified" without a source |
| "Not checked" | A reassuring score for a check that did not run |

- **Indicators, not verdicts.** Every report lists evidence, confidence and limitations. It is not a legal or regulatory finding.
- **Unverified is not fraudulent.** No match in a trusted source is reported as unverified.
- **Model scores are not probabilities.** A model's confidence is kept separate from any likelihood of fraud.
- **Transparent rules.** Every flag shows the words or signals that triggered it.
- **No face recognition.** Face similarity is never used to establish who someone is.
- **Privacy by design.** Uploaded files are validated, processed and deleted immediately. Saved reports hold findings only, never the file or the pasted text.
- **Sourced references.** Trusted references carry a source link and the date checked.

### Identity verification and trusted references

The identity module detects explicit endorsement, association, partnership, investment, recommendation, and brand-ambassador claims. It compares each detected entity, relationship type, and target separately with `backend/modules/identity_references.json`. A matching name alone never verifies a claim. A supported specific claim is `verified`; a directly contradicted specific claim is `inconsistent`; a claim without matching evidence is `unverified`. If no claim is detected, or no usable reference database is available, the result is `not_run` and contributes no risk score.

The JSON file contains a top-level `references` array. Each entry has:

- `name` and optional `aliases` for one public person or organisation.
- Optional `official_website` information.
- `verified_claims` and `contradicted_claims` arrays. Each claim has a `type` (`endorsement`, `association`, `partnership`, `investment`, `recommendation`, or `brand_ambassadorship`), an exact `target`, and `source_ids`.
- A `sources` array. Every source has a unique `id`, `title`, `url`, `source_type`, and ISO `date_checked`. Supported source types are `official_website`, `verified_public_statement`, and `authoritative_announcement`.

Schematic template only; the placeholder values below are not evidence and must be replaced with details that have been independently validated:

```json
{
  "version": 1,
  "references": [
    {
      "name": "<entity name>",
      "aliases": [],
      "official_website": "<official website URL>",
      "verified_claims": [
        {
          "type": "endorsement",
          "target": "<exact brand, product, or organisation>",
          "source_ids": ["source-1"]
        }
      ],
      "contradicted_claims": [],
      "sources": [
        {
          "id": "source-1",
          "title": "<source title>",
          "url": "<traceable source URL>",
          "source_type": "official_website",
          "date_checked": "YYYY-MM-DD"
        }
      ]
    }
  ]
}
```

To add a reference, independently confirm the source and its relevance to that exact entity, relationship, and target; record the source metadata and date checked; then connect the claim to the source with its ID. Do not infer a contradiction from silence or lack of search results. The loader skips malformed entries and evidence without valid, traceable source records.

This is an offline, manually curated database: the module does not perform live searches, fetch sources, establish who appears in media, or prove fraud. Name and claim extraction uses conservative text patterns, so it can miss paraphrases, ambiguous names, and complex grammar. The bundled database is intentionally empty until authentic references have been independently validated.

### Investment and platform checks

The investment wording rules report the matched phrase and an explanation. In addition to guaranteed/high returns, risk-free language, urgency and private tip groups, they look for advance fees tied to unlocking funds, asserted regulatory approval, immediate payment pressure and transfers to personal accounts. Nearby negation is checked to avoid treating statements such as “we do not offer guaranteed returns” as a positive promise. These are heuristic indicators, not fraud findings; identity/endorsement verification remains separate.

Platform checks are offline URL heuristics. They can flag lookalike domains, URL credentials, unusual ports and other structural signals. An unfamiliar domain or missing HTTPS alone does not establish fraud. The `registration_check` output separates:

1. **Format:** a generic SEBI-style format check only; no claimed category is currently submitted for category-specific validation.
2. **Official lookup:** not performed live. Use the [official SEBI intermediaries directory](https://www.sebi.gov.in/intermediaries.html).
3. **Entity match:** not performed because there is no registry result or registered-entity name to compare.

A format match is not proof that a registration exists or belongs to the promoter. No SEBI registry records are fabricated or bundled.

## Who it serves

**Primary user:** the retail investor, at the moment before a payment.

**Wider ecosystem this is designed with in mind:** SEBI and exchanges, banks and payment providers, registered intermediaries, social platforms and cybercrime authorities.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, OpenCV, SQLite |
| Media model | [`prithivMLmods/deepfake-detector-model-v1`](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1) (Apache-2.0) via PyTorch and Hugging Face transformers |
| Frontend | React, Vite |
| OCR | Text extraction from supported images and sampled video frames |

## Quick start

You need Python 3.10 or newer (3.12 recommended), Node.js 18 or newer, and Git.

```bash
git clone https://github.com/shwn1627/NISM.git
cd NISM
```

**Backend** (terminal 1)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
The model (about 370 MB) downloads from Hugging Face on first run, so the first start needs internet and takes a few minutes.
Interactive API docs: http://localhost:8000/docs

Run the backend tests and the existing 20-case wording/link baseline from `backend/`:

```bash
python -m unittest discover -s tests -v
python -m evaluation.scripts.evaluate
```

Evaluation scripts and saved artifacts are organized under [`backend/evaluation/`](backend/evaluation/). The media evaluation overview is in [`media_evaluation_report.md`](backend/evaluation/reports/media_evaluation_report.md). The repository does not contain the original benchmark datasets.

**Frontend** (terminal 2)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 and try one of the built-in examples.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Server check |
| `POST` | `/analyze/combined` | Run all available checks and return a saved report (`file`, `text`, `url`, `registration_no`) |
| `POST` | `/analyze/investment` | Screen promotional text |
| `POST` | `/analyze/platform` | Check a URL and registration number |
| `POST` | `/analyze/frames` | Validate a file and report extracted frames |
| `GET` | `/reports/{id}` | Reopen a saved report |

Every module returns the same structure (`status`, `indicators`, `risk`, `confidence`, `sources`, `limitations`). A check that did not run has `status: "not_run"` and `risk: null`.

<details>
<summary>Example response (shortened, values illustrative)</summary>

```json
{
  "id": "a1b2c3d4e5",
  "overall": {
    "risk_level": "high",
    "score": 86,
    "evidence_coverage": 0.77,
    "missing_checks": [{"module": "identity", "reason": "No identity claim was available."}]
  },
  "modules": {
    "investment": {"status": "suspicious", "indicators": ["Guaranteed or assured returns claimed"]},
    "platform": {"status": "suspicious_indicators", "indicators": ["Domain resembles an official domain but is not that domain."]},
    "media": {"status": "not_run", "experimental": true, "score": null, "risk": null}
  }
}
```
</details>

## Evaluation and transparency

| What | Result | How to read it |
|---|---|---|
| Wording and link rules | On 20 simulated promotions (10 scam-style, 10 honest), 9 of 10 scam-style were flagged and 0 of 10 honest ones | A small, team-written set. It shows how the rules behave, not real-world accuracy. The one miss contained no scam wording at all |
| Media model | Celeb-DF v2 (518 official test videos): full-frame ROC-AUC 0.5192; historical MTCNN ROC-AUC 0.6664. Both had very high false-positive rates. | [Celeb-DF comparison](backend/evaluation/results/celeb-df-v2/celeb_df_fulltest_comparison_report.md); no reliable cross-dataset performance claim |
| DFDC proxy | 76 real and 76 fake extracted PNG groups; both configurations had zero fake recall at 0.5. This is not an original-video benchmark. | [DFDC report](backend/evaluation/results/dfdc/dfdc_evaluation_report.md) |

The media model is retained as an experimental, informational component and does not affect overall fraud risk. We do not claim reliable deepfake detection or generalization to real-world videos.

## Scope and current boundaries

- Identity verification uses an intentionally empty local reference database until authentic, independently validated records are added; claims therefore cannot currently be verified against bundled records.
- The deepfake model is experimental, scores single frames, and has not demonstrated reliable cross-dataset performance.
- The media evaluation harness requires at least 20 held-out originals per class plus compressed counterparts and source/license metadata; evaluation is pending a suitable dataset.
- Risk weights are illustrative and not yet calibrated.
- Scam wording is detected with keyword patterns, which can miss new phrasing and can flag legitimate marketing.
- OCR extracts some visible text from supported images and sampled video frames; extraction can fail or miss text.
- SEBI registration is checked for format only. Users are pointed to the official lookup.
- URL checks are offline heuristics without domain-age or reputation data.
- No audio analysis.

## Roadmap

| Now | Next | Later |
|---|---|---|
| Backend, frontend, saved reports | Expand identity check with verified, sourced references | Calibrated fraud-risk weights |
| Risk engine with honest missing-check handling | Evaluate media on additional independent, labelled source-video cohorts | Audio analysis |
| Upload validation and frame extraction | Threshold tuning on our own data | Speech and audio analysis |
| Pretrained experimental media analysis integrated | Demo walkthrough and recording | Stronger registry-verification workflow |
| Wording and link rules with an evaluation script | | |

## Repository layout

```
NISM/
├── backend/
│   ├── main.py, common.py, risk.py, media_utils.py, store.py
│   ├── assets/                 detector asset and license
│   ├── modules/                identity, investment, OCR, platform, media
│   ├── tests/                  unit/integration tests and media fixtures
│   ├── evaluation/
│   │   ├── data/rule-based/    simulated wording/link cases
│   │   ├── scripts/            evaluation commands
│   │   ├── results/            rule-based, Celeb-DF, DFDC, calibration outputs
│   │   └── reports/            methodology and model comparisons
│   └── requirements.txt
├── frontend/
│   └── src/                    app, components, services, assets
├── docs/
│   ├── architecture/           media module documentation
│   └── screenshots/
├── NOTES.md                    working notes and progress
└── README.md
```

## Team

| | Role |
|---|---|
| **Member 1** | AI/ML and fraud intelligence |
| **Shawn** | Backend, frontend and integration |

## Acknowledgements

The deepfake classifier is the work of its author, [prithivMLmods](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1), released under Apache-2.0. Built for the NISM Ideathon on Digital Safety and Responsible AI.

## Disclaimer

NiveshaQ is an educational prototype. Results are automated indicators, not legal, regulatory or investment advice. If you have paid money to a suspicious scheme, contact your bank and report at [cybercrime.gov.in](https://cybercrime.gov.in) or call **1930**.
