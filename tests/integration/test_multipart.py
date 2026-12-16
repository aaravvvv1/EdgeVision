"""Offline, synthetic wire exchanges. No HTTP service or real model."""

import cv2
import numpy as np
import pytest

from edgevision.common.accounting import ByteBudget
from edgevision.common.contracts import (
    CropReceipt, CropUpload, Detection, FrameMetadata, FrameResponse,
)
from edgevision.common.multipart import decode_body, encode_body, validate_crop_upload


def detector_double(image):
    """Return a fixed synthetic detection only for the red fixture."""
    if image[0, 0, 2] > 200:
        return Detection(class_id=1, confidence=0.4, rect=(8, 4, 24, 12))
    return None


def test_two_frame_exchange(frames, frame, key, response, jpeg):
    original = frames[frame]
    preview = jpeg(cv2.resize(original, frame.preview_size))
    content_type, body = encode_body(frame, preview)
    meta, wire_jpeg = decode_body(content_type, body, FrameMetadata)
    assert meta == frame and wire_jpeg == preview
    assert len(body) > len(preview) + len(meta.model_dump_json())
    decoded = cv2.imdecode(np.frombuffer(wire_jpeg, np.uint8), cv2.IMREAD_COLOR)
    assert detector_double(decoded).rect == (8, 4, 24, 12)
    assert detector_double(list(frames.values())[1]) is None

    reply = response.model_dump_json().encode()
    request_list = FrameResponse.model_validate_json(reply)
    frame.require_same_frame(request_list)
    crop = CropUpload(**key, roi_id="r1", rect=(16, 8, 48, 24), status="ok",
                      encoded_size=(32, 16))
    pixels = jpeg(frames[meta][8:24, 16:48])
    kind, upload = encode_body(crop, pixels)
    received, image = decode_body(kind, upload, CropUpload)
    validate_crop_upload(frame, request_list, received, image)
    assert image == pixels and received == crop
    receipt = CropReceipt(**key, roi_id="r1", status="accepted").model_dump_json().encode()

    expected = len(body) + len(reply) + len(upload) + len(receipt)
    budget = ByteBudget(expected)
    for direction, data in [("up", body), ("down", reply), ("up", upload), ("down", receipt)]:
        budget.reserve(len(data))
        budget.record(direction, data, reservation=len(data))
    assert budget.remaining == 0
    assert budget.uplink == len(body) + len(upload)
    assert budget.downlink == len(reply) + len(receipt)


def test_exact_cap_and_identity(frames, frame, key, response, jpeg):
    pixels = jpeg(frames[frame][8:24, 16:48])
    fields = dict(**key, roi_id="r1", rect=(16, 8, 48, 24), status="ok", encoded_size=(32, 16))
    crop = CropUpload(**fields)
    request = response.requests[0].model_dump()
    request["max_bytes"] = len(pixels)
    grants = FrameResponse(**key, requests=(request,))
    validate_crop_upload(frame, grants, crop, pixels)
    with pytest.raises(ValueError, match="cap"):
        validate_crop_upload(frame, grants, crop, pixels + b"x")
    for change in ({"roi_id": "other"}, {"frame_id": 1}, {"rect": (0, 0, 32, 16)},
                   {"encoded_size": (31, 16)}):
        with pytest.raises(ValueError):
            validate_crop_upload(frame, grants, CropUpload(**(fields | change)), pixels)


@pytest.mark.parametrize("status", ["missing", "expired", "oversized"])
def test_metadata_only_failure(status, key):
    crop = CropUpload(**key, roi_id="r1", rect=(16, 8, 48, 24), status=status)
    kind, body = encode_body(crop, None)
    assert decode_body(kind, body, CropUpload) == (crop, None)
    with pytest.raises(ValueError):
        encode_body(crop, b"unexpected")


def test_corrupt_or_wrong_size(frame, frames, jpeg):
    for bad in (None, b"bad data", jpeg(frames[frame])):
        with pytest.raises(ValueError):
            encode_body(frame, bad)
    with pytest.raises(ValueError):
        decode_body("multipart/form-data; boundary=test", b"--test--\r\n", FrameMetadata)


def test_truncated_message_and_invalid_grid(frame, frames, jpeg):
    preview = jpeg(cv2.resize(frames[frame], frame.preview_size))
    kind, body = encode_body(frame, preview)
    with pytest.raises(ValueError, match="boundary"):
        decode_body(kind, body[:-5], FrameMetadata)
    with pytest.raises(ValueError, match="motion_grid"):
        decode_body(kind, body.replace(b"null", b"[[1]]"), FrameMetadata)
    with pytest.raises(ValueError, match="version"):
        decode_body(kind, body.replace(b'"version":"v1",', b""), FrameMetadata)
