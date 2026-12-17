"""Repeat the predeclared bursts. Never overwrite a completed recording."""
import argparse
import json
from pathlib import Path
import random
import subprocess
import sys
import time

from ..camera.deferred import HistoryClient
from ..camera.frame_cache import FrameCache
from ..common.network import Link, Profile
from ..evaluation.runner import digest, health, image, prime, sample, server, setup, write

ROOT = Path("runs/phase5")
FRAME = 1920*1080*3
ARMS = ("legacy","full","region","fifo1","fifo5","adaptive5")
SEQUENCE = "MOT17-13-FRCNN"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def check_reference():
    for filename,expected in read(ROOT/"reference.json").items():
        if digest(Path(filename))!=expected:
            raise ValueError("reference changed "+filename)


def burst(port,proc,cfg,seq,context,arm,validation):
    historical = arm in ("legacy","full","region")
    method = "A2" if arm.startswith("fifo") else "P"
    c = setup(port,method,cfg,"fast" if validation else "mid",507,deferred=historical)
    if arm.endswith("5"):
        c.link = Link(Profile(up_mbps=5,down_mbps=5,rtt_ms=80))
    c.cache = FrameCache(capacity=1 if arm=="region" else 8,
                         max_bytes=FRAME if arm=="region" else 8*FRAME)
    c.history = HistoryClient(c,mode=arm if arm in ("region","full") else None,
                              region_bytes=7*FRAME)
    fps = 30 if validation else 25
    prime(c,method,seq,context,fps)
    while health(c)["jobs"] or health(c)["live_pending"]:
        time.sleep(.2)
    start = time.perf_counter()
    rows = []
    for i in range(6 if validation else 12):
        n = context+i+1
        pixels = image(seq,n)
        time.sleep(max(0,start+.5*i-time.perf_counter()))
        t,_ = c.run(pixels,method,round(1000*n/fps))
        resources = sample(c,proc)
        resources["region_bytes"] = c.history.store.used
        assert resources["cache_bytes"]+resources["region_bytes"]<=8*FRAME
        rows.append(dict(seq=seq,frame=n,mode=method,profile=arm,report=t,resources=resources))
    horizon = rows[-1]["report"]["frame"]["admitted_ns"] + 10_000_000_000
    polls = []
    if historical:
        c.link = Link(Profile(up_mbps=5,down_mbps=5,rtt_ms=20))
        for _ in range(65):
            if time.perf_counter_ns()>=horizon:
                break
            p = c.history.poll()
            p["receipt_ns"] = time.perf_counter_ns()
            polls.append(p)
            if "revision" not in p:
                break
    histories = {}
    for row in rows:
        t = row["report"]
        if not t.get("result"):
            continue
        f = t["frame"]
        path = f'/{f["camera_id"]}/{f["frame_id"]}'
        def get(route):
            resp = c.http.get(c.base+route+path,timeout=5)
            resp.raise_for_status()
            return resp.json()
        assert get("/results")==t["result"], "mutated live output"
        histories[str(f["frame_id"])] = get("/history")
    c.http.close()
    return dict(seq=seq,arm=arm,live=rows,horizon_ns=horizon,polls=polls,histories=histories,
                enabled=historical,history_bytes=c.history.budget.total)


def order(validation):
    if validation:
        for code in ("02","10"):
            for arm in (("adaptive","fifo") if code=="02" else ("fifo","adaptive")):
                yield f"MOT17-{code}-FRCNN",1,arm,1
    else:
        rng = random.Random(507)
        for rep in (1,2):
            for context in (1,376):
                for arm in rng.sample(ARMS,len(ARMS)):
                    yield SEQUENCE,context,arm,rep


def main(validation=False):
    cfg = read(Path("configs/frozen.json"))
    folder = ROOT/("validation" if validation else "independent")
    folder.mkdir(exist_ok=True,parents=True)
    data = Path("data/splits/mot.json" if validation else "data/splits/mot13.json")
    manifest = read(data)
    if not validation:
        assert digest(data)=="6e82d609e99cb29bb410d91b2fa785305078790cdef337a6ba6b17fd68126de9"
        assert SEQUENCE not in read(Path("data/splits/mot.json"))["sequences"]
    for name,h in manifest["sha256"].items():
        assert digest(Path(name))==h
    todo = list(order(validation))
    files = [folder/f"block-{seq}-{ctx}-{arm}-{rep}.json" for seq,ctx,arm,rep in todo]
    revision = subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    snapshot = dict(config=cfg,manifest=manifest,seed=507,order=todo,revision=revision,
                    pins=subprocess.check_output([sys.executable,"-m","pip","freeze"],
                                                 text=True).splitlines())
    lock = folder/"snapshot.json"
    if lock.exists():
        previous = read(lock)
        if all(f.exists() for f in files):
            print("Recorded blocks already present",previous["revision"])
            return
        if previous!=json.loads(json.dumps(snapshot)):
            raise ValueError("resume requires the same snapshot")
    else:
        write(lock,snapshot)
    with server(cfg["settings"],folder) as (port,proc):
        for f,(seq,ctx,arm,rep) in zip(files,todo):
            if f.exists():
                continue
            try:
                result = burst(port,proc,cfg,seq,ctx,arm,validation)
                write(f,dict(result,rep=rep,context=ctx))
                print(f.name,len(result["polls"]),result["history_bytes"],flush=True)
            except Exception as exc:
                write(folder/f"failure-{time.time_ns()}.json",dict(file=f.name,error=repr(exc)))
                raise


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--validation",action="store_true")
    main(parser.parse_args().validation)
