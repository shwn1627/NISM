import os
import tempfile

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