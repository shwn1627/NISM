<<<<<<< HEAD
"""Pretrained Hugging Face deepfake detector module.

Model: prithivMLmods/deepfake-detector-model-v1
Temporary implementation until Member 1's final model module is ready.
"""
from typing import List, Tuple

import cv2  # pyright: ignore[reportMissingImports]

from common import module_result

MODEL_ID = "prithivMLmods/deepfake-detector-model-v1"
FRAME_FLAG_THRESHOLD = 0.5
INCONCLUSIVE_THRESHOLD = 0.4
POTENTIALLY_MANIPULATED_THRESHOLD = 0.7

_processor = None
_model = None
_device = None
_fake_label_idx = None


def _load():
    """Lazy-load and cache the Hugging Face image processor and model."""
    global _processor, _model, _device, _fake_label_idx
    if _model is not None and _processor is not None:
        return _processor, _model, _device, _fake_label_idx

    import torch  # pyright: ignore[reportMissingImports]
    from transformers import (  # pyright: ignore[reportMissingImports]
        AutoImageProcessor,
        AutoModelForImageClassification,
    )

    if torch.backends.mps.is_available():
        _device = "mps"
    elif torch.cuda.is_available():
        _device = "cuda"
    else:
        _device = "cpu"

    _processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    _model = AutoModelForImageClassification.from_pretrained(MODEL_ID)
    _model.to(_device)
    _model.eval()

    # Determine which class index corresponds to fake / manipulated media.
    id2label = getattr(_model.config, "id2label", {}) or {}
    fake_idx = None
    real_idx = None
    for idx, label in id2label.items():
        name = str(label).lower()
        if any(k in name for k in ("fake", "deepfake", "manipulated", "synthetic", "ai")):
            fake_idx = int(idx)
        elif "real" in name or "authentic" in name:
            real_idx = int(idx)

    if fake_idx is None and real_idx is not None and len(id2label) == 2:
        fake_idx = 1 - real_idx
    _fake_label_idx = fake_idx if fake_idx is not None else 0

    return _processor, _model, _device, _fake_label_idx


def _score_frame(bgr_frame, processor, model, device, fake_idx) -> float:
    """Return the model's fake-class probability (0.0 to 1.0) for one BGR frame."""
    import torch  # pyright: ignore[reportMissingImports]
    from PIL import Image  # pyright: ignore[reportMissingImports]

    rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
    image = Image.fromarray(rgb)
    inputs = processor(images=image, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        logits = model(**inputs).logits
        probs = torch.softmax(logits, dim=-1)[0]

    return float(probs[fake_idx].item())


def analyze_media(frames: List[Tuple[float, object]]):
    """Analyze extracted (timestamp, BGR frame) pairs with the deepfake detector."""
    if not frames:
        return module_result("media", "not_run", ["No image or video was submitted."])

    try:
        processor, model, device, fake_idx = _load()
    except Exception as err:
        return module_result(
            "media",
            "not_run",
            [f"Media model could not be loaded: {err}"],
            risk=None,
            confidence=None,
            sources=[f"Hugging Face: {MODEL_ID}"],
            limitations=[
                "Install torch, transformers, and pillow in the backend venv and "
                "ensure internet access for the first model download."
            ],
        )

    scores = []
    flagged_timestamps = []
    for ts, frame in frames:
        p_fake = _score_frame(frame, processor, model, device, fake_idx)
        scores.append(p_fake)
        if p_fake >= FRAME_FLAG_THRESHOLD:
            flagged_timestamps.append(ts)

    avg_fake = sum(scores) / len(scores)
    max_fake = max(scores)
    # Use the average probability for the 0-100 risk score so different media
    # produce distinct, representative scores.
    risk = int(round(avg_fake * 100))
    confidence = round(max_fake if avg_fake >= 0.5 else (1.0 - avg_fake), 3)

    if avg_fake >= POTENTIALLY_MANIPULATED_THRESHOLD:
        status = "potentially_manipulated"
    elif avg_fake >= INCONCLUSIVE_THRESHOLD:
        status = "inconclusive"
    else:
        status = "low_signal"

    indicators = [
        f"{len(frames)} frame(s) analyzed with {MODEL_ID}.",
        f"{len(flagged_timestamps)} of {len(frames)} frame(s) scored >= {FRAME_FLAG_THRESHOLD:.2f} for manipulation signals "
        f"(average score: {avg_fake:.2f}, peak: {max_fake:.2f}).",
    ]
    if flagged_timestamps:
        ts_preview = ", ".join(f"{t}s" for t in flagged_timestamps[:5])
        indicators.append(f"Highest-signal timestamp(s) include: {ts_preview}.")
=======
from functools import lru_cache
from PIL import Image
from common import module_result

MODEL_ID = "prithivMLmods/deepfake-detector-model-v1"

MEDIA_LIMITATIONS = [
    "Experimental visual screening using prithivMLmods/deepfake-detector-model-v1; not a definitive authenticity or deepfake verdict.",
    "No audio deepfake analysis is performed.",
]

SYNTHETIC_SOFTWARE_HINTS = ("midjourney", "stable diffusion", "dall-e", "firefly", "runway", "sora")


@lru_cache(maxsize=1)
def _load_detector():
    """Lazily load the Hugging Face image processor and classification model."""
    import torch
    from transformers import AutoImageProcessor, AutoModelForImageClassification

    device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    processor = AutoImageProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForImageClassification.from_pretrained(MODEL_ID)
    model.to(device)
    model.eval()

    id2label = {int(k): str(v) for k, v in (model.config.id2label or {}).items()}
    fake_idx = None
    real_idx = None
    for idx, label in id2label.items():
        low = label.lower()
        if "fake" in low or "deepfake" in low or "ai" in low or "synthetic" in low:
            fake_idx = idx
        elif "real" in low or "authentic" in low or "human" in low:
            real_idx = idx

    # Fallback if id2label uses generic names (e.g., LABEL_0 / LABEL_1)
    if fake_idx is None:
        fake_idx = 1 if 1 in id2label and real_idx != 1 else 0
    if real_idx is None:
        real_idx = 0 if fake_idx != 0 else 1

    return processor, model, device, id2label, fake_idx, real_idx


def predict_frames_fake_prob(
    frames: list[Image.Image],
    aggregation: str = "mean",
    top_k: int = 3,
) -> dict:
    """Run prithivMLmods/deepfake-detector-model-v1 on one or more RGB PIL images.

    Returns dict with fake_prob, real_prob, label, confidence, frame_probs, and id2label.
    """
    if not frames:
        raise ValueError("At least one frame is required for inference.")

    import torch

    processor, model, device, id2label, fake_idx, real_idx = _load_detector()
    rgb_frames = [f.convert("RGB") for f in frames]

    inputs = processor(images=rgb_frames, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.inference_mode():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=-1).detach().cpu().tolist()

    frame_fake_probs = [float(p[fake_idx]) for p in probs]
    frame_real_probs = [float(p[real_idx]) for p in probs]

    if aggregation == "max":
        agg_fake = max(frame_fake_probs)
    elif aggregation == "top_k":
        k = min(top_k, len(frame_fake_probs))
        top_vals = sorted(frame_fake_probs, reverse=True)[:k]
        agg_fake = sum(top_vals) / len(top_vals)
    else:
        agg_fake = sum(frame_fake_probs) / len(frame_fake_probs)

    agg_real = 1.0 - agg_fake
    predicted_label = id2label.get(fake_idx, "fake") if agg_fake >= 0.5 else id2label.get(real_idx, "real")

    return {
        "model_id": MODEL_ID,
        "fake_prob": round(agg_fake, 4),
        "real_prob": round(agg_real, 4),
        "label": predicted_label,
        "confidence": round(max(agg_fake, agg_real), 4),
        "aggregation": aggregation,
        "frame_probs": [round(p, 4) for p in frame_fake_probs],
        "id2label": id2label,
    }


def predict_image_fake_prob(image: Image.Image) -> dict:
    """Convenience wrapper for a single RGB PIL image."""
    return predict_frames_fake_prob([image], aggregation="mean")


def analyze_media(
    filename: str | None = None,
    media_type: str | None = None,
    image: Image.Image | None = None,
    frames: list[Image.Image] | None = None,
    mock_media_on: bool = False,
) -> dict:
    """Screen uploaded image or video frames using the deepfake model with safe fallback."""
    if not filename and not mock_media_on:
        return module_result(
            "media",
            "not_run",
            ["No image or video was submitted."],
            limitations=MEDIA_LIMITATIONS,
        )

    if mock_media_on and not filename:
        return module_result(
            "media",
            "potentially_manipulated",
            ["MOCK: visual inconsistencies detected in 5 of 12 sampled frames."],
            risk=85,
            confidence=0.89,
            mock=True,
            limitations=["Mock data. Real model output replaces this."],
        )

    indicators: list[str] = []
    target_frames: list[Image.Image] = []
    if media_type == "image" and image is not None:
        w, h = image.size
        indicators.append(f"Image '{filename}' received ({w}x{h} px).")
        exif = image.getexif()
        software = str(exif.get(305, "")).lower() if exif else ""
        if any(hint in software for hint in SYNTHETIC_SOFTWARE_HINTS):
            indicators.append(f"Image metadata references generative/editing software ('{software}').")
        target_frames = [image]
    elif media_type == "video" and frames:
        indicators.append(f"Video '{filename}' received; {len(frames)} frame(s) sampled for screening.")
        target_frames = list(frames)

    risk = 15
    status = "no_indicators"
    confidence = None
    model_output = None

    if target_frames and not mock_media_on:
        try:
            model_output = predict_frames_fake_prob(target_frames, aggregation="mean")
            fake_prob = model_output["fake_prob"]
            confidence = model_output["confidence"]
            risk = round(fake_prob * 100)
            if fake_prob >= 0.5:
                status = "potentially_manipulated"
                indicators.append(
                    f"Model ({MODEL_ID}) flagged synthetic/manipulation indicators "
                    f"(mean score {fake_prob:.2f}; not a definitive verdict)."
                )
            else:
                status = "no_indicators"
                indicators.append(
                    f"Model ({MODEL_ID}) found low synthetic-media score ({fake_prob:.2f}; not proof of authenticity)."
                )
        except Exception as exc:  # noqa: BLE001
            indicators.append(
                f"Deepfake model inference unavailable in this environment ({exc.__class__.__name__}); "
                "metadata/frame screening only."
            )
            status = "not_verified"
            risk = 20

    if mock_media_on:
        indicators.append("MOCK: simulated visual inconsistencies flagged in sampled media.")
        risk = max(risk, 85)
        confidence = 0.89
        status = "potentially_manipulated"
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)

    return module_result(
        "media",
        status,
        indicators,
        risk=risk,
        confidence=confidence,
<<<<<<< HEAD
        sources=[f"Hugging Face: {MODEL_ID}"],
        limitations=[
            "Model confidence is a visual manipulation score, not a probability of fraud.",
            "Compression, low resolution, or unusual lighting can affect predictions.",
        ],
=======
        mock=mock_media_on,
        filename=filename,
        media_type=media_type,
        frames_sampled=len(target_frames) if media_type == "video" else 1,
        model_output=model_output,
        limitations=MEDIA_LIMITATIONS,
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
    )
