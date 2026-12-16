"""Body-byte accounting and absolute monotonic deadlines for one frame."""

from collections.abc import Callable
from dataclasses import dataclass, field
from time import perf_counter_ns
from typing import Literal

NS_PER_MS = 1_000_000


def _count(value: int) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("expected a nonnegative integer")
    return value


@dataclass
class ByteBudget:
    """Check before sending. Always record actual traffic, even on overrun."""

    limit: int
    uplink: int = field(init=False, default=0)
    downlink: int = field(init=False, default=0)
    reserved: int = field(init=False, default=0)

    def __post_init__(self) -> None:
        _count(self.limit)

    @property
    def total(self) -> int:
        return self.uplink + self.downlink

    @property
    def remaining(self) -> int:
        return self.limit - self.total - self.reserved

    def reserve(self, amount: int) -> None:
        if _count(amount) > self.remaining:
            raise ValueError("insufficient byte budget")
        self.reserved += amount

    def release(self, amount: int) -> None:
        if _count(amount) > self.reserved:
            raise ValueError("cannot release more than reserved")
        self.reserved -= amount

    def record(self, direction: Literal["up", "down"], body: bytes,
               *, reservation: int = 0) -> None:
        if not isinstance(body, bytes) or direction not in ("up", "down"):
            raise ValueError("expected serialized bytes and direction up or down")
        self.release(reservation)
        if direction == "up":
            self.uplink += len(body)
        else:
            self.downlink += len(body)


class Deadline:
    """One shared host clock. Once shortened, expiry can never move later."""

    def __init__(self, admitted_ns: int, duration_ms: int,
                 clock: Callable[[], int] = perf_counter_ns):
        self.clock = clock
        self.admitted_ns = _count(admitted_ns)
        self.expires_ns = self.admitted_ns + _count(duration_ms) * NS_PER_MS
        self._now()

    def _now(self) -> int:
        now = _count(self.clock())
        if now < self.admitted_ns:
            raise ValueError("admission is in the future")
        return now

    def shorten(self, ttl_ms: int) -> None:
        candidate = self._now() + _count(ttl_ms) * NS_PER_MS
        self.expires_ns = min(self.expires_ns, candidate)

    @property
    def remaining_ns(self) -> int:
        return max(0, self.expires_ns - self._now())

    @property
    def ttl_ms(self) -> int:
        return self.remaining_ns // NS_PER_MS

    @property
    def expired(self) -> bool:
        return self.remaining_ns == 0
