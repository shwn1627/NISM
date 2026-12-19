from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from modules.investment import analyze_text
from modules.platform_check import analyze_platform
from risk import aggregate
from mocks import mock_media, mock_identity
from media_utils import process_upload
from store import save_report, load_report

app = FastAPI(title="NiveSHAK", description="A tool to detect fraudulent investment promotions.", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
def warm_up():
    try:
        from modules.media_model import _load
        _load()
    except Exception as err:
        print("Model warm-up skipped:", err)

DISCLAIMER = ("This report shows indicators, evidence and limitations. It is not a legal "
              "or regulatory finding and cannot prove that anything is fraudulent.")


PRECAUTIONS = [
    "Do not pay or share personal or banking details yet.",
    "Find the official website yourself instead of using the ad's link.",
    "Check the adviser on SEBI's official registry before any payment.",
    "If you already paid, contact your bank and report at cybercrime.gov.in or call 1930.",
]


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/analyze/frames")
def analyze_frames(file: UploadFile = File(...)):
    frames = process_upload(file)
    return {"frames_extracted": len(frames),
            "timestamps": [t for t, _ in frames]}


@app.post("/analyze/investment")
def analyze_investment(text: str = Form("")):
    return analyze_text(text)


@app.post("/analyze/platform")
def analyze_platform_endpoint(url: str = Form(""), registration_no: str = Form("")):
    return analyze_platform(url, registration_no)


@app.post("/analyze/combined")
def analyze_combined(file: Optional[UploadFile] = File(None),
                     text: str = Form(""), url: str = Form(""),
                     registration_no: str = Form("")):
    frames = []
    if file is not None and file.filename:
        frames = process_upload(file)

    media = mock_media(bool(frames))             # replace with Member 1's module
    if frames:
        media["indicators"].insert(0, f"{len(frames)} frame(s) extracted for analysis.")

    modules = {
        "media": media,
        "identity": mock_identity(text),         # replace with Member 1's module
        "investment": analyze_text(text),
        "platform": analyze_platform(url, registration_no),
    }
    report = {
        "modules": modules,
        "overall": aggregate(modules),
        "precautions": PRECAUTIONS,
        "disclaimer": DISCLAIMER,
        # only metadata is stored, never the raw text or the file
        "input": {"had_file": bool(frames), "text_characters": len(text), "url": url},
    }
    return save_report(report)


@app.get("/reports/{report_id}")
def get_report(report_id: str):
    report = load_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report