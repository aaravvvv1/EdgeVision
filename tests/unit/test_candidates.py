import numpy as np
from edgevision.server.candidate import generate
from edgevision.common.live import Settings, Box


def test_motion_only_and_dual():
    grid = np.zeros((16,16))
    grid[1:3,2:4] = 255
    cfg = Settings(padding=0.)
    assert generate([], (160,160), grid, "P", cfg)[0].norm == (.125,.0625,.25,.1875)
    box = Box(class_id=1, confidence=.4, rect=(20,10,40,30), label="x", source="preview")
    both = generate([box], (160,160), grid, "P", cfg)
    assert len(both) == 1 and both[0].reason == "both"
    accepted = box.model_copy(update={"confidence":.6})
    assert not generate([accepted], (160,160), grid, "P", cfg)
    assert not generate([], (160,160), grid, "B2", cfg)
    assert not generate([box], (160,160), None, "A1", cfg)
    assert not generate([], (160,160), grid + 255, "P", cfg)
    grid[9,9] = 100
    assert len(generate([], (160,160), grid, "A1", cfg)) == 2
