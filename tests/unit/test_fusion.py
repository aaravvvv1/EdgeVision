from edgevision.common.live import Box, Settings
from edgevision.server.fusion import fuse, proposals, restore


def sample(score, category=0, source="preview"):
    return Box(label="test", class_id=category, rect=(0, 0, 10, 10),
               confidence=score, source=source)


def test_candidates():
    cfg = Settings()
    assert not proposals([sample(.09), sample(.5)], (20, 20), cfg)
    assert proposals([sample(.1), sample(.4)], (20, 20), cfg) == [(0, 0, .575, .575)]


def test_sources_and_classes():
    first = sample(.6)
    second = sample(.8, source="r1")
    third = sample(.7, category=1)
    assert fuse([first, second, third], .5) == [second, third]
    assert restore([second], (10, 10), (100, 100), (30, 20, 40, 30))[0].rect == (30, 20, 40, 30)
