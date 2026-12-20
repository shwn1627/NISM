# Niveshak (working name)

**An investor-safety tool that checks investment promotions before you pay.**

Scam promotions often combine a manipulated video, a fabricated endorsement by a well-known person, and a platform that cannot be verified. Each of these normally needs a different tool. This project brings the checks into one pre-investment report that explains *why* something looks risky and what to verify next.

> It reports indicators, evidence, confidence and limitations. It is **not** a legal or regulatory finding, and it cannot prove that media, an endorsement or a platform is fraudulent.

Built for the NISM Ideathon (Digital Safety and Responsible AI).

## What it checks

| Check | Question it answers | Status |
|---|---|---|
| Media authenticity | Does the image or video show signs of manipulation? | Working with a pretrained model (experimental) |
| Endorsement | Is the named person or institution backed by a trusted reference? | Not connected yet. The report lists it as not checked |
| Investment claims | Does the wording match known scam patterns? | Working (transparent rules) |
| Platform and intermediary | Does the link look suspicious? Can the adviser be verified? | URL heuristics and registration-format check; registry lookup is manual |

The four findings stay separate on purpose. A manipulated video, a fabricated endorsement and a suspicious offer are related but not interchangeable.

## How it works

```
 User input                 Backend (FastAPI)                           Output
 ----------                 -----------------                           ------
 image / video  ──┐     ┌─ validate + extract frames ─┐
 promo text     ──┼──►  │  media analysis             │
 website link   ──┤     │  endorsement check          ├─► risk engine ─► saved report
 SEBI reg. no.  ──┘     │  investment-claim rules     │   (transparent     (indicators,
                        └─ platform / URL checks ─────┘    rules)           sources,
                                                                           limitations,
                                                                           next steps)
```

**Risk engine.** Each check returns a risk contribution from 0 to 100. The engine combines them using illustrative weights (media 35%, endorsement 25%, investment claims 25%, platform 15%). Weights are not yet calibrated.

Two rules protect against false reassurance:
- **A check that did not run is never counted as safe.** Its weight is removed, the rest are rescaled, and the report shows how much evidence was actually available.
- **A low score based on little evidence** is shown as "insufficient evidence", not "low risk".

A single very strong signal also escalates the overall level, so it cannot be diluted by other checks.

## Using the app
- Upload an image or video (drag and drop), paste the promotion text, add the link and any SEBI registration number quoted.
- Try one of the three built-in examples: a simulated scam ad, an honest fund notice, or a lookalike link.
- The report shows a risk dial, an evidence strip (which checks ran and which did not), findings per check with what each check cannot tell you, and steps to take before paying.
- Flagged wording is highlighted in the text you pasted.
- Every report gets an ID in the address bar so it can be reopened. Copy a plain-text summary, copy the link, or print or save the report as PDF.
- Recent checks are listed in your own browser only.

## Tech stack
- **Backend:** Python, FastAPI, OpenCV, SQLite
- **Media model:** [`prithivMLmods/deepfake-detector-model-v1`](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1) (Apache-2.0) via PyTorch and Hugging Face transformers
- **Frontend:** React, Vite
- **Planned:** OCR for text inside images

## Getting started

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
Interactive API page: http://localhost:8000/docs

**Frontend** (terminal 2)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Server check |
| POST | `/analyze/combined` | Run all available checks and return a saved report (file, text, url, registration_no) |
| POST | `/analyze/investment` | Screen promotional text |
| POST | `/analyze/platform` | Check a URL and registration number |
| POST | `/analyze/frames` | Validate a file and report extracted frames |
| GET | `/reports/{id}` | Reopen a saved report |

Every module returns the same structure: `status`, `indicators`, `risk`, `confidence`, `sources`, `limitations`. A check that did not run has `status: "not_run"` and `risk: null`.

**Example response (shortened, values illustrative)**
```json
{
  "id": "a1b2c3d4e5",
  "overall": {
    "risk_level": "high",
    "score": 86,
    "evidence_coverage": 0.65,
    "missing_checks": [{"module": "media", "reason": "No image or video was submitted."}]
  },
  "modules": {
    "investment": {"status": "suspicious", "indicators": ["Guaranteed or assured returns claimed"]},
    "platform": {"status": "suspicious_indicators", "indicators": ["Domain resembles an official domain but is not that domain."]}
  }
}
```

## Evaluation
- **Text and link rules:** 20 simulated promotions (10 scam-style, 10 honest) in `backend/tests/cases.csv`, scored by `backend/evaluate.py`. Initial run: 9 of 10 scam-style flagged, 0 of 10 honest flagged. The set is small and written by the team, so it shows how the rules behave, not real-world accuracy. One scam-style case with no scam wording was missed.
- **Media model:** the author's published accuracy is measured on the author's own images and is not our result. Evaluation on our own labelled real and fake samples, including compressed copies, is in progress.

## Responsible AI

- **Wording:** results say "potentially manipulated", "unverified" or "suspicious indicators". They never say "confirmed fake" or "confirmed fraud".
- **Unverified is not fraud:** an endorsement or registration with no matching trusted source is reported as unverified.
- **No face recognition:** the tool never uses face similarity to establish who someone is.
- **Privacy:** uploaded files are validated, processed and deleted immediately. Saved reports contain findings only, not the file or the pasted text.
- **Transparent rules:** every flag shows the exact words or signals that triggered it. A generative model never decides fraud.
- **Limits stated in every report:** each check lists what it cannot tell the user.
- **Sources recorded:** references carry a source link and the date they were checked.

## Known limitations
- The endorsement check is not connected yet, so reports show it as not checked.
- The deepfake model is experimental, scores single frames only, and has not been validated on compressed social-media scam videos. A model score is not the probability that media is fake.
- Risk weights are illustrative and not calibrated.
- Scam wording is detected with keyword patterns, which can miss new phrasing and can flag legitimate marketing. Negated phrases such as "we do not offer guaranteed returns" may be flagged.
- Text inside images is not read, so wording must be pasted.
- SEBI registration is checked for format only. Users are pointed to the official lookup.
- URL checks are offline heuristics and do not use domain-age or reputation data.
- No audio analysis.

## Project structure
```
NISM/
├── backend/
│   ├── main.py               API endpoints
│   ├── risk.py               risk engine
│   ├── common.py             shared result format
│   ├── media_utils.py        upload validation and frame extraction
│   ├── store.py              report storage (SQLite)
│   ├── mocks.py              placeholders for checks not yet connected
│   ├── evaluate.py           evaluation of text and link rules
│   ├── requirements.txt
│   ├── tests/cases.csv       20 simulated promotions
│   └── modules/
│       ├── investment.py     scam-wording rules
│       ├── platform_check.py URL and registration checks
│       └── media_model.py    deepfake model wrapper
├── frontend/
│   └── src/ (App.jsx, api.js, index.css, main.jsx)
├── NOTES.md                  working notes and progress
└── README.md
```

## Roadmap
- [x] Backend, frontend and report storage
- [x] Risk engine with honest handling of missing checks
- [x] Upload validation and frame extraction
- [x] Pretrained deepfake model integrated
- [x] Evaluation script for text and link rules
- [ ] Endorsement check with verified trusted references (sources and dates)
- [ ] Evaluation of the media model on labelled real and fake samples
- [ ] Calibrated risk weights
- [ ] Optional: OCR on images and video frames, speech/audio analysis

## Team
- **Member 1:** AI/ML and fraud intelligence
- **Member 2:** backend, frontend and integration

## Disclaimer
This is an educational prototype. Results are automated indicators, not legal, regulatory or investment advice. If you have paid money to a suspicious scheme, contact your bank and report at cybercrime.gov.in or call 1930.