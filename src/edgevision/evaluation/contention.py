"""Validation-only contention probe. Deliberately remove link pacing to expose lock waits."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import time

from .runner import server, setup, prime, image, health, write, Link


def main():
    folder = Path("runs/contention")
    folder.mkdir(exist_ok=True)
    dest = folder/"probe.json"
    if dest.exists():
        raise ValueError("existing probe retained")
    cfg = json.loads(Path("configs/frozen.json").read_text())
    rows = []
    seq = "MOT17-02-FRCNN"
    with server(cfg["settings"],folder) as (port,proc), ThreadPoolExecutor(1) as pool:
        camera = setup(port,"P",cfg,"mid",407,deferred=True)
        prime(camera,"P",seq,1,30)
        source,_ = camera.run(image(seq,2),"P",67)
        camera.link = Link()
        live = setup(port,"B1",cfg,"fast",407)
        live.link = Link()
        for i in range(6):
            pixels = image(seq,3+i)
            for overlap in ([True,False] if i%2 else [False,True]):
                future,observed = None,False
                if overlap:
                    future = pool.submit(camera.history.poll)
                    while not future.done():
                        if health(live)["running"]:
                            observed = True
                            break
                        time.sleep(.001)
                report,_ = live.run(pixels,"B1",round((3+i)*1000/30))
                history = future.result() if future else {}
                # Check handler start against end of history processing.
                start = report["frame"]["admitted_ns"]+report["result"]["timings_ns"]["admission_to_server_ns"]
                concurrent = bool(observed and start<history.get("updated_ns",0))
                rows.append(dict(frame=i+3,overlap=overlap,observed=observed,concurrent=concurrent,
                                 report=report,history=history))
                print(i,overlap,observed,concurrent,history.get("status"),
                      report["client_timely"],report["transaction_ns"]/1e6,flush=True)
        before = source["result"]
        after = live.http.get(live.base+f'/results/{before["camera_id"]}/{before["frame_id"]}',timeout=5)
        assert after.json()==before
        write(dest,dict(source=source,rows=rows,config=cfg,
                        revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()))


if __name__ == "__main__":
    main()
