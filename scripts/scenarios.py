"""Synthetic communication fixtures only. Use demo.py --scenarios."""

import json
from pathlib import Path
import sys
from time import sleep

import numpy as np
from edgevision.camera.camera import Client, save_run
from edgevision.camera.frame_cache import FrameCache
from edgevision.common.live import Policy
from edgevision.common.network import Profile


def main(port):
    camera = Client(port)
    still = np.zeros((240,320,3),np.uint8)
    moved = still.copy()
    moved[20:75,20:75] = (70,160,255)

    def run(image,variant,ms):
        report, pixels = camera.run(image,variant,ms)
        report["synthetic"] = True
        folder = save_run(image,report,pixels)
        print(folder, report["result"]["inspection"])
        return report["result"]

    assert run(still,"B2",0)["requests"]
    run(still,"A1",500)
    assert run(moved,"A1",1000)["requests"][0]["reason"] == "motion_without_detection"
    camera.policy = Policy(budget=5000,deferred=True,deadline_ms=1000)
    camera.link.profile = Profile(up_mbps=.5,down_mbps=1,rtt_ms=80)
    live = run(moved,"P",1500)
    assert live["inspection"]["budget_skipped"]
    camera.link.profile = Profile(up_mbps=5,down_mbps=5,rtt_ms=20)
    root = Path("runs") / camera.sequence.camera_id
    for i in range(4):
        rev = camera.history.poll()
        (root / f"history-{i}.json").write_text(json.dumps(rev,indent=2))
        print(rev["status"], rev["bytes"])
        if i == 0:
            assert rev["revision"] == 1
        if not rev["pending"]:
            break
    saved = camera.http.get(f"{camera.base}/results/{camera.sequence.camera_id}/3",timeout=5)
    assert saved.json() == live
    camera.cache = FrameCache(ttl_ms=200)
    run(moved,"P",2000)
    sleep(.25)
    expiry = camera.history.poll()
    (root/"expiry.json").write_text(json.dumps(expiry,indent=2))
    assert expiry["status"] == "expired" and expiry["detail"] == "original expired"
    print(expiry["detail"], "live unchanged")


if __name__ == "__main__":
    main(int(sys.argv[1]))
