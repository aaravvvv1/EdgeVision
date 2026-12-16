import subprocess
import sys
from time import monotonic_ns

import pytest

from edgevision.common.accounting import ByteBudget, Deadline


def test_reserve_release_retry_and_overrun():
    budget = ByteBudget(10)
    budget.reserve(7)
    with pytest.raises(ValueError):
        budget.reserve(4)
    budget.record("up", b"abc")
    budget.record("down", b"error", reservation=7)
    assert budget.remaining == 2
    budget.record("up", b"abc")
    assert (budget.total, budget.remaining, budget.uplink) == (11, -1, 6)


def test_deadline_never_restarts():
    now = 0
    deadline = Deadline(0, 300, lambda: now)
    now = 100_000_000
    deadline.shorten(500)
    assert deadline.ttl_ms == 200
    deadline.shorten(20)
    now = 119_999_999
    assert deadline.remaining_ns == 1 and deadline.ttl_ms == 0
    now += 1
    assert deadline.expired
    now += 1
    assert deadline.remaining_ns == 0


@pytest.mark.parametrize("bad", [-1, True, 0.5, "0", None])
def test_invalid_quantities(bad):
    with pytest.raises(ValueError):
        ByteBudget(bad)
    with pytest.raises(ValueError):
        Deadline(0, bad)


def test_bad_events():
    budget = ByteBudget(0)
    for direction, data in [("side", b""), ("up", "abc")]:
        with pytest.raises(ValueError):
            budget.record(direction, data)
    with pytest.raises(ValueError):
        budget.release(1)
    with pytest.raises(ValueError):
        Deadline(10, 5, lambda: 9)
    assert Deadline(0, 0, lambda: 0).expired


def test_clock_is_comparable_across_local_processes():
    before = monotonic_ns()
    child = subprocess.check_output(
        [sys.executable, "-c", "import time; print(time.monotonic_ns())"]
    )
    assert before <= int(child) <= monotonic_ns()
