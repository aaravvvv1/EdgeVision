"""Small synthetic protocol lessons with a separate loopback scripted detector."""
from contextlib import contextmanager
from pathlib import Path
import socket
from threading import Thread
import time

import cv2
import numpy as np
import uvicorn

from ..camera.camera import Client
from ..camera.deferred import HistoryClient
from ..camera.frame_cache import FrameCache
from ..common.live import Settings, Policy
from ..common.network import Profile, Link
from ..server.detector import Scripted
from ..server.server import create_app
from ..evaluation.runner import write

LESSONS = {
    "A":"Request a sharper crop",
    "B":"See a budget refusal",
    "C":"Restore the link",
    "D":"Keep a region after eviction",
    "E":"Let retained pixels expire",
}
FOLDER = Path("runs/final-ui/faculty")


def scene():
    """A geometric test card with a textured center, never labeled as real imagery."""
    image = np.full((480,800,3),(72,49,27),np.uint8)
    for x in range(0,800,40):
        cv2.line(image,(x,0),(x,480),(91,66,43))
    for y in range(0,480,40):
        cv2.line(image,(0,y),(800,y),(91,66,43))
    cv2.rectangle(image,(200,120),(600,360),(219,206,154),-1)
    for x in range(218,580,12):
        cv2.line(image,(x,155),(x,278),(93,76,22),2 if x%5 else 5)
    cv2.putText(image,"TARGET  01",(260,335),cv2.FONT_HERSHEY_DUPLEX,1.3,(82,47,17),2)
    cv2.putText(image,"SYNTHETIC   /   CAMERA 01",(24,44),cv2.FONT_HERSHEY_DUPLEX,.65,
                (238,237,229),1,cv2.LINE_AA)
    return image


@contextmanager
def fixture_server():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port = sock.getsockname()[1]
        config = uvicorn.Config(create_app(Scripted(),Settings()),host="127.0.0.1",port=port,
                                log_level="error",access_log=False)
        server = uvicorn.Server(config)
        thread = Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        thread.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                time.sleep(.02)
            if not server.started:
                raise RuntimeError("scripted server did not start")
            yield port
        finally:
            server.should_exit = True
            thread.join(5)


def run(lesson,port):
    c = Client(port,cache=FrameCache(capacity=1),deliver=True,trace=True)
    historical = lesson in ("C","D","E")
    c.history = HistoryClient(c,mode="region" if historical else None,
                              ttl_ms=500 if lesson=="E" else 18000)
    c.link = Link(Profile(up_mbps=.5 if historical else 5,down_mbps=5,rtt_ms=20))
    c.policy = Policy(deferred=historical,budget=20000 if lesson=="B" else 600000,
                      deadline_ms=1000,communication_ms=1000,processing_ms=1000)
    image = scene()
    t,pixels = c.run(image,"P")
    if not t["client_timely"]:
        raise RuntimeError(t.get("error","live deadline missed, try again"))
    result = t["result"]
    key = f"/{c.sequence.camera_id}/0"
    diagnostics = []
    def get(route):
        start = time.perf_counter_ns()
        r = c.http.get(c.base+route+key,timeout=3)
        diagnostics.append(dict(path=route+key,dispatch_ns=start,http_ns=time.perf_counter_ns()-start,
            up=0,down=len(r.content),status=r.status_code,server_ns=int(r.headers.get("X-Server-Ns",0)),
            reply=r.json()))
        r.raise_for_status()
        return r.json()
    pending = get("/history")
    if lesson in ("D","E"):
        c.cache.put(c.sequence.issue(time.perf_counter_ns()),np.zeros_like(image))
    if lesson=="E":
        time.sleep(.55)
    c.history.store.purge()
    retained = list(c.history.store.items.items())
    exact = False
    if retained:
        identity, (_, (x,y,r,b), stored) = retained[0]
        exact = identity==(c.sequence.camera_id,0,t["frame"]["admitted_ns"],"r0") and np.array_equal(stored,image[y:b,x:r])
    poll = {}
    if historical:
        c.link = Link(Profile(up_mbps=5,down_mbps=5,rtt_ms=20))
        poll = c.history.poll()
    history = get("/history")
    after = get("/results")
    if result!=after:
        raise AssertionError("live result changed")
    c.http.close()
    record = dict(diagnostics=diagnostics,original_bytes=image.nbytes,retained_before_poll=c.history.mode=="region" and bool(retained),
                  exact_pixels=exact,lesson=lesson,synthetic=True,report=t,before=pending,poll=poll,history=history,
                  original_available=(c.sequence.camera_id,0) in c.cache.entries,
                  immutable=result==after,historical_bytes=c.history.budget.total)
    FOLDER.mkdir(parents=True,exist_ok=True)
    # Keep the exact encoded examples next to this scripted record for review.
    if poll and c.history.review_jpeg:
        pixels["history"] = c.history.review_jpeg
    for name,data in pixels.items():
        (FOLDER / f"{c.sequence.camera_id}-{name}.jpg").write_bytes(data)
    write(FOLDER/f"{lesson}-{time.time_ns()}.json",record)
    return record


def main():
    with fixture_server() as port:
        for lesson in LESSONS:
            record = run(lesson,port)
            print(lesson,record["report"]["result"]["regions"][0]["state"],
                  record["poll"].get("status"),record["history"]["availability"],
                  record["historical_bytes"],flush=True)


if __name__=="__main__":
    main()
