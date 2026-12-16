import pytest
from edgevision.camera.camera import Client
from edgevision.common.live import Policy
from test_http import client


@pytest.mark.parametrize("evict", [True,False])
def test_history(client, frame, frames, evict):
    c = Client(int(client.base.rsplit(":",1)[1]))
    c.policy = Policy(deferred=True,budget=2200)
    report, _ = c.run(frames[frame],"P")
    live = report["result"]
    assert live["regions"][0]["state"]=="budget_skipped"
    if evict:
        c.cache._drop((live["camera_id"],live["frame_id"]))
    assert c.history.poll(live_pending=True)["bytes"]==0
    rev = c.history.poll()
    assert rev["revision"] == 1
    assert rev["status"] == ("expired" if evict else "recovered")
    assert rev["bytes"] == sum(e["up"]+e["down"] for e in rev["events"])
    assert rev["bytes"] == c.history.budget.total
    assert c.history.poll()["pending"]==0
    url = f"{c.base}/results/{live['camera_id']}/{live['frame_id']}"
    assert c.http.get(url,timeout=3).json() == live
    saved = c.http.get(url.replace("/results/", "/history/"),timeout=3).json()
    assert len(saved["revisions"]) == 1 and not saved["pending"]
    assert saved["revisions"][0]["source_timestamp_ms"] == live["source_timestamp_ms"]
