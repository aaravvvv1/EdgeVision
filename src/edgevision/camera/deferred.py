"""One voluntary recovery per idle poll. Never attach historical boxes to live results."""

from time import perf_counter_ns
import json

from ..common.accounting import ByteBudget
from ..common.contracts import FrameResponse
from ..common.live import LiveFrame
from ..common.multipart import encode_body
from .encoding import make_crop


class HistoryClient:
    def __init__(self, client, budget=500000):
        self.client = client
        self.budget = ByteBudget(budget)

    def poll(self, live_pending=False, high=95):
        c = self.client
        report = {"events": [], "status": "live priority", "bytes": 0}
        if live_pending:
            return report

        def exchange(path, kind, body, reserve):
            if len(body)+reserve > self.budget.remaining:
                report["status"] = "deferred budget exhausted"
                return None
            event = dict(path=path, up=len(body))
            report["events"].append(event)
            c.link.delay("up", len(body), event, 2000)
            start = perf_counter_ns()
            response = c.http.post(c.base+path, data=body, headers={"Content-Type":kind},
                                   timeout=10, allow_redirects=False)
            event.update(http_ns=perf_counter_ns()-start, status=response.status_code,
                         down=len(response.content))
            self.budget.record("up", body)
            self.budget.record("down", response.content)
            report["bytes"] += len(body)+len(response.content)
            report["overrun"] = max(0,-self.budget.remaining)
            c.link.delay("down", len(response.content), event, 2000)
            return response.json()

        query = dict(camera_id=c.sequence.camera_id, link=c.link.current().model_dump())
        answer = exchange("/deferred/poll", "application/json", json.dumps(query).encode(), 8192)
        if not answer:
            return report
        report.update(status=answer["status"], pending=answer["pending"])
        if "grant" in answer:
            frame = LiveFrame.model_validate_json(json.dumps(answer["frame"]))
            grant = FrameResponse.model_validate_json(json.dumps(answer["grant"]))
            if frame.camera_id != c.sequence.camera_id:
                raise ValueError("wrong camera")
            crop, image = make_crop(c.cache, frame, grant, grant.requests[0], high)
            report.update(frame_id=frame.frame_id, roi_id=crop.roi_id, cache=crop.status)
            out = exchange("/deferred/crops", *encode_body(crop,image), 65536)
            if out:
                report.update(out)
        return report
