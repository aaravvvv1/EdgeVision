"""Release regressions use a scripted local server and synthetic pixels."""
import asyncio
from pathlib import Path
import socket

from fastapi import HTTPException
import pytest

from edgevision.camera.camera import Client
from edgevision.common.live import Policy
from edgevision.dashboard import scenarios
from edgevision.server.server import read_control


def test_wrong_diagnostic_identity_cannot_confirm_delivery(monkeypatch, frames, frame):
    with scenarios.fixture_server() as port:
        camera = Client(port, deliver=True)
        camera.policy = Policy(deferred=True)
        original = camera.http.request

        def switched(method, url, **kwargs):
            response = original(method, url, **kwargs)
            if "/results/" in url:
                data = response.json()
                data["admitted_ns"] += 1
                response.json = lambda: data
            return response

        monkeypatch.setattr(camera.http, "request", switched)
        report, _ = camera.run(frames[frame], "P")
        assert report["inspection_error"] == "mismatched diagnostic frame"
        assert not report["client_timely"] and not report["server_timely"]
        assert "result" not in report and not report["inspection"]["layers"]
        camera.http.close()


@pytest.mark.parametrize("timeout, expected", [(True, 408), (False, 413)])
def test_control_body_rejection(timeout, expected):
    class Body:
        async def stream(self):
            yield b"123"
            if timeout:
                raise TimeoutError
            yield b"456"

    with pytest.raises(HTTPException) as error:
        asyncio.run(read_control(Body(), 5))
    assert error.value.status_code == expected


def test_scenario_a_saves_transmitted_jpegs(tmp_path, monkeypatch):
    monkeypatch.setattr(scenarios, "FOLDER", tmp_path)
    with scenarios.fixture_server() as port:
        report = scenarios.run("A", port)["report"]
    for event in report["events"][:2]:
        path = tmp_path / f"{report['frame']['camera_id']}-{event.get('roi_id','preview')}.jpg"
        assert path.stat().st_size == event["jpeg"] > 0


def test_offline_dashboard_disables_replay(monkeypatch, tmp_path):
    from streamlit.testing.v1 import AppTest
    from edgevision.dashboard import session
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 0))
        monkeypatch.setattr(session, "PORT", reserved.getsockname()[1])
        path = Path("src/edgevision/dashboard/app.py").resolve()
        monkeypatch.chdir(tmp_path)
        app = AppTest.from_file(str(path), default_timeout=20).run()
        assert not app.exception
        assert any("unavailable" in warning.value for warning in app.warning)
        assert next(button for button in app.button if button.label == "Start").disabled


def test_history_timeout_has_specific_revision(monkeypatch, frames, frame):
    original = scenarios.Scripted.predict

    def timeout_on_crop(detector, image, source):
        if source == "r0":
            raise TimeoutError
        return original(detector, image, source)

    monkeypatch.setattr(scenarios.Scripted, "predict", timeout_on_crop)
    with scenarios.fixture_server() as port:
        camera = Client(port, deliver=True)
        camera.policy = Policy(deferred=True, budget=2200)
        report, _ = camera.run(frames[frame], "P")
        revision = camera.history.poll()
        assert revision["status"] == "expired"
        assert revision["detail"] == "historical inference timed out"
        assert revision["revision"] == 1 and not revision["detections"]
        url = f"{camera.base}/results/{camera.sequence.camera_id}/0"
        assert camera.http.get(url, timeout=3).json() == report["result"]
        camera.http.close()
