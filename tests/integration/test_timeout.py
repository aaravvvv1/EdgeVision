import asyncio
import time
from types import SimpleNamespace

from edgevision.server.server import create_app
from edgevision.common.live import LiveFrame, Settings
from edgevision.common.multipart import encode_body
from edgevision.camera.encoding import preview


def test_slow_initial_inference(frames, frame):
    class Slow:
        info = {}

        def predict(self, image, source):
            time.sleep(.5)
            return []

    app = create_app(Slow(), Settings(deadline_ms=100))
    endpoint = next(r.endpoint for r in app.routes if r.path == "/frames")
    size, data = preview(frames[frame], 32, 50)

    async def check():
        start = time.perf_counter_ns()
        meta = LiveFrame(**(frame.model_dump() | {"admitted_ns":start, "variant":"B2"}))
        kind, body = encode_body(meta, data)

        async def stream():
            yield body

        req = SimpleNamespace(headers={"content-type":kind},stream=stream,
                              state=SimpleNamespace(start=start,sent=0))
        answer = await endpoint(req)
        assert answer.status_code == 200
        assert time.perf_counter_ns()-start < 400_000_000

    asyncio.run(check())
