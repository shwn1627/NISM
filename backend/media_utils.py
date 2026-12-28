import os
import tempfile
<<<<<<< HEAD

import cv2  # pyright: ignore[reportMissingImports]
from fastapi import HTTPException, UploadFile  # pyright: ignore[reportMissingImports]

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
MAX_MB = 50
SAMPLE_EVERY_S = 1.5      # take one frame every 1.5 seconds of video
MAX_FRAMES = 24           # never process more than this many frames


def extract_frames(path, ext):
    """Returns a list of (timestamp_in_seconds, image) pairs."""
    if ext in IMAGE_EXT:
        img = cv2.imread(path)
        return [(0.0, img)] if img is not None else []

    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    step = max(int(fps * SAMPLE_EVERY_S), 1)     # keep every Nth frame
    frames, i = [], 0
    while len(frames) < MAX_FRAMES:
        ok, frame = cap.read()
        if not ok:
            break
        if i % step == 0:
            frames.append((round(i / fps, 2), frame))
        i += 1
    cap.release()
    return frames


def process_upload(file: UploadFile):
    """Validate, save to a temp file, extract frames, delete the temp file.
    Raises a clear HTTP error for every kind of bad file."""
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in IMAGE_EXT | VIDEO_EXT:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{ext}'. Use JPG, PNG, WEBP, MP4, MOV, AVI, MKV or WEBM.")

    fd, path = tempfile.mkstemp(suffix=ext)
    size = 0
    try:
        with os.fdopen(fd, "wb") as out:
            while True:
                chunk = file.file.read(1024 * 1024)      # read 1 MB at a time
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_MB * 1024 * 1024:
                    raise HTTPException(status_code=413,
                                        detail=f"File is larger than {MAX_MB} MB.")
                out.write(chunk)

        frames = extract_frames(path, ext)
        if not frames:
            raise HTTPException(status_code=422,
                                detail="The file could not be read as an image or video.")
        return frames
    finally:
        os.remove(path)      # always delete, even if something failed
=======
from pathlib import Path

import cv2
from PIL import Image, UnidentifiedImageError

MAX_FILE_BYTES = 50 * 1024 * 1024  # 50 MB
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov", ".avi", ".mkv"}
ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS


def classify_media(filename: str, content_type: str = "") -> str:
    """Return 'image', 'video', or '' if unsupported."""
    ext = Path(filename or "").suffix.lower()
    ct = (content_type or "").lower()
    if ext in IMAGE_EXTENSIONS or ct.startswith("image/"):
        return "image"
    if ext in VIDEO_EXTENSIONS or ct.startswith("video/"):
        return "video"
    return ""


async def save_upload_temp(upload_file) -> tuple[str, str, int]:
    """Validate and persist an UploadFile to a temporary path.

    Returns (temp_path, media_type, byte_size).
    Raises ValueError on invalid type, empty file, or size > 50 MB.
    """
    filename = upload_file.filename or "upload"
    media_type = classify_media(filename, upload_file.content_type or "")
    if not media_type:
        raise ValueError(
            "Unsupported file type. Upload an image (JPEG, PNG, WebP, GIF) or video (MP4, WebM, MOV)."
        )

    data = await upload_file.read()
    size = len(data)
    if size == 0:
        raise ValueError("Uploaded file is empty.")
    if size > MAX_FILE_BYTES:
        raise ValueError("Uploaded file exceeds the 50 MB limit.")

    suffix = Path(filename).suffix.lower() or (".png" if media_type == "image" else ".mp4")
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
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


def load_image(path: str) -> Image.Image:
    """Load an image file as RGB PIL.Image, raising ValueError if unreadable."""
    try:
        with Image.open(path) as img:
            return img.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(f"Could not read image file: {exc}") from exc


def extract_video_frames(path: str, max_frames: int = 6) -> list[Image.Image]:
    """Extract up to `max_frames` evenly spaced RGB frames from a video."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError("Could not open video file for frame extraction.")

    try:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        frames: list[Image.Image] = []
        if total <= 0:
            # Fallback: read sequentially up to max_frames
            while len(frames) < max_frames:
                ok, bgr = cap.read()
                if not ok:
                    break
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                frames.append(Image.fromarray(rgb))
        else:
            step = max(1, total // max_frames)
            indices = [min(i * step, total - 1) for i in range(max_frames)]
            seen = set()
            for idx in indices:
                if idx in seen:
                    continue
                seen.add(idx)
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ok, bgr = cap.read()
                if ok:
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    frames.append(Image.fromarray(rgb))

        if not frames:
            raise ValueError("No readable video frames could be extracted.")
        return frames
    finally:
        cap.release()
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
