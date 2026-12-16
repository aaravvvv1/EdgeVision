"""Application-level replay. Sleep outside the measured localhost call."""

import random
import time

from pydantic import Field

from .contracts import Message


class Profile(Message):
    up_mbps: float = Field(default=0, ge=0, le=10000)
    down_mbps: float = Field(default=0, ge=0, le=10000)
    rtt_ms: float = Field(default=0, ge=0, le=5000)
    jitter_ms: float = Field(default=0, ge=0, le=1000)

    def transfer_ms(self, size, direction):
        speed = self.up_mbps if direction == "up" else self.down_mbps
        return 8 * size / (1000 * speed) if speed else 0.0


class Link:
    """Zero rate setting disables pacing in that direction. One RTT per POST."""

    def __init__(self, profile=None, seed=42, sleep=time.sleep, now=time.perf_counter):
        self.profile = profile or Profile()
        self.random = random.Random(seed)
        self.sleep, self.now = sleep, now
        self.schedule = []
        self.start = now()

    def change_at(self, seconds, profile):
        self.schedule.append((seconds, profile))
        self.schedule.sort(key=lambda pair: pair[0])

    def current(self):
        while self.schedule and self.now() - self.start >= self.schedule[0][0]:
            self.profile = self.schedule.pop(0)[1]
        return self.profile

    def delay(self, direction, size, event, allowance_ms=None):
        p = self.current()
        if direction == "up":
            jitter = self.random.uniform(-p.jitter_ms, p.jitter_ms)
            event["rtt_ms"] = max(0, p.rtt_ms + jitter)
        propagation = event["rtt_ms"] / 2
        transfer = p.transfer_ms(size, direction)
        wait = propagation + transfer
        event[direction + "_profile"] = p.model_dump()
        event[direction + "_transfer_ms"] = transfer
        event[direction + "_propagation_ms"] = propagation
        before = self.now()
        if allowance_ms is not None and wait > allowance_ms:
            event["blocked"] = direction
            raise TimeoutError("emulated link exceeds remaining communication allowance")
        if wait:
            self.sleep(wait / 1000)
        event[direction + "_wait_ms"] = (self.now() - before) * 1000
