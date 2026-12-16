from edgevision.camera.camera import Client
from edgevision.common.live import Policy
from edgevision.common.network import Profile, Link
from test_http import client


def test_deliver(client, frames, frame):
    c = Client(int(client.base.rsplit(":",1)[1]), deliver=True)
    c.link = Link(Profile(rtt_ms=20, up_mbps=2, down_mbps=5))
    report, _ = c.run(frames[frame], "B2")
    assert report["client_timely"] and report["delivered"][0]["source"] == "r0"
    result = report["result"]
    assert report["total"] == result["uplink_bytes"] + result["downlink_bytes"]
    for e in report["events"][:2]:
        assert e["dispatch_ns"]-e["before_upload_ns"] >= 9_000_000
        assert e["received_ns"]-e["dispatch_ns"]-e["http_ns"] >= 9_000_000


def test_late_downlink(client, frames, frame):
    c = Client(int(client.base.rsplit(":",1)[1]), deliver=True)
    c.policy = Policy(deadline_ms=200)
    c.link = Link(Profile(down_mbps=.004))
    report, _ = c.run(frames[frame], "B1")
    assert report["server_timely"] and not report["client_timely"]
    assert report["delivered"] == []


def test_blocked(client, frames, frame):
    c = Client(int(client.base.rsplit(":",1)[1]), deliver=True)
    c.link = Link(Profile(up_mbps=.0001))
    report, _ = c.run(frames[frame], "P")
    assert report["events"][0]["blocked"] == "up"
    assert not report["client_timely"] and report["total"] == 0
    assert report["events"][0]["attempted_bytes"] > 0
