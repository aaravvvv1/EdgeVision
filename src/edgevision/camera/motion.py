"""Per-stream temporal evidence. No object model runs on the camera."""

import cv2
import numpy as np


class Motion:
    def __init__(self, threshold=24):
        if not 1 <= threshold <= 255:
            raise ValueError("invalid pixel threshold")
        self.threshold = threshold
        self.previous = None

    def observe(self, key, timestamp_ms, image):
        small = cv2.resize(image, (256, 256), interpolation=cv2.INTER_AREA)
        gray = cv2.GaussianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), (5, 5), 0)
        old = self.previous
        self.previous = (key, timestamp_ms, gray, image.shape)
        if old is None:
            return None, None
        prior, stamp, last, shape = old
        if (key.camera_id != prior.camera_id or key.admitted_ns <= prior.admitted_ns
                or stamp >= timestamp_ms or shape != image.shape):
            return None, None
        # Remove uniform brightness changes before measuring local differences.
        delta = gray.astype(np.int16) - last
        mask = (np.abs(delta - np.median(delta)) >= self.threshold).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        occupancy = mask.reshape(16, 16, 16, 16).mean(axis=(1, 3))
        grid = np.rint(255 * occupancy).astype(int).tolist()
        return tuple(map(tuple, grid)), prior.frame_id
