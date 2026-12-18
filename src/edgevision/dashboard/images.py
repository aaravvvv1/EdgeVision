"""Local upload and same-pixel image comparisons through the HTTP camera."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import streamlit as st

from .analysis import analyze, png, draw, csv_bytes, comparison
from .media import IMAGE_MB, decode_image
from .results import panels, detail, download, transfer_summary, compare_view
from .settings import controls
from .shell import action, heading
from .walkthrough import image_steps, METHODS


def clear():
    state = st.session_state
    for key in ("still","images"):
        state.pop(key,None)
    state.image_id = state.get("image_id",0)+1


def page(server):
    heading("CAMERA INPUT  /  STILL","Image Analysis","Send a preview, inspect selected crops and compare four ways to send the same pixels.")
    state = st.session_state
    left,right = st.columns([1,1.15])
    with left:
        key = "upload_image_"+str(state.get("image_id",0))
        file = st.file_uploader("Upload or replace image",type=["jpg","jpeg","png","webp"],
                                max_upload_size=IMAGE_MB,key=key)
        bus = Path(sys.prefix)/"Lib/site-packages/ultralytics/assets/bus.jpg"
        sample = bus.is_file() and st.button("Use sample image",icon=":material/image:")
        if sample or file is not None:
            data,name = (bus.read_bytes(),bus.name) if sample else (file.getvalue(),file.name)
            identity = sha256(data).hexdigest(),name
            if state.get("still",{}).get("identity") != identity:
                clear()
                try:
                    state.still = dict(identity=identity,pixels=decode_image(name,data),size=len(data))
                except ValueError as exc:
                    st.error(str(exc))
        if "still" in state:
            info = state.still
            h,w = info["pixels"].shape[:2]
            st.text(f'{info["identity"][1]}  ·  {info["size"]:,} B  ·  {w} × {h} px')
            st.button("Clear Image",on_click=clear,icon=":material/delete:")
    with right:
        options = controls("still")
        st.caption("Motion is unavailable on a single image. Use Video Analysis for earlier-frame recovery.")
        busy = getattr(state.get("video_run"),"active",False)
        disabled = not server or "still" not in state or busy
        if not server or busy:
            st.warning("Wait for the camera and server to be ready.")
        run = st.button("Analyze Image",type="primary",width="stretch",disabled=disabled)
        compare = st.button("Compare Transmission Methods",width="stretch",disabled=disabled)
    if "still" not in state:
        return
    if run or compare:
        state.pop("images",None)
        progress = st.progress(0)
        try:
            state.images = analyze(state.still["pixels"],options,compare,progress=progress.progress)
            state.last_source = "Image"
        except Exception as exc:
            st.error(f"Analysis interrupted. Check the local server and try again. {type(exc).__name__}")
        finally:
            progress.empty()
    if not state.get("images"):
        st.image(state.still["pixels"],channels="BGR",width=480,caption="Camera preview · orientation corrected")
        return
    samples = state.images
    if len(samples)>1:
        compare_view(samples)
        idx = st.selectbox("Inspect method",range(len(samples)),index=len(samples)-1,
                           format_func=lambda i:samples[i].report["frame"]["variant"])
    else:
        idx = 0
    s = samples[idx]
    mode = s.report["frame"]["variant"]
    st.subheader(f"Recorded result · {mode} · {METHODS[mode]}")
    image_steps(s)
    with st.expander("Original, server input and final detections · enlarged"):
        panels(s)
    with st.expander("Detection, region and inspection details"):
        detail(s)
    cols = st.columns(4)
    with cols[0]:
        download("Annotated image",png(draw(s)),"annotated.png","image/png")
    if len(samples)==1:
        with cols[1]:
            download("Measurements",csv_bytes(comparison(samples)),"image.csv","text/csv")
        with cols[2]:
            download("Transaction JSON",json.dumps(s.report),"image.json","application/json")
        with cols[3]:
            download("Summary",transfer_summary(samples),"image.txt","text/plain")
    action("View Network Communication","Network Communication")
