"""Video controls, playback, independent history and local exports."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path

import cv2
import streamlit as st

from .analysis import measure, csv_bytes, draw
from .results import panels, detail, download, transfer_summary
from .settings import controls, STORES
from .shell import heading, action
from .walkthrough import sample_story, link_changes
from .video_worker import VIDEO_MB, DURATION, Run, inspect_video, rates, export_video


def reset():
    state = st.session_state
    run = state.get("video_run")
    if run and run.active:
        run.stop.set()
        state.reset_pending = True
        return
    for key in ("video_source","video_run","reset_pending","avi"):
        state.pop(key,None)
    state.movie_id = state.get("movie_id",0)+1


def choose(active):
    state = st.session_state
    upload = st.file_uploader("Upload or replace video",type=["mp4","avi","mov"],
                              max_upload_size=VIDEO_MB,disabled=active,
                              key="movie_"+str(state.get("movie_id",0)))
    sample = Path("data/raw/traffic.mp4")
    use = sample.is_file() and st.button("Use sample video",disabled=active,icon=":material/movie:")
    if (upload or use) and not active:
        name,data = (sample.name,sample.read_bytes()) if use else (upload.name,upload.getvalue())
        reset()
        try:
            state.video_source = inspect_video(name,data)
        except (ValueError,cv2.error,OSError) as exc:
            st.error(str(exc) if isinstance(exc,ValueError) else "Video unavailable. Check its codec.")
    src = state.get("video_source")
    if src:
        st.text(f"{src.name} · {len(src.data):,} B · {src.width} × {src.height} · "
                f"{src.count/src.fps:.1f} s · {src.fps:.2f} fps · {src.count} reported frames")
        with st.expander("Original video · Preview footage",expanded=not active and "video_run" not in state):
            if src.suffix==".mp4":
                st.video(src.data)
            st.image(src.poster,caption="First decoded video frame",width="stretch")
    else:
        st.caption(f"Up to {VIDEO_MB} MiB and {DURATION} s. Codec support depends on OpenCV. Try H.264 MP4.")
    return src


def historical(run):
    st.subheader("Recover earlier unresolved regions")
    st.caption("Switch to Fast Network and poll before expiry. Each click can retrieve one earlier region. The original live result remains unchanged.")
    c = run.client
    if not c:
        return
    c.history.store.purge()
    c.cache.purge()
    st.write(f"{STORES[run.options.storage]} · {len(c.cache.entries)} full frames · "
             f"{c.history.store.used:,} retained region bytes · {c.history.budget.remaining:,} B history allowance left")
    if st.button("Poll historical queue",type="primary",disabled=len(run.polls)>=64):
        try:
            run.recover()
            st.rerun()
        except (ValueError,KeyError,TimeoutError):
            st.error("Historical reply failed the identity or format checks.")
    if run.polls:
        poll = run.polls[-1]
        st.info(f'Latest poll · {poll["status"]} · {poll["bytes"]:,} B · {poll.get("detail","")}')
    revisions = [p for p in run.polls if "revision" in p]
    if revisions:
        index = st.selectbox("Historical result",range(len(revisions)),index=len(revisions)-1,
                             format_func=lambda i:f'Frame {revisions[i]["frame_id"]} · revision {revisions[i]["revision"]}')
        p = revisions[index]
        s = next(s for s in run.samples if s.report["frame"]["admitted_ns"]==p["admitted_ns"])
        a,b = st.columns(2)
        a.image(draw(s),caption="Original live result · saved camera view",width="stretch")
        b.image(draw(s,"history",boxes=p["detections"]),caption=f'Historical revision {p["revision"]} · {p["status"]}',width="stretch")
        sample_story(s,run.polls)
        with st.expander("Technical record for this revision"):
            st.json(p,expanded=False)


def exports(run):
    rows = [measure(s.report) for s in run.samples]
    labels = Counter(b["label"] for s in run.samples if s.report["client_timely"]
                     for b in s.report["result"]["detections"])
    states = Counter(r["state"] for s in run.samples for r in s.report.get("result",{}).get("regions",[]))
    st.caption("Annotated AVI shows sampled frames only, at two samples per second, with source time and frame number. No audio.")
    if "avi" not in st.session_state and st.button("Prepare annotated video"):
        try:
            with st.spinner("Encoding sampled frames…"):
                st.session_state.avi = export_video(run.samples)
        except (cv2.error,ValueError,OSError):
            st.error("MJPEG export unavailable. JSON and CSV records remain available.")
    if "avi" in st.session_state:
        download("Download annotated video",st.session_state.avi,"edgevision-samples.avi","video/x-msvideo")
    a,b,c,d = st.columns(4)
    with a:
        download("Frame CSV",csv_bytes(rows),"frames.csv","text/csv")
    with b:
        data = dict(frames=[s.report for s in run.samples],history=run.polls)
        download("Records JSON",json.dumps(data),"video.json","application/json")
    with c:
        download("Detection summary",json.dumps(dict(timely_class_observations=labels),indent=2),
                 "detections.json","application/json")
    with d:
        download("Inspection summary",json.dumps(dict(states=states,frames=transfer_summary(run.samples)),indent=2),
                 "inspection.json","application/json")


def page(server):
    state = st.session_state
    run = state.get("video_run")
    if state.get("reset_pending") and not (run and run.active):
        reset()
        st.rerun()
    active = bool(run and run.active)
    heading("CAMERA INPUT  /  SEQUENCE","Video Analysis","We inspect selected frames. Playback skips unsampled frames. A link change applies to the next sample or later review.")
    a,b = st.columns([1,1.2])
    with a:
        src = choose(active)
    with b:
        opt = controls("clip",True,active)
    run = state.get("video_run")
    if run:
        run.options = replace(run.options,network=opt.network,deadline=opt.deadline,budget=opt.budget,
                              quality=opt.quality,side=opt.side,mapping=opt.mapping)
    if not server:
        st.warning("Detection server unavailable. Check the launcher.")
    if src:
        st.caption(f"Every {opt.stride} frames · up to {src.estimate(opt.stride)} samples · target at most 2 admissions/s. Storage and method changes require a fresh run.")
    cols = st.columns([1.6,1,1,1,1])
    start = cols[0].button("Start Analysis",type="primary",disabled=active or not src or not server,width="stretch")
    if cols[1].button("Resume" if active and run.pause.is_set() else "Pause", disabled=not active,width="stretch"):
        run.pause.clear() if run.pause.is_set() else run.pause.set()
        st.rerun()
    if cols[2].button("Stop",disabled=not active,width="stretch"):
        run.stop.set()
    replay = cols[3].button("Replay",disabled=active or not run or not server,width="stretch")
    cols[4].button("Reset",on_click=reset,width="stretch")
    if (start or replay) and not active:
        state.pop("avi",None)
        state.video_run = Run(src,opt)
        state.last_source = "Video"
        st.rerun()

    @st.fragment(run_every=.6 if active else None)
    def progress():
        if active and not run.active:
            st.rerun()
        samples = run.samples.copy()
        count = len(samples)
        st.progress(min(1.,count/run.expected),text=f"{run.state} · {count} / {run.expected} samples")
        if run.error:
            st.warning(run.error)
        if not samples:
            return
        rows = [measure(s.report) for s in samples]
        fps,admit = rates(samples,run.elapsed)
        if not active:
            st.subheader("Video summary")
        st.write(f'{sum(r["timely"] for r in rows)} / {count} on time · {sum(r["bytes"] for r in rows):,} live B · '
                 f'{run.client.history.budget.total:,} historical B · {sum(r["requests"] for r in rows)} requests · '
                 f'{sum(r["inspected"] or 0 for r in rows)} inspected · {sum(r["unresolved"] or 0 for r in rows)} unresolved')
        st.caption(f'Observed processing {fps:.2f} samples/s · admission {f"{admit:.2f} fps" if admit else "pending"} · '
                   f'mean handler time {sum(r["processing_ms"] for r in rows)/count:.1f} ms')
        i = count-1 if active else st.selectbox("Review sample",range(count),index=count-1,
                format_func=lambda i:f'Sample {i+1} · source frame {samples[i].report["source_index"]+1}')
        s = samples[i]
        f = s.report["frame"]
        net = f["policy"]["link"]
        st.caption(f'Applied · {f["variant"]} · source frame {s.report["source_index"]+1} · {f["source_timestamp_ms"]} ms · '
                   f'{net["up_mbps"]:g} ↑ / {net["down_mbps"]:g} ↓ Mbps · {net["rtt_ms"]:g} ms RTT · {f["policy"]["deadline_ms"]} ms deadline')
        link_changes(samples)
        panels(s)
        sample_story(s,run.polls)
        if not active:
            if run.options.deferred:
                historical(run)
            with st.expander("Review detections, regions and motion"):
                detail(s,run.polls)
            exports(run)
            action("View Network Communication","Network Communication")
    if run:
        progress()
    if not active and st.button("Open saved replay lab",icon=":material/folder_open:"):
        state.review_mode = True
        st.rerun()
