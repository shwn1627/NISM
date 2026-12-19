# NISM (temporary name): Project Notes

Investor-safety tool that checks investment promotions for manipulated media,
unverified endorsements, suspicious claims and unverified platforms.

**Core rule:** report indicators, evidence, confidence and limitations.
Never say "confirmed fake" or "confirmed fraud". A missing check is never a pass.

## How to run

**Backend**
```
cd ~/Desktop/nism/backend
source .venv/bin/activate
uvicorn main:app --reload --port 8000
```
API test page: http://localhost:8000/docs

**Frontend**
```
cd ~/Desktop/nism/frontend
npm run dev
```
App: http://localhost:5173

## Standard result format (every module returns this)
module, status, indicators[], risk (0-100 or None), confidence, sources[], limitations[]
- `risk = None` means the check did not run. It is NOT counted as safe.
- `confidence` is only for model outputs and is not the probability of fraud.

## Progress

| Step | What | Status |
|---|---|---|
| 1 | Setup, FastAPI + React connected | Done |
| 2 | Investment-claim rules (`modules/investment.py`) | Done |
| 3 | URL / platform checks (`modules/platform_check.py`) | Done |
| 4 | Endorsement check + trusted references *| To do |*
| 5 | Risk engine (combine results) *| To do |*
| 6 | Combined endpoint + upload validation *| To do |*
| 7 | React form and results page *| To do |*
| 8 | Image/video analysis with pretrained model *| To do |*
| 9 | Testing, evaluation metrics, README *| To do |*

## Files

| File | Purpose |
|---|---|
| `backend/main.py` | FastAPI app and endpoints |
| `backend/common.py` | `module_result()` shared result format |
| `backend/modules/investment.py` | Scam-wording rules (regex + weights) |
| `backend/modules/platform_check.py` | URL red flags, SEBI number format check |
| `frontend/src/App.jsx` | Frontend (`APP_NAME` constant holds the name) |

## Endpoints
- `GET /health`
- `POST /analyze/investment` (text)
- `POST /analyze/platform` (url, registration_no)

## Placeholders and known limitations
- Risk weights (35/25/25/15) are illustrative and NOT yet calibrated.
- Scam rules are keyword patterns. They can miss new wording and flag legitimate ads.
- SEBI registration is a FORMAT check only. No live registry lookup.
  Verify the lookup link in `platform_check.py` before submission.
- Official domain list is temporary (moves to trusted references in Step 4).
- Trusted references must be verified manually with source URL and date checked.
- Deepfake model not chosen yet (check licence, test on own samples).

## To verify before final submission
- [ ] Case-study facts, dates and amounts from reliable current sources
- [ ] Current SEBI resources and how to verify a registration
- [ ] Current IT / data-protection / cybercrime provisions
- [ ] Dataset and model licences
- [ ] Competitor capabilities

## Rename checklist (when the final name is decided)
- `APP_NAME` in `frontend/src/App.jsx`
- `<title>` in `frontend/index.html`
- `FastAPI(title=...)` in `backend/main.py`
- Project folder name and GitHub repo name
- Headings in this file and the README

## Decisions log
- Use a pretrained model, no training from scratch.
- Keep media, endorsement and investment findings separate.
- Demo uses only clearly labelled simulated content.