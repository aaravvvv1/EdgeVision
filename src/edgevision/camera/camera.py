"""Synchronous replay client. Health and result inspection are separate from POST costs."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns, sleep
from uuid import uuid4

import cv2
import numpy as np
import requests

from ..common.accounting import ByteBudget, Deadline
from ..common.contracts import CropReceipt, FrameResponse, FrameSequence
from ..common.live import LiveFrame, Settings, Policy
from ..common.network import Link
from ..common.multipart import encode_body
from .encoding import make_crop, preview, replay
from .frame_cache import FrameCache
from .visual import render
from .maps import overlay
from PIL import Image
from ..common.inspection import records
from .motion import Motion
from .deferred import HistoryClient
from ..common.live import VARIANTS


class Client:
    def __init__(self, port=8000, cache=None, deliver=False, trace=False):
        self.trace = trace
        self.deliver = deliver
        self.base = f"http://127.0.0.1:{port}"
        self.http = requests.Session()
        self.http.trust_env = False
        try:
            health = self.http.get(self.base + "/health", timeout=5, allow_redirects=False)
            health.raise_for_status()
            self.info = health.json()
            self.cfg = Settings(**self.info["settings"])
        except (requests.RequestException, KeyError, TypeError, ValueError):
            self.http.close()
            raise
        self.policy = Policy(deadline_ms=self.cfg.deadline_ms, budget=self.cfg.budget,
                             communication_ms=self.cfg.deadline_ms, processing_ms=self.cfg.deadline_ms)
        self.link = Link()
        self.motion = {v: Motion() for v in VARIANTS if not v.startswith("B")}
        self.history = HistoryClient(self)
        self.sequence = FrameSequence("cam-" + uuid4().hex)
        self.cache = cache if cache is not None else FrameCache(ttl_ms=max(15000, self.cfg.deadline_ms))

    def run(self, image, variant, timestamp=0, side=480, quality=45, high=95):
        key = self.sequence.issue(perf_counter_ns())
        policy = self.policy.model_copy(update={"link": self.link.current()})
        clock = Deadline(key.admitted_ns, policy.deadline_ms)
        self.cache.put(key, image)
        size, initial = preview(image, 8192 if variant == "B0" else side,
                                high if variant == "B0" else quality)
        motion_start = perf_counter_ns()
        grid, prior = (self.motion[variant].observe(key, timestamp, image)
                       if variant in self.motion else (None, None))
        motion_ns = perf_counter_ns()-motion_start if variant in self.motion else 0
        frame = LiveFrame(motion_grid=grid, previous_id=prior, **key.model_dump(), source_timestamp_ms=timestamp,
                          original_size=image.shape[1::-1], preview_size=size,
                          variant=variant, ttl_ms=clock.ttl_ms, policy=policy)
        events, pixels = [], {"preview": initial}
        budget = ByteBudget(policy.budget)
        report = dict(config=self.info, frame=frame.model_dump(), events=events,
                      encoding=dict(side=side, preview_quality=quality, high_quality=high))

        report.update(motion_ns=motion_ns, motion_grid_bytes=len(json.dumps(grid, separators=(",", ":")))
                      if grid else 0)

        def exchange(path, message=None, data=None):
            headers, body = {}, b""
            if message is not None:
                kind, body = encode_body(message, data)
                headers["Content-Type"] = kind
                if variant != "B0":
                    if len(body) + 256 > budget.remaining:
                        raise ValueError("insufficient exchange budget")
                if clock.expired:
                    raise TimeoutError("live deadline reached")
            event = dict(path=path, attempted_bytes=len(body), jpeg=len(data or b""),
                         metadata=len(message.model_dump_json().encode()) if message else 0)
            if self.trace and message:
                event["request"] = message.model_dump()
            if path == "/crops":
                event.update(roi_id=message.roi_id, status_sent=message.status)
            events.append(event)
            if message:
                if path=="/frames" and policy.deferred and self.history.mode:
                    headers["X-Retain"] = self.history.mode
                if self.deliver:
                    headers["X-Deliver-Decision"] = "1"
                event["before_upload_ns"] = perf_counter_ns()
                spent = sum(e.get("up_wait_ms", 0) + e.get("down_wait_ms", 0) for e in events)
                self.link.delay("up", len(body), event,
                                min(clock.remaining_ns / 1e6, policy.communication_ms-spent))
            start = perf_counter_ns()
            event["dispatch_ns"] = start
            headers["X-Sent-Ns"] = str(start)
            response = self.http.request("POST" if message else "GET", self.base + path,
                                         data=body, headers=headers, timeout=65,
                                         allow_redirects=False)
            elapsed = perf_counter_ns() - start
            server = int(response.headers.get("X-Server-Ns", "0"))
            event.update(status=response.status_code, up=len(body), down=len(response.content),
                         http_ns=elapsed, server_ns=server, residual_ns=elapsed-server)
            if self.trace and message:
                # Retain only protocol JSON. No HTTP headers, paths to user files or JPEG data.
                try:
                    event["reply"] = [json.loads(line) for line in response.content.splitlines()]
                except ValueError:
                    event["reply"] = None
            if message:
                budget.record("up", body)
                budget.record("down", response.content)
                # Once a response has been sent, always model its full delivery.
                self.link.delay("down", len(response.content), event)
                event["received_ns"] = perf_counter_ns()
                if spent + event["up_wait_ms"] + event["down_wait_ms"] > policy.communication_ms:
                    raise TimeoutError("communication allowance exhausted on receipt")
            response.raise_for_status()
            if not message:
                return response
            ack, separator, decision = response.content.partition(b"\n")
            if separator:
                report["delivered"] = json.loads(decision)
                event["decision_bytes"] = len(decision) + 1
            return ack

        try:
            response = exchange("/frames", frame, initial)
            grants = FrameResponse.model_validate_json(response)
            frame.require_same_frame(grants)
            for roi in grants.requests:
                clock.shorten(roi.ttl_ms)
                crop, data = make_crop(self.cache, frame, grants, roi, high)
                if data:
                    pixels[roi.roi_id] = data
                answer = exchange("/crops", crop, data)
                receipt = CropReceipt.model_validate_json(answer)
                frame.require_same_frame(receipt)
                if receipt.roi_id != roi.roi_id or receipt.status != "accepted":
                    raise ValueError("unexpected crop receipt")
        except (requests.RequestException, TimeoutError, ValueError) as exc:
            report["error"] = str(exc)
        report.update(transaction_ns=perf_counter_ns()-key.admitted_ns, uplink=budget.uplink,
                      downlink=budget.downlink, total=budget.total,
                      budget_overrun=max(0, -budget.remaining) if variant != "B0" else 0)
        if events and events[0].get("status") == 200:
            while True:
                try:
                    result = exchange(f"/results/{frame.camera_id}/{frame.frame_id}")
                except requests.RequestException as exc:
                    report["inspection_error"] = str(exc)
                    break
                report["result"] = result.json()
                if result.status_code == 200 or perf_counter_ns() > clock.expires_ns + 1_000_000_000:
                    break
                sleep(.1)
        result = report.get("result", {})
        if result and any(result.get(field) != getattr(frame, field)
                          for field in ("camera_id", "frame_id", "admitted_ns")):
            report["inspection_error"] = "mismatched diagnostic frame"
            report.pop("result")
            result = {}
        report["server_timely"] = bool(result.get("on_time"))
        report["client_timely"] = bool(
            self.deliver and "error" not in report and report["server_timely"]
            and report["transaction_ns"] <= policy.deadline_ms * 1_000_000
            and report.get("delivered") == result.get("detections")
            and "delivered" in report)
        if policy.mapping:
            report["inspection"] = records(report)
        report["with_inspection"] = sum(e.get("up", 0) + e.get("down", 0) for e in events)
        report["bytes_complete"] = all("status" in e for e in events)
        if policy.deferred and self.history.mode and result.get("complete"):
            report["retention"] = self.history.retain(frame,result)
        return report, pixels


def save_run(image, report, pixels):
    """Persist camera-owned evidence after the timing window."""
    meta = report["frame"]
    report["source_pixels_sha256"] = sha256(image.tobytes()).hexdigest()
    folder = Path("runs") / meta["camera_id"] / f"{meta['frame_id']}-{meta['variant']}"
    folder.mkdir(parents=True, exist_ok=True)
    # Publish a complete summary atomically so the dashboard cannot read partial JSON.
    summary = folder / "summary.tmp"
    summary.write_text(json.dumps(report, indent=2), encoding="utf8")
    if not cv2.imwrite(str(folder / "original.png"), image):
        raise OSError("Could not save original image. Check free disk space.")
    for name, data in pixels.items():
        (folder / f"{name}.jpg").write_bytes(data)
    if "inspection" in report:
        original = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        overlay(original, report).save(folder / "inspection.png")
        overlay(original, report, motion=True).save(folder / "motion.png")
    if report.get("result", {}).get("complete") and report["bytes_complete"]:
        render(folder, report)
    summary.replace(folder / "summary.json")
    return folder


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--variant", choices=[*VARIANTS, "all"], default="B2")
    parser.add_argument("--side", type=int, default=480)
    parser.add_argument("--quality", type=int, default=45)
    parser.add_argument("--high", type=int, default=95)
    parser.add_argument("--limit", type=int, default=1)
    parser.add_argument("--stride", type=int, default=1)
    parser.add_argument("--fps", type=float, default=2)
    parser.add_argument("--up", type=float, default=0)
    parser.add_argument("--down", type=float, default=0)
    parser.add_argument("--rtt", type=float, default=0)
    parser.add_argument("--jitter", type=float, default=0)
    parser.add_argument("--deadline", type=int)
    parser.add_argument("--budget", type=int)
    parser.add_argument("--communication-ms", type=int)
    parser.add_argument("--processing-ms", type=int)
    parser.add_argument("--motion-threshold", type=int, default=24)
    parser.add_argument("--no-map", action="store_true")
    parser.add_argument("--deferred", action="store_true")
    parser.add_argument("--deferred-budget", type=int, default=500000)
    args = parser.parse_args()
    client = Client(args.port)
    from ..common.network import Profile
    client.link = Link(Profile(up_mbps=args.up, down_mbps=args.down,
                               rtt_ms=args.rtt, jitter_ms=args.jitter))
    duration = args.deadline or client.cfg.deadline_ms
    client.history = HistoryClient(client, args.deferred_budget)
    client.policy = Policy(deferred=args.deferred, mapping=not args.no_map, deadline_ms=duration,
                           communication_ms=args.communication_ms or duration,
                           processing_ms=args.processing_ms or duration, budget=args.budget or client.cfg.budget)
    for variant in client.motion:
        client.motion[variant] = Motion(args.motion_threshold)
    if args.input:
        frames = replay(args.input, args.limit, args.stride, args.fps)
    else:
        synthetic = np.zeros((480, 800, 3), np.uint8)
        synthetic[120:360, 200:600] = (20, 120, 240)
        frames = [(0, synthetic)]
    failures = 0
    for timestamp, image in frames:
        for variant in (VARIANTS if args.variant == "all" else [args.variant]):
            report, pixels = client.run(image, variant, timestamp, args.side, args.quality, args.high)
            report["synthetic"] = args.input is None
            report["replay"] = dict(stride=args.stride, fps=args.fps, limit=args.limit)
            folder = save_run(image, report, pixels)
            print(folder, report["total"], "POST body bytes", report.get("error", ""))
            if "error" in report or not report.get("result", {}).get("complete"):
                print(f"Incomplete exchange, see {folder}/summary.json")
                failures += 1

    if args.deferred:
        for turn in range(32):
            history = client.history.poll(high=args.high)
            destination = Path("runs") / client.sequence.camera_id / f"history-{turn}.json"
            destination.write_text(json.dumps(history, indent=2), encoding="utf8")
            print(destination, history["status"], history["bytes"])
            if "revision" not in history:
                break
    if failures:
        raise SystemExit(f"{failures} incomplete exchanges, inspect the saved summaries")


if __name__ == "__main__":
    main()
