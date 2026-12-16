"""One live transaction. No pixels or model tensors are kept after inference."""

from time import perf_counter_ns

from ..common.accounting import ByteBudget, Deadline
from ..common.contracts import CropRequest, FrameResponse, RegionOutcome
from ..common.live import Policy
from ..common.inspection import summarize
from .fusion import combine
from .scheduler import schedule, ENVELOPE, CONTROL
from .candidate import generate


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
        self.archive = None
        self.archived = False
        self.history, self.historical_boxes = [], []

    def processing_expired(self):
        elapsed = sum(v for k, v in self.times.items() if k.endswith("_detection_ns"))
        return self.frame.policy is not None and elapsed > self.frame.policy.processing_ms * 1e6

    def propose(self, boxes):
        cfg = self.settings
        self.initial = boxes
        self.accepted = [b for b in boxes if b.confidence >= cfg.accept]
        f = self.frame
        policy = f.policy or Policy()
        candidates = generate(boxes, f.original_size, f.motion_grid, f.variant, cfg)
        requests = []
        link = policy.link
        comm = policy.communication_ms - link.transfer_ms(self.bytes.uplink, "up") - link.rtt_ms/2
        processing = policy.processing_ms - self.times.get("initial_detection_ns", 0)/1e6
        rows = schedule(candidates, f.original_size, f.variant, cfg, link, self.bytes.remaining,
                        self.clock.ttl_ms, comm, processing)
        for row in rows:
            roi = row["roi_id"]
            row.update(**self.key, source_timestamp_ms=f.source_timestamp_ms,
                       proposed_ns=perf_counter_ns(), crop_exchange_bytes=0)
            self.regions[roi] = row
            if row["state"] == "requested":
                requests.append(CropRequest(frame_id=f.frame_id, roi_id=roi,
                                            bbox_norm=row["norm"], reason=row["reason"],
                                            max_bytes=row["cap"], ttl_ms=max(1,self.clock.ttl_ms)))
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
            region["finished_ns"] = perf_counter_ns()
            RegionOutcome.model_validate({k: region[k] for k in RegionOutcome.model_fields})
        self.closed = perf_counter_ns()
        if self.archive:
            self.archive.enqueue(self)
        if self.timer:
            self.timer.cancel()

    def result(self):
        self.close_if_ready()
        return dict(**self.key, source_timestamp_ms=self.frame.source_timestamp_ms,
                    original_size=self.frame.original_size, preview_size=self.frame.preview_size,
                    variant=self.frame.variant, revision=0, complete=self.closed is not None,
                    processing_expired=self.processing_expired(),
                    deadline_ns=self.clock.expires_ns, finalized_ns=self.closed,
                    on_time=(self.closed <= self.clock.expires_ns and
                             "initial_timeout_ns" not in self.times and
                             not self.processing_expired()) if self.closed else None,
                    initial=self.initial, detections=self.final, requests=self.reply.requests,
                    fusion_rejections=getattr(self, "rejections", {}),
                    inspection=summarize(self.regions.values()),
                    regions=list(self.regions.values()), crops=self.crops, timings_ns=self.times,
                    uplink_bytes=self.bytes.uplink, downlink_bytes=self.bytes.downlink)
