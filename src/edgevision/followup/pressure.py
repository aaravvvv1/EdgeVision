"""Supplemental engineering stress check on validation data with a running launcher."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time
import psutil
import requests

from ..camera.deferred import HistoryClient
from ..camera.frame_cache import FrameCache
from ..evaluation.runner import setup, prime, image, sample, write
from .trials import ROOT, FRAME, read


def main():
    seq = "MOT17-02-FRCNN"
    cfg = read(Path("configs/frozen.json"))
    c = setup(8000,"P",cfg,"fast",507,deferred=True)
    c.cache = FrameCache(capacity=1,max_bytes=FRAME)
    c.history = HistoryClient(c,mode="region",region_bytes=FRAME*7,budget=2_000_000)
    proc = psutil.Process(c.info["pid"])
    check = requests.Session()
    check.trust_env = False
    rows = []
    start = time.perf_counter()
    with ThreadPoolExecutor(1) as pool:
        for i in range(96):
            n = i%15+2
            if n==2:
                prime(c,"P",seq,1,30)
            probe = {}
            future = pool.submit(c.run,image(seq,n),"P",round(n*1000/30))
            if i%4==1:
                time.sleep(.08)
                for _ in range(30):
                    if future.done():
                        break
                    if check.get(c.base+"/health",timeout=5).json()["live_pending"]:
                        p = check.post(c.base+"/deferred/poll",timeout=5,json={
                            "camera_id":c.sequence.camera_id,"link":c.link.profile.model_dump()})
                        probe = dict(answer=p.json(),bytes=len(p.request.body)+len(p.content))
                        break
                    time.sleep(.005)
            t,_ = future.result()
            event = c.history.poll() if i%4==3 else {}
            resources = sample(c,proc)
            assert resources["pending"]<=32 and resources["retained"]<=64
            assert c.cache.used+c.history.store.used<=FRAME*8
            rows.append(dict(report=t,resources=resources,probe=probe,poll=event,
                             retained_bytes=c.history.store.used))
            if len(rows)%24==0:
                print(len(rows),flush=True)
    result = dict(seconds=time.perf_counter()-start,rows=rows,history_bytes=c.history.budget.total)
    write(ROOT/f"pressure-{time.time_ns()}.json",result)
    print(result["seconds"],sum(r["report"]["client_timely"] for r in rows))


if __name__=="__main__":
    main()
