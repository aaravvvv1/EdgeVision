"""Prepare short offers. Only acknowledged, available work can occupy the queue."""
from ..common.retention import Instruction, Plan
from .deferred import Job

ELIGIBLE = {"budget_skipped","deadline_skipped","expired"}


def offer(archive, tx, inquiry):
    tx.frame.require_same_frame(inquiry)
    if not tx.closed or not getattr(tx,"retention",None) or not tx.frame.policy.deferred:
        raise ValueError("no closed retention-enabled frame")
    if inquiry.oldest>inquiry.frame_id+1:
        raise ValueError("invalid FIFO watermark")
    if hasattr(tx,"offer"):
        raise ValueError("duplicate retention query")
    archive.expire()
    archive.prune(inquiry.camera_id,inquiry.oldest)
    expires = tx.closed + archive.lifetime_ms*1_000_000
    if expires <= archive.clock():
        raise ValueError("late retention query")
    # Detector-order confidence candidates first, then motion. Within each
    # trigger use the original proposal ID rather than cost-ranked order.
    rows = sorted((r for r in tx.regions.values() if r["state"] in ELIGIBLE),
                  key=lambda r:(r["reason"]=="motion_without_detection",int(r["roi_id"][1:])))
    regions = tuple(Instruction(roi_id=r["roi_id"],rect=r["rect"]) for r in rows[:3])
    tx.offer = Plan(**tx.key,mode=tx.retention,expires_ns=expires,regions=regions)
    tx.retention_status = {r["roi_id"]: "not selected" for r in rows}
    for r in regions:
        tx.retention_status[r.roi_id] = "offered"
    return tx.offer


def acknowledge(archive, tx, reply):
    tx.frame.require_same_frame(reply)
    plan = getattr(tx,"offer",None)
    if not plan or getattr(tx,"acknowledged",False):
        raise ValueError("unknown or duplicate acknowledgement")
    offered = {r.roi_id for r in plan.regions}
    if not set(reply.available)<=offered or len(set(reply.available))!=len(reply.available):
        raise ValueError("invalid availability")
    archive.expire()
    if not archive.clock()<reply.expires_ns<=plan.expires_ns:
        raise ValueError("invalid retention lifetime")
    tx.acknowledged = True
    queued = []
    for item in plan.regions:
        roi = item.roi_id
        if roi not in reply.available:
            status = "unavailable"
        elif len(archive.jobs)>=archive.capacity:
            status = "queue capacity"
        else:
            job = Job(tx,tx.regions[roi],reply.expires_ns)
            archive.jobs[job.key] = job
            queued.append(roi)
            status = "pending"
        tx.retention_status[roi] = status
    return dict(queued=queued,status="acknowledged")
