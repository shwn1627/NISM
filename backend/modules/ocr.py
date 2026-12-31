import os
import re
import shutil
from typing import Sequence

import cv2
import numpy as np
from PIL import Image, ImageOps

try:
    import pytesseract
except ImportError:  # pragma: no cover - optional runtime dependency
    pytesseract = None

OCR_LIMITATIONS = [
    "OCR accuracy depends on image resolution, font styling, contrast, and layout.",
    "Original extracted text is preserved separately from conservative normalisations for auditability.",
]


def _configure_tesseract() -> str | None:
    """Locate tesseract binary across common macOS/Linux paths."""
    if pytesseract is None:
        return None
    found = shutil.which("tesseract")
    if found:
        pytesseract.pytesseract.tesseract_cmd = found
        return found
    for candidate in ("/opt/homebrew/bin/tesseract", "/usr/local/bin/tesseract", "/usr/bin/tesseract"):
        if os.path.exists(candidate):
            pytesseract.pytesseract.tesseract_cmd = candidate
            return candidate
    return None


def _preprocess_variants(image: Image.Image) -> list[tuple[str, Image.Image]]:
    """Generate preprocessed image variants (contrast-enhanced grayscale and Otsu threshold)."""
    rgb = image.convert("RGB")
    w, h = rgb.size
    if w < 1000:
        scale = 2 if w >= 400 else 3
        rgb = rgb.resize((w * scale, h * scale), Image.Resampling.LANCZOS)

    gray = ImageOps.autocontrast(ImageOps.grayscale(rgb))
    arr = np.array(gray)
    _, otsu = cv2.threshold(arr, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    thresh_img = Image.fromarray(otsu)
    return [("autocontrast", gray), ("otsu_threshold", thresh_img)]


def _run_tesseract_with_confidence(img: Image.Image, psm: int) -> tuple[list[str], float | None]:
    """Run pytesseract and return (non-empty lines, mean word confidence 0-100)."""
    config = f"--psm {psm}"
    raw_text = pytesseract.image_to_string(img, config=config)
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

    data = pytesseract.image_to_data(img, config=config, output_type=pytesseract.Output.DICT)
    confs = []
    for c, txt in zip(data.get("conf", []), data.get("text", [])):
        if not str(txt).strip():
            continue
        try:
            val = float(c)
            if val >= 0:
                confs.append(val)
        except (TypeError, ValueError):
            continue

    mean_conf = round(sum(confs) / len(confs), 1) if confs else None
    return lines, mean_conf


def normalize_ocr_text(raw_text: str) -> tuple[str, list[str]]:
    """Conservatively normalise common OCR recognition errors without altering raw_text.

    Returns (normalized_text, list_of_normalizations_applied).
    """
    if not raw_text:
        return "", []

    text = raw_text
    notes: list[str] = []

    # 1. 'Al Trading' -> 'AI Trading'
    new_text, n = re.subn(
        r"\bAl\b(?=\s+(?:Trading|Bot|Signals?|System|Powered|Driven))",
        "AI",
        text,
    )
    if n:
        text = new_text
        notes.append("Normalised 'Al' before trading/bot context to 'AI'.")

    # 2. 'SEBI Re' (truncated 'g') -> 'SEBI Reg'
    new_text, n = re.subn(r"\bSEBI\s+Re\b(?!g)", "SEBI Reg", text, flags=re.I)
    if n:
        text = new_text
        notes.append("Normalised truncated 'SEBI Re' label to 'SEBI Reg'.")

    # 3. '215,000+ DAILY' -> '₹15,000+ DAILY' (₹ misread as leading '2' before comma-grouped amount)
    new_text, n = re.subn(
        r"(?<!\d)2(\d{1,3}(?:,\d{3})+\+?)(?=\s*(?:DAILY|PER\s+DAY|EVERY\s+DAY))",
        r"₹\1",
        text,
        flags=re.I,
    )
    if n:
        text = new_text
        notes.append("Normalised leading '2' before comma-grouped daily amount to '₹'.")

    return text, notes


def extract_text_from_image(image: Image.Image) -> dict:
    """Extract visible text from a single PIL Image with confidence tracking and normalisation."""
    if pytesseract is None:
        return {
            "status": "error",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": 1,
            "confidence": None,
            "limitations": OCR_LIMITATIONS,
            "error": "pytesseract Python package is not installed on the server.",
        }

    if not _configure_tesseract():
        return {
            "status": "error",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": 1,
            "confidence": None,
            "limitations": OCR_LIMITATIONS,
            "error": "Tesseract OCR engine is not installed on the server.",
        }

    try:
        variants = _preprocess_variants(image)
        best_lines: list[str] = []
        best_conf: float | None = None

        # Primary pass: autocontrast with --psm 3
        lines, conf = _run_tesseract_with_confidence(variants[0][1], psm=3)
        best_lines, best_conf = lines, conf

        # Retry with --psm 11 (sparse text) or Otsu threshold if empty or low confidence
        if not best_lines or (best_conf is not None and best_conf < 65.0):
            for _, variant_img in variants:
                for psm in (11, 6, 3):
                    cand_lines, cand_conf = _run_tesseract_with_confidence(variant_img, psm=psm)
                    if not cand_lines:
                        continue
                    cand_score = (cand_conf or 0.0) + min(len(cand_lines), 10) * 1.5
                    best_score = (best_conf or 0.0) + min(len(best_lines), 10) * 1.5
                    if not best_lines or cand_score > best_score:
                        best_lines, best_conf = cand_lines, cand_conf

        raw_cleaned = "\n".join(best_lines)
        if not raw_cleaned:
            return {
                "status": "no_text_detected",
                "text": "",
                "normalized_text": "",
                "normalizations_applied": [],
                "lines": [],
                "regions_detected": 0,
                "frames_processed": 1,
                "confidence": None,
                "limitations": OCR_LIMITATIONS,
                "error": None,
            }

        normalized_text, norm_notes = normalize_ocr_text(raw_cleaned)

        return {
            "status": "extracted",
            "text": raw_cleaned,
            "normalized_text": normalized_text,
            "normalizations_applied": norm_notes,
            "lines": best_lines,
            "regions_detected": len(best_lines),
            "frames_processed": 1,
            "confidence": best_conf,
            "limitations": OCR_LIMITATIONS,
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "status": "error",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": 1,
            "confidence": None,
            "limitations": OCR_LIMITATIONS,
            "error": f"OCR processing failed: {exc}",
        }


def extract_text_from_frames(frames: Sequence[Image.Image]) -> dict:
    """Extract and deduplicate visible text across multiple video frames."""
    if not frames:
        return {
            "status": "no_text_detected",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": 0,
            "confidence": None,
            "limitations": OCR_LIMITATIONS,
            "error": None,
        }

    seen_lines: set[str] = set()
    combined_lines: list[str] = []
    confs: list[float] = []
    errors: list[str] = []

    for frame in frames:
        res = extract_text_from_image(frame)
        if res["status"] == "error" and res.get("error"):
            errors.append(res["error"])
            continue
        if isinstance(res.get("confidence"), (int, float)):
            confs.append(float(res["confidence"]))
        for line in res.get("lines", []):
            norm = " ".join(line.split()).lower()
            if norm and norm not in seen_lines:
                seen_lines.add(norm)
                combined_lines.append(line)

    if not combined_lines and errors:
        return {
            "status": "error",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": len(frames),
            "confidence": None,
            "limitations": OCR_LIMITATIONS,
            "error": errors[0],
        }

    if not combined_lines:
        return {
            "status": "no_text_detected",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": len(frames),
            "confidence": None,
            "limitations": OCR_LIMITATIONS,
            "error": None,
        }

    raw_cleaned = "\n".join(combined_lines)
    normalized_text, norm_notes = normalize_ocr_text(raw_cleaned)
    mean_conf = round(sum(confs) / len(confs), 1) if confs else None

    return {
        "status": "extracted",
        "text": raw_cleaned,
        "normalized_text": normalized_text,
        "normalizations_applied": norm_notes,
        "lines": combined_lines,
        "regions_detected": len(combined_lines),
        "frames_processed": len(frames),
        "confidence": mean_conf,
        "limitations": OCR_LIMITATIONS,
        "error": None,
    }
