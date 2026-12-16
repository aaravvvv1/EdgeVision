"""Version 1 message schemas. All coordinates use x before y."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .geometry import Normalized, Rect, Size, Unit, crop_pixels, validate_crop

Identifier = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")]
Count = Annotated[int, Field(strict=True, ge=0, le=2**63 - 1)]
Tile = Annotated[int, Field(strict=True, ge=0, le=255)]
Row = Annotated[tuple[Tile, ...], Field(min_length=16, max_length=16)]
Grid = Annotated[tuple[Row, ...], Field(min_length=16, max_length=16)]
Reason = Literal["low_confidence", "motion_without_detection", "both"]
RegionState = Literal[
    "recovered", "inconclusive", "budget_skipped", "deadline_skipped", "expired", "error"
]
MAX_JPEG_BYTES = 32 * 1024 * 1024


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False, strict=True)


class FrameKey(Message):
    """Camera IDs include the run namespace. Admission distinguishes ID reuse."""

    version: Literal["v1"] = "v1"
    camera_id: Identifier
    frame_id: Count
    admitted_ns: Count

    def require_same_frame(self, other: "FrameKey") -> None:
        if not isinstance(other, FrameKey) or (
            self.camera_id, self.frame_id, self.admitted_ns
        ) != (other.camera_id, other.frame_id, other.admitted_ns):
            raise ValueError("frame identity mismatch")


class FrameSequence:
    """One owner per run-scoped camera ID, across all replay clips."""

    def __init__(self, camera_id: str):
        self.camera_id = camera_id
        self._next_id = 0

    def issue(self, admitted_ns: int) -> FrameKey:
        key = FrameKey(camera_id=self.camera_id, frame_id=self._next_id,
                       admitted_ns=admitted_ns)
        self._next_id += 1
        return key


class FrameMetadata(FrameKey):
    source_timestamp_ms: Count
    original_size: Size
    preview_size: Size
    ttl_ms: Count
    motion_grid: Grid | None = None

    @model_validator(mode="after")
    def check_sizes(self) -> Self:
        if any(p > o for p, o in zip(self.preview_size, self.original_size)):
            raise ValueError("preview exceeds original")
        return self


class CropRequest(Message):
    frame_id: Count
    roi_id: Identifier
    bbox_norm: Normalized
    reason: Reason
    max_bytes: int = Field(gt=0, le=MAX_JPEG_BYTES)
    ttl_ms: int = Field(gt=0, le=2**63 - 1)


class FrameResponse(FrameKey):
    requests: tuple[CropRequest, ...]

    @model_validator(mode="after")
    def check_requests(self) -> Self:
        if any(r.frame_id != self.frame_id for r in self.requests):
            raise ValueError("request references a different frame")
        if len({r.roi_id for r in self.requests}) != len(self.requests):
            raise ValueError("duplicate ROI")
        return self


class CropUpload(FrameKey):
    roi_id: Identifier
    rect: Rect
    status: Literal["ok", "missing", "expired", "oversized"]
    encoded_size: Size | None = None

    @model_validator(mode="after")
    def check_size(self) -> Self:
        x1, y1, x2, y2 = self.rect
        expected = (x2 - x1, y2 - y1) if self.status == "ok" else None
        if self.encoded_size != expected:
            raise ValueError("encoded size must match native crop or be absent on failure")
        return self

    def check_request(self, frame: FrameMetadata, response: FrameResponse) -> CropRequest:
        frame.require_same_frame(response)
        frame.require_same_frame(self)
        request = next((r for r in response.requests if r.roi_id == self.roi_id), None)
        if request is None:
            raise ValueError("unrequested ROI")
        if self.rect != crop_pixels(request.bbox_norm, frame.original_size):
            raise ValueError("wrong crop rectangle")
        return request


class CropReceipt(FrameKey):
    roi_id: Identifier
    status: Literal["accepted", "duplicate", "unknown", "expired", "oversized",
                    "invalid", "conflict"]

    @property
    def http_status(self) -> int:
        return {"accepted": 200, "duplicate": 200, "unknown": 404, "expired": 410,
                "oversized": 413, "invalid": 422, "conflict": 409}[self.status]


class Detection(Message):
    class_id: Count
    confidence: Unit
    rect: Rect


class RegionOutcome(Message):
    roi_id: Identifier
    reason: Reason
    state: RegionState
    detail: str | None = Field(default=None, max_length=256)

    @property
    def unresolved(self) -> bool:
        return self.state != "recovered"


class FrameResult(FrameKey):
    original_size: Size
    detections: tuple[Detection, ...]
    regions: tuple[RegionOutcome, ...]
    uplink_bytes: Count
    downlink_bytes: Count
    finalized_ns: Count
    deadline_ns: Count
    on_time: bool
    timings_ns: dict[Identifier, Count]

    @model_validator(mode="after")
    def check_result(self) -> Self:
        if min(self.finalized_ns, self.deadline_ns) < self.admitted_ns:
            raise ValueError("timestamps precede admission")
        if self.on_time != (self.finalized_ns <= self.deadline_ns):
            raise ValueError("inconsistent deadline status")
        if len({r.roi_id for r in self.regions}) != len(self.regions):
            raise ValueError("duplicate region outcome")
        for detection in self.detections:
            validate_crop(detection.rect, self.original_size)
        return self
