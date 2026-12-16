from time import perf_counter_ns

from edgevision.common.live import Box, LiveFrame, Settings
from edgevision.server.ledger import CONTROL, ENVELOPE, Transaction


def transaction(budget=600000):
    now = perf_counter_ns()
    frame = LiveFrame(camera_id="synthetic", frame_id=1, admitted_ns=now,
                      source_timestamp_ms=0, original_size=(64, 64), preview_size=(32, 32),
                      ttl_ms=1000, variant="B2")
    tx = Transaction(frame, Settings(budget=budget), b"digest", now)
    tx.bytes.record("up", b"x"*300)
    tx.propose([Box(class_id=1, label="object", source="preview", rect=(1, 1, 40, 40),
                    confidence=.3)])
    return tx


def test_budget():
    tx = transaction(300 + ENVELOPE + CONTROL)
    assert not tx.reply.requests and tx.result()["regions"][0]["state"] == "budget_skipped"
    exact = transaction(300 + ENVELOPE + CONTROL + 500)
    assert exact.reply.requests[0].max_bytes == 500


def test_inconclusive_and_frozen():
    tx = transaction()
    tx.regions["r0"]["state"] = "processed"
    result = tx.result()
    assert result["regions"][0]["state"] == "inconclusive"
    assert result["complete"] and result == tx.result()


def test_duplicate_suppressed_is_inconclusive():
    tx = transaction()
    preview = tx.initial[0].model_copy(update={"confidence": .9})
    tx.accepted = [preview, preview.model_copy(update={"source": "r0", "confidence": .7})]
    tx.regions["r0"]["state"] = "processed"
    result = tx.result()
    assert result["detections"] == [preview]
    assert result["regions"][0]["state"] == "inconclusive"
