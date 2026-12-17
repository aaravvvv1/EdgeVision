"""One serial camera worker per dashboard session. UI reads completed folders only."""

from collections import deque
import json
from threading import Event, Thread
from time import monotonic

from ..camera.camera import Client, save_run
from ..camera.encoding import replay
from ..camera.deferred import HistoryClient
from ..camera.frame_cache import FrameCache


class Session:
    def __init__(self, source, options):
        self.source, self.options = source, options
        self.stop, self.pause = Event(), Event()
        self.state = "Starting"
        self.paths = deque(maxlen=100)
        self.error = ""
        self.client = None
        self.history = deque(maxlen=64)
        self.worker = Thread(target=self.run, daemon=True)
        self.worker.start()

    def run(self):
        try:
            c = self.client = Client(deliver=True)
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
            self.state = "Stopped" if self.stop.is_set() else "Complete"
        except Exception as exc:
            self.error = str(exc)
            self.state = "Error"

    def recover(self):
        if self.worker.is_alive() or not self.paths:
            return
        self.client.link.profile = self.options["network"]
        event = self.client.history.poll()
        self.history.append(event)
        path = self.paths[-1].parent / f"history-{self.client.history.budget.total}.json"
        path.write_text(json.dumps(event,indent=2), encoding="utf8")
