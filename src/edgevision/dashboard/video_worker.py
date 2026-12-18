"""One bounded serial replay per session. Only the independent API owns YOLO."""
from contextlib import contextmanager
from dataclasses import dataclass
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
import time

import cv2
import numpy as np

from edgevision.camera.camera import Client
from edgevision.camera.frame_cache import FrameCache
from edgevision.camera.deferred import HistoryClient
from .analysis import capture, draw, shrink
from .media import check_size, dimensions
from . import session

VIDEO_MB = int(os.getenv("EDGEVISION_VIDEO_MB","100"))
DURATION = int(os.getenv("EDGEVISION_VIDEO_SECONDS","300"))
MAX_SAMPLES = 120
TEMP = Path("runs/final-ui/tmp")


@contextmanager
def opened(data,suffix):
    """Use a private filename, never a browser path. Release before cleanup on Windows."""
    TEMP.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=TEMP) as folder:
        path = Path(folder)/("input"+suffix)
        path.write_bytes(data)
        handle = cv2.VideoCapture(str(path),cv2.CAP_FFMPEG)
        try:
            if not handle.isOpened():
                raise ValueError("Unsupported codec or damaged video. Try a local H.264 MP4.")
            yield handle
        finally:
            handle.release()


@dataclass
class Source:
    name: str
    data: bytes
    suffix: str
    fps: float
    count: int
    width: int
    height: int
    poster: bytes

    def estimate(self,stride):
        return min(MAX_SAMPLES,math.ceil(self.count/stride))


def inspect_video(name,data):
    suffix = check_size(name,data,{".mp4",".mov",".avi",".mkv"},VIDEO_MB)
    # Do not pass text playlists or remote URLs disguised as footage to a decoder.
    signatures = {".avi":data.startswith(b"RIFF") and data[8:12]==b"AVI ",
                  ".mkv":data.startswith(b"\x1aE\xdf\xa3")}
    if not signatures.get(suffix,data[4:8] in (b"ftyp",b"moov",b"wide",b"mdat",b"free")):
        raise ValueError("The file contents do not match a supported video container.")
    with opened(data,suffix) as cap:
        count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(count) or count<1 or not 0 < fps <= 240:
            raise ValueError("Video needs readable frame count and frame rate.")
        if count/fps>DURATION:
            raise ValueError(f"Choose a shorter clip (maximum {DURATION} seconds).")
        dimensions(int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        ok,im = cap.read()
        if not ok:
            raise ValueError("Cannot decode the first video frame.")
        h,w = im.shape[:2]
        dimensions(w,h)
        return Source(name,data,suffix,fps,int(count),w,h,shrink(im,640))


class Run:
    """A worker publishes completed samples. No Streamlit calls on the worker thread."""
    def __init__(self,source,options,port=None):
        self.source,self.options = source,options
        self.port = port or session.PORT
        self.samples,self.polls = [],[]
        self.history_media = {}
        self.stop,self.pause = Event(),Event()
        self.state,self.error = "Starting",""
        self.client = None
        self.expected = source.estimate(options.stride)
        self.start = time.monotonic()
        self.elapsed = 0.
        self.worker = Thread(target=self.process,daemon=True)
        self.worker.start()

    @property
    def active(self):
        return self.worker.is_alive()

    def ready(self):
        since = time.monotonic()
        while self.pause.is_set() and not self.stop.wait(.08):
            self.state = "Paused"
            if time.monotonic()-since>120:
                self.stop.set()
        return not self.stop.is_set()

    def process(self):
        opt,src = self.options,self.source
        used = 0
        try:
            c = self.client = Client(self.port,deliver=True,trace=True)
            if opt.deferred:
                if opt.storage=="region":
                    c.cache = FrameCache(capacity=1)
                mode = None if opt.storage=="legacy" else opt.storage
                c.history = HistoryClient(c,budget=opt.historical,mode=mode)
            with opened(src.data,src.suffix) as cap:
                for index in range(0,src.count,opt.stride):
                    if len(self.samples)>=MAX_SAMPLES or not self.ready():
                        break
                    self.state = "Playing"
                    before = time.monotonic()
                    if index:
                        for _ in range(opt.stride-1):
                            if self.stop.is_set() or not cap.grab():
                                break
                    if not self.ready():
                        break
                    ok,image = cap.read()
                    if not ok:
                        raise ValueError("Video ended early or a sample could not be decoded.")
                    dimensions(image.shape[1],image.shape[0])
                    stamp = max(0,round(cap.get(cv2.CAP_PROP_POS_MSEC)))
                    if not stamp and index:
                        stamp = round(index*1000/src.fps)
                    if stamp>DURATION*1000:
                        raise ValueError("Video exceeded its permitted duration.")
                    current = self.options
                    sample = capture(c,image,current,current.mode,stamp,video=True)
                    sample.report["source_index"] = index
                    self.samples.append(sample)
                    self.elapsed = time.monotonic()-self.start
                    used += sum(map(len,sample.media.values()))
                    if used>=96<<20:
                        self.error = "Review media limit reached. Use a shorter clip or larger stride."
                        self.stop.set()
                    if any("dispatch_ns" in e and "status" not in e for e in sample.report["events"]):
                        raise ConnectionError
                    if len(self.samples)<self.expected:
                        self.stop.wait(max(0,.5-(time.monotonic()-before)))
            self.state = "Stopped" if self.stop.is_set() else "Complete"
        except ValueError as exc:
            self.state,self.error = "Interrupted",str(exc)
        except Exception:
            self.state,self.error = "Interrupted","Check the local server and video codec, then replay."
        finally:
            if self.client:
                self.client.http.close()
            self.elapsed = time.monotonic()-self.start

    def recover(self):
        if self.active or not self.client or not self.options.deferred or len(self.polls)>=64:
            return
        self.client.link.profile = self.options.network
        try:
            poll = self.client.history.poll()
            if self.client.history.review_jpeg:
                self.history_media[len(self.polls)] = self.client.history.review_jpeg
            self.polls.append(poll)
            return poll
        finally:
            self.client.http.close()


def rates(samples,elapsed):
    stamps = [s.report["frame"]["admitted_ns"] for s in samples]
    span = stamps[-1]-stamps[0] if stamps else 0
    return len(stamps)/elapsed if elapsed else 0, (len(stamps)-1)*1e9/span if span else None


def export_video(samples):
    """MJPEG at two samples per second with explicit source frame and time."""
    if not samples:
        raise ValueError("No samples recorded.")
    TEMP.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=TEMP) as folder:
        path = Path(folder)/"samples.avi"
        writer = cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"MJPG"),2.,(960,576))
        try:
            if not writer.isOpened():
                raise ValueError("The local MJPEG encoder is unavailable.")
            for s in samples:
                t = s.report
                canvas = np.full((576,960,3),(60,39,14),np.uint8)
                im = draw(s)
                im.thumbnail((960,532))
                x,y = (960-im.width)//2,(532-im.height)//2
                canvas[y:y+im.height,x:x+im.width] = np.asarray(im)[:,:,::-1]
                label = (f'SAMPLES ONLY  |  Playback 2 fps  |  Source frame {t["source_index"]+1}'
                         f'  |  {t["frame"]["source_timestamp_ms"]} ms  |  {t["frame"]["variant"]}')
                cv2.putText(canvas,label,(16,560),cv2.FONT_HERSHEY_SIMPLEX,.64,(255,255,255),1,cv2.LINE_AA)
                writer.write(canvas)
        finally:
            writer.release()
        return path.read_bytes()
