"""Offline adapters. Only the YOLO adapter loads GPU libraries."""

from hashlib import sha256
import math
import os
from pathlib import Path
from time import perf_counter_ns

import numpy as np

from ..common.live import Box

CHECKSUM = "0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1"


class Scripted:
    info = {"model": "scripted", "device": "cpu"}

    def predict(self, image, source):
        h, w = image.shape[:2]
        rect = (w//4, h//4, max(1, 3*w//4), max(1, 3*h//4))
        return [Box(label="fixture", source=source, class_id=0, rect=rect,
                    confidence=0.25 if source == "preview" else 0.90)]


class Yolo:
    """One fixed, checksum-verified model shared across variants and crops."""

    def __init__(self, settings):
        weights = Path("models/yolo11n.pt")
        if not weights.is_file() or sha256(weights.read_bytes()).hexdigest() != CHECKSUM:
            raise ValueError("missing or mismatched YOLO11n weights, see README")
        os.environ.update(YOLO_OFFLINE="true", YOLO_AUTOINSTALL="false",
                          YOLO_CONFIG_DIR=str(Path("runs/config").resolve()))
        import torch
        import ultralytics

        if not torch.cuda.is_available():
            raise RuntimeError("CUDA unavailable, run scripts/check_cuda.py")
        ultralytics.settings.update({"sync": False})
        self.torch = torch
        self.cfg = settings
        self.model = ultralytics.YOLO(str(weights), task="detect")
        self.model.to("cuda:0")
        self.info = dict(model=weights.name, sha256=CHECKSUM, device=torch.cuda.get_device_name(0),
                         torch=str(torch.__version__), ultralytics=ultralytics.__version__, imgsz=640)
        start = perf_counter_ns()
        self.predict(np.zeros((640, 640, 3), np.uint8), "warmup")
        # Exercise postprocessing on a synthetic input before timed requests.
        import torchvision
        torchvision.ops.nms(torch.tensor([[0.,0.,2.,2.]],device="cuda"),
                            torch.tensor([.9],device="cuda"), .5)
        probe = np.random.default_rng(3).integers(0,256,(360,640,3),dtype=np.uint8)
        self.model.predict(source=probe, imgsz=640, device=0, verbose=False,
                           conf=.0001, iou=settings.iou, max_det=100, save=False)
        torch.cuda.synchronize()
        self.info["warmup_ns"] = perf_counter_ns() - start
        torch.cuda.reset_peak_memory_stats()

    def predict(self, image, source):
        torch = self.torch
        with torch.inference_mode():
            result = self.model.predict(source=image, imgsz=640, device=0, verbose=False,
                                        conf=self.cfg.candidate, iou=self.cfg.iou,
                                        max_det=100, save=False)[0]
        torch.cuda.synchronize()
        if not result.boxes.data.is_cuda:
            raise RuntimeError("detector returned non-CUDA tensors")
        self.info.update(tensor_device=str(result.boxes.data.device),
                         allocated_bytes=torch.cuda.memory_allocated(),
                         peak_allocated_bytes=torch.cuda.max_memory_allocated())
        boxes = []
        h, w = image.shape[:2]
        for x, y, right, bottom, score, cls in result.boxes.data.tolist():
            left, top = max(0, math.floor(x)), max(0, math.floor(y))
            right, bottom = min(w, math.ceil(right)), min(h, math.ceil(bottom))
            if left < right and top < bottom:
                boxes.append(Box(label=result.names[int(cls)], source=source, class_id=int(cls),
                                 rect=(left, top, right, bottom), confidence=score))
        return boxes
