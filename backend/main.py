from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from common import module_result
from modules.investment import analyze_text
from modules.platform_check import analyze_platform
from modules.identity import analyze_identity
from modules.media_model import analyze_media
from risk import aggregate
from media_utils import process_upload
from store import save_report, load_report

app = FastAPI(title="NiveshaQ",
              description="A tool to detect fraudulent investment promotions.", version="0.1.0")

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

MAX_TEXT = 50000
MAX_URL = 2000
MAX_REG = 50


def check_inputs(has_file, text, url, registration_no):
    if not (has_file or text.strip() or url.strip() or registration_no.strip()):
        raise HTTPException(status_code=400,
                            detail="Add an image, video, text, link or registration number to check.")
    if len(text) > MAX_TEXT:
        raise HTTPException(
            status_code=413, detail=f"Text is longer than {MAX_TEXT:,} characters.")
    if len(url) > MAX_URL:
        raise HTTPException(
            status_code=413, detail="That link is too long to be a normal web address.")
    if len(registration_no) > MAX_REG:
        raise HTTPException(
            status_code=413, detail="That registration number is too long.")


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
    has_file = bool(file is not None and file.filename)
    check_inputs(has_file, text, url, registration_no)

    frames = process_upload(file) if has_file else []

    if frames:
        media = analyze_media(frames)
    else:
        media = module_result("media", "not_run", [
                              "No image or video was submitted."])

    modules = {
        "media": media,
        "identity": analyze_identity(text),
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
