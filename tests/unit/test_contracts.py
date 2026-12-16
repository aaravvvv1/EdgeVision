import pytest
from pydantic import ValidationError

from edgevision.common.contracts import (
    CropReceipt, CropRequest, Detection, FrameKey, FrameMetadata, FrameResponse,
    FrameResult, FrameSequence, RegionOutcome,
)


def test_unique_ids_even_when_clock_ticks_match():
    sequence = FrameSequence("run01.cam0")
    assert [sequence.issue(123).frame_id for _ in range(3)] == [0, 1, 2]
    with pytest.raises(ValidationError):
        sequence.issue(-1)
    assert sequence.issue(125).frame_id == 3


@pytest.mark.parametrize("field,value", [
    ("camera_id", ""), ("camera_id", "../x"), ("camera_id", "x" * 65),
    ("frame_id", -1), ("frame_id", True), ("frame_id", "1"),
    ("admitted_ns", -1), ("ttl_ms", 1.2), ("version", "v2"),
    ("preview_size", (65, 32)), ("original_size", (0, 1)),
    ("original_size", (8193, 32)), ("motion_grid", ((0,) * 16,) * 15),
    ("motion_grid", ((256,) * 16,) * 16), ("motion_grid", ((0,) * 15,) * 16),
    ("unexpected", 1),
])
def test_bad_frame(frame, field, value):
    with pytest.raises(ValidationError):
        FrameMetadata(**(frame.model_dump() | {field: value}))


def test_motion_grid_wire_format(frame):
    message = FrameMetadata(**(frame.model_dump() | {"motion_grid": ((255,) * 16,) * 16}))
    assert FrameMetadata.model_validate_json(message.model_dump_json()) == message


@pytest.mark.parametrize("change", [{"camera_id": "other"}, {"frame_id": 1}, {"admitted_ns": 0}])
def test_identity_collision(frame, key, change):
    with pytest.raises(ValueError, match="identity"):
        frame.require_same_frame(FrameKey(**(key | change)))


@pytest.mark.parametrize("change", [
    {"bbox_norm": (0, 0, 1.1, 1)}, {"bbox_norm": (0, 0, 0, 1)},
    {"roi_id": " "}, {"reason": "guess"}, {"max_bytes": 0}, {"ttl_ms": 0},
])
def test_invalid_request(response, change):
    with pytest.raises(ValidationError):
        CropRequest(**(response.requests[0].model_dump() | change))


def test_duplicate_and_wrong_frame(response, key):
    with pytest.raises(ValidationError):
        FrameResponse(**key, requests=response.requests * 2)
    with pytest.raises(ValidationError):
        FrameResponse(**(key | {"frame_id": 42}), requests=response.requests)


@pytest.mark.parametrize("confidence", [float("nan"), 1.001, -0.01, True, "0.2"])
def test_confidence(confidence):
    with pytest.raises(ValidationError):
        Detection(class_id=1, confidence=confidence, rect=(0, 0, 1, 1))


def test_final_result(key):
    outcomes = tuple(
        RegionOutcome(roi_id=f"r{i}", state=state, reason="both")
        for i, state in enumerate(("recovered", "inconclusive", "expired", "budget_skipped",
                                   "deadline_skipped", "error"))
    )
    assert sum(item.unresolved for item in outcomes) == 5
    result = FrameResult(**key, original_size=(64, 32), detections=(), regions=outcomes,
                         uplink_bytes=100, downlink_bytes=10, finalized_ns=300,
                         deadline_ns=300, on_time=True, timings_ns={"decode": 4})
    assert result.on_time
    assert FrameResult.model_validate_json(result.model_dump_json()) == result
    with pytest.raises(ValidationError):
        FrameResult(**(result.model_dump() | {"regions": outcomes * 2}))
    with pytest.raises(ValidationError):
        FrameResult(**(result.model_dump() | {"finalized_ns": 301}))
    assert CropReceipt(**key, roi_id="r1", status="duplicate").http_status == 200
    assert CropReceipt(**key, roi_id="r1", status="conflict").http_status == 409
