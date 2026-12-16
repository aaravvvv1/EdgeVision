"""Single-camera FIFO. The byte limit counts retained pixel arrays."""

from collections import OrderedDict
from time import perf_counter_ns

import numpy as np

from ..common.contracts import FrameKey


class FrameCache:
    def __init__(self, capacity=8, max_bytes=128 << 20, ttl_ms=15000, clock=perf_counter_ns):
        if any(type(n) is not int or n <= 0 for n in (capacity, max_bytes, ttl_ms)):
            raise ValueError("cache limits must be positive integers")
        self.capacity, self.max_bytes = capacity, max_bytes
        self.ttl_ns = ttl_ms * 1_000_000
        self.clock = clock
        self.entries = OrderedDict()
        self.used = 0

    def _drop(self, index):
        _, pixels = self.entries.pop(index)
        self.used -= pixels.nbytes

    def purge(self):
        now = self.clock()
        for index, (key, _) in list(self.entries.items()):
            if now >= key.admitted_ns + self.ttl_ns:
                self._drop(index)

    def put(self, key: FrameKey, pixels: np.ndarray):
        self.purge()
        index = (key.camera_id, key.frame_id)
        if index in self.entries or not 0 <= self.clock() - key.admitted_ns < self.ttl_ns:
            raise ValueError("duplicate or stale frame")
        if pixels.dtype != np.uint8 or pixels.ndim != 3 or pixels.shape[2] != 3:
            raise ValueError("expected BGR pixels")
        if not 0 < pixels.nbytes <= self.max_bytes:
            raise ValueError("frame cannot fit cache")
        while len(self.entries) >= self.capacity or self.used + pixels.nbytes > self.max_bytes:
            self._drop(next(iter(self.entries)))
        original = pixels.copy()
        original.flags.writeable = False
        self.entries[index] = key, original
        self.used += original.nbytes

    def get(self, key: FrameKey) -> np.ndarray:
        self.purge()
        if self.clock() >= key.admitted_ns + self.ttl_ns:
            raise TimeoutError("expired frame")
        stored, pixels = self.entries[key.camera_id, key.frame_id]
        stored.require_same_frame(key)
        return pixels
