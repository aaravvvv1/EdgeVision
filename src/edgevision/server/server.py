"""Run one bounded, local-only FastAPI worker."""

import argparse
import json
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from collections import OrderedDict
from hashlib import sha256
from time import perf_counter_ns

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response

from ..common.contracts import CropReceipt, CropUpload, MAX_JPEG_BYTES
from ..common.live import LiveFrame, Settings
from ..common.multipart import MAX_METADATA_BYTES, decode_body, validate_crop_upload
from .detector import Scripted, Yolo
from .deferred import Archive, Poll
from .retention import offer, acknowledge
from ..common.retention import Inquiry, Availability
from .fusion import restore
from .ledger import ENVELOPE, Transaction


class Traffic:
    """Count each ASGI body chunk once, including rejected and duplicate exchanges."""

    def __init__(self, app, totals):
        self.app = app
        self.totals = totals

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)

        async def counted_receive():
            event = await receive()
            self.totals["up"] += len(event.get("body", b""))
            return event

        async def counted_send(event):
            if event["type"] == "http.response.start" and event["status"] >= 400:
                self.totals["errors"] += 1
            self.totals["down"] += len(event.get("body", b""))
            await send(event)

        await self.app(scope, counted_receive, counted_send)


async def read_control(request, limit):
    """Small control bodies need the same finite read window as image uploads."""
    body = bytearray()
    try:
        async with asyncio.timeout(10):
            async for chunk in request.stream():
                if len(body) + len(chunk) > limit:
                    raise HTTPException(413, "control message too large")
                body.extend(chunk)
    except TimeoutError as exc:
        raise HTTPException(408, "control message timed out") from exc
    return bytes(body)


async def read_upload(request, schema):
    content_type = request.headers.get("content-type", "")
    if not content_type.startswith("multipart/form-data;"):
        raise HTTPException(415, "multipart JPEG required")
    limit = MAX_JPEG_BYTES + MAX_METADATA_BYTES + 2048
    body = bytearray()
    try:
        async with asyncio.timeout(10):
            async for chunk in request.stream():
                if len(body) + len(chunk) > limit:
                    raise HTTPException(413, "body too large")
                body.extend(chunk)
    except TimeoutError as exc:
        raise HTTPException(408, "body timed out") from exc
    try:
        message, image = decode_body(content_type, bytes(body), schema)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        raise HTTPException(422, "invalid metadata or JPEG") from exc
    # Multipart boundaries may change on retry. Compare semantic payloads.
    digest = sha256(message.model_dump_json().encode() + (image or b"")).digest()
    return message, image, digest, bytes(body)


def send(model, status=200, tx=None):
    body = model.model_dump_json().encode()
    if tx is not None:
        tx.bytes.record("down", body)
        if isinstance(model, CropReceipt):
            tx.regions[model.roi_id]["crop_exchange_bytes"] += len(body)
        tx.close_if_ready()
        # Evaluation mode delivers the decision with the final acknowledgement.
        # This runs synchronously before the event loop can expose the snapshot.
        if tx.closed and getattr(tx, "deliver", False):
            tail = b"\n" + json.dumps([b.model_dump() for b in tx.final],
                                      separators=(",", ":")).encode()
            if tx.frame.variant == "B0" or len(tail) <= tx.bytes.remaining:
                tx.bytes.record("down", tail)
                body += tail
            return Response(body, status, media_type="application/x-ndjson")
    return Response(body, status, media_type="application/json")


def infer(detector, image, source):
    pixels = cv2.imdecode(np.frombuffer(image, np.uint8),
                          cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if pixels is None:
        raise ValueError("unreadable JPEG")
    start = perf_counter_ns()
    boxes = detector.predict(pixels, source)
    return boxes, perf_counter_ns() - start


def create_app(detector, cfg, worker=None):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    records = OrderedDict()
    worker = worker or ThreadPoolExecutor(max_workers=1)
    running = set()

    async def predict(image, source, deadline):
        # A running CUDA kernel cannot be cancelled. Drop its output and refuse
        # to queue additional work behind an exhausted worker.
        if running:
            raise HTTPException(503, "inference worker busy")
        future = asyncio.get_running_loop().run_in_executor(worker, infer, detector, image, source)
        running.add(future)
        def finished(task):
            running.discard(task)
            if not task.cancelled():
                task.exception()  # consume late failures even after deadline closure
        future.add_done_callback(finished)
        return await asyncio.wait_for(asyncio.shield(future),
                                      timeout=max(0, (deadline-perf_counter_ns())/1e9))

    archive = Archive()
    lock = asyncio.Lock()
    totals = dict(up=0, down=0, errors=0)
    app.add_middleware(Traffic, totals=totals)

    @app.middleware("http")
    async def timing(request: Request, call_next):
        request.state.start = perf_counter_ns()
        stamp = request.headers.get("X-Sent-Ns", "")
        request.state.sent = int(stamp) if stamp.isascii() and stamp.isdigit() and len(stamp) <= 19 else 0
        response = await call_next(request)
        response.headers["X-Server-Ns"] = str(perf_counter_ns() - request.state.start)
        return response

    @app.get("/health")
    async def health():
        archive.expire()
        return {"settings": cfg, "detector": detector.info, "post_totals": totals.copy(),
                "pid": os.getpid(), "transactions": len(records), "jobs": len(archive.jobs),
                "running": len(running), "live_pending": live_pending()}

    @app.post("/frames")
    async def frames(request: Request):
        start = request.state.start
        async with lock:
            frame, image, digest, body = await read_upload(request, LiveFrame)
            index = frame.camera_id, frame.frame_id
            if index in records:
                if records[index].digest != digest:
                    raise HTTPException(409, "conflicting frame identity")
                raise HTTPException(409, "already submitted, inspect results")
            if frame.admitted_ns > start:
                raise HTTPException(422, "future admission")
            effective = cfg
            if frame.policy:
                effective = cfg.model_copy(update={"deadline_ms": frame.policy.deadline_ms,
                                                   "budget": frame.policy.budget})
            tx = Transaction(frame, effective, digest, start)
            tx.retention = request.headers.get("X-Retain")
            if tx.retention and (tx.retention not in ("full","region") or
                                 not frame.policy or not frame.policy.deferred):
                raise HTTPException(422,"invalid retention mode")
            tx.deliver = request.headers.get("X-Deliver-Decision") == "1"
            tx.archive = archive
            if frame.admitted_ns <= request.state.sent <= start:
                tx.times["frame_to_handler_ns"] = start - request.state.sent
            if tx.clock.expired:
                raise HTTPException(410, "expired frame")
            if frame.variant != "B0" and len(body) + ENVELOPE > effective.budget:
                raise HTTPException(413, "initial exchange exceeds budget")
            if len(records) >= 64:
                victim = next((k for k, v in records.items() if v.closed), None)
                if victim is None:
                    raise HTTPException(503, "too many pending frames")
                for job in list(archive.jobs.values()):
                    if job.tx is records[victim]:
                        archive.finish(job, "expired", "result retention limit")
                del records[victim]
            tx.bytes.record("up", body)
            source = "full" if frame.variant == "B0" else "preview"
            try:
                boxes, elapsed = await predict(image, source, tx.clock.expires_ns)
            except TimeoutError:
                boxes, elapsed = [], None
                tx.times["initial_timeout_ns"] = perf_counter_ns()-start
            except HTTPException:
                raise
            except Exception as exc:
                raise HTTPException(500, "preview processing failed") from exc
            if elapsed is not None:
                tx.times["initial_detection_ns"] = elapsed
            tx.detector_info = detector.info.copy()
            if not tx.clock.expired and not tx.processing_expired() and "initial_timeout_ns" not in tx.times:
                tx.propose(restore(boxes, frame.preview_size, frame.original_size))
            tx.times["frame_processing_ns"] = perf_counter_ns() - start
            records[index] = tx
            response = send(tx.reply, tx=tx)
            if not tx.closed:
                tx.timer = asyncio.get_running_loop().call_later(
                    tx.clock.remaining_ns / 1e9 + 0.001, tx.close_if_ready)
            return response

    @app.post("/crops")
    async def crops(request: Request):
        async with lock:
            crop, image, digest, body = await read_upload(request, CropUpload)
            roi = crop.roi_id
            tx = records.get((crop.camera_id, crop.frame_id))

            def receipt(status, charge=False):
                model = CropReceipt(camera_id=crop.camera_id, frame_id=crop.frame_id,
                                    admitted_ns=crop.admitted_ns, roi_id=roi, status=status)
                return send(model, model.http_status, tx if charge else None)

            if tx is None or tx.frame.admitted_ns != crop.admitted_ns:
                return receipt("unknown")
            if roi in tx.seen:
                return receipt("duplicate" if tx.seen[roi] == digest else "conflict")
            grants = {r.roi_id: r for r in tx.reply.requests}
            if roi not in grants:
                return receipt("unknown")
            if tx.closed or tx.clock.expired:
                tx.close_if_ready()
                return receipt("expired")
            if len(image or b"") > grants[roi].max_bytes or len(body)+ENVELOPE > tx.bytes.remaining:
                return receipt("oversized")
            try:
                validate_crop_upload(tx.frame, tx.reply, crop, image)
            except ValueError:
                return receipt("invalid")
            tx.bytes.record("up", body)
            tx.seen[roi] = digest
            if crop.admitted_ns <= request.state.sent <= request.state.start:
                tx.times[roi + "_to_handler_ns"] = request.state.start - request.state.sent
            region = tx.regions[roi]
            region.update(crop_exchange_bytes=len(body), received_ns=perf_counter_ns())
            status = "accepted"
            if crop.status != "ok":
                region.update(state="expired" if crop.status == "expired" else "error",
                              detail=crop.status)
            else:
                try:
                    boxes, elapsed = await predict(image, roi, tx.clock.expires_ns)
                    if tx.closed or tx.clock.expired:
                        tx.close_if_ready()
                        return receipt("expired")
                    tx.times[roi + "_detection_ns"] = elapsed
                    if tx.processing_expired():
                        region.update(state="error", detail="processing time exhausted")
                        return receipt("accepted", True)
                    tx.detector_info = detector.info.copy()
                    mapped = restore(boxes, crop.encoded_size, tx.frame.original_size, crop.rect)
                    tx.crops[roi] = mapped
                    tx.accepted.extend(b for b in mapped if b.confidence >= cfg.accept)
                    region.update(state="processed")
                except TimeoutError:
                    tx.close_if_ready()
                    return receipt("expired")
                except Exception:
                    if tx.closed:
                        return receipt("expired")
                    region.update(state="error", detail="processing error")
                    status = "invalid"
            tx.times[roi + "_processing_ns"] = perf_counter_ns() - request.state.start
            return receipt(status, True)

    @app.get("/results/{camera_id}/{frame_id}")
    async def result(camera_id: str, frame_id: int, response: Response):
        tx = records.get((camera_id, frame_id))
        if tx is None:
            raise HTTPException(404, "unknown frame")
        snapshot = tx.result()
        response.status_code = 200 if tx.closed else 202
        return dict(snapshot, detector=tx.detector_info, settings=tx.settings)

    def live_pending():
        return bool(running) or lock.locked() or any(tx.closed is None for tx in records.values())

    @app.post("/deferred/retain")
    @app.post("/deferred/availability")
    async def retain(request: Request):
        data = await read_control(request, 2048)
        ask = request.url.path.endswith("/retain")
        try:
            msg = (Inquiry if ask else Availability).model_validate_json(bytes(data))
            tx = records.get((msg.camera_id,msg.frame_id))
            if not tx:
                raise HTTPException(404,"unknown frame")
            return (offer if ask else acknowledge)(archive,tx,msg)
        except ValueError as exc:
            raise HTTPException(422,"invalid, duplicate or expired retention message") from exc

    @app.post("/deferred/poll")
    async def poll(request: Request):
        body = await read_control(request, 1024)
        try:
            query = Poll.model_validate_json(bytes(body))
        except ValueError as exc:
            raise HTTPException(422, "invalid poll") from exc
        return archive.poll(query, live_pending())

    @app.post("/deferred/crops")
    async def historical(request: Request):
        crop, image, _, _ = await read_upload(request, CropUpload)
        archive.expire()
        key = crop.camera_id, crop.frame_id, crop.admitted_ns, crop.roi_id
        job = archive.jobs.get(key)
        if not job or job.processing or not job.grant or job.lease_until <= perf_counter_ns():
            return {"status": "duplicate or expired"}
        if live_pending():
            job.lease_until = perf_counter_ns()
            return {"status": "live priority"}
        try:
            validate_crop_upload(job.tx.frame, job.grant, crop, image)
        except ValueError:
            return {"status": "invalid historical crop"}
        if not image:
            return archive.finish(job, "expired" if crop.status in ("missing","expired")
                                  else "error", "original " + crop.status)
        job.processing = True
        async with lock:
            try:
                boxes, _ = await predict(image, crop.roi_id, job.expires)
                mapped = restore(boxes, crop.encoded_size, job.tx.frame.original_size, crop.rect)
            except TimeoutError:
                return archive.finish(job, "expired", "historical inference timed out")
            except Exception:
                return archive.finish(job, "error", "processing failed")
            if perf_counter_ns() >= job.expires:
                return archive.finish(job, "expired", "late historical inference")
            return archive.finish(job, "processed", "", mapped)

    @app.get("/history/{camera_id}/{frame_id}")
    async def history(camera_id: str, frame_id: int):
        archive.expire()
        tx = records.get((camera_id, frame_id))
        if tx is None:
            raise HTTPException(404, "unknown history")
        return {"revisions": tx.history, "availability": getattr(tx,"retention_status",{}),
                "pending": [j.row["roi_id"]
                for j in archive.jobs.values() if j.tx is tx]}

    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--yolo", action="store_true")
    parser.add_argument("--port", type=int, default=8000)
    for name, field in Settings.model_fields.items():
        parser.add_argument("--" + name.replace("_", "-"), type=type(field.default),
                            default=field.default)
    args = vars(parser.parse_args())
    port = args.pop("port")
    yolo = args.pop("yolo")
    cfg = Settings(**args)
    with ThreadPoolExecutor(max_workers=1) as worker:
        # Initialize CUDA on the same thread that will handle every inference.
        detector = worker.submit(Yolo, cfg).result() if yolo else Scripted()
        uvicorn.run(create_app(detector, cfg, worker), host="127.0.0.1", port=port,
                    limit_concurrency=8, access_log=False)


if __name__ == "__main__":
    main()
