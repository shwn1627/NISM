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

    return module_result(
        "media",
        status,
        indicators,
        risk=risk,
        confidence=confidence,
        sources=[f"Hugging Face: {MODEL_ID}"],
        limitations=[
            "Model confidence is a visual manipulation score, not a probability of fraud.",
            "Compression, low resolution, or unusual lighting can affect predictions.",
        ],
    )
