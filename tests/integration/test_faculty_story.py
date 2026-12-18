"""Local synthetic transactions for the teaching views."""
from copy import deepcopy
from edgevision.dashboard import scenarios
from edgevision.dashboard.analysis import analyze, comparison
from edgevision.dashboard.conversation import conversation, image_for
from edgevision.dashboard.settings import Options, Profile
from edgevision.dashboard.walkthrough import no_crop


def test_recorded_directions_and_sizes():
    with scenarios.fixture_server() as port:
        samples = analyze(scenarios.scene(),Options(),True,port)
        blocked, = analyze(scenarios.scene(),Options(network=Profile(up_mbps=.001)),port=port)
    for s in samples:
        t = s.report
        rows = conversation(t,[])
        assert [r["sender"] for r in rows]==["Camera","Server"]*(len(rows)//2)
        assert sum(r["body_B"] for r in rows)==t["total"]
        for row in rows:
            image = image_for(s,row,[],{})
            assert (len(image) if image else 0)==row["jpeg_B"]
    assert "never asks" in no_crop(samples[1].report)
    assert "coordinates" in conversation(samples[-1].report,[])[1]["explanation"]
    attempt, = conversation(blocked.report,[])
    assert not attempt["status"] and image_for(blocked,attempt,[],{}) is None
    assert "blocked" in attempt["explanation"]
    changed = deepcopy(samples)
    changed[-1].report["frame"]["policy"]["budget"] += 1
    assert comparison(changed)[-1]["fewer_B_vs_B0_pct"] is None
    samples[-1].report["source_pixels_sha256"] = "different"
    assert comparison(samples)[-1]["fewer_B_vs_B0_pct"] is None


def test_different_links_during_recovery(tmp_path,monkeypatch):
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    with scenarios.fixture_server() as port:
        record = scenarios.run("D",port)
        refused = scenarios.run("B",port)
    rows = conversation(record["report"],[record["poll"]])
    assert rows[0]["link"]["up_mbps"]==.5
    assert rows[-1]["link"]["up_mbps"]==5
    assert rows[-1]["sender"]=="Server" and "recovered" in rows[-1]["explanation"]
    assert sum(r["body_B"] for r in rows if r["scope"]=="historical")==record["historical_bytes"]
    assert "allowance" in no_crop(refused["report"])
    assert len(conversation(refused["report"],[]))==2

def test_tour_reuses_one_comparison_and_one_eviction_record(tmp_path,monkeypatch):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    from edgevision.dashboard import session, tour
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    monkeypatch.setattr(tour,"BUS",tmp_path/"image.jpg")
    from edgevision.camera.encoding import jpeg
    tour.BUS.write_bytes(jpeg(scenarios.scene(),95))
    calls = []
    def measured(*args,**kwargs):
        calls.append(1)
        return analyze(*args,**kwargs)
    monkeypatch.setattr(tour,"analyze",measured)
    with scenarios.fixture_server() as port:
        monkeypatch.setattr(session,"PORT",port)
        app = AppTest.from_file(str(Path("src/edgevision/dashboard/app.py").resolve()),default_timeout=20).run()
        def click(name):
            next(b for b in app.button if b.label==name).click().run()
            assert not app.exception
        click("Start Faculty Demo")
        for i in range(10):
            assert app.session_state.tour==i
            if i==4:
                click("Previous")
                click("Next")
            if i==7:
                saved = app.session_state.tour_D
                assert saved["exact_pixels"] and not saved["original_available"]
            if i==8:
                assert saved==app.session_state.tour_D
            click("Next" if i<9 else "Finish")
        assert calls==[1] and "tour" not in app.session_state


def test_expiry_has_no_fake_crop_or_recovery(tmp_path,monkeypatch):
    from edgevision.dashboard.lessons import story
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    with scenarios.fixture_server() as port:
        e = scenarios.run("E",port)
    early,later,result = story(e)
    assert "expired" in result and not e["retained_before_poll"]
    assert "Earlier pixels" not in [name for name,_ in later]
    assert not any(row["endpoint"]=="/deferred/crops" for row in conversation(e["report"],[e["poll"]]))
