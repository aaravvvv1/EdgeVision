"""One serial camera worker per dashboard session. UI reads completed folders only."""

from collections import deque
import json
import os
from threading import Event, Thread
from time import monotonic, time_ns

from ..camera.camera import Client, save_run
from ..camera.encoding import replay
from ..camera.deferred import HistoryClient
from ..camera.frame_cache import FrameCache


PORT = int(os.getenv("EDGEVISION_PORT", "8000"))


class Session:
    def __init__(self, source, options):
        self.source, self.options = source, options
        self.stop, self.pause = Event(), Event()
        self.state = "Starting"
        self.paths = deque(maxlen=100)
        self.error = ""
        self.client = None
        self.history = deque(maxlen=64)
        self.deferred = options["policy"].deferred
        self.worker = Thread(target=self.run, daemon=True)
        self.worker.start()

    def run(self):
        try:
            c = self.client = Client(port=PORT, deliver=True)
            mode = self.options["retention"]
            if mode=="region" and self.options["policy"].deferred:
                c.cache = FrameCache(capacity=1)
            c.history = HistoryClient(c,mode=None if mode=="legacy" else mode)
            for timestamp, image in replay(self.source, limit=120, stride=self.options["stride"], fps=2):
                paused = monotonic()
                while self.pause.is_set() and not self.stop.wait(.1):
                    self.state = "Paused"
                    if monotonic()-paused > 120:
                        self.stop.set()
                if self.stop.is_set():
                    break
                options = self.options
                self.state = "Playing"
                c.link.profile = options["network"]
                c.policy = options["policy"]
                report, pixels = c.run(image, options["variant"], timestamp,
                                       options["side"], options["quality"])
                report["synthetic"] = False
                folder = save_run(image, report, pixels)
                self.paths.append(folder)
                if report.get("events") and any("dispatch_ns" in e and "status" not in e for e in report["events"]):
                    raise ConnectionError("Server communication interrupted. Check status and start a new replay.")
            self.state = "Stopped" if self.stop.is_set() else "Complete"
        except Exception as exc:
            self.error = str(exc)
            self.state = "Error"
        finally:
            if self.client:
                self.client.http.close()

    def recover(self):
        if self.worker.is_alive() or not self.paths:
            return
        if not self.deferred:
            return
        self.client.link.profile = self.options["network"]
        try:
            event = self.client.history.poll()
        finally:
            self.client.http.close()
        self.history.append(event)
        path = self.paths[-1].parent / f"history-{time_ns()}.json"
        path.write_text(json.dumps(event,indent=2), encoding="utf8")
