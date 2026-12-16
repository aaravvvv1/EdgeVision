"""One live transaction. No pixels or model tensors are kept after inference."""

from time import perf_counter_ns

from ..common.accounting import ByteBudget, Deadline
from ..common.contracts import CropRequest, FrameResponse, RegionOutcome
from ..common.geometry import crop_pixels
from .fusion import combine, proposals

# Conservative space for the response envelope, each request, multipart overhead and receipt.
ENVELOPE = 256
CONTROL = 2048


class Transaction:
    def __init__(self, frame, settings, digest, start):
        self.frame, self.settings, self.digest = frame, settings, digest
        self.key = frame.model_dump(include={"camera_id", "frame_id", "admitted_ns"})
        self.clock = Deadline(frame.admitted_ns, settings.deadline_ms)
        self.clock.shorten(frame.ttl_ms)
        self.bytes = ByteBudget(settings.budget)
        self.times = {"admission_to_server_ns": start - frame.admitted_ns}
        self.initial, self.accepted = [], []
        self.crops, self.regions, self.seen = {}, {}, {}
        self.reply = FrameResponse(**self.key, requests=())
        self.closed = None
        self.final = []
        self.timer = None

    def processing_expired(self):
        elapsed = sum(v for k, v in self.times.items() if k.endswith("_detection_ns"))
        return self.frame.policy is not None and elapsed > self.frame.policy.processing_ms * 1e6

    def propose(self, boxes):
        cfg = self.settings
        self.initial = boxes
        self.accepted = [b for b in boxes if b.confidence >= cfg.accept]
        if self.frame.variant != "B2":
            return
        requests = []
        available = self.bytes.remaining - ENVELOPE
        for index, norm in enumerate(proposals(boxes, self.frame.original_size, cfg)):
            roi = f"r{index}"
            region = {"roi_id": roi, "rect": crop_pixels(norm, self.frame.original_size),
                      "reason": "low_confidence", "state": "requested", "detail": None}
            self.regions[roi] = region
            ttl = self.clock.ttl_ms
            if not ttl:
                region["state"] = "deadline_skipped"
            elif available <= CONTROL or len(requests) >= cfg.max_regions:
                region.update(state="budget_skipped", detail="request or byte limit")
            else:
                cap = min(available - CONTROL, cfg.crop_cap)
                requests.append(CropRequest(frame_id=self.frame.frame_id, roi_id=roi,
                                            bbox_norm=norm, reason="low_confidence",
                                            max_bytes=cap, ttl_ms=ttl))
                available -= CONTROL + cap
        self.reply = FrameResponse(**self.key, requests=tuple(requests))

    def close_if_ready(self):
        if self.closed is not None:
            return
        pending = [r for r in self.regions.values() if r["state"] == "requested"]
        if pending and not self.clock.expired:
            return
        for region in pending:
            region.update(state="expired", detail="no timely completion")
        start = perf_counter_ns()
        self.final, self.rejections = combine(self.accepted, self.regions, self.settings)
        self.times["fusion_ns"] = perf_counter_ns() - start
        sources = {b.source for b in self.final}
        for roi, region in self.regions.items():
            if region["state"] == "processed":
                region["state"] = "recovered" if roi in sources else "inconclusive"
                if roi not in sources:
                    region["detail"] = self.rejections.get(roi, "no qualifying unique box")
            RegionOutcome.model_validate({k: v for k, v in region.items() if k != "rect"})
        self.closed = perf_counter_ns()
        if self.timer:
            self.timer.cancel()

    def result(self):
        self.close_if_ready()
        return dict(**self.key, source_timestamp_ms=self.frame.source_timestamp_ms,
                    original_size=self.frame.original_size, preview_size=self.frame.preview_size,
                    variant=self.frame.variant, revision=0, complete=self.closed is not None,
                    processing_expired=self.processing_expired(),
                    deadline_ns=self.clock.expires_ns, finalized_ns=self.closed,
                    on_time=self.closed <= self.clock.expires_ns if self.closed else None,
                    initial=self.initial, detections=self.final, requests=self.reply.requests,
                    fusion_rejections=getattr(self, "rejections", {}),
                    regions=list(self.regions.values()), crops=self.crops, timings_ns=self.times,
                    uplink_bytes=self.bytes.uplink, downlink_bytes=self.bytes.downlink)
