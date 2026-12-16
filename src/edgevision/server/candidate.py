"""Propose uncertain boxes and connected components of unexplained motion."""

from dataclasses import dataclass
import cv2
import numpy as np

from ..common.geometry import normalize, iou
from .fusion import area


@dataclass
class Candidate:
    norm: tuple
    reason: str
    uncertainty: float = 0.
    motion: float = 0.


def generate(boxes, size, grid, variant, cfg):
    out = []
    if variant in ("B0", "B1"):
        return out

    def add(rect, reason, u=0., m=0.):
        x, y, r, b = rect
        dx, dy = cfg.padding*(r-x), cfg.padding*(b-y)
        norm = max(0., x-dx), max(0., y-dy), min(1., r+dx), min(1., b+dy)
        if reason.startswith("motion") and not cfg.min_area <= area(norm) <= cfg.max_area:
            return
        for old in out:
            if iou(old.norm, norm) >= cfg.iou:
                union = tuple(fn(a, b) for fn, a, b in zip((min,min,max,max), old.norm, norm))
                if area(union) <= cfg.max_area:
                    old.norm = union
                if old.reason != reason:
                    old.reason = "both"
                old.uncertainty = max(old.uncertainty, u)
                old.motion = max(old.motion, m)
                return
        out.append(Candidate(norm, reason, u, m))

    if variant != "A1":
        for box in boxes:
            if cfg.candidate <= box.confidence < cfg.accept:
                add(normalize(box.rect, size), "low_confidence", 1-box.confidence)
    if grid is None or variant == "B2":
        return out
    # Rasterize the union so overlapping accepted boxes never count coverage twice.
    covered = np.zeros((256, 256), np.uint8)
    for box in boxes:
        if box.confidence >= cfg.accept:
            x, y, r, b = (round(v*256) for v in normalize(box.rect, size))
            covered[y:b, x:r] = 1
    fractions = covered.reshape(16,16,16,16).mean(axis=(1,3))
    scores = np.asarray(grid)
    active = (scores >= cfg.active_tile) & (fractions <= cfg.explained)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(active.astype(np.uint8))
    for label in range(1, count):
        x, y, w, h, _ = map(int, stats[label])
        strength = float(scores[labels == label].mean()/255)
        add((x/16,y/16,(x+w)/16,(y+h)/16), "motion_without_detection", m=strength)
    return out
