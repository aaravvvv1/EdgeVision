"""Local replay, OpenCV JPEG processing and exact-frame crop responses."""

from pathlib import Path
from time import monotonic, sleep

import cv2
import numpy as np

from ..common.contracts import CropUpload, FrameMetadata, FrameResponse
from ..common.geometry import crop_pixels
from .frame_cache import FrameCache


def replay(path: Path, limit=1, stride=1, fps=2.0):
    if min(limit, stride) < 1 or not np.isfinite(fps) or fps <= 0:
        raise ValueError("invalid replay settings")
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError("unreadable image")
        yield 0, image
        return
    if path.suffix.lower() not in {".mp4", ".avi", ".mkv", ".mov"}:
        raise ValueError("unsupported local media")
    video = cv2.VideoCapture(str(path))
    try:
        for i in range(limit):
            if i:
                for _ in range(stride - 1):
                    video.grab()
            ok, frame = video.read()
            if not ok:
                if i == 0:
                    raise ValueError("unreadable video")
                break
            if i:
                sleep(max(0, next_at - monotonic()))
            next_at = monotonic() + 1 / fps
            yield max(0, round(video.get(cv2.CAP_PROP_POS_MSEC))), frame
    finally:
        video.release()


def jpeg(image: np.ndarray, quality: int) -> bytes:
    if not 1 <= quality <= 100 or not image.size:
        raise ValueError("invalid JPEG settings")
    ok, data = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise ValueError("JPEG encoding failed")
    return data.tobytes()


def preview(image, side, quality):
    if not 1 <= side <= 8192:
        raise ValueError("invalid long side")
    h, w = image.shape[:2]
    scale = min(1, side / max(w, h))
    size = max(1, round(w * scale)), max(1, round(h * scale))
    resized = cv2.resize(image, size, interpolation=cv2.INTER_AREA)
    return size, jpeg(resized, quality)


def make_crop(cache: FrameCache, frame: FrameMetadata, reply: FrameResponse, roi, quality):
    frame.require_same_frame(reply)
    if roi not in reply.requests:
        raise ValueError("unknown region")
    rect = crop_pixels(roi.bbox_norm, frame.original_size)
    x, y, right, bottom = rect
    fields = dict(camera_id=frame.camera_id, frame_id=frame.frame_id,
                  admitted_ns=frame.admitted_ns, roi_id=roi.roi_id, rect=rect)
    try:
        image = cache.get(frame)
    except TimeoutError:
        return CropUpload(**fields, status="expired"), None
    except KeyError:
        return CropUpload(**fields, status="missing"), None
    if image.shape[1::-1] != frame.original_size:
        raise ValueError("original shape mismatch")
    data = jpeg(image[y:bottom, x:right], quality)
    if len(data) > roi.max_bytes:
        return CropUpload(**fields, status="oversized"), None
    return CropUpload(**fields, status="ok", encoded_size=(right-x, bottom-y)), data
