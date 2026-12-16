"""Real HTTP on an ephemeral loopback port with a separate scripted process."""

import os
import socket
import subprocess
import sys
import time

import pytest
import requests

from edgevision.camera.camera import Client
from edgevision.camera.encoding import make_crop, preview
from edgevision.common.contracts import FrameResponse
from edgevision.common.live import LiveFrame
from edgevision.common.multipart import encode_body


@pytest.fixture(scope="module")
def client():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    proc = subprocess.Popen(
        [sys.executable, "-m", "edgevision.server.server", "--port", str(port),
         "--deadline-ms", "2000", "--padding", "0"],
        env=dict(os.environ, PYTHONPATH="src"))
    try:
        for _ in range(150):
            if proc.poll() is not None:
                pytest.fail("server exited")
            try:
                instance = Client(port)
                break
            except requests.ConnectionError:
                time.sleep(.05)
        else:
            pytest.fail("server startup timeout")
        yield instance
    finally:
        proc.terminate()
        proc.wait(timeout=10)


@pytest.mark.parametrize("variant", ["B0", "B1", "B2"])
def test_loop(client, frames, frame, variant):
    report, images = client.run(frames[frame], variant, side=32)
    assert "error" not in report
    result = report["result"]
    assert result["complete"] and result["on_time"]
    assert report["total"] == result["uplink_bytes"] + result["downlink_bytes"]
    assert report["total"] == sum(e["up"]+e["down"] for e in report["events"][:-1])
    if variant == "B2":
        assert "r0" in images
        assert result["detections"][0]["rect"] == [24, 12, 40, 20]
        assert result["regions"][0]["state"] == "recovered"
    else:
        assert not result["requests"]


def post(client, path, meta, image):
    kind, data = encode_body(meta, image)
    return client.http.post(client.base + path, headers={"Content-Type": kind},
                            data=data, timeout=5)


def submit(client, pixels, ttl=1500):
    key = client.sequence.issue(time.perf_counter_ns())
    client.cache.put(key, pixels)
    size, image = preview(pixels, 32, 40)
    meta = LiveFrame(**key.model_dump(), original_size=(64, 32), preview_size=size,
                     source_timestamp_ms=0, ttl_ms=ttl, variant="B2")
    response = post(client, "/frames", meta, image)
    grants = FrameResponse.model_validate_json(response.content)
    return meta, make_crop(client.cache, meta, grants, grants.requests[0], 95)


def test_retries(client, frames, frame):
    meta, (crop, data) = submit(client, frames[frame])
    assert post(client, "/crops", crop.model_copy(update={"roi_id": "other"}), data).status_code == 404
    assert post(client, "/crops", crop.model_copy(update={"camera_id": "other"}), data).status_code == 404
    assert post(client, "/crops", crop, data).json()["status"] == "accepted"
    assert post(client, "/crops", crop, data).json()["status"] == "duplicate"


def test_late(client, frames, frame):
    meta, (crop, data) = submit(client, frames[frame], 300)
    time.sleep(.36)
    assert post(client, "/crops", crop, data).status_code == 410
    url = f"{client.base}/results/{meta.camera_id}/{meta.frame_id}"
    assert client.http.get(url, timeout=5).json()["regions"][0]["state"] == "expired"


@pytest.mark.parametrize("variant", ["P", "A1", "A2", "A3"])
def test_paired_motion(client, frames, frame, variant):
    image = frames[frame].copy()
    start, _ = client.run(image, variant)
    assert start["frame"]["motion_grid"] is None
    image[:12, :12] = 0
    report, _ = client.run(image, variant, 500)
    assert report["frame"]["previous_id"] == start["frame"]["frame_id"]
    assert report["motion_grid_bytes"] > 0
    assert any(r["reason"].startswith("motion") for r in report["result"]["requests"])


def test_bad_http(client):
    url = client.base + "/frames"
    assert client.http.post(url, data=b"bad", timeout=5).status_code == 415
    headers = {"Content-Type": "multipart/form-data; boundary=t"}
    assert client.http.post(url, headers=headers, data=b"bad", timeout=5).status_code == 422
    assert client.http.get(client.base + "/results/missing/1", timeout=5).status_code == 404


def test_rejected_traffic_counted(client):
    def stats():
        return client.http.get(client.base + "/health", timeout=5).json()["post_totals"]

    before = stats()
    bad = client.http.post(client.base + "/frames", timeout=5,
                           files={"metadata": (None, b"{}", "application/json")})
    after = stats()
    assert bad.status_code == 422 and after["errors"] == before["errors"] + 1
    assert after["up"] - before["up"] == len(bad.request.body)
    assert after["down"] - before["down"] == len(bad.content)


def test_missing_original_report(client, frames, frame):
    meta, (crop, _) = submit(client, frames[frame])
    failure = crop.model_copy(update={"status": "missing", "encoded_size": None})
    assert post(client, "/crops", failure, None).status_code == 200
    url = f"{client.base}/results/{meta.camera_id}/{meta.frame_id}"
    record = client.http.get(url, timeout=5).json()
    assert record["regions"][0]["detail"] == "missing"
    assert not record["detections"]


def test_unexpected_rect_and_conflict(client, frames, frame):
    meta, (crop, jpeg) = submit(client, frames[frame])
    bad = crop.model_copy(update={"rect": (0, 0, 32, 16)})
    assert post(client, "/crops", bad, jpeg).status_code == 422
    assert post(client, "/crops", crop, jpeg).status_code == 200
    assert post(client, "/crops", crop, jpeg + b"x").status_code == 409


def test_performance_clock_and_accounting(client, frames, frame):
    report, _ = client.run(frames[frame], "B2")
    times = report["result"]["timings_ns"]
    assert 0 <= times["frame_to_handler_ns"] < report["events"][0]["http_ns"]
    assert 0 <= times["r0_to_handler_ns"] < report["events"][1]["http_ns"]
    assert report["with_inspection"] == report["total"] + report["events"][-1]["down"]
    assert report["total"] <= client.cfg.budget
