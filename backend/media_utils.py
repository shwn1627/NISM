import os
import tempfile
from pathlib import Path

import cv2
import numpy as np
from fastapi import HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
IMAGE_EXTENSIONS = IMAGE_EXT | {".gif", ".bmp"}
VIDEO_EXTENSIONS = VIDEO_EXT
ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS

MAX_MB = 50
MAX_FILE_BYTES = MAX_MB * 1024 * 1024
SAMPLE_EVERY_S = 1.5
MAX_FRAMES = 24


def classify_media(filename: str, content_type: str = "") -> str:
    """Return 'image', 'video', or an empty string for unsupported media."""
    extension = Path(filename or "").suffix.lower()
    if extension in IMAGE_EXTENSIONS:
        return "image"
    if extension in VIDEO_EXTENSIONS:
        return "video"

    content_type = (content_type or "").lower()
    if content_type.startswith("image/"):
        return "image"
    if content_type.startswith("video/"):
        return "video"
    return ""


def extract_frames(path: str, ext: str) -> list[tuple[float, np.ndarray]]:
    """Extract timestamped BGR frames for the production media model."""
    extension = ext.lower()
    if extension in IMAGE_EXTENSIONS:
        if extension == ".gif":
            try:
                with Image.open(path) as image:
                    rgb = np.asarray(image.convert("RGB"))
                return [(0.0, cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))]
            except (UnidentifiedImageError, OSError):
                return []
        image = cv2.imread(path)
        return [(0.0, image)] if image is not None else []

    if extension not in VIDEO_EXTENSIONS:
        return []

    capture = cv2.VideoCapture(path)
    if not capture.isOpened():
        capture.release()
        return []

    fps = capture.get(cv2.CAP_PROP_FPS) or 25
    step = max(int(fps * SAMPLE_EVERY_S), 1)
    frames = []
    frame_index = 0
    try:
        while len(frames) < MAX_FRAMES:
            ok, frame = capture.read()
            if not ok:
                break
            if frame_index % step == 0:
                frames.append((round(frame_index / fps, 2), frame))
            frame_index += 1
    finally:
        capture.release()
    return frames


def process_upload(file: UploadFile) -> list[tuple[float, np.ndarray]]:
    """Validate and process an upload, always deleting its temporary file."""
    extension = os.path.splitext(file.filename or "")[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Unsupported file type '{extension}'. "
                "Use JPG, PNG, WEBP, GIF, BMP, MP4, MOV, AVI, MKV or WEBM."
            ),
        )

    descriptor, path = tempfile.mkstemp(suffix=extension)
    size = 0
    try:
        with os.fdopen(descriptor, "wb") as output:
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
                output.write(chunk)

        frames = extract_frames(path, extension)
        if not frames:
            raise HTTPException(
                status_code=422,
                detail="The file could not be read as an image or video.",
            )
        return frames
    finally:
        if os.path.exists(path):
            os.remove(path)


async def save_upload_temp(upload_file: UploadFile) -> tuple[str, str, int]:
    """Stream an upload to disk and return its path, media type, and byte size."""
    filename = upload_file.filename or "upload"
    media_type = classify_media(filename, upload_file.content_type or "")
    if not media_type:
        raise ValueError("Unsupported image or video file type.")

    suffix = Path(filename).suffix.lower() or (
        ".png" if media_type == "image" else ".mp4"
    )
    descriptor, path = tempfile.mkstemp(suffix=suffix)
    size = 0
    try:
        with os.fdopen(descriptor, "wb") as output:
            while chunk := await upload_file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_FILE_BYTES:
                    raise ValueError("Uploaded file exceeds the 50 MB limit.")
                output.write(chunk)
        if size == 0:
            raise ValueError("Uploaded file is empty.")
        return path, media_type, size
    except Exception:
        if os.path.exists(path):
            os.remove(path)
        raise


def cleanup_temp_file(path: str | None) -> None:
    if path and os.path.exists(path):
        os.remove(path)


def load_image(path: str) -> Image.Image:
    """Load an image as RGB, raising ValueError when it cannot be decoded."""
    try:
        with Image.open(path) as image:
            return image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(f"Could not read image file: {exc}") from exc


def extract_video_frames(path: str, max_frames: int = 6) -> list[Image.Image]:
    """Extract up to max_frames evenly spaced RGB PIL frames from a video."""
    if max_frames < 1:
        raise ValueError("max_frames must be at least 1.")

    capture = cv2.VideoCapture(path)
    if not capture.isOpened():
        capture.release()
        raise ValueError("Could not open video file for frame extraction.")

    try:
        total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        frames = []
        if total_frames <= 0:
            while len(frames) < max_frames:
                ok, bgr = capture.read()
                if not ok:
                    break
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                frames.append(Image.fromarray(rgb))
        else:
            frame_count = min(max_frames, total_frames)
            indices = [
                round(index * (total_frames - 1) / max(frame_count - 1, 1))
                for index in range(frame_count)
            ]
            for frame_index in indices:
                capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
                ok, bgr = capture.read()
                if ok:
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    frames.append(Image.fromarray(rgb))

        if not frames:
            raise ValueError("No readable video frames could be extracted.")
        return frames
    finally:
        capture.release()
