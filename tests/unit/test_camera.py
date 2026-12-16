import cv2
import numpy as np
import pytest

from edgevision.camera.encoding import make_crop, preview, replay
from edgevision.camera.frame_cache import FrameCache


@pytest.mark.parametrize("limits", [{"capacity": 1}, {"max_bytes": 64*32*3}])
def test_fifo(frames, limits):
    cache = FrameCache(clock=lambda: 999, **limits)
    first, second = frames
    cache.put(first, frames[first])
    cache.put(second, frames[second])
    assert cache.used == frames[second].nbytes
    with pytest.raises(KeyError):
        cache.get(first)
    assert np.array_equal(cache.get(second), frames[second])
    with pytest.raises(ValueError):
        cache.get(second.model_copy(update={"admitted_ns": 102}))


def test_exact_and_expired(frames, frame, response):
    now = 999
    cache = FrameCache(clock=lambda: now, ttl_ms=1)
    assert make_crop(cache, frame, response, response.requests[0], 95)[0].status == "missing"
    for key, pixels in frames.items():
        cache.put(key, pixels)
    frames[frame][:] = 0
    _, data = make_crop(cache, frame, response, response.requests[0], 95)
    decoded = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    assert decoded.shape == (16, 32, 3) and decoded[0, 0, 2] > 250
    small = response.requests[0].model_copy(update={"max_bytes": 1})
    limited = response.model_copy(update={"requests": (small,)})
    assert make_crop(cache, frame, limited, small, 95)[0].status == "oversized"
    now += 1_000_000
    assert make_crop(cache, frame, response, response.requests[0], 95)[0].status == "expired"
    assert cache.used == 0


def test_replay(frames, frame, tmp_path):
    path = tmp_path / "sample.png"
    cv2.imwrite(str(path), frames[frame])
    _, image = next(replay(path))
    assert preview(image, 20, 60)[0] == (20, 10)
    assert preview(image, 128, 60)[0] == (64, 32)
    with pytest.raises(ValueError):
        FrameCache(max_bytes=1, clock=lambda: 999).put(frame, image)
    path.write_bytes(b"invalid")
    with pytest.raises(ValueError):
        next(replay(path))


def test_video(tmp_path, frames):
    path = tmp_path / "test.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 2, (64, 32))
    for pixels in frames.values():
        writer.write(pixels)
    writer.release()
    assert len(list(replay(path, 2, fps=100))) == 2
    assert len(list(replay(path, 2, stride=2))) == 1
