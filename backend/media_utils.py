
import os
import tempfile
from pathlib import Path

import cv2
from PIL import Image, UnidentifiedImageError
from fastapi import HTTPException, UploadFile


# --------------------------------------------------
# Constants and supported formats
# --------------------------------------------------

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm"}

# Compatibility aliases used by the newer frontend/backend.
IMAGE_EXTENSIONS = IMAGE_EXT | {".gif", ".bmp"}
VIDEO_EXTENSIONS = VIDEO_EXT
ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS

MAX_MB = 50
MAX_FILE_BYTES = MAX_MB * 1024 * 1024

SAMPLE_EVERY_S = 1.5
MAX_FRAMES = 24


# --------------------------------------------------
# Media classification
# --------------------------------------------------

def classify_media(filename: str, content_type: str = "") -> str:
    """Return image, video, or empty string if unsupported."""
    ext = Path(filename or "").suffix.lower()

    if ext in IMAGE_EXTENSIONS:
        return "image"

    if ext in VIDEO_EXTENSIONS:
        return "video"

    ct = (content_type or "").lower()

    if ct.startswith("image/"):
        return "image"

    if ct.startswith("video/"):
        return "video"

    return ""


# --------------------------------------------------
# Original OpenCV frame extraction
# --------------------------------------------------

def extract_frames(path, ext):
    """Return a list of (timestamp, BGR image) pairs."""

    ext = ext.lower()

    if ext in IMAGE_EXTENSIONS:
        img = cv2.imread(path)
        return [(0.0, img)] if img is not None else []

    if ext not in VIDEO_EXTENSIONS:
        return []

    cap = cv2.VideoCapture(path)

    if not cap.isOpened():
        cap.release()
        return []

    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    step = max(int(fps * SAMPLE_EVERY_S), 1)

    frames = []
    i = 0

    try:
        while len(frames) < MAX_FRAMES:
            ok, frame = cap.read()

            if not ok:
                break

            if i % step == 0:
                frames.append((round(i / fps, 2), frame))

            i += 1

    finally:
        cap.release()

    return frames


# --------------------------------------------------
# Existing NiveshaQ upload processing
# --------------------------------------------------

def process_upload(file: UploadFile):
    """Validate, temporarily save, extract frames and clean up."""

    ext = os.path.splitext(file.filename or "")[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Unsupported file type '{ext}'. "
                "Use JPG, PNG, WEBP, MP4, MOV, AVI, MKV or WEBM."
            ),
        )

    fd, path = tempfile.mkstemp(suffix=ext)
    size = 0

    try:
        with os.fdopen(fd, "wb") as out:
            while True:
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                size += len(chunk)

                if size > MAX_FILE_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File is larger than {MAX_MB} MB.",
                    )

                out.write(chunk)

        frames = extract_frames(path, ext)

        if not frames:
            raise HTTPException(
                status_code=422,
                detail="The file could not be read as an image or video.",
            )

        return frames

    finally:
        if os.path.exists(path):
            os.remove(path)


# --------------------------------------------------
# Newer upload handling
# --------------------------------------------------

async def save_upload_temp(upload_file) -> tuple[str, str, int]:
    """Save an UploadFile and return path, media type and byte size."""

    filename = upload_file.filename or "upload"

    media_type = classify_media(
        filename,
        upload_file.content_type or "",
    )

    if not media_type:
        raise ValueError("Unsupported image or video file type.")

    data = await upload_file.read()

    size = len(data)

    if size == 0:
        raise ValueError("Uploaded file is empty.")

    if size > MAX_FILE_BYTES:
        raise ValueError("Uploaded file exceeds the 50 MB limit.")

    suffix = (
        Path(filename).suffix.lower()
        or (".png" if media_type == "image" else ".mp4")
    )

    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=suffix,
    )

    try:
        tmp.write(data)
        tmp.flush()
    finally:
        tmp.close()

    return tmp.name, media_type, size


def cleanup_temp_file(path: str | None) -> None:
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass


# --------------------------------------------------
# PIL image loading
# --------------------------------------------------

def load_image(path: str) -> Image.Image:
    """Load an image as RGB PIL Image."""

    try:
        with Image.open(path) as img:
            return img.convert("RGB")

    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(
            f"Could not read image file: {exc}"
        ) from exc


# --------------------------------------------------
# Video extraction for deepfake evaluation
# --------------------------------------------------

def extract_video_frames(
    path: str,
    max_frames: int = 6,
) -> list[Image.Image]:
    """Extract evenly spaced RGB PIL frames from a video."""

    if max_frames < 1:
        raise ValueError("max_frames must be at least 1.")

    cap = cv2.VideoCapture(path)

    if not cap.isOpened():
        cap.release()
        raise ValueError(
            "Could not open video file for frame extraction."
        )

    try:
        total = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
        )

        frames = []

        if total <= 0:
            while len(frames) < max_frames:
                ok, bgr = cap.read()

                if not ok:
                    break

                rgb = cv2.cvtColor(
                    bgr,
                    cv2.COLOR_BGR2RGB,
                )

                frames.append(Image.fromarray(rgb))

        else:
            indices = [
                round(i * (total - 1) / max(max_frames - 1, 1))
                for i in range(min(max_frames, total))
            ]

            for idx in indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)

                ok, bgr = cap.read()

                if not ok:
                    continue

                rgb = cv2.cvtColor(
                    bgr,
                    cv2.COLOR_BGR2RGB,
                )

                frames.append(Image.fromarray(rgb))

        if not frames:
            raise ValueError(
                "No readable video frames could be extracted."
            )

        return frames

    finally:
        cap.release()
