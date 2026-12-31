import re
from pathlib import Path
from typing import Optional

import cv2
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from media_utils import (
    cleanup_temp_file,
    extract_frames,
    extract_video_frames,
    load_image,
    process_upload,
    save_upload_temp,
)
from modules.identity import analyze_identity
from modules.investment import analyze_text
from modules.media_model import analyze_media
from modules.ocr import extract_text_from_frames, extract_text_from_image
from modules.platform_check import analyze_platform
from risk import aggregate
from store import load_report, save_report

app = FastAPI(
    title="NiveshaQ",
    description="A tool to detect fraudulent investment promotions.",
    version="0.1.0",
)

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


DISCLAIMER = (
    "This report shows indicators, evidence and limitations. It is not a legal "
    "or regulatory finding and cannot prove that anything is fraudulent."
)

PRECAUTIONS = [
    "Do not pay or share personal or banking details yet.",
    "Find the official website yourself instead of using the ad's link.",
    "Check the adviser on SEBI's official registry before any payment.",
    "If you already paid, contact your bank and report at cybercrime.gov.in or call 1930.",
]

MAX_TEXT = 50000
MAX_URL = 2000
MAX_REG = 50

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

    def add_reg(value: str) -> None:
        cleaned = value.strip().rstrip(".,;:)")
        if cleaned and cleaned not in reg_nos:
            reg_nos.append(cleaned)

    for prefix, digits in SEBI_REG_EXTRACT_RE.findall(text or ""):
        add_reg(f"{prefix.upper()}{digits.upper().replace('O', '0')}")

    for candidate in LABELED_REG_RE.findall(text or ""):
        if any(char.isdigit() for char in candidate) or candidate.startswith("#"):
            add_reg(candidate.upper())

    for candidate in HASH_ID_RE.findall(text or ""):
        add_reg(candidate.upper())

    return urls, reg_nos


def check_inputs(has_file, text, url, registration_no):
    if not (has_file or text.strip() or url.strip() or registration_no.strip()):
        raise HTTPException(
            status_code=400,
            detail="Add an image, video, text, link or registration number to check.",
        )
    if len(text) > MAX_TEXT:
        raise HTTPException(
            status_code=413,
            detail=f"Text is longer than {MAX_TEXT:,} characters.",
        )
    if len(url) > MAX_URL:
        raise HTTPException(
            status_code=413,
            detail="That link is too long to be a normal web address.",
        )
    if len(registration_no) > MAX_REG:
        raise HTTPException(
            status_code=413,
            detail="That registration number is too long.",
        )


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/analyze/frames")
def analyze_frames(file: UploadFile = File(...)):
    frames = process_upload(file)
    return {
        "frames_extracted": len(frames),
        "timestamps": [timestamp for timestamp, _ in frames],
    }


@app.post("/analyze/investment")
def analyze_investment(text: str = Form("")):
    return analyze_text(text)


@app.post("/analyze/platform")
def analyze_platform_endpoint(url: str = Form(""), registration_no: str = Form("")):
    return analyze_platform(url, registration_no)


@app.post("/analyze/combined")
async def analyze_combined(
    file: Optional[UploadFile] = File(None),
    text: str = Form(""),
    url: str = Form(""),
    registration_no: str = Form(""),
    mock_media_on: bool = Form(False),
):
    has_file = bool(file is not None and file.filename)
    check_inputs(has_file, text, url, registration_no)

    temp_path = None
    media_type = None
    frames = []
    media_error = None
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
        if has_file:
            try:
                temp_path, media_type, _size = await save_upload_temp(file)
            except ValueError as exc:
                message = str(exc)
                if "exceeds the 50 MB limit" in message:
                    raise HTTPException(status_code=413, detail=message) from exc
                if not any((text.strip(), url.strip(), registration_no.strip())):
                    raise HTTPException(status_code=400, detail=message) from exc
                media_error = message

            if temp_path:
                extension = Path(file.filename or "").suffix.lower()
                if not extension:
                    extension = ".png" if media_type == "image" else ".mp4"
                try:
                    frames = extract_frames(temp_path, extension)
                    if not frames:
                        media_error = "No readable media frames could be extracted."
                    elif media_type == "image":
                        ocr_result = extract_text_from_image(load_image(temp_path))
                    elif media_type == "video":
                        try:
                            ocr_frames = extract_video_frames(temp_path, max_frames=6)
                            ocr_result = extract_text_from_frames(ocr_frames)
                        except (ValueError, OSError, cv2.error) as exc:
                            ocr_result["error"] = str(exc)
                except (ValueError, OSError, cv2.error) as exc:
                    media_error = str(exc)
                    ocr_result["error"] = str(exc)

        if mock_media_on and not has_file:
            media = {
                "module": "media",
                "status": "simulated",
                "indicators": ["MOCK: simulated visual inconsistencies in sampled media."],
                "risk": None,
                "confidence": None,
                "experimental": True,
                "mock": True,
                "limitations": ["Mock output only; it is not an analysis of uploaded media."],
            }
        else:
            media = analyze_media(
                frames,
                media_type=media_type,
                extraction_error=media_error,
                filename=file.filename if has_file else None,
            )

        user_text = (text or "").strip()
        ocr_raw = (ocr_result.get("text") or "").strip()
        ocr_normalized = (ocr_result.get("normalized_text") or ocr_raw).strip()
        text_parts = [part for part in (user_text, ocr_normalized) if part]
        combined_text = "\n\n".join(text_parts)

        extracted_urls, extracted_regs = extract_platform_entities(
            f"{combined_text}\n{ocr_raw}".strip()
        )
        effective_url = (url or "").strip() or (
            extracted_urls[0] if extracted_urls else ""
        )
        effective_reg = (registration_no or "").strip() or (
            extracted_regs[0] if extracted_regs else ""
        )

        modules = {
            "media": media,
            "identity": analyze_identity(combined_text),
            "investment": analyze_text(combined_text),
            "platform": analyze_platform(effective_url, effective_reg),
        }
        report = {
            "modules": modules,
            "overall": aggregate(modules),
            "media_assessment": media,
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
            "input": {
                "had_file": has_file,
                "text_characters": len(text),
                "url": url,
            },
        }
        return save_report(report)
    finally:
        cleanup_temp_file(temp_path)


@app.get("/reports/{report_id}")
def get_report(report_id: str):
    report = load_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report
