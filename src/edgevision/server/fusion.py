"""Common coordinate space and deterministic same-class suppression."""

from ..common.geometry import crop_pixels, crop_to_original, iou, normalize


def restore(boxes, size, original, crop=None):
    restored = []
    for box in boxes:
        if crop is None:
            rect = crop_pixels(normalize(box.rect, size), original)
        else:
            rect = tuple(map(int, crop_to_original(box.rect, crop, original)))
        restored.append(box.model_copy(update={"rect": rect}))
    return restored


def fuse(boxes, threshold):
    kept = []
    for box in sorted(boxes, key=lambda b: -b.confidence):
        if not any(box.class_id == other.class_id and iou(box.rect, other.rect) >= threshold
                   for other in kept):
            kept.append(box)
    return kept


def proposals(boxes, size, settings):
    """Pad uncertain boxes. Avoid requesting the same pixels for multiple classes."""
    selected = []
    for box in boxes:
        if not settings.candidate <= box.confidence < settings.accept:
            continue
        x, y, right, bottom = box.rect
        dx = (right - x) * settings.padding
        dy = (bottom - y) * settings.padding
        rect = normalize((x-dx, y-dy, right+dx, bottom+dy), size)
        if all(iou(rect, old) < settings.iou for old in selected):
            selected.append(rect)
    return selected
