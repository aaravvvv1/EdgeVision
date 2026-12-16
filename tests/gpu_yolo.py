"""Explicit opt-in check. Run pytest tests/gpu_yolo.py from the project root."""

from pathlib import Path
import sys

import cv2

from edgevision.common.live import Settings
from edgevision.server.detector import Yolo


def test_gpu_yolo():
    path = Path(sys.prefix) / "Lib/site-packages/ultralytics/assets/bus.jpg"
    image = cv2.imread(str(path))
    assert image is not None
    detector = Yolo(Settings())
    predictions = detector.predict(image, "full")
    assert predictions
    assert detector.info["tensor_device"] == "cuda:0"
    assert detector.info["peak_allocated_bytes"] > 0
