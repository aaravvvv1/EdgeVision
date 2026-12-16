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


def area(rect):
    x, y, right, bottom = rect
    return (right-x) * (bottom-y)


def intersection_over_smaller(a, b):
    width = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    height = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return width * height / min(area(a), area(b))


def combine(boxes, regions, cfg):
    """Quarantine truncated fragments before NMS, even if their score is higher."""
    initial = [b for b in boxes if b.source in ("preview", "full")]
    eligible, rejected = list(initial), {}
    for box in boxes:
        if box.source not in regions:
            continue
        crop = regions[box.source]["rect"]
        w, h = crop[2]-crop[0], crop[3]-crop[1]
        truncated = any(abs(a-b) <= size*cfg.edge_margin
                        for a, b, size in zip(box.rect, crop, (w, h, w, h)))
        for old in initial:
            if (old.class_id == box.class_id and truncated
                    and area(box.rect) <= cfg.fragment_ratio * area(old.rect)
                    and intersection_over_smaller(box.rect, old.rect) >= cfg.containment):
                rejected[box.source] = "contained same-class crop-edge fragment"
                break
            if old.class_id != box.class_id and iou(box.rect, old.rect) >= cfg.containment:
                rejected[box.source] = "conflicting class at same location"
                break
        else:
            eligible.append(box)
    return fuse(eligible, cfg.iou), rejected
