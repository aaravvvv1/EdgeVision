"""Tiny synthetic inputs only. These never enter a research benchmark."""

import cv2
import numpy as np
import pytest

from edgevision.common.contracts import CropRequest, FrameMetadata, FrameResponse


@pytest.fixture
def frames():
    originals = {}
    for index, color in enumerate(((0, 0, 255), (0, 255, 0))):
        meta = FrameMetadata(camera_id="test.cam", frame_id=index, admitted_ns=100 + index,
                             source_timestamp_ms=500 * index, original_size=(64, 32),
                             preview_size=(32, 16), ttl_ms=300)
        originals[meta] = np.full((32, 64, 3), color, dtype=np.uint8)
    return originals


@pytest.fixture
def frame(frames):
    return next(iter(frames))


@pytest.fixture
def key(frame):
    return frame.model_dump(include={"camera_id", "frame_id", "admitted_ns"})


@pytest.fixture
def response(key):
    request = CropRequest(frame_id=key["frame_id"], roi_id="r1", reason="low_confidence",
                          bbox_norm=(0.25, 0.25, 0.75, 0.75), max_bytes=4096, ttl_ms=100)
    return FrameResponse(**key, requests=(request,))


@pytest.fixture
def jpeg():
    def encode(pixels):
        ok, encoded = cv2.imencode(".jpg", pixels)
        assert ok
        return encoded.tobytes()
    return encode
