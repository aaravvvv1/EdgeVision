"""Bounded engineering replay of public validation frames. No accuracy scoring."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import time

import psutil
import requests

from edgevision.camera.deferred import HistoryClient
from edgevision.camera.frame_cache import FrameCache
from edgevision.common.network import Profile
from edgevision.evaluation.runner import health, image, prime, sample, setup
from edgevision.followup.trials import FRAME


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    target = Path("runs/phase6") / f"soak-{time.time_ns()}.jsonl"
    target.parent.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path("configs/frozen.json").read_text())
    seq = "MOT17-02-FRCNN"
    camera = setup(args.port, "P", cfg, "fast", 607, deferred=True)
    camera.cache = FrameCache(capacity=1, max_bytes=FRAME)
    camera.history = HistoryClient(camera, mode="region", region_bytes=7*FRAME, budget=12_000_000)
    server = psutil.Process(camera.info["pid"])
    print(target, server.pid, flush=True)
    start = time.monotonic()
    with target.open("x") as stream, ThreadPoolExecutor(1) as pool, requests.Session() as probe:
        probe.trust_env = False
        for i in range(1800):
            n = 2 + i % 15
            if n == 2:
                prime(camera, "P", seq, 1, 30)
            up, rtt = [(2, 20), (1, 80), (.5, 150), (5, 20)][(i//5) % 4]
            camera.link.profile = Profile(up_mbps=up, down_mbps=5, rtt_ms=rtt)
            task = pool.submit(camera.run, image(seq, n), "P", round(n*1000/30))
            contention = {}
            if i % 8 == 1:
                time.sleep(.08)
                for _ in range(35):
                    if task.done():
                        break
                    if probe.get(camera.base+"/health", timeout=5).json()["live_pending"]:
                        reply = probe.post(camera.base+"/deferred/poll", timeout=5, json={
                            "camera_id": camera.sequence.camera_id, "link": camera.link.profile.model_dump()})
                        contention = dict(answer=reply.json(), code=reply.status_code,
                                          size=len(reply.request.body)+len(reply.content))
                        break
                    time.sleep(.005)
            report, _ = task.result()
            poll = {}
            if i % 4 == 3:
                camera.link.profile = Profile(up_mbps=5, down_mbps=5, rtt_ms=20)
                poll = camera.history.poll()
            resources = sample(camera, server)
            regions = camera.history.store.used
            assert resources["pending"] <= 32 and resources["retained"] <= 64
            assert regions + camera.cache.used <= 8*FRAME
            elapsed = time.monotonic() - start
            row = dict(elapsed=elapsed, source=n, report=report, contention=contention,
                       poll=poll, resources=resources, region_bytes=regions,
                       history_bytes=camera.history.budget.total)
            print(json.dumps(row, separators=(",", ":")), file=stream, flush=True)
            if i % 100 == 0 or elapsed >= 600:
                print(i+1, round(elapsed, 2), flush=True)
            if elapsed >= 600:
                break
    print(health(camera))
    camera.http.close()


if __name__ == "__main__":
    main()
