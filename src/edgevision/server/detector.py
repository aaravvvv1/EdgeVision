"""The scripted detector provides a deterministic offline test target."""

from ..common.live import Box


class Scripted:
    info = {"model": "scripted", "device": "cpu"}

    def predict(self, image, source):
        h, w = image.shape[:2]
        rect = (w//4, h//4, max(1, 3*w//4), max(1, 3*h//4))
        return [Box(label="fixture", source=source, class_id=0, rect=rect,
                    confidence=0.25 if source == "preview" else 0.90)]
