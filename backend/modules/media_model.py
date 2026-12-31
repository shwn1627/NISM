"""Experimental Hugging Face deepfake screening, separate from fraud risk."""

import math
import time
from pathlib import Path
from typing import Sequence

import cv2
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
    "OpenCV Haar detection is used as a face-presence check; the original full frame is passed to the deepfake model without cropping.",
    "No audio deepfake analysis is performed.",
]

_processor = None
_model = None
_device = None
_fake_label_idx = None
_face_detector = None


def _load():
    """Lazily load and cache the existing Hugging Face detector."""
    global _processor, _model, _device, _fake_label_idx
    if _model is not None and _processor is not None:
        return _processor, _model, _device, _fake_label_idx

    import torch
    from transformers import AutoImageProcessor, AutoModelForImageClassification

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

    labels = getattr(_model.config, "id2label", {}) or {}
    fake_index = None
    real_index = None
    for index, label in labels.items():
        name = str(label).lower()
        if any(term in name for term in ("fake", "deepfake", "manipulated", "synthetic", "ai")):
            fake_index = int(index)
        elif "real" in name or "authentic" in name:
            real_index = int(index)
    if fake_index is None and real_index is not None and len(labels) == 2:
        fake_index = 1 - real_index
    _fake_label_idx = fake_index if fake_index is not None else 0
    return _processor, _model, _device, _fake_label_idx


def _load_face_detector():
    """Load the bundled OpenCV face-presence detector."""
    global _face_detector
    if _face_detector is None:
        detector = cv2.CascadeClassifier(str(FACE_CASCADE_PATH))
        if detector.empty():
            raise RuntimeError(f"Could not load face detector cascade: {FACE_CASCADE_PATH}")
        _face_detector = detector
    return _face_detector


def _detect_face_count(bgr_frame, detector) -> int:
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
    """Return the model's fake-class softmax score for one BGR frame."""
    import torch
    from PIL import Image

    rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
    inputs = processor(images=Image.fromarray(rgb), return_tensors="pt")
    inputs = {key: value.to(device) for key, value in inputs.items()}
    with torch.inference_mode():
        probabilities = torch.softmax(model(**inputs).logits, dim=-1)[0]
    return float(probabilities[fake_idx].item())


def predict_frames_fake_prob(
    frames: Sequence[object],
    aggregation: str = "mean",
    top_k: int = 3,
) -> dict:
    """Score RGB PIL images or arrays with the existing detector."""
    if not frames:
        raise ValueError("At least one frame is required for inference.")
    if aggregation not in ("mean", "max", "top_k"):
        raise ValueError(
            f"Unsupported aggregation method: {aggregation!r}. "
            "Expected 'mean', 'max', or 'top_k'."
        )

    processor, model, device, fake_index = _load()
    scores = []
    for frame in frames:
        rgb = np.asarray(frame.convert("RGB")) if hasattr(frame, "convert") else np.asarray(frame)
        if rgb.ndim != 3 or rgb.shape[2] < 3:
            raise ValueError("Each frame must be a 3-channel RGB image.")
        bgr = cv2.cvtColor(rgb[:, :, :3], cv2.COLOR_RGB2BGR)
        scores.append(_score_frame(bgr, processor, model, device, fake_index))

    if aggregation == "max":
        aggregate_score = max(scores)
    elif aggregation == "top_k":
        selected = sorted(scores, reverse=True)[: max(1, min(top_k, len(scores)))]
        aggregate_score = sum(selected) / len(selected)
    else:
        aggregate_score = sum(scores) / len(scores)

    return {
        "fake_prob": round(float(aggregate_score), 4),
        "frame_scores": [round(float(score), 4) for score in scores],
        "aggregation": aggregation,
    }


def predict_image_fake_prob(image) -> dict:
    """Score one RGB PIL image using the existing detector."""
    return predict_frames_fake_prob([image])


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
    return module_result(
        "media",
        status,
        indicators=indicators or [],
        risk=None,
        confidence=None,
        sources=[f"Hugging Face: {MODEL_ID}"],
        limitations=LIMITATIONS + (extra_limitations or []),
        experimental=True,
        model_id=MODEL_ID,
        score=round(score, 4) if score is not None else None,
        score_type="mean fake-class softmax output; not a calibrated probability",
        assessment=assessment,
        raw_model_output=(
            {
                "frame_fake_class_scores": [round(value, 4) for value in frame_scores],
                "aggregation": "mean",
            }
            if frame_scores is not None
            else None
        ),
        frames_sampled=frames_sampled,
        frames_processed=frames_processed,
        face_detection=face_detection
        or {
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


def _analyze_media(
    frames: Sequence[tuple[float, object]],
    media_type: str | None = None,
    extraction_error: str | None = None,
):
    """Assess timestamped BGR frames without changing fraud-risk aggregation."""
    started = time.perf_counter()
    frame_count = len(frames)
    if not frames:
        if extraction_error:
            return _result(
                "unavailable",
                "Media analysis unavailable.",
                started,
                frame_count,
                indicators=[f"Media frames could not be prepared: {extraction_error}"],
                error=extraction_error,
            )
        return _result(
            "not_run",
            "No media was submitted.",
            started,
            frame_count,
            indicators=["No image or video was submitted."],
        )
    if extraction_error:
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frame_count,
            indicators=[f"Media frames could not be prepared: {extraction_error}"],
            error=extraction_error,
        )

    media_type = media_type or "video"
    if media_type not in ("image", "video"):
        message = f"Unsupported media type: {media_type}."
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frame_count,
            indicators=[message],
            error=message,
        )
    minimum_frames = 1 if media_type == "image" else MIN_VIDEO_FRAMES
    if frame_count < minimum_frames:
        message = (
            f"Only {frame_count} frame(s) were sampled; at least {minimum_frames} "
            f"are required for this {media_type} assessment."
        )
        return _result(
            "inconclusive",
            "Inconclusive media assessment.",
            started,
            frame_count,
            indicators=[message],
            extra_limitations=["Too few sampled frames were available for assessment."],
        )

    try:
        processor, model, device, fake_index = _load()
        detector = _load_face_detector()
    except Exception as err:
        message = f"{type(err).__name__}: {err}"
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frame_count,
            indicators=[f"Experimental model or face check could not be initialized: {message}"],
            error=message,
        )

    detections = []
    frames_with_faces = 0
    try:
        for _, frame in frames:
            count = _detect_face_count(frame, detector)
            detections.append(count)
            if count:
                frames_with_faces += 1
    except Exception as err:
        message = f"{type(err).__name__}: {err}"
        face_data = {
            "method": "OpenCV Haar cascade",
            "status": "failed",
            "frames_checked": len(detections),
            "frames_with_faces": frames_with_faces,
            "faces_detected": sum(detections),
            "detections_per_frame": detections,
            "cropping_applied": False,
        }
        return _result(
            "unavailable",
            "Media analysis unavailable.",
            started,
            frame_count,
            face_detection=face_data,
            indicators=[f"Face-presence check failed: {message}"],
            error=message,
        )

    face_data = {
        "method": "OpenCV Haar cascade",
        "status": "completed",
        "frames_checked": len(detections),
        "frames_with_faces": frames_with_faces,
        "faces_detected": sum(detections),
        "detections_per_frame": detections,
        "cropping_applied": False,
    }
    if not face_data["faces_detected"]:
        return _result(
            "inconclusive",
            "Inconclusive media assessment.",
            started,
            frame_count,
            face_detection=face_data,
            indicators=["OpenCV Haar detection found no usable face in the sampled frames."],
        )

    scores = []
    flagged_timestamps = []
    for timestamp, frame in frames:
        try:
            score = float(_score_frame(frame, processor, model, device, fake_index))
        except Exception as err:
            message = f"{type(err).__name__}: {err}"
            return _result(
                "inconclusive",
                "Inconclusive media assessment.",
                started,
                frame_count,
                frames_processed=len(scores),
                frame_scores=scores,
                face_detection=face_data,
                indicators=[f"Frame inference failed: {message}"],
                error=message,
            )
        if not math.isfinite(score) or not 0.0 <= score <= 1.0:
            message = f"Invalid fake-class score returned for frame at {timestamp}s."
            return _result(
                "inconclusive",
                "Inconclusive media assessment.",
                started,
                frame_count,
                frames_processed=len(scores),
                frame_scores=scores,
                face_detection=face_data,
                indicators=[message],
                error=message,
            )
        scores.append(score)
        if score >= FRAME_FLAG_THRESHOLD:
            flagged_timestamps.append(timestamp)

    if len(scores) < minimum_frames:
        message = (
            f"Only {len(scores)} frame(s) were successfully processed; at least "
            f"{minimum_frames} are required for this {media_type} assessment."
        )
        return _result(
            "inconclusive",
            "Inconclusive media assessment.",
            started,
            frame_count,
            frames_processed=len(scores),
            frame_scores=scores,
            face_detection=face_data,
            indicators=[message],
            extra_limitations=["Too few frames were successfully processed."],
        )

    mean_score = sum(scores) / len(scores)
    peak_score = max(scores)
    if mean_score >= POTENTIALLY_MANIPULATED_THRESHOLD:
        status = "indicators_observed"
        assessment = "Experimental manipulation indicators observed."
    elif mean_score >= INCONCLUSIVE_THRESHOLD:
        status = "inconclusive"
        assessment = "Inconclusive media assessment."
    else:
        status = "no_indicators_detected"
        assessment = "No manipulation indicators detected by the experimental model."

    indicators = [
        f"{len(scores)} of {frame_count} sampled frame(s) were processed by {MODEL_ID}.",
        f"{len(flagged_timestamps)} frame(s) scored at or above the existing "
        f"{FRAME_FLAG_THRESHOLD:.2f} frame threshold.",
        f"Mean fake-class softmax output: {mean_score:.4f}; peak frame score: {peak_score:.4f}.",
    ]
    if flagged_timestamps:
        timestamps = ", ".join(f"{value}s" for value in flagged_timestamps[:5])
        indicators.append(f"Frame-level indicators occurred at: {timestamps}.")

    return _result(
        status,
        assessment,
        started,
        frame_count,
        frames_processed=len(scores),
        score=mean_score,
        frame_scores=scores,
        face_detection=face_data,
        indicators=indicators,
        extra_limitations=[
            "Compression, low resolution, unusual lighting, and unfamiliar media sources can affect scores."
        ],
    )


def analyze_media(
    frames: Sequence[tuple[float, object]],
    media_type: str | None = None,
    extraction_error: str | None = None,
    filename: str | None = None,
):
    """Assess frames and attach upload metadata without changing risk semantics."""
    result = _analyze_media(
        frames,
        media_type=media_type,
        extraction_error=extraction_error,
    )
    if filename:
        result["filename"] = filename
    if media_type:
        result["media_type"] = media_type
    return result
