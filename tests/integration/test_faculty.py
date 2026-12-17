"""Synthetic guided scenarios and a bounded many-frame pressure check."""

from edgevision.camera.camera import Client
from edgevision.camera.deferred import HistoryClient
from edgevision.common.live import Policy
from edgevision.dashboard import scenarios


def test_lessons(tmp_path,monkeypatch):
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    with scenarios.fixture_server() as port:
        records = [scenarios.run(k,port) for k in scenarios.LESSONS]
    assert all(r["immutable"] and r["synthetic"] for r in records)
    assert records[0]["report"]["result"]["regions"][0]["state"]=="recovered"
    assert records[1]["report"]["result"]["regions"][0]["detail"]=="insufficient byte allowance"
    for r in records[2:4]:
        assert r["before"]["pending"]==["r0"]
        assert r["report"]["result"]["regions"][0]["state"]=="deadline_skipped"
        assert r["poll"]["status"]=="recovered" and r["history"]["revisions"][0]["revision"]==1
    assert not records[3]["original_available"]
    assert records[4]["history"]["availability"]["r0"]=="expired"


def test_bounded_pressure(frames,frame):
    with scenarios.fixture_server() as port:
        c = Client(port,deliver=True)
        c.history = HistoryClient(c,mode="region",region_bytes=32768,budget=1_000_000)
        c.policy = Policy(deferred=True,budget=2200)
        for i in range(120):
            t,_ = c.run(frames[frame],"P",i)
            assert t["client_timely"]
            assert c.history.store.used<=32768 and len(c.history.store.items)<=32
        health = c.http.get(c.base+"/health",timeout=5).json()
        assert health["transactions"]==64 and health["jobs"]<=32
        assert c.history.poll(live_pending=True)["bytes"]==0


def test_dashboard(tmp_path,monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    app = AppTest.from_file("../../src/edgevision/dashboard/app.py",default_timeout=20).run()
    assert not app.exception
    app.segmented_control[0].set_value("Faculty demo").run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception and len(app.metric)==4
    assert "Retained pixels" in [m.label for m in app.metric]
