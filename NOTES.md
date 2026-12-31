# NiveshaQ: Project Notes

Working notes for the team. Update after every step.
Last updated: (20|12|26)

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
The model loads at startup, so wait for "Application startup complete".

**Frontend (terminal 2)**
```
cd ~/Desktop/nism/frontend
npm run dev
```
App: http://localhost:5173

**Save progress to GitHub** (always from the project root)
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
| indicators | plain-English findings |
| risk | 0-100 contribution to the score, or None if the check did not run |
| confidence | confidence field; the experimental media score is separately exposed and is not a calibrated probability |
| sources | where the information came from |
| limitations | what the check cannot tell you |

## Roles
| Member 2 (me): Backend, Frontend, Integration | Member 1: AI/ML and Fraud Intelligence |
|---|---|
| FastAPI, endpoints, file validation | Deepfake model choice, thresholds, evaluation |
| Risk engine, reports and storage | Endorsement check + verified trusted references |
| React dashboard | Investment-claim rules (review and extend) |
| Integration, error handling, README, deploy | SEBI verification research |
| | Labelled real/fake sample sets |
| **Shared:** scope, risk logic, testing, PPT, demo | |

## Progress

| # | What | Owner | Status |
|---|---|---|---|
| 1 | Setup: FastAPI + React connected | M2 | Done |
| 2 | Investment-claim rules (`modules/investment.py`) | M1 area | Expanded, tested heuristics; 20-case baseline unchanged |
| 3 | URL / platform checks (`modules/platform_check.py`) | M1 area | URL-structure checks and explicit SEBI stages; offline only |
| 4 | Identity check + trusted references | M1 | Module connected; local reference database intentionally empty pending source validation |
| 5 | Risk engine + combined endpoint (`risk.py`) | M2 | Done |
| 6 | File upload, validation, frame extraction (`media_utils.py`) | M2 | Done |
| 7 | React dashboard, including visual redesign | M2 | Done |
| 8 | Report storage + reopen by ID (`store.py`) | M2 | Done |
| 9 | Deepfake model integrated (`modules/media_model.py`) | M1 chose, M2 integrated | Done, working |
| 10 | Input hardening and edge cases | M2 | Partly done (see Known issues) |
| 11 | Evaluation of text and link rules (`evaluation/scripts/evaluate.py`, 20 cases) | Both | Script and cases done; record own results |
| 12 | Evaluation of the media model | M1 | Celeb-DF v2, diagnostic, threshold, and DFDC frame-group reports saved under `backend/evaluation/`; the DFDC source-video limitation remains |
| 13 | README and NOTES updated | M2 | Done |
| 14 | OCR for text inside images | Optional | Integrated for supported image and sampled video frames; extraction remains fallible |
| 15 | Demo script, backup screen recording, PPT | Both | To do |

## Files

| File | Purpose |
|---|---|
| `backend/main.py` | FastAPI app and endpoints, model warm-up at startup |
| `backend/common.py` | `module_result()` shared format |
| `backend/risk.py` | Risk engine (weights, missing-check handling, escalation rules) |
| `backend/media_utils.py` | Upload validation (type, size), frame extraction, temp-file cleanup |
| `backend/store.py` | SQLite report storage |
| `backend/mocks.py` | Legacy stand-ins (identity is no longer wired into the combined endpoint) |
| `backend/evaluation/scripts/evaluate.py` | Scores text and link rules on the evaluation cases |
| `backend/evaluation/scripts/evaluate_media.py` | Media evaluation CLI and manifest helpers |
| `backend/evaluation/reports/media_evaluation_report.md` | Initial model inspection and evaluation overview |
| `backend/evaluation/data/rule-based/cases.csv` | 20 simulated promotions (10 scam-style, 10 honest) |
| `backend/tests/fixtures/media/` | Upload/decode test fixtures; not benchmark data |
| `backend/tests/test_identity.py` | Focused identity verification tests |
| `backend/tests/test_investment.py` | Investment wording and negation tests |
| `backend/tests/test_platform_check.py` | URL and registration-stage tests |
| `backend/tests/test_media_model.py` | Existing media threshold/status-band tests |
| `backend/tests/test_evaluate_media.py` | Evaluation metric calculation test |
| `backend/tests/test_api_integration.py` | Combined endpoint, risk, and report persistence test |
| `backend/modules/identity.py` | Local, source-backed identity verification |
| `backend/modules/identity_references.json` | Curated identity references (currently empty) |
| `backend/modules/investment.py` | Scam-wording rules (regex + weights) |
| `backend/modules/platform_check.py` | URL red flags, SEBI number format check |
| `backend/modules/media_model.py` | Deepfake model wrapper |
| `backend/modules/ocr.py` | Text extraction from supported images and sampled video frames |
| `backend/requirements.txt` | Python dependencies |
| `frontend/src/App.jsx` | Form + dashboard (`APP_NAME` holds the name) |
| `frontend/src/services/api.js` | Calls to the backend |
| `frontend/src/index.css` | Styles |

## Endpoints
- `GET /health`
- `POST /analyze/combined` (file?, text, url, registration_no) returns a saved report
- `POST /analyze/investment` (text)
- `POST /analyze/platform` (url, registration_no)
- `POST /analyze/frames` (file) frame extraction test
- `GET /reports/{id}`

## Settings and limits
- Upload limit 50 MB. Types: JPG, PNG, WEBP, MP4, MOV, AVI, MKV, WEBM.
- Video: 1 frame every 1.5 s, max 24 frames.
- Uploaded files are deleted right after analysis. Reports store findings only, not the file or the raw text.
- Report IDs are 10 characters. Reports live in `backend/reports.db` (git-ignored).
- Python 3.10+ needed for the model libraries (3.12 recommended).

## Media model
- Model: `prithivMLmods/deepfake-detector-model-v1` (Apache-2.0, SigLIP-based, labels fake/real).
- Marked EXPERIMENTAL by its author. About 370 MB download on first run.
- Its published accuracy (about 94%) is on the author's own test images. It is NOT our accuracy and must not be presented as ours.
- Scores single frames. No audio or motion analysis.
- Behaviour on compressed social-media video and on face-swap content must be tested on our own samples.
- Frame indicator threshold is 0.5; aggregate statuses use 0.4/0.7 bands. None have been tuned on NiveshaQ data.
- See `backend/evaluation/reports/media_evaluation_report.md` and dataset-specific reports under `backend/evaluation/results/`. Existing metrics are historical and do not establish reliable cross-dataset detection.

## Frontend features
- Drag-and-drop upload with image preview, 50 MB check before upload.
- Risk dial and an evidence strip (solid = checked, hatched = not checked).
- Findings with icons, status chips and a "what this check cannot tell you" section.
- Three example scenarios: simulated scam ad, honest fund notice, lookalike link only.
- Flagged wording highlighted in the pasted text (only for a report just run; not stored).
- Recent checks (kept in this browser only), copy summary, copy link, print or save as PDF.
- Report ID in the address bar so a report can be reopened or shared.

## Evaluation: text and link rules
20 simulated promotions written by the team. From `backend/`, run `python -m evaluation.scripts.evaluate`.

| Result (reproduced in a separate run, confirm with your own) | Value |
|---|---|
| Scam caught / missed | 9 / 1 |
| Honest flagged / passed | 0 / 10 |
| Precision / Recall / F1 | 1.00 / 0.90 / 0.95 |
| Average time | under 0.1 ms per case (rules only) |

Notes:
- S9 missed: it has no scam wording ("A friend recommended this platform...").
- S7 and S8 were caught only by the link check. Combined checks help.
- The set is small and team-written. It shows rule behaviour, NOT real-world accuracy.
- Do not edit rules until all 20 pass. If rules change, score them on NEW cases and keep this baseline.
- Negation cases are covered by focused tests; the rules remain pattern-based and may miss more complex context.
- Media model timing and accuracy are NOT covered here.

## Known issues to fix
- [ ] Populate the identity reference database only with independently validated, authentic sources; no real-world endorsement records are bundled yet.
- [x] Combined endpoint returns media as `not_run` when no file is submitted.
- [x] Empty combined submissions are rejected with HTTP 400; text and URL size limits are enforced.
- [x] Project branding standardized as NiveshaQ across the backend, frontend and documentation.
- [ ] Confirm `requirements.txt` is up to date, committed, and installs in a fresh environment.
- [x] Added a focused test confirming negated guaranteed-return language is not treated as a positive claim.

## Placeholders and limitations
- Identity verification compares explicit claims against a local, manually curated database; the database is empty until authentic sources are validated.
- Media analysis has zero weight in overall risk. The identity, investment, and platform coefficients (0.25, 0.25, 0.15) are illustrative and not calibrated.
- Scam rules remain keyword patterns. They miss new wording and can flag honest ads.
- SEBI registration: generic format check only. No live registry lookup or entity matching; use the official directory in `platform_check.py`.
- URL checks are offline heuristics (no domain age or reputation data).
- OCR may miss text in low-resolution, occluded, or stylized media. No audio checks, no user accounts, no deployment.

## Test checklist (run before every push)
- [ ] Simulated scam example gives elevated or high risk
- [ ] Honest fund example does NOT show elevated or high risk
- [ ] Text only: media shown as "Not checked"
- [ ] Image + text: media row shows a result, strip segment solid
- [ ] Video (`tests/fixtures/media/test_video.mp4`): sampled frames analysed
- [ ] `tests/fixtures/media/notes.txt` gives "Unsupported file type"
- [ ] `tests/fixtures/media/fake.mp4` and `broken.png` give "could not be read"
- [ ] Backend stopped: "Cannot reach the server"
- [ ] Refresh keeps the report (ID in address bar)
- [ ] Wrong report ID gives "not found"

## To verify before submission
- [ ] Case-study facts, dates, amounts (reliable current sources)
- [ ] Current SEBI resources and how to verify a registration
- [ ] Current IT / data-protection / cybercrime provisions
- [ ] Dataset and model licences (model card and training data)
- [ ] Competitor capabilities
- [ ] No invented impact percentages. Use only measured results.

## Rename checklist (final name)
- `APP_NAME` in `frontend/src/App.jsx`
- `<title>` in `frontend/index.html`
- `FastAPI(title=...)` in `backend/main.py`
- Headings in README and this file
- GitHub repo name and local folder name

## Decisions log
- Use a pretrained model; no training from scratch.
- Keep media, endorsement, claims and platform findings separate.
- SQLite for reports; uploaded files are never stored.
- A missing check is shown as missing, never as a pass.
- Local demo plus backup recording, not hosted model inference.

## Open items for Member 1
- Labelled real and fake samples, including compressed copies
- Verified trusted references (source link + date checked for each)
- SEBI verification method
- Media threshold chosen on the samples
- Review of the investment and platform rules