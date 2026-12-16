"""Greedy admission with an explicit cap and deterministic tie breaks."""

from math import ceil
from ..common.geometry import crop_pixels
from .fusion import area

ENVELOPE = 256
CONTROL = 2048  # 1 KiB upward multipart, 1 KiB downward grant + receipt


def schedule(candidates, size, variant, cfg, link, remaining, ttl, communication, processing):
    rows = []
    for i, c in enumerate(candidates):
        rect = crop_pixels(c.norm, size)
        estimate = ceil(area(rect) * cfg.bytes_per_pixel) + cfg.jpeg_intercept
        value = cfg.confidence_weight*c.uncertainty + cfg.motion_weight*c.motion
        priority = value * (1.25 if c.reason == "both" else 1) / (estimate + CONTROL)
        rows.append(dict(roi_id=f"r{i}", rect=rect, norm=c.norm, reason=c.reason,
                         uncertainty=c.uncertainty, motion=c.motion, priority=priority,
                         estimated_jpeg=estimate, state="requested", detail=None))
    if variant == "P":
        rows.sort(key=lambda r: -r["priority"])
    adaptive = variant in ("P", "A1", "A2")
    available = remaining - ENVELOPE
    network = link.transfer_ms(ENVELOPE, "down") + link.rtt_ms/2
    count = 0
    for row in rows:
        estimate = row["estimated_jpeg"]
        cap = min(available-CONTROL, cfg.crop_cap)
        if adaptive:
            cap = min(cap, 2*estimate)
        cost = (link.transfer_ms(estimate+1024, "up")
                + link.transfer_ms(1024, "down") + link.rtt_ms)
        row["estimated_network_ms"] = cost
        predicted = network + cost + (count+1)*cfg.crop_ms
        if count >= cfg.max_regions:
            row.update(state="budget_skipped", detail="request limit")
        elif cap < (estimate if adaptive else 1):
            row.update(state="budget_skipped", detail="insufficient byte allowance")
        elif ttl <= 0 or (adaptive and (predicted >= ttl or network+cost > communication
                                        or (count+1)*cfg.crop_ms > processing)):
            row.update(state="deadline_skipped", detail="estimated time exceeds allowance")
        else:
            row.update(cap=cap, selection="priority" if variant == "P" else "FIFO")
            count += 1
            available -= cap + CONTROL
            network += cost
    return rows
