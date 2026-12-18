"""Cross-check projected HTTP messages with real local exchanges."""
import pytest
from edgevision.dashboard import scenarios
from edgevision.dashboard.analysis import analyze, csv_bytes
from edgevision.dashboard.protocol import messages, totals, flat
from edgevision.dashboard.settings import PRESETS, Options, Profile


def test_network():
    with scenarios.fixture_server() as port:
        s, = analyze(scenarios.scene(),Options(),port=port)
    t = s.report
    rows = messages(t)
    assert [r["sender"] for r in rows]==["Camera","Server"]*3
    assert [r["method"] for r in rows]==["POST"]*4+["GET"]*2
    assert all(r["status"]==200 for r in rows)
    assert rows[0]["metadata"]["frame_id"]==0
    assert rows[1]["metadata"][0]["requests"][0]["roi_id"]=="r0"
    assert rows[2]["body_B"]==sum(rows[2][k] for k in ("jpeg_B","framing_B","metadata_B"))
    assert totals(rows)["live_B"]==t["total"]
    assert totals(rows)["upload_B"]==t["uplink"]
    assert sum(r["body_B"] for r in rows)==t["with_inspection"]
    assert b"/crops" in csv_bytes(flat(rows))
    assert len(PRESETS)==4 and PRESETS["Very Slow Network"]==(.5,5.,150)


def test_blocked():
    with scenarios.fixture_server() as port:
        s, = analyze(scenarios.scene(),Options(network=Profile(up_mbps=.001)),port=port)
    rows = messages(s.report)
    assert len(rows)==1 and rows[0]["status"] is None
    assert totals(rows)["live_B"]==0 and rows[0]["offered_B"]>0


def test_history_messages(tmp_path,monkeypatch):
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    with scenarios.fixture_server() as port:
        record = scenarios.run("D",port)
    t = record["report"]
    rows = messages(t,[record["poll"]],record["diagnostics"])
    assert totals(rows)["historical_B"]==record["historical_bytes"]
    assert record["exact_pixels"] and not record["original_available"]
    assert any(r["endpoint"]=="/deferred/crops" and r["jpeg_B"]>0 for r in rows)
    assert any(r["endpoint"].startswith("/history/") for r in rows)

def test_cross_camera_poll_excluded():
    from edgevision.dashboard.protocol import exchanges
    key = dict(camera_id="cam-a",frame_id=3,admitted_ns=1000)
    t = dict(frame=key,events=[])
    poll = dict(key,events=[dict(path="/deferred/poll")])
    assert exchanges(t,[poll])==poll["events"]
    for change in (dict(camera_id="cam-b"),dict(frame_id=4),dict(admitted_ns=1001)):
        assert not exchanges(t,[dict(poll,**change)])
