<<<<<<< HEAD
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from common import module_result
=======
import re
from fastapi import FastAPI, File, Form, HTTPException, UploadFile  # type: ignore[import-not-found]
from fastapi.middleware.cors import CORSMiddleware  # type: ignore[import-not-found]

from media_utils import (
    cleanup_temp_file,
    extract_video_frames,
    load_image,
    save_upload_temp,
)
from modules.identity import analyze_identity
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
from modules.investment import analyze_text
from modules.media_model import analyze_media
from modules.ocr import extract_text_from_frames, extract_text_from_image
from modules.platform_check import analyze_platform
from modules.identity import analyze_identity
from modules.media_model import analyze_media
from risk import aggregate
<<<<<<< HEAD
from media_utils import process_upload
from store import save_report, load_report

app = FastAPI(title="NiveshaQ", description="A tool to detect fraudulent investment promotions.", version="0.1.0")
=======

app = FastAPI(title="NiveshaQ API")
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

<<<<<<< HEAD

@app.on_event("startup")
def warm_up():
    try:
        from modules.media_model import _load
        _load()
    except Exception as err:
        print("Model warm-up skipped:", err)


DISCLAIMER = ("This report shows indicators, evidence and limitations. It is not a legal "
              "or regulatory finding and cannot prove that anything is fraudulent.")
=======
DISCLAIMER = (
    "This report shows indicators, evidence and limitations. It is not a legal "
    "or regulatory finding and cannot prove that anything is fraudulent."
)
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)

PRECAUTIONS = [
    "Do not pay or share personal or banking details yet.",
    "Find the official website yourself instead of using the ad's link.",
    "Check the adviser on SEBI's official registry before any payment.",
    "If you already paid, contact your bank and report at cybercrime.gov.in or call 1930.",
]

<<<<<<< HEAD
MAX_TEXT = 20000
MAX_URL = 2000
MAX_REG = 30


def check_inputs(has_file, text, url, registration_no):
    if not (has_file or text.strip() or url.strip() or registration_no.strip()):
        raise HTTPException(status_code=400,
                            detail="Add an image, video, text, link or registration number to check.")
    if len(text) > MAX_TEXT:
        raise HTTPException(status_code=413, detail=f"Text is longer than {MAX_TEXT:,} characters.")
    if len(url) > MAX_URL:
        raise HTTPException(status_code=413, detail="That link is too long to be a normal web address.")
    if len(registration_no) > MAX_REG:
        raise HTTPException(status_code=413, detail="That registration number is too long.")
=======
URL_EXTRACT_RE = re.compile(
    r"(?:https?://[^\s<>\"']+|(?:www\.|t\.me/|wa\.me/|chat\.whatsapp\.com/|bit\.ly/|tinyurl\.com/)[^\s<>\"']+)",
    re.I,
)
SEBI_REG_EXTRACT_RE = re.compile(r"\b(IN[A-Z])([0-9O]{9})\b", re.I)
LABELED_REG_RE = re.compile(
    r"(?:SEBI\s*Re(?:g(?:istration)?)?(?:\s*No\.?)?|Reg(?:istration)?\s*No\.?)\s*[:\-]?\s*(?:\r?\n\s*)?([#A-Z0-9][A-Z0-9\-]{4,24})",
    re.I,
)
HASH_ID_RE = re.compile(r"(#[A-Z0-9\-]*\d[A-Z0-9\-]{3,22})\b", re.I)


def extract_platform_entities(text: str) -> tuple[list[str], list[str]]:
    """Extract candidate URLs and SEBI/registration-like identifiers from text."""
    urls = []
    for match in URL_EXTRACT_RE.findall(text or ""):
        cleaned = match.rstrip(".,;:)")
        if cleaned and cleaned not in urls:
            urls.append(cleaned)

    reg_nos = []

    def add_reg(val: str) -> None:
        v = val.strip().rstrip(".,;:)")
        if v and v not in reg_nos:
            reg_nos.append(v)

    for prefix, digits in SEBI_REG_EXTRACT_RE.findall(text or ""):
        add_reg(f"{prefix.upper()}{digits.upper().replace('O', '0')}")

    for candidate in LABELED_REG_RE.findall(text or ""):
        # Avoid capturing plain words like 'NUMBER' unless it has digits or '#'
        if any(ch.isdigit() for ch in candidate) or candidate.startswith("#"):
            add_reg(candidate.upper())

    for candidate in HASH_ID_RE.findall(text or ""):
        add_reg(candidate.upper())

    return urls, reg_nos
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)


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
<<<<<<< HEAD
def analyze_combined(file: Optional[UploadFile] = File(None),
                     text: str = Form(""), url: str = Form(""),
                     registration_no: str = Form("")):
    has_file = bool(file is not None and file.filename)
    check_inputs(has_file, text, url, registration_no)

    frames = process_upload(file) if has_file else []

    if frames:
        media = analyze_media(frames)
    else:
        media = module_result("media", "not_run", ["No image or video was submitted."])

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
=======
async def analyze_combined(
    file: UploadFile | None = File(None),
    text: str = Form(""),
    url: str = Form(""),
    registration_no: str = Form(""),
    mock_media_on: bool = Form(False),
):
    temp_path = None
    media_type = None
    filename = file.filename if file and file.filename else None
    image = None
    frames = None
    ocr_result = {
        "status": "not_run",
        "text": "",
        "normalized_text": "",
        "normalizations_applied": [],
        "lines": [],
        "regions_detected": 0,
        "frames_processed": 0,
        "confidence": None,
        "limitations": [],
        "error": None,
    }

    try:
        if file and filename:
            try:
                temp_path, media_type, _size = await save_upload_temp(file)
                if media_type == "image":
                    image = load_image(temp_path)
                    ocr_result = extract_text_from_image(image)
                elif media_type == "video":
                    frames = extract_video_frames(temp_path, max_frames=6)
                    ocr_result = extract_text_from_frames(frames)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

        user_text = (text or "").strip()
        ocr_raw = (ocr_result.get("text") or "").strip()
        ocr_norm = (ocr_result.get("normalized_text") or ocr_raw).strip()

        text_parts = []
        if user_text:
            text_parts.append(user_text)
        if ocr_norm:
            text_parts.append(ocr_norm)
        combined_text = "\n\n".join(text_parts)

        # Extract entities from both normalized and raw OCR text for auditability
        extracted_urls, extracted_regs = extract_platform_entities(
            f"{combined_text}\n{ocr_raw}".strip()
        )
        effective_url = (url or "").strip() or (extracted_urls[0] if extracted_urls else "")
        effective_reg = (registration_no or "").strip() or (
            extracted_regs[0] if extracted_regs else ""
        )

        modules = {
            "media": analyze_media(
                filename=filename,
                media_type=media_type,
                image=image,
                frames=frames,
                mock_media_on=mock_media_on,
            ),
            "identity": analyze_identity(combined_text),
            "investment": analyze_text(combined_text),
            "platform": analyze_platform(effective_url, effective_reg),
        }

        return {
            "modules": modules,
            "overall": aggregate(modules),
            "ocr": ocr_result,
            "text_sources": {
                "user_text_provided": bool(user_text),
                "ocr_text_extracted": bool(ocr_raw),
            },
            "extracted_entities": {
                "urls": extracted_urls,
                "registration_numbers": extracted_regs,
                "effective_url": effective_url,
                "effective_registration_no": effective_reg,
            },
            "precautions": PRECAUTIONS,
            "disclaimer": DISCLAIMER,
        }
    finally:
        cleanup_temp_file(temp_path)
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
