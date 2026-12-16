"""Loopback-specific request and detection fields."""

from typing import Literal
from pydantic import Field, model_validator

from .contracts import Detection, FrameMetadata, Identifier, Message, Unit
from .network import Profile


class Policy(Message):
    link: Profile = Profile()
    deadline_ms: int = Field(default=5000, ge=1, le=60000)
    communication_ms: int = Field(default=5000, gt=0, le=60000)
    processing_ms: int = Field(default=5000, gt=0, le=60000)
    budget: int = Field(default=600000, gt=0, le=64 << 20)
    mapping: bool = True
    deferred: bool = False


VARIANTS = ("B0", "B1", "B2", "P", "A1", "A2", "A3")


class LiveFrame(FrameMetadata):
    previous_id: int | None = Field(default=None, ge=0)
    policy: Policy | None = None
    variant: Literal["B0", "B1", "B2", "P", "A1", "A2", "A3"]

    @model_validator(mode="after")
    def check_full(self):
        if self.variant == "B0" and self.original_size != self.preview_size:
            raise ValueError("B0 requires the original dimensions")
        if (self.previous_id is None) != (self.motion_grid is None):
            raise ValueError("motion requires a paired identity")
        if self.previous_id is not None and self.previous_id >= self.frame_id:
            raise ValueError("invalid prior ID")
        if self.motion_grid is not None and self.variant.startswith("B"):
            raise ValueError("motion is outside B0-B2")
        return self


class Box(Detection):
    label: str = Field(min_length=1, max_length=80)
    source: Identifier


class Settings(Message):
    candidate: Unit = 0.10
    accept: Unit = 0.50
    iou: float = Field(default=0.50, gt=0, le=1)
    padding: Unit = 0.15
    containment: Unit = 0.85
    fragment_ratio: Unit = 0.35
    edge_margin: Unit = 0.03
    active_tile: int = Field(default=40, ge=1, le=255)
    explained: Unit = 0.5
    min_area: Unit = 0.001
    max_area: Unit = 0.65
    confidence_weight: float = Field(default=1., ge=0, le=10)
    motion_weight: float = Field(default=1., ge=0, le=10)
    bytes_per_pixel: float = Field(default=.55, gt=0, le=10)
    jpeg_intercept: int = Field(default=800, ge=0, le=1000000)
    crop_ms: float = Field(default=40., gt=0, le=5000)
    max_regions: int = Field(default=4, ge=1, le=12)
    crop_cap: int = Field(default=100_000, ge=1, le=32 << 20)
    budget: int = Field(default=600_000, gt=0)
    deadline_ms: int = Field(default=5000, gt=0, le=60000)

    @model_validator(mode="after")
    def thresholds(self):
        if self.min_area > self.max_area:
            raise ValueError("invalid area interval")
        if self.candidate >= self.accept:
            raise ValueError("candidate must be lower than acceptance")
        return self
