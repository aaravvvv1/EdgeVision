"""Historical work has a separate queue, clock, quota and append-only results."""

from collections import OrderedDict
from dataclasses import dataclass
from time import perf_counter_ns

from ..common.contracts import CropRequest, FrameResponse, Identifier, Message, Count
from ..common.network import Profile
from .fusion import combine


class Poll(Message):
    camera_id: Identifier
    link: Profile
    oldest: Count | None = None


@dataclass
class Job:
    tx: object
    row: dict
    expires: int
    attempts: int = 0
    lease_until: int = 0
    grant: FrameResponse | None = None
    processing: bool = False

    @property
    def key(self):
        f = self.tx.frame
        return f.camera_id, f.frame_id, f.admitted_ns, self.row["roi_id"]


class Archive:
    def __init__(self, capacity=32, lifetime_ms=20000, clock=perf_counter_ns):
        self.capacity, self.lifetime_ms, self.clock = capacity, lifetime_ms, clock
        self.jobs = OrderedDict()

    def finish(self, job, status, detail, boxes=()):
        tx, roi = job.tx, job.row["roi_id"]
        self.jobs.pop(job.key, None)
        if status == "processed":
            tx.historical_boxes.extend(b for b in boxes if b.confidence >= tx.settings.accept)
            final, rejected = combine(tx.final + tx.historical_boxes, tx.regions, tx.settings)
            status = "recovered" if any(b.source == roi for b in final) else "inconclusive"
            detail = rejected.get(roi, status)
        else:
            final = tx.history[-1]["detections"] if tx.history else tx.final
        revision = dict(**tx.key, roi_id=roi, source_timestamp_ms=tx.frame.source_timestamp_ms,
                        original_state=job.row["state"], historical=True, status=status,
                        detail=detail, revision=len(tx.history)+1, updated_ns=self.clock(),
                        expires_ns=job.expires, attempts=job.attempts, detections=final,
                        crop_boxes=boxes)
        tx.history.append(revision)
        if hasattr(tx,"retention_status"):
            tx.retention_status[roi] = status
        return revision

    def prune(self, camera_id, oldest):
        """A FIFO cache cannot serve frames before its oldest surviving ID."""
        if oldest is None:
            return
        for job in list(self.jobs.values()):
            if (job.key[0]==camera_id and job.key[1]<oldest and not job.processing
                    and getattr(job.tx,"retention",None)=="full"):
                self.finish(job,"expired","frame evicted")

    def expire(self):
        for job in list(self.jobs.values()):
            if job.processing:
                continue
            if self.clock() >= job.expires:
                self.finish(job, "expired", "historical deadline")
            elif job.attempts >= 2 and self.clock() >= job.lease_until:
                self.finish(job, "expired", "retry limit")

    def enqueue(self, tx):
        self.expire()
        if not tx.frame.policy or not tx.frame.policy.deferred or tx.archived:
            return
        tx.archived = True
        if getattr(tx,"retention",None):
            return  # only a subsequent availability ACK admits managed work
        for row in sorted(tx.regions.values(), key=lambda r: -r["priority"]):
            if row["state"] not in ("expired", "deadline_skipped", "budget_skipped"):
                continue
            job = Job(tx, row, tx.closed+self.lifetime_ms*1_000_000)
            if len(self.jobs) >= self.capacity:
                self.finish(job, "expired", "queue capacity")
            else:
                self.jobs[job.key] = job

    def poll(self, query, busy=False):
        self.expire()
        self.prune(query.camera_id,query.oldest)
        jobs = [j for j in self.jobs.values() if j.key[0] == query.camera_id]
        reply = dict(pending=len(jobs), status="live priority" if busy else "idle")
        if busy:
            return reply
        def order(job):
            if getattr(job.tx,"retention",None):
                return (0,job.row["reason"]=="motion_without_detection",
                        job.expires,int(job.row["roi_id"][1:]))
            return (1,-job.row["priority"])
        for j in sorted(jobs, key=order):
            if j.processing:
                reply["status"] = "leased"
                continue
            if self.clock() < j.lease_until:
                reply["status"] = "leased"
                continue
            ttl = (j.expires-self.clock())//1_000_000
            size = j.row["estimated_jpeg"]
            p = query.link
            projected = p.transfer_ms(size+1024, "up") + p.transfer_ms(2048, "down") + 1.5*p.rtt_ms
            if ttl <= 0 or projected+j.tx.settings.crop_ms >= min(ttl, 2000):
                reply["status"] = "waiting for capacity"
                continue
            j.attempts += 1
            j.lease_until = min(self.clock()+3_000_000_000, j.expires)
            request = CropRequest(frame_id=j.key[1], roi_id=j.key[-1], bbox_norm=j.row["norm"],
                                  reason=j.row["reason"], ttl_ms=ttl, max_bytes=j.tx.settings.crop_cap)
            j.grant = FrameResponse(**j.tx.key, requests=(request,))
            return dict(reply, status="granted", grant=j.grant, frame=j.tx.frame)
        return reply
