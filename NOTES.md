# NISM (temporary name): Project Notes

Working notes for the team. Update this file after every step.
Last updated: 20 Dec 2026.

## Deadlines
| Date | Milestone |
|---|---|
| 28 Dec | Feature freeze. Bug fixes only after this |
| 29 Dec | PPT polish and demo rehearsal |
| 30 Dec | Submit on the NISM portal (31 Dec is the spare day only) |

## Core rules
- Report indicators, evidence, confidence and limitations.
- Never say "confirmed fake" or "confirmed fraud".
- A check that did not run is NEVER counted as safe. It is listed as missing.
- "Unverified" and "not verified" are not the same as "fraudulent".
- Model confidence is not the probability of fraud.
- The demo uses only clearly labelled simulated content.

## How to run

**Backend (terminal 1)**
```
cd ~/Desktop/nism/backend
source .venv/bin/activate
uvicorn main:app --reload --port 8000
```
API test page: http://localhost:8000/docs

**Frontend (terminal 2)**
```
cd ~/Desktop/nism/frontend
npm run dev
```
App: http://localhost:5173

**Stop a server:** click in its terminal and press Control + C.

**Save progress to GitHub**
```
cd ~/Desktop/nism
git status
git add .
git commit -m "what I did"
git push
```

## Standard result format
Every analysis module returns this shape (`common.module_result`):

| Field | Meaning |
|---|---|
| module | media / identity / investment / platform |
| status | e.g. suspicious, unverified, not_verified, not_run |
| indicators | list of plain-English findings |
| risk | 0-100 contribution to the score, or None if the check did not run |
| confidence | model score (media only), not a fraud probability |
| sources | where the information came from |
| limitations | what this check cannot tell you |

## Roles
| Member 2 (me): Backend, Frontend, Integration | Member 1: AI/ML and Fraud Intelligence |
|---|---|
| FastAPI, endpoints, file validation | Pretrained deepfake model + frame analysis |
| Risk engine, reports and storage | Endorsement check, verified trusted references |
| React dashboard | Investment-claim rules (refine and extend) |
| Integration, error handling, README, deploy | SEBI verification research |
| | Test samples and model evaluation |
| **Shared:** scope, risk logic, testing, PPT, demo | |

## Progress

| Step | What | Owner | Status |
|---|---|---|---|
| 1 | Setup: FastAPI + React connected | M2 | Done |
| 2 | Investment-claim rules (`modules/investment.py`) | M1 | Stand-in done; M1 to refine |
| 3 | URL / platform checks (`modules/platform_check.py`) | M1 | Stand-in done; M1 to refine |
| 4 | Endorsement check + trusted references (`modules/identity.py`) | M1 | Stand-in (or mock); M1 to deliver verified references |
| 5 | Risk engine + combined endpoint (`risk.py`) | M2 | Done |
| 6 | File upload, validation, frame extraction (`media_utils.py`) | M2 | Done |
| 7 | React upload form + results dashboard | M2 | Done |
| 8 | Report storage + reopen by ID (`store.py`) | M2 | Done |
| 9 | Real deepfake model replaces `mock_media` | M1 | To do |
| 10 | Error handling and edge-case testing | M2 | To do |
| 11 | Evaluation: precision, recall, FPR, processing time | Both | To do |
| 12 | README, architecture notes, deploy (optional) | M2 | In progress |
| 13 | Demo script, backup screen recording, PPT | Both | To do |

## Files

| File | Purpose |
|---|---|
| `backend/main.py` | FastAPI app and endpoints |
| `backend/common.py` | `module_result()` format, `load_references()` |
| `backend/risk.py` | Risk engine (weights, missing-check handling, escalation rules) |
| `backend/mocks.py` | Placeholder media/identity results (delete when real ones are in) |
| `backend/media_utils.py` | Upload validation (type, size), frame extraction, temp-file cleanup |
| `backend/store.py` | SQLite report storage |
| `backend/modules/investment.py` | Scam-wording rules (regex + weights) |
| `backend/modules/platform_check.py` | URL red flags, SEBI number format check |
| `backend/modules/identity.py` | Endorsement check against trusted references |
| `backend/data/trusted_references.json` | Curated references (each needs source URL + date checked) |
| `frontend/src/App.jsx` | Form + dashboard (`APP_NAME` holds the temporary name) |
| `frontend/src/api.js` | Calls to the backend |
| `frontend/src/index.css` | Styles |

## Endpoints
- `GET /health`
- `POST /analyze/combined` (file?, text, url, registration_no) returns a saved report
- `POST /analyze/investment` (text)
- `POST /analyze/platform` (url, registration_no)
- `POST /analyze/frames` (file) frame extraction test
- `GET /reports/{id}`

## Limits and settings
- Upload limit 50 MB. Types: JPG, PNG, WEBP, MP4, MOV, AVI, MKV, WEBM.
- Video: 1 frame every 1.5 s, max 24 frames.
- Uploaded files are deleted right after analysis. Reports store findings only, not the file or raw text.
- Report IDs are 10 characters; reports live in `backend/reports.db` (git-ignored).

## Risk weights (illustrative, NOT calibrated)
Media 35% / Endorsement 25% / Investment claims 25% / Platform 15%.
Checks that did not run are dropped and the rest are rescaled; the report shows evidence coverage.
Rules: a single check at risk 85+ escalates the level to at least "elevated";
a low score with under 40% coverage becomes "insufficient evidence".

## Known placeholders and limitations
- Media analysis is still a MOCK until Member 1 delivers the model.
- Weights are not calibrated; test on real examples before the PPT.
- Scam rules are keyword patterns; they miss new wording and can flag honest ads.
- SEBI registration: FORMAT check only, no live registry lookup. Verify the lookup link in `platform_check.py`.
- Trusted references contain institutions and one FICTIONAL demo person. Add real people only with an official source and date.
- URL checks are offline heuristics (no domain age or reputation data).
- No audio checks, no user accounts, no deployment yet.

## Test checklist (run before every push)
- [ ] Simulated example gives elevated/high risk
- [ ] Text only: media shown as "Not checked", coverage below 1
- [ ] Image + text: "1 frame(s) extracted"
- [ ] `.txt` upload gives 415 error message
- [ ] `fake.mp4` gives 422 error message
- [ ] Backend stopped: "Cannot reach the server" message
- [ ] Refresh keeps the report (ID in address bar)
- [ ] Wrong report ID gives "not found"
- [ ] Honest text (e.g. "Mutual fund investments are subject to market risks") does NOT flag

## To verify before submission
- [ ] Case-study facts, dates, amounts (reliable current sources)
- [ ] Current SEBI resources and how to verify a registration
- [ ] Current IT / data-protection / cybercrime provisions
- [ ] Dataset and model licences
- [ ] Competitor capabilities
- [ ] Do NOT invent impact percentages; use only measured results

## Rename checklist (final name)
- `APP_NAME` in `frontend/src/App.jsx`
- `<title>` in `frontend/index.html`
- `FastAPI(title=...)` in `backend/main.py`
- Headings in README and this file
- GitHub repo name and local folder name

## Decisions log
- Use a pretrained model; no training from scratch.
- Keep media, endorsement, investment and platform findings separate.
- SQLite for reports; files are never stored.
- Missing check is shown as missing, never as a pass.

## Open questions for Member 1
- Which deepfake model, and is it licensed for our use?
- Can it run on our laptops or does it need Colab?
- Which public figures go in the trusted references, with which sources?
- How do we verify SEBI registration reliably?