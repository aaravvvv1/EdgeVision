"""Exercise real Streamlit reruns with synthetic HTTP only."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
from edgevision.dashboard import scenarios, session
from edgevision.dashboard.shell import PAGES
from edgevision.dashboard.research import checked
import pytest


def test_navigation(tmp_path,monkeypatch):
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    with scenarios.fixture_server() as port:
        monkeypatch.setattr(session,"PORT",port)
        app = AppTest.from_file(str(Path("src/edgevision/dashboard/app.py").resolve()),default_timeout=30).run()
        for name in PAGES:
            app.segmented_control[0].set_value(name).run()
            assert not app.exception,name
            if name=="Image Analysis":
                assert any(exp.label=="Advanced Settings" for exp in app.expander)
                if any(b.label=="Use sample image" for b in app.button):
                    next(b for b in app.button if b.label=="Use sample image").click().run()
                    for _ in range(2):
                        next(b for b in app.button if b.label=="Analyze Image").click().run()
                        assert not app.exception
                    assert any(x.label=="Inspect a region" for x in app.selectbox)
            if name=="Network Communication" and app.metric:
                assert app.dataframe and any("Transaction playback" in h.proto.body for h in app.get("html"))
                next(b for b in app.selectbox if b.label=="Inspect a message").set_value(1).run()
                assert not app.exception and app.session_state.position==1
            if name=="Research Results":
                app.radio[0].set_value("Phase 5 · Historical").run()
                assert not app.exception
                if Path("runs/phase5/evidence.sha256").exists():
                    assert len(app.metric)==3
                else:
                    assert app.warning


@pytest.mark.parametrize("letter",list("ABCDE"))
def test_lesson_network_view(letter,tmp_path,monkeypatch):
    monkeypatch.setattr(scenarios,"FOLDER",tmp_path)
    with scenarios.fixture_server() as port:
        monkeypatch.setattr(session,"PORT",port)
        record = scenarios.run(letter,port)
        app = AppTest.from_file(str(Path("src/edgevision/dashboard/app.py").resolve()),default_timeout=30).run()
        app.session_state.lesson = record
        app.segmented_control[0].set_value("Network Communication").run()
        assert not app.exception
        assert any("Scripted test card" in warning.value for warning in app.warning)
        assert app.dataframe and app.metric[2].value==f'{record["report"]["total"]:,} B'
        poll = record["poll"]
        unassigned = poll.get("bytes",0) if "frame_id" not in poll else 0
        assert app.metric[3].value==f'{record["historical_bytes"]-unassigned:,} B'
        if letter=="E":
            assert unassigned and any("without a frame grant" in x.value for x in app.caption)


def test_corrupt_table(tmp_path):
    p = tmp_path/"table.csv"
    p.write_text("invalid")
    with pytest.raises(ValueError):
        checked(p,"0"*64)
