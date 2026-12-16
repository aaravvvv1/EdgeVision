from time import perf_counter_ns
from edgevision.common.live import LiveFrame, Policy, Settings
from edgevision.common.network import Profile
from edgevision.server.ledger import Transaction
from edgevision.server.deferred import Archive, Poll


def test_bounded_queue():
    now = perf_counter_ns()
    queue = Archive(1, clock=lambda: now)
    frame = LiveFrame(camera_id="cam", frame_id=1, admitted_ns=now, original_size=(10,10),
                      preview_size=(5,5), ttl_ms=5000, source_timestamp_ms=0, variant="P",
                      policy=Policy(deferred=True))
    tx = Transaction(frame, Settings(), b"", now)
    tx.closed = now
    for n in range(2):
        tx.regions[str(n)] = dict(roi_id=str(n), priority=1, state="expired",estimated_jpeg=800,
                                  reason="low_confidence",norm=(0.,0.,1.,1.))
    queue.enqueue(tx)
    queue.enqueue(tx)
    assert len(queue.jobs)==1 and len(tx.history)==1
    q = Poll(camera_id="cam", link=Profile())
    assert queue.poll(q, True)["status"] == "live priority"
    assert queue.poll(q)["status"] == "granted"
    assert queue.poll(q)["status"] == "leased"
    now += 21_000_000_000
    assert queue.poll(q)["pending"] == 0
    assert tx.history[-1]["detail"] == "historical deadline"


def test_idle_poll_never_borrows_live_budget():
    from edgevision.camera.deferred import HistoryClient
    from edgevision.common.network import Link
    from types import SimpleNamespace
    client = SimpleNamespace(link=Link(),sequence=SimpleNamespace(camera_id="test"))
    limited = HistoryClient(client,budget=100)
    assert limited.poll()["status"] == "deferred budget exhausted"
    assert limited.budget.total == 0
