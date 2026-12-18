"""Small reusable teaching visuals. The road photo is only an analogy."""
from base64 import b64encode
from html import escape
from pathlib import Path
import sys

import streamlit as st

BUS = Path(sys.prefix)/"Lib/site-packages/ultralytics/assets/bus.jpg"


def street(view="whole"):
    if not BUS.exists():
        return '<div class="ev-empty">Road camera · sample unavailable</div>'
    src = b64encode(BUS.read_bytes()).decode("ascii")
    return (f'<div class="ev-street {view}"><img src="data:image/jpeg;base64,{src}" '
            'alt="Illustration using a bus and pedestrians on a street"><span></span></div>')


def road_problem():
    st.html(f"""<section class="ev-cover">
    <div><div class="eyebrow">EDGEVISION &nbsp; / &nbsp; ROAD CAMERAS</div>
    <h1>What if the camera sees more than the link can carry?</h1>
    <p>A pedestrian steps beside a bus. Sending the entire frame can take too long.
    A small preview may hide the very detail we need.</p></div>
    {street("focus")}</section>""")


def routes(which="both"):
    lanes = []
    if which!="selective":
        lanes.append(("Full image",["Camera captures","Whole image sent","Server detects"]))
    if which!="full":
        lanes.append(("EdgeVision",["Camera sends preview","Server checks","Crop if needed","Result"]))
    html = ""
    for label,steps in lanes:
        items = "<i>›</i>".join(f"<span>{s}</span>" for s in steps)
        html += f'<div class="ev-route"><strong>{label}</strong>{items}</div>'
    st.html(f'<div class="ev-routes">{html}</div>')


def timeline(steps,start=1):
    """Non-animated local states. Message movement is reserved for recorded HTTP."""
    blocks = "".join(f'<div><b>{i:02}</b><strong>{escape(title)}</strong><p>{escape(body)}</p></div>'
                     for i,(title,body) in enumerate(steps,start))
    st.html(f'<div class="ev-timeline">{blocks}</div>')


def bars(values,unit):
    largest = max([v for _,v in values]+[1])
    chart = ""
    for name,value in values:
        chart += (f'<div><strong>{escape(name)}</strong><span><i style="width:{100*value/largest:.3f}%"></i></span>'
                  f'<b>{value:,} {escape(unit)}</b></div>')
    st.html(f'<div class="ev-bars">{chart}</div>')


def backend():
    with st.expander("How the Backend Works"):
        st.write("One laptop plays three roles. Streamlit displays the controls, a camera program owns the images, "
                 "and a separate FastAPI program answers requests. Paths below start in src/edgevision.")
        sections = [
            ("1 · Capture and compress", [
                ("dashboard/app.py · images.page and videos.page","Streamlit runs the selected page. A button starts image analysis or a serial video worker. Reviewing a result does not run the detector again."),
                ("camera/camera.py · Client.run","The camera assigns an identity to each frame before compression. FrameCache.put in camera/frame_cache.py keeps a bounded copy of its original pixels."),
                ("camera/encoding.py · preview and jpeg","OpenCV shrinks the longest side and uses lossy JPEG encoding. This saves bytes but can remove detail. The full-image baseline keeps the resolution.")
            ]),
            ("2 · Ask the server", [
                ("server/server.py · create_app, frames and crops","An endpoint is an address for one operation. The camera starts HTTP requests on this laptop. POST /frames carries a JPEG and metadata. The server returns instructions in its reply. POST /crops carries the next crop or a failure notice."),
                ("server/detector.py · Yolo.predict","The server runs the frozen network on the GPU. It produces rectangles, class labels and scores. A high score can still be wrong."),
                ("server/candidate.py · generate","A weak score or motion unexplained by accepted boxes can suggest a closer look. Motion needs two samples. B2 uses only scores."),
                ("server/scheduler.py · schedule","The scheduler compares expected cost with the remaining bytes and time. Even a useful region can miss its opportunity.")
            ]),
            ("3 · Retrieve the right pixels", [
                ("camera/encoding.py · make_crop","The reply describes corners as fractions of the original width and height. The camera checks the frame key and grant, converts to pixel bounds and reads that rectangle from the cache."),
                ("server/fusion.py · restore and combine","The server translates local crop boxes back to the original image and combines overlapping predictions. An inspection can end without a new accepted object."),
                ("server/ledger.py · Transaction.close_if_ready","The server closes the live decision. Unresolved areas remain explicit. A blank area is no guarantee that nothing is there.")
            ]),
            ("4 · Review an earlier frame", [
                ("server/retention.py · offer and acknowledge","The camera asks what to save. The server replies with selected rectangles. The camera confirms which pixels it could keep."),
                ("camera/retention.py · RegionStore.keep and serve","A small copy can outlive the full frame. Camera, frame, admission time and region must match. The camera never uses a newer frame as a replacement."),
                ("camera/deferred.py · HistoryClient.poll","While idle the camera asks for a job. If granted, it sends an earlier crop under a separate allowance. Live work has priority."),
                ("server/deferred.py · Archive.finish","The historical answer receives its own revision. Expiry can also be recorded. The original live result stays intact.")
            ])
        ]
        for name,rows in sections:
            st.subheader(name)
            for source,explanation in rows:
                st.write(explanation)
                st.caption(source)
            if name.startswith("3"):
                st.code("frame.require_same_frame(reply)\nimage = cache.get(frame)\ndata = jpeg(image[y:bottom, x:right], high)",language="python")
                st.caption("Selected lines from make_crop. Bounds and availability checks are omitted here.")
