"""Half-open rectangles. Sizes are always (width, height)."""

from math import ceil, floor
from typing import Annotated

from pydantic import AfterValidator, Field, TypeAdapter

Side = Annotated[int, Field(strict=True, gt=0, le=8192)]
Size = tuple[Side, Side]
Pixel = Annotated[int, Field(strict=True, ge=0, le=8192)]
Coord = Annotated[float, Field(strict=True, allow_inf_nan=False, ge=-65536, le=65536)]
Unit = Annotated[float, Field(strict=True, allow_inf_nan=False, ge=0, le=1)]


def _ordered(box: tuple) -> tuple:
    x1, y1, x2, y2 = box
    if x1 >= x2 or y1 >= y2:
        raise ValueError("rectangle must have positive area")
    return box


Box = Annotated[tuple[Coord, Coord, Coord, Coord], AfterValidator(_ordered)]
Normalized = Annotated[tuple[Unit, Unit, Unit, Unit], AfterValidator(_ordered)]
Rect = Annotated[tuple[Pixel, Pixel, Pixel, Pixel], AfterValidator(_ordered)]

_size = TypeAdapter(Size)
_box = TypeAdapter(Box)
_norm = TypeAdapter(Normalized)
_rect = TypeAdapter(Rect)


def validate_crop(rect: Rect, original: Size) -> Rect:
    rect = _rect.validate_python(rect)
    w, h = _size.validate_python(original)
    if rect[2] > w or rect[3] > h:
        raise ValueError("crop exceeds original frame")
    return rect


def clip(box: Box, size: Size) -> Box:
    x1, y1, x2, y2 = _box.validate_python(box)
    w, h = _size.validate_python(size)
    return _ordered((max(0, x1), max(0, y1), min(w, x2), min(h, y2)))


def normalize(box: Box, size: Size) -> Normalized:
    x1, y1, x2, y2 = clip(box, size)
    w, h = size
    return x1 / w, y1 / h, x2 / w, y2 / h


def _scaled(box: Normalized, size: Size) -> Box:
    w, h = _size.validate_python(size)
    x1, y1, x2, y2 = _norm.validate_python(box)
    return x1 * w, y1 * h, x2 * w, y2 * h


def resize_box(box: Box, source: Size, target: Size) -> Box:
    """Map between preview and original, in either direction."""
    return _scaled(normalize(box, source), target)


def crop_pixels(box: Normalized, original: Size) -> Rect:
    # Remove floating-point noise at integer boundaries before rounding out.
    left, top, right, bottom = _scaled(box, original)
    x1, y1 = floor(round(left, 10)), floor(round(top, 10))
    x2, y2 = ceil(round(right, 10)), ceil(round(bottom, 10))
    return validate_crop((x1, y1, x2, y2), original)


def undo_letterbox(box: Box, content: Rect, source: Size) -> Box:
    """content is the exact resized image rectangle inside the padded input."""
    left, top, right, bottom = _rect.validate_python(content)
    x1, y1, x2, y2 = _box.validate_python(box)
    local = (x1 - left, y1 - top, x2 - left, y2 - top)
    return resize_box(local, (right - left, bottom - top), source)


def crop_to_original(box: Box, crop: Rect, original: Size) -> Box:
    left, top, right, bottom = validate_crop(crop, original)
    x1, y1, x2, y2 = clip(box, (right - left, bottom - top))
    return x1 + left, y1 + top, x2 + left, y2 + top


def iou(first: Box, second: Box) -> float:
    x1, y1, x2, y2 = _box.validate_python(first)
    a, b, c, d = _box.validate_python(second)
    width = max(0, min(x2, c) - max(x1, a))
    height = max(0, min(y2, d) - max(y1, b))
    overlap = width * height
    union = (x2 - x1) * (y2 - y1) + (c - a) * (d - b) - overlap
    if union <= 0:
        raise ValueError("rectangle area too small to represent")
    return overlap / union
