import pytest

from edgevision.common.geometry import (
    clip, crop_pixels, crop_to_original, iou, normalize, resize_box,
    undo_letterbox, validate_crop,
)


def test_preview_round_trip_and_crop_offset():
    box = (256, 90, 352, 234)
    original = (1920, 1080)
    preview = (640, 360)
    rect = crop_pixels(normalize(box, preview), original)
    assert rect == (768, 270, 1056, 702)
    assert resize_box(rect, original, preview) == pytest.approx(box)
    assert crop_to_original((-1, 1, 999, 5), rect, original) == (768, 271, 1056, 275)


def test_letterbox_and_outward_rounding():
    content = (0, 140, 640, 500)
    assert undo_letterbox((10, 100, 20, 160), content, (1280, 720)) == (20, 0, 40, 40)
    assert crop_pixels((0.11, 0.17, 0.52, 0.91), (10, 10)) == (1, 1, 6, 10)
    assert clip((-1, -2, 30, 40), (10, 10)) == (0, 0, 10, 10)
    with pytest.raises(ValueError):
        undo_letterbox((0, 10, 5, 20), content, (1280, 720))


@pytest.mark.parametrize("box", [(0, 0, 0, 1), (0, 1, 2, 0), (-3, 0, -1, 1),
                                 (0, 0, float("inf"), 1), (0, 0, 1, float("nan")),
                                 (False, 1, 2, 3), (1, 2, 3)])
def test_bad_box(box):
    with pytest.raises(ValueError):
        clip(box, (10, 10))


@pytest.mark.parametrize("rect", [(-1, 0, 1, 1), (0, 0, 11, 1), (0, 0, 1.5, 1)])
def test_invalid_native_rect(rect):
    with pytest.raises(ValueError):
        validate_crop(rect, (10, 10))


def test_iou():
    base = (0, 0, 2, 2)
    assert iou(base, base) == 1
    assert iou(base, (2, 0, 4, 2)) == 0
    assert iou(base, (1, 1, 3, 3)) == pytest.approx(1 / 7)
