"""Synthetic, repeated, independent test of pacing, including a profile change."""
import json
from pathlib import Path
import statistics
import time

from edgevision.common.network import Link, Profile


def main():
    rows = []
    for trial in range(12):
        link = Link(Profile(up_mbps=1, down_mbps=5, rtt_ms=20))
        link.change_at(.032, Profile(up_mbps=2, down_mbps=4, rtt_ms=40))
        for i in range(4):
            event = dict(trial=trial, index=i)
            # 2 kB at 1 or 2 Mbps plus one half RTT. 500 B return.
            expected = (26, 10.8) if not i else (28, 21)
            for direction, size, ms in zip(("up","down"), (2000,500), expected):
                start = time.perf_counter_ns()
                link.delay(direction, size, event)
                measured = (time.perf_counter_ns()-start)/1e6
                event[direction+"_error"] = measured-ms
            rows.append(event)
    Path("runs/pacing.json").write_text(json.dumps(rows, indent=2))
    errors = [row[d+"_error"] for row in rows for d in ("up","down")]
    print(len(errors), min(errors), statistics.median(errors), max(errors))
    assert all(-1 <= e <= 15 for e in errors)


if __name__ == "__main__":
    main()
