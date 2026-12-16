import pytest
from edgevision.common.live import Box, Settings
from edgevision.server.fusion import combine


@pytest.mark.parametrize("rect,category,expected", [
    ((40, 80, 50, 100), 0, 1),   # same-class truncated fragment
    ((40, 80, 50, 95), 0, 2),    # interior nested object
    ((40, 80, 50, 100), 1, 2),   # smaller different class
    ((0, 0, 99, 100), 1, 1),     # conflicting labels on near-identical boxes
    ((80, 80, 120, 100), 0, 2),  # crop boundary, low containment
])
def test_containment(rect, category, expected):
    old = Box(label="person", source="preview", class_id=0, confidence=.8, rect=(0, 0, 100, 100))
    new = Box(label="candidate", source="r0", class_id=category, confidence=.95, rect=rect)
    kept, reasons = combine([old, new], {"r0": {"rect": (0, 0, 120, 100)}}, Settings())
    assert len(kept) == expected and old in kept
    assert bool(reasons) == (expected == 1)
