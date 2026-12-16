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
    key = client.sequence.issue(time.monotonic_ns())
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


def test_bad_http(client):
    url = client.base + "/frames"
    assert client.http.post(url, data=b"bad", timeout=5).status_code == 415
    headers = {"Content-Type": "multipart/form-data; boundary=t"}
    assert client.http.post(url, headers=headers, data=b"bad", timeout=5).status_code == 422
    assert client.http.get(client.base + "/results/missing/1", timeout=5).status_code == 404
