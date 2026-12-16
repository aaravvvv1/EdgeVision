"""Run paired blocks with a dedicated loopback process. Never send annotations."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import random
import socket
import subprocess
import sys
import time
import traceback

import cv2
import psutil
import requests

from ..camera.camera import Client
from ..camera.motion import Motion
from ..common.live import Policy, Settings, VARIANTS
from ..common.network import Link, Profile

ROOT = Path("data/raw/mot17")
PROFILES = {"pilot": (2,80,600), "low": (.5,150,300), "mid": (1,80,600),
            "fast": (2,20,600), "high": (5,20,1000)}
MATRIX = ["low","mid","fast","high"]
FROZEN_SPLIT = "30d0b522c87468683658a3d363bc887e81fe3ddfb53e20435ad6d1b7b20d7f69"


def write(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=1), encoding="utf8")
    tmp.replace(path)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def dataset(path):
    data = json.loads(path.read_text())
    seen = set()
    for seq, item in data["sequences"].items():
        source = seq.rsplit("-",1)[0]
        if source in seen or not seq.endswith("-FRCNN"):
            raise ValueError("aliased sequence")
        seen.add(source)
        for prior, block in zip(item["context"],item["blocks"],strict=True):
            if block != list(range(prior+1,prior+1+len(block))):
                raise ValueError("missing context")
    for name, checksum in data["sha256"].items():
        if digest(Path(name)) != checksum:
            raise ValueError(f"input changed {name}")
    return data


def image(seq, n):
    pixels = cv2.imread(str(ROOT/seq/"img1"/f"{n:06d}.jpg"))
    if pixels is None:
        raise ValueError("missing source")
    return pixels


def health(c):
    return c.http.get(c.base+"/health",timeout=5).json()


@contextmanager
def server(cfg, folder):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port = sock.getsockname()[1]
    args = [sys.executable,"-m","edgevision.server.server","--yolo","--port",str(port)]
    for name, value in cfg.items():
        args.extend(["--"+name.replace("_","-"),str(value)])
    start = time.perf_counter()
    proc = subprocess.Popen(args, env=dict(os.environ,PYTHONPATH="src"))
    try:
        while True:
            if proc.poll() is not None or time.perf_counter()-start > 180:
                raise RuntimeError("GPU server failed to start")
            try:
                probe = Client(port, deliver=True)
                break
            except requests.ConnectionError:
                time.sleep(.2)
        assert probe.cfg == Settings(**cfg)
        warm = {"startup_s": time.perf_counter()-start, "info": probe.info, "probes":[]}
        # Same validation-only input even for held-out runs.
        for mode in ("B1","B0","P"):
            report, _ = probe.run(image("MOT17-02-FRCNN",1),mode)
            warm["probes"].append(report)
            if not report["client_timely"]:
                write(folder/f"warm-{proc.pid}.json",warm)
                raise RuntimeError("warm-up failed")
        write(folder/f"warm-{proc.pid}.json",warm)
        print("Ready", proc.pid, "startup", round(warm["startup_s"],2),flush=True)
        yield port, psutil.Process(probe.info["pid"])
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(20)


def setup(port, mode, params, profile, seed, deferred=False, mapping=True):
    c = Client(port, deliver=True)
    up, rtt, deadline = PROFILES[profile]
    c.link = Link(Profile(up_mbps=up,down_mbps=5,rtt_ms=rtt),seed)
    c.policy = Policy(deadline_ms=deadline,communication_ms=deadline,processing_ms=deadline,
                      deferred=deferred,mapping=mapping,budget=60000)
    if mode in c.motion:
        c.motion[mode] = Motion(params["motion"])
    return c


def prime(c, mode, seq, n, fps):
    if mode in c.motion:
        c.motion[mode].observe(c.sequence.issue(time.perf_counter_ns()),
                               round(n*1000/fps),image(seq,n))


def sample(c, proc):
    state = health(c)
    return dict(camera_rss=psutil.Process().memory_info().rss, server_rss=proc.memory_info().rss,
                retained=state["transactions"], pending=state["jobs"], running=state["running"],
                cache_bytes=c.cache.used, cache_count=len(c.cache.entries),
                tensors=state["detector"]["allocated_bytes"],
                peak=state["detector"]["peak_allocated_bytes"])


def plan(args, manifest):
    rng = random.Random(args.seed)
    names = [s for s,item in manifest["sequences"].items() if item["split"] == args.split]
    for index, seq in enumerate(names):
        for block, frames in enumerate(manifest["sequences"][seq]["blocks"][:args.blocks]):
            profile = MATRIX[(index+block)%4] if args.profile == "matrix" else args.profile
            modes = list(args.modes)
            rng.shuffle(modes)
            for mode in modes:
                yield seq, block, profile, mode, frames[:args.limit]


def collect(args):
    manifest = dataset(Path(args.manifest))
    folder = Path("runs") / args.out
    if Path("runs").resolve() not in folder.resolve().parents:
        raise ValueError("results must stay under runs/")
    folder.mkdir(parents=True,exist_ok=True)
    params = json.loads(Path(args.config).read_text())
    config = Settings(**params["settings"]).model_dump()
    if args.split == "held" and (digest(Path(args.manifest)) != FROZEN_SPLIT or
                                 params != json.loads(Path("configs/frozen.json").read_text())):
        raise ValueError("held-out protocol mismatch")
    runs = list(plan(args, manifest))
    revision = subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip()
    snapshot = dict(arguments=vars(args), parameters=params, server=config,
                    profiles=PROFILES, manifest=manifest, order=runs, commit=revision,
                    python=sys.version, packages=subprocess.check_output(
                        [sys.executable,"-m","pip","freeze"],text=True).splitlines())
    path = folder/"snapshot.json"
    if path.exists() and json.loads(path.read_text()) != json.loads(json.dumps(snapshot)):
        raise ValueError("changed experiment, choose another output")
    write(path,snapshot)
    if not runs:
        raise ValueError("empty selection")
    if all((folder/f"{s}-{b}-{m}.json").exists() for s,b,_,m,_ in runs):
        return
    with server(config,folder) as (port,proc):
        for i,(seq,b,p,m,frames) in enumerate(runs):
            file = folder/f"{seq}-{b}-{m}.json"
            if file.exists():
                continue
            c = setup(port,m,params,p,args.seed)
            fps = manifest["sequences"][seq]["fps"]
            prime(c,m,seq,frames[0]-1,fps)
            rows = []
            for n in frames:
                start = time.perf_counter()
                pixels = image(seq,n)
                try:
                    report,_ = c.run(pixels,m,round(n*1000/fps))
                except Exception:
                    report = dict(error=traceback.format_exc(), client_timely=False,
                                  server_timely=False,bytes_complete=False,events=[])
                rows.append(dict(seq=seq,frame=n,profile=p,mode=m,report=report,
                                 resources=sample(c,proc),elapsed=time.perf_counter()-start))
            write(file,rows)
            c.http.close()
            print(i+1,len(runs),file.name,p,sum(r["report"]["client_timely"] for r in rows),
                  "timely",round(sum(r["elapsed"] for r in rows),2),"s",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest",default="data/splits/mot.json")
    parser.add_argument("--out",required=True)
    parser.add_argument("--split",choices=["validation","held"],default="validation")
    parser.add_argument("--config",default="configs/default.json")
    parser.add_argument("--modes",nargs="+",choices=VARIANTS,default=list(VARIANTS))
    parser.add_argument("--profile",choices=[*PROFILES,"matrix"],default="pilot")
    parser.add_argument("--blocks",type=int,choices=range(1,5),default=4)
    parser.add_argument("--limit",type=int,choices=range(1,16),default=15)
    parser.add_argument("--seed",type=int,default=407)
    collect(parser.parse_args())
