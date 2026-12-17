"""Bounded post-live instructions. All timestamps share one local monotonic clock."""
from typing import Literal
from pydantic import Field, model_validator

from .contracts import FrameKey, Message, Count, Identifier
from .geometry import Rect


class Inquiry(FrameKey):
    oldest: Count


class Instruction(Message):
    roi_id: Identifier
    rect: Rect


class Plan(FrameKey):
    mode: Literal["full","region"]
    expires_ns: Count
    regions: tuple[Instruction,...] = Field(max_length=3)

    @model_validator(mode="after")
    def unique(self):
        if len({r.roi_id for r in self.regions}) != len(self.regions):
            raise ValueError("duplicate region")
        return self


class Availability(FrameKey):
    available: tuple[Identifier,...] = Field(max_length=3)
    expires_ns: Count
