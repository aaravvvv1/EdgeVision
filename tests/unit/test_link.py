import pytest
from edgevision.common.network import Profile, Link


def test_link():
    times = [0.]
    link = Link(Profile(up_mbps=1, down_mbps=2, rtt_ms=80),
                sleep=lambda s: times.append(times[-1]+s), now=lambda: times[-1])
    e = {}
    link.change_at(.15, Profile(up_mbps=.5))
    link.delay("up", 10000, e)
    link.delay("down", 10000, e)
    assert times[-1] == pytest.approx(.20)
    assert link.current().up_mbps == .5
    with pytest.raises(TimeoutError):
        link.delay("up", 50000, {}, 100)


def test_jitter():
    p = Profile(rtt_ms=150, jitter_ms=10)
    a, b = {}, {}
    for event in (a, b):
        Link(p, sleep=lambda s: None).delay("up", 0, event)
    assert 140 <= a["rtt_ms"] == b["rtt_ms"] <= 160
