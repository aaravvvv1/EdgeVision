"""One voluntary recovery per idle poll. Never attach historical boxes to live results."""

from time import perf_counter_ns
import requests
import json

from ..common.accounting import ByteBudget
from ..common.contracts import FrameResponse
from ..common.live import LiveFrame
from ..common.multipart import encode_body
from .encoding import make_crop
from .retention import RegionStore, identity
from ..common.retention import Plan, Inquiry, Availability


class HistoryClient:
    def __init__(self, client, budget=500000, mode=None, region_bytes=16<<20, ttl_ms=18000):
        if mode not in (None,"region","full") or not 0 < ttl_ms <= 20000:
            raise ValueError("invalid retention configuration")
        self.mode, self.ttl_ms = mode, ttl_ms
        self.store = RegionStore(region_bytes)
        self.client = client
        self.budget = ByteBudget(budget)

    def exchange(self, report, path, kind, body, reserve, crop=None, image=None):
        c = self.client
        if len(body)+reserve > self.budget.remaining:
            report["status"] = "deferred budget exhausted"
            return None
        event = dict(path=path, attempted_bytes=len(body))
        if getattr(c,"trace",False):
            event.update(before_upload_ns=perf_counter_ns(), jpeg=len(image or b""),
                         metadata=len(crop.model_dump_json().encode()) if crop else len(body),
                         request=crop.model_dump() if crop else json.loads(body))
        report["events"].append(event)
        try:
            c.link.delay("up", len(body), event, 2000)
            start = perf_counter_ns()
            if getattr(c,"trace",False):
                event["dispatch_ns"] = start
            response = c.http.post(c.base+path, data=body, headers={"Content-Type":kind},
                                   timeout=10, allow_redirects=False)
        except (requests.RequestException, TimeoutError) as exc:
            report.update(status="communication error", error=str(exc), bytes_complete=False)
            return None
        event.update(http_ns=perf_counter_ns()-start, status=response.status_code,
                     up=len(body), down=len(response.content))
        if getattr(c,"trace",False):
            event["server_ns"] = int(response.headers.get("X-Server-Ns",0))
            try:
                event["reply"] = response.json()
            except ValueError:
                event["reply"] = None
            if image:
                self.review_jpeg = image
        self.budget.record("up", body)
        self.budget.record("down", response.content)
        report["bytes"] += len(body)+len(response.content)
        report["overrun"] = max(0,-self.budget.remaining)
        try:
            c.link.delay("down", len(response.content), event, 2000)
            if getattr(c,"trace",False):
                event["received_ns"] = perf_counter_ns()
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, TimeoutError, ValueError) as exc:
            report.update(status="communication error", error=str(exc))
            return None

    def oldest(self, fallback):
        cache = self.client.cache
        cache.purge()
        return next(iter(cache.entries),(None,fallback))[1]

    def retain(self, frame, result):
        """Two small exchanges after version zero. Never use a diagnostic GET as a grant."""
        start = perf_counter_ns()
        self.store.purge()
        log = dict(events=[],bytes=0,status="no offer",mode=self.mode,available=[],queued=[])
        key = frame.model_dump(include={"camera_id","frame_id","admitted_ns"})
        def send(route,msg):
            return self.exchange(log,"/deferred/"+route,"application/json",
                                 msg.model_dump_json().encode(),2048)
        try:
            if not any(r["state"] in ("expired","deadline_skipped","budget_skipped")
                       for r in result["regions"]):
                return log
            answer = send("retain",Inquiry(**key,oldest=self.oldest(frame.frame_id+1)))
            if not answer:
                return log
            plan = Plan.model_validate_json(json.dumps(answer))
            frame.require_same_frame(plan)
            if plan.mode != self.mode or perf_counter_ns() >= plan.expires_ns:
                raise ValueError("wrong mode or expired plan")
            log["plan"] = plan.model_dump()
            expires = min(plan.expires_ns,start+self.ttl_ms*1_000_000)
            if self.mode=="full":
                expires = min(expires,frame.admitted_ns+self.client.cache.ttl_ns)
            log["expires_ns"] = expires
            for item in plan.regions:
                try:
                    if self.mode=="full":
                        self.client.cache.get(frame)
                    elif not self.store.keep(frame,item,expires,self.client.cache):
                        continue
                    log["available"].append(item.roi_id)
                except (TimeoutError,KeyError):
                    continue
            if perf_counter_ns()>=expires:
                raise TimeoutError("expired before acknowledgement")
            ack = send("availability",Availability(**key,available=tuple(log["available"]),
                                                   expires_ns=expires))
            if ack:
                log.update(ack)
        except (ValueError,TimeoutError) as exc:
            log.update(status="invalid retention",error=str(exc))
        finally:
            for roi in set(log["available"])-set(log["queued"]):
                self.store.drop(identity(frame,roi))
            log.update(pixel_bytes=self.store.used,elapsed_ms=(perf_counter_ns()-start)/1e6)
        return log

    def poll(self, live_pending=False, high=95):
        c = self.client
        report = {"events": [], "status": "live priority", "bytes": 0}
        if live_pending:
            return report

        self.review_jpeg = None
        query = dict(camera_id=c.sequence.camera_id, link=c.link.current().model_dump())
        self.store.purge()
        if self.mode=="full":
            query["oldest"] = self.oldest(2**63-1)
        answer = self.exchange(report,"/deferred/poll", "application/json", json.dumps(query).encode(), 8192)
        if not answer:
            return report
        report.update(status=answer["status"], pending=answer["pending"])
        if "grant" in answer:
            frame = LiveFrame.model_validate_json(json.dumps(answer["frame"]))
            grant = FrameResponse.model_validate_json(json.dumps(answer["grant"]))
            if frame.camera_id != c.sequence.camera_id:
                raise ValueError("wrong camera")
            if getattr(c,"trace",False):
                report.update(camera_id=frame.camera_id, admitted_ns=frame.admitted_ns)
            if self.mode=="region":
                crop,image = self.store.serve(frame,grant,high)
            else:
                crop,image = make_crop(c.cache, frame, grant, grant.requests[0], high)
            report.update(frame_id=frame.frame_id, roi_id=crop.roi_id, cache=crop.status)
            out = self.exchange(report,"/deferred/crops", *encode_body(crop,image), 65536, crop, image)
            if out:
                if "revision" in out:
                    if any(out[k]!=getattr(frame,k) for k in ("camera_id","frame_id","admitted_ns")) or out["roi_id"]!=crop.roi_id:
                        raise ValueError("mismatched historical revision")
                    self.store.drop(identity(frame,crop.roi_id))
                report.update(out)
        return report
