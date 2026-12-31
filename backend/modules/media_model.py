"""Pretrained Hugging Face deepfake detector module.

Model: prithivMLmods/deepfake-detector-model-v1
Experimental media signal only; it is not used to calculate fraud risk.
"""
import math
import time
from pathlib import Path
from typing import List, Sequence, Tuple

import cv2  # pyright: ignore[reportMissingImports]
import numpy as np

from common import module_result

MODEL_ID = "prithivMLmods/deepfake-detector-model-v1"
FRAME_FLAG_THRESHOLD = 0.5
INCONCLUSIVE_THRESHOLD = 0.4
POTENTIALLY_MANIPULATED_THRESHOLD = 0.7
MIN_VIDEO_FRAMES = 2
MIN_FACE_SIZE = 20
FACE_CASCADE_PATH = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "haarcascade_frontalface_default.xml"
)

LIMITATIONS = [
    "This model has not demonstrated reliable cross-dataset performance. Its output is informational only and should not be interpreted as proof that a video is authentic or manipulated.",
    "The model's softmax score is not a calibrated probability.",
    "OpenCV Haar detection is used only as a face-presence check and can miss faces; the original full frame is passed to the deepfake model without cropping.",
]

_processor = None
_model = None
_device = None
_fake_label_idx = None
_face_detector = None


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


def _load_face_detector():
    """Load the bundled OpenCV cascade for face-presence checks only."""
    global _face_detector
    if _face_detector is None:
        detector = cv2.CascadeClassifier(str(FACE_CASCADE_PATH))
        if detector.empty():
            raise RuntimeError(
                f"Could not load face detector cascade: {FACE_CASCADE_PATH}"
            )
        _face_detector = detector
    return _face_detector


def _detect_face_count(bgr_frame, detector) -> int:
    """Count Haar detections without modifying the model input."""
    frame = np.asarray(bgr_frame)
    if frame.ndim != 3 or frame.shape[2] < 3:
        raise ValueError("Frame must be a 3-channel BGR image.")

    gray = cv2.cvtColor(frame[:, :, :3], cv2.COLOR_BGR2GRAY)
    detections = detector.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(MIN_FACE_SIZE, MIN_FACE_SIZE),
    )
    return len(detections)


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


def predict_frames_fake_prob(
    frames: Sequence[object],
    aggregation: str = "mean",
    top_k: int = 3,
) -> dict:
    """Predict video/frame fake probability from RGB PIL images using _load() and _score_frame()."""
    if not frames:
        raise ValueError("At least one frame is required for inference.")
    if aggregation not in ("mean", "max", "top_k"):
        raise ValueError(
            f"Unsupported aggregation method: {aggregation!r}. Expected 'mean', 'max', or 'top_k'."
        )

    processor, model, device, fake_idx = _load()
    frame_scores = []
    for frame in frames:
        if hasattr(frame, "convert"):
            rgb = np.asarray(frame.convert("RGB"))
        else:
            rgb = np.asarray(frame)
        if rgb.ndim != 3 or rgb.shape[2] < 3:
            raise ValueError("Each frame must be a 3-channel RGB image.")
        bgr = cv2.cvtColor(rgb[:, :, :3], cv2.COLOR_RGB2BGR)
        frame_scores.append(_score_frame(bgr, processor, model, device, fake_idx))

    if aggregation == "mean":
        fake_prob = sum(frame_scores) / len(frame_scores)
    elif aggregation == "max":
        fake_prob = max(frame_scores)
    else:
        k = max(1, min(top_k, len(frame_scores)))
        top_vals = sorted(frame_scores, reverse=True)[:k]
        fake_prob = sum(top_vals) / len(top_vals)

    return {
        "fake_prob": round(float(fake_prob), 4),
        "frame_scores": [round(float(s), 4) for s in frame_scores],
        "aggregation": aggregation,
    }


def _result(
    status: str,
    assessment: str,
    started: float,
    frames_sampled: int,
    frames_processed: int = 0,
    score: float | None = None,
    frame_scores: list[float] | None = None,
    face_detection: dict | None = None,
    indicators: list[str] | None = None,
    error: str | None = None,
    extra_limitations: list[str] | None = None,
):
    limitations = LIMITATIONS + (extra_limitations or [])
    return module_result(
        "media",
        status,
        indicators=indicators or [],
        risk=None,
        confidence=None,
        sources=[f"Hugging Face: {MODEL_ID}"],
        limitations=limitations,
        experimental=True,
        model_id=MODEL_ID,
        score=round(score, 4) if score is not None else None,
        score_type="mean fake-class softmax output; not a calibrated probability",
        assessment=assessment,
        raw_model_output=(
            {
                "frame_fake_class_scores": [
                    round(value, 4) for value in frame_scores
                ],
                "aggregation": "mean",
            }
            if frame_scores is not None
            else None
        ),
        frames_sampled=frames_sampled,
        frames_processed=frames_processed,
        face_detection=face_detection or {
            "method": "OpenCV Haar cascade",
            "status": "not_run",
            "frames_checked": 0,
            "frames_with_faces": 0,
            "faces_detected": 0,
            "detections_per_frame": [],
            "cropping_applied": False,
        },
        processing_duration_ms=round((time.perf_counter() - started) * 1000, 3),
        error=error,
    )


def analyze_media(
    frames: List[Tuple[float, object]],
    media_type: str | None = None,
    extraction_error: str | None = None,
):
    """Return an experimental assessment for extracted (timestamp, BGR) frames.

    The bundled OpenCV Haar cascade gates analysis and records face counts, but
    the detector receives the unmodified full frame. Video scores are the mean
    of successfully scored frames.
    """
    started = time.perf_counter()
    frames_sampled = len(frames)

    if not frames:
        if extraction_error:
            return _result(
                "unavailable",
                "Media analysis unavailable.",
                started,
                frames_sampled,
                indicators=[f"Media frames could not be prepared: {extraction_error}"],
                error=extraction_error,
            )
        return _result(
            "not_run",
            "No media was submitted.",
            started,
            frames_sampled,
            indicators=["No image or video was submitted."],
        )

    if extraction_error:
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frames_sampled,
            indicators=[f"Media frames could not be prepared: {extraction_error}"],
            error=extraction_error,
        )

    media_type = media_type or "video"
    if media_type not in ("image", "video"):
        error = f"Unsupported media type: {media_type}."
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frames_sampled,
            indicators=[error],
            error=error,
        )

    minimum_frames = 1 if media_type == "image" else MIN_VIDEO_FRAMES
    if frames_sampled < minimum_frames:
        message = (
            f"Only {frames_sampled} frame(s) were sampled; at least "
            f"{minimum_frames} are required for this {media_type} assessment."
        )
        return _result(
            "inconclusive",
            "Inconclusive media assessment.",
            started,
            frames_sampled,
            indicators=[message],
            extra_limitations=["Too few sampled frames were available for assessment."],
        )

    try:
        processor, model, device, fake_idx = _load()
        face_detector = _load_face_detector()
    except Exception as err:
        message = f"{type(err).__name__}: {err}"
        return module_result(
            "media",
            "unavailable",
            [f"Experimental model or face check could not be initialized: {message}"],
            risk=None,
            confidence=None,
            sources=[f"Hugging Face: {MODEL_ID}"],
            limitations=LIMITATIONS,
            experimental=True,
            model_id=MODEL_ID,
            score=None,
            score_type="mean fake-class softmax output; not a calibrated probability",
            assessment="Media analysis unavailable.",
            raw_model_output=None,
            frames_sampled=frames_sampled,
            frames_processed=0,
            face_detection={
                "method": "OpenCV Haar cascade",
                "status": "unavailable",
                "frames_checked": 0,
                "frames_with_faces": 0,
                "faces_detected": 0,
                "detections_per_frame": [],
                "cropping_applied": False,
            },
            processing_duration_ms=round(
                (time.perf_counter() - started) * 1000, 3
            ),
            error=message,
        )

    detections_per_frame = []
    frames_with_faces = 0
    try:
        for _, frame in frames:
            face_count = _detect_face_count(frame, face_detector)
            detections_per_frame.append(face_count)
            if face_count:
                frames_with_faces += 1
    except Exception as err:
        message = f"{type(err).__name__}: {err}"
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frames_sampled,
            face_detection={
                "method": "OpenCV Haar cascade",
                "status": "failed",
                "frames_checked": len(detections_per_frame),
                "frames_with_faces": frames_with_faces,
                "faces_detected": sum(detections_per_frame),
                "detections_per_frame": detections_per_frame,
                "cropping_applied": False,
            },
            indicators=[f"Face-presence check failed: {message}"],
            error=message,
        )

    face_detection = {
        "method": "OpenCV Haar cascade",
        "status": "completed",
        "frames_checked": len(detections_per_frame),
        "frames_with_faces": frames_with_faces,
        "faces_detected": sum(detections_per_frame),
        "detections_per_frame": detections_per_frame,
        "cropping_applied": False,
    }
    if not face_detection["faces_detected"]:
        return _result(
            "inconclusive",
            "Inconclusive media assessment.",
            started,
            frames_sampled,
            face_detection=face_detection,
            indicators=[
                "OpenCV Haar detection found no usable face in the sampled frames."
            ],
        )

    scores = []
    flagged_timestamps = []
    for ts, frame in frames:
        try:
            p_fake = float(_score_frame(frame, processor, model, device, fake_idx))
        except Exception as err:
            message = f"{type(err).__name__}: {err}"
            return _result(
                "inconclusive",
                "Inconclusive media assessment.",
                started,
                frames_sampled,
                frames_processed=len(scores),
                face_detection=face_detection,
                frame_scores=scores,
                indicators=[f"Frame inference failed: {message}"],
                error=message,
            )
        if not math.isfinite(p_fake) or not 0.0 <= p_fake <= 1.0:
            message = f"Invalid fake-class score returned for frame at {ts}s."
            return _result(
                "inconclusive",
                "Inconclusive media assessment.",
                started,
                frames_sampled,
                frames_processed=len(scores),
                face_detection=face_detection,
                frame_scores=scores,
                indicators=[message],
                error=message,
            )
        scores.append(p_fake)
        if p_fake >= FRAME_FLAG_THRESHOLD:
            flagged_timestamps.append(ts)

    if len(scores) < minimum_frames:
        message = (
            f"Only {len(scores)} frame(s) were successfully processed; at least "
            f"{minimum_frames} are required for this {media_type} assessment."
        )
        return _result(
            "inconclusive",
            "Inconclusive media assessment.",
            started,
            frames_sampled,
            frames_processed=len(scores),
            face_detection=face_detection,
            frame_scores=scores,
            indicators=[message],
            extra_limitations=["Too few frames were successfully processed."],
        )

    avg_fake = sum(scores) / len(scores)
    max_fake = max(scores)

    if avg_fake >= POTENTIALLY_MANIPULATED_THRESHOLD:
        status = "indicators_observed"
        assessment = "Experimental manipulation indicators observed."
    elif avg_fake >= INCONCLUSIVE_THRESHOLD:
        status = "inconclusive"
        assessment = "Inconclusive media assessment."
    else:
        status = "no_indicators_detected"
        assessment = "No manipulation indicators detected by the experimental model."

    indicators = [
        f"{len(scores)} of {frames_sampled} sampled frame(s) were processed by {MODEL_ID}.",
        f"{len(flagged_timestamps)} frame(s) scored at or above the existing {FRAME_FLAG_THRESHOLD:.2f} frame threshold.",
        f"Mean fake-class softmax output: {avg_fake:.4f}; peak frame score: {max_fake:.4f}.",
    ]
    if flagged_timestamps:
        ts_preview = ", ".join(f"{t}s" for t in flagged_timestamps[:5])
        indicators.append(f"Frame-level indicators occurred at: {ts_preview}.")

    return _result(
        status,
        assessment,
        started,
        frames_sampled,
        frames_processed=len(scores),
        score=avg_fake,
        frame_scores=scores,
        face_detection=face_detection,
        indicators=indicators,
        extra_limitations=[
            "Compression, low resolution, unusual lighting, and unfamiliar media sources can affect scores."
        ],
    )
