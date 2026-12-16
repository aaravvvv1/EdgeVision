import numpy as np
import pytest
from edgevision.camera.motion import Motion
from edgevision.common.contracts import FrameSequence


@pytest.mark.parametrize("change", ["still", "lighting", "noise", "object", "shake"])
def test_temporal(change):
    seq = FrameSequence("sample")
    motion = Motion()
    image = np.zeros((256, 256, 3), np.uint8)
    image[64:128, 64:128] = 150
    assert motion.observe(seq.issue(1), 0, image) == (None, None)
    new = image.copy()
    if change == "lighting":
        new += 40
    if change == "noise":
        new += np.random.default_rng(7).integers(0, 10, image.shape, np.uint8)
    if change == "object":
        new[160:200, 50:100] = 255
    if change == "shake":
        new = np.roll(image, 12, axis=0)
    grid, prev = motion.observe(seq.issue(2), 500, new)
    assert prev == 0 and np.shape(grid) == (16, 16)
    assert bool(np.max(grid)) == (change in ("object", "shake"))
    assert motion.observe(seq.issue(3), 0, new) == (None, None)
