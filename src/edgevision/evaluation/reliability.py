"""Independent map, contention, continuous replay and history probes."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import time

import requests

from .runner import (dataset, digest, FROZEN_SPLIT, image, prime, server, setup, sample,
                     write, health, Profile, Link)


FOLDER = Path("runs/reliability")
HORIZON = 10


def gpu_mib():
    output = subprocess.check_output(["nvidia-smi","--query-gpu=memory.used",
                                     "--format=csv,noheader,nounits"],text=True)
    return int(output.strip().splitlines()[0])


def burst(port, proc, cfg, seq, item, enabled):
    c = setup(port,"P",cfg,"mid",407,deferred=enabled)
    first = item["blocks"][0][0]
    fps = item["fps"]
    prime(c,"P",seq,first-1,fps)
    live = []
    start = time.perf_counter()
    for i,n in enumerate(item["blocks"][0][:12]):
        pixels = image(seq,n)
        time.sleep(max(0,start+i*.5-time.perf_counter()))
        t,_ = c.run(pixels,"P",round(n*1000/fps))
        live.append(dict(seq=seq,frame=n,mode="P",profile="mid",report=t,
                         resources=sample(c,proc)))
    horizon_ns = live[-1]["report"]["frame"]["admitted_ns"]+HORIZON*10**9
    c.link = Link(Profile(up_mbps=5,down_mbps=5,rtt_ms=20))
    polls, histories = [], {}
    if enabled:
        for _ in range(65):
            if time.perf_counter_ns() >= horizon_ns:
                break
            p = c.history.poll()
            p["receipt_ns"] = time.perf_counter_ns()
            polls.append(p)
            if "revision" not in p:
                break
        time.sleep(max(0,(horizon_ns-time.perf_counter_ns())/1e9))
        for r in live:
            t = r["report"]
            if not t.get("result"):
                continue
            f = t["frame"]
            path = f'/{f["camera_id"]}/{f["frame_id"]}'
            def get(route):
                resp = c.http.get(c.base+route+path,timeout=5)
                resp.raise_for_status()
                return resp.json()
            if get("/results") != t["result"]:
                raise AssertionError("historical revision changed live output")
            histories[str(f["frame_id"])] = get("/history")
    return dict(live=live,polls=polls,histories=histories,horizon_ns=horizon_ns,
                enabled=enabled,seq=seq)


def stress(port, proc, cfg):
    """Poll for same camera work from a second session during live GPU handling."""
    seq = "MOT17-02-FRCNN"
    c = setup(port,"P",cfg,"fast",407,deferred=True)
    rows = []
    competing = requests.Session()
    competing.trust_env = False
    with ThreadPoolExecutor(1) as pool:
        for i in range(72):
            if i%15==0:
                prime(c,"P",seq,1,30)
            frame = i%15+2
            pixels = image(seq,frame)
            start = time.perf_counter_ns()
            future = pool.submit(c.run,pixels,"P",round(frame*1000/30))
            probe = None
            # Give the upload time to arrive. The probe simulates an independent
            # misbehaving poller. It never sends pixels or starts historical GPU work.
            if i%3 == 1:
                time.sleep(.08)
                for _ in range(40):
                    if future.done():
                        break
                    state = competing.get(c.base+"/health",timeout=5).json()
                    if state["live_pending"]:
                        p = competing.post(c.base+"/deferred/poll",timeout=5,json={
                            "camera_id":c.sequence.camera_id,"link":c.link.profile.model_dump()})
                        probe = dict(answer=p.json(),bytes=len(p.request.body)+len(p.content))
                        break
                    time.sleep(.004)
            t,_ = future.result()
            resources = sample(c,proc)
            if i%12==0 or i==71:
                resources["gpu_mib"] = gpu_mib()
            rows.append(dict(index=i,start_ns=start,resources=resources,probe=probe,report=t))
    return rows


def maps(port, cfg):
    rows = []
    for seq in ("MOT17-02-FRCNN","MOT17-10-FRCNN"):
        for enabled in ([True,False] if "02" in seq else [False,True]):
            c = setup(port,"P",cfg,"fast",407,mapping=enabled)
            prime(c,"P",seq,1,30)
            for n in range(2,8):
                pixels = image(seq,n)
                start = time.perf_counter_ns()
                t,_ = c.run(pixels,"P",round(n*1000/30))
                rows.append(dict(seq=seq,n=n,mapping=enabled,report=t,
                                 wall_ms=(time.perf_counter_ns()-start)/1e6))
    return rows


def main():
    FOLDER.mkdir(exist_ok=True)
    path = Path("data/splits/mot.json")
    assert digest(path)==FROZEN_SPLIT
    manifest = dataset(path)
    cfg = json.loads(Path("configs/frozen.json").read_text())
    snapshot = dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                    config=cfg,manifest=manifest,seed=407,horizon_s=HORIZON)
    lock = FOLDER/"snapshot.json"
    if lock.exists() and json.loads(lock.read_text())!=snapshot:
        raise ValueError("snapshot mismatch")
    write(lock,snapshot)
    with server(cfg["settings"],FOLDER) as (port,proc):
        for name in ("stress","maps"):
            dest = FOLDER/(name+".json")
            if not dest.exists():
                if name=="stress":
                    data = stress(port,proc,cfg)
                else:
                    data = maps(port,cfg)
                write(dest,data)
                print(name,len(data),flush=True)
        # Allow previous jobs to expire so the held bursts start with an empty queue.
        for i,(seq,item) in enumerate(manifest["sequences"].items()):
            if item["split"]!="held":
                continue
            for enabled in ([False,True] if i%2==0 else [True,False]):
                dest = FOLDER/f"{seq}-{int(enabled)}.json"
                if dest.exists():
                    continue
                c = setup(port,"P",cfg,"mid",407)
                while health(c)["jobs"]:
                    time.sleep(.25)
                data = burst(port,proc,cfg,seq,item,enabled)
                write(dest,data)
                print(seq,enabled,len(data["polls"]),flush=True)


if __name__ == "__main__":
    main()
