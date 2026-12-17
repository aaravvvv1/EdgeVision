import time
import pytest

from edgevision.camera.camera import Client
from edgevision.camera.deferred import HistoryClient
from edgevision.camera.frame_cache import FrameCache
from edgevision.common.live import Policy
from edgevision.common.network import Link,Profile
from test_http import client


def managed(client,mode,ttl=18000):
    c = Client(int(client.base.rsplit(":",1)[1]),cache=FrameCache(capacity=1),deliver=True)
    c.history = HistoryClient(c,mode=mode,ttl_ms=ttl)
    c.policy = Policy(deferred=True,budget=2200)
    return c


@pytest.mark.parametrize("mode",["full","region"])
def test_ack_eviction(client,frames,frame,mode):
    c = managed(client,mode)
    log,_ = c.run(frames[frame],"P")
    key = {k:log["frame"][k] for k in ["camera_id","frame_id","admitted_ns"]}
    info = log["retention"]
    assert info["queued"]==["r0"]
    assert info["bytes"]==sum(e["up"]+e["down"] for e in info["events"])
    ack = dict(**key,available=["r0"],expires_ns=info["expires_ns"])
    assert c.http.post(c.base+"/deferred/availability",json=ack,timeout=3).status_code==422
    c.cache.put(c.sequence.issue(time.perf_counter_ns()),frames[frame].copy())
    c.link = Link(Profile(up_mbps=5,down_mbps=5,rtt_ms=20))
    assert c.history.poll(live_pending=True)["bytes"]==0
    event = c.history.poll()
    assert event["status"]==("recovered" if mode=="region" else "idle")
    assert c.history.budget.total==event["bytes"]+info["bytes"]
    assert c.history.poll()["pending"]==0
    path = f"/{c.sequence.camera_id}/0"
    assert c.http.get(c.base+"/results"+path,timeout=3).json()==log["result"]
    hist = c.http.get(c.base+"/history"+path,timeout=3).json()
    assert [r["revision"] for r in hist["revisions"]]==[1]
    assert hist["availability"]["r0"]==("recovered" if mode=="region" else "expired")
    assert c.history.store.used==0


def test_expired_is_pruned(client,frames,frame):
    c = managed(client,"region",150)
    log,_ = c.run(frames[frame],"P")
    assert log["retention"]["queued"]
    time.sleep(.17)
    assert c.history.poll()["pending"]==0 and c.history.store.used==0


def test_control_budget(client,frames,frame):
    c = managed(client,"region")
    c.history = HistoryClient(c,mode="region",budget=500)
    t,_ = c.run(frames[frame],"P")
    assert t["client_timely"] and t["retention"]["bytes"]==0
    assert t["retention"]["status"]=="deferred budget exhausted"
