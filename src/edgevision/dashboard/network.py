"""Replay measured request/response pairs. Playback never sends another frame."""
import json
from pathlib import Path
import streamlit as st

from .analysis import measure, csv_bytes, draw, png, Sample
from .protocol import messages, flat, totals, ENDPOINTS, diagram, stages
from .results import download
from .shell import heading, action
from .video_worker import rates
from . import scenarios


def recorded():
    sources = {}
    state = st.session_state
    if state.get("images"):
        sources["Image"] = (state.images,[],[])
    video = state.get("video_run")
    if video and video.samples:
        sources["Video"] = (video.samples.copy(),video.polls.copy(),[])
    demo = state.get("lesson")
    if demo:
        # Older and current lesson files mark the outer record, unlike upload samples.
        t = dict(demo["report"],synthetic=True)
        files = scenarios.FOLDER.glob(t["frame"]["camera_id"]+"-*.jpg")
        media = {p.stem.rsplit("-",1)[1]:p.read_bytes() for p in files}
        from .analysis import shrink
        media["original"] = shrink(scenarios.scene())
        sources["Scripted demo"] = ([Sample(t,media)],[demo["poll"]] if demo["poll"] else [],demo.get("diagnostics",[]))
    return sources


def inspector(rows,identity):
    if not rows:
        st.caption("No confirmed exchange for this selection.")
        return
    st.session_state.position = st.selectbox("Inspect a message",range(len(rows)),
        key="inspect_"+str(identity),
        format_func=lambda i:f'{i+1} · {rows[i]["sender"]} · {rows[i]["message"]}')
    row = rows[st.session_state.position]
    with st.expander("HTTP transaction inspector",expanded=True):
        st.code(f'{row["method"]} {row["endpoint"]}    HTTP {row["status"] or "unconfirmed"}')
        st.caption(f'{row["sender"]} to {row["receiver"]} · {row["body_B"]} B · {row["at_ms"]} ms after camera admission')
        st.json(row["metadata"] if row["metadata"] is not None else {},expanded=1)
        st.json(flat([row])[0],expanded=False)


def page(server):
    heading("NETWORKING  /  HTTP","Network Communication","Transaction playback · completed exchanges only. Refresh to include newly completed video samples.")
    from .conversation import playback
    sources = recorded()
    if not sources:
        st.info("Analyze an image or video, or run a guided demonstration to inspect a real exchange.")
        action("Analyze an Image","Image Analysis",True)
        action("Start Project Demonstration","Faculty demo")
        return
    a,b,c = st.columns([1,2,1])
    default = st.session_state.get("last_source")
    source = a.selectbox("Recording",list(sources),index=list(sources).index(default) if default in sources else 0)
    samples,polls,diagnostics = sources[source]
    i = b.selectbox("Frame and configuration",range(len(samples)),index=len(samples)-1,
        format_func=lambda j:f'Frame {samples[j].report["frame"]["frame_id"]} · {samples[j].report["frame"]["variant"]} · {samples[j].report["frame"]["source_timestamp_ms"]} ms')
    c.button("Refresh records",icon=":material/refresh:")
    sample = samples[i]
    t = sample.report
    if t["synthetic"]:
        st.warning("Scripted test card · genuine local messages with a controlled detector. No YOLO inference.")
    run = st.session_state.get("video_run") if source=="Video" else None
    st.markdown("**Visual Mode** · Recorded messages over an emulated connection")
    playback(sample,polls,run.history_media if run else {})
    if any("frame_id" not in p for p in polls):
        st.caption("Polls without a frame grant appear in the session statistics in Technical Mode.")
    with st.expander("Technical Mode · HTTP inspector, measurements and downloads"):
        technical(server,sample,samples,polls,diagnostics,run,i)


def technical(server,sample,samples,polls,diagnostics,run,i):
    t = sample.report
    if not t["synthetic"]:
        cam = t["camera"]
        st.caption(f'Camera cache at capture · {cam["original_bytes"]:,} B originals · '
                   f'{cam["retained_bytes"]:,} B selected pixels. Current server queue · {server.get("jobs","—")} jobs.')
    rows = messages(t,polls,diagnostics)
    if not rows:
        st.warning(t.get("error") or "No confirmed exchanges for this frame.")
    stats = totals(rows)
    idle_bytes = sum(p.get("bytes",0) for p in polls if "frame_id" not in p)
    if idle_bytes:
        st.caption(f"Session polls without a frame grant · {idle_bytes:,} B extra. See the polling records in networking statistics.")
    if stats["live_B"]!=t["total"]:
        st.error("Incomplete accounting. Inspect the recorded events.")
    cols = st.columns(4)
    for col,label,k in zip(cols,["Uploaded","Downloaded","Live traffic","Historical traffic"],
                           ["upload_B","download_B","live_B","historical_B"]):
        col.metric(label,f"{stats[k]:,} B")
    st.caption(f'Selected frame · confirmed POST bodies only. Diagnostic reads add {stats["diagnostic_B"]:,} B separately. '
               'HTTP headers and physical packets are outside these totals.')
    with st.container(border=True):
        kind = st.selectbox("Message type",["All messages",*dict.fromkeys(r["message"] for r in rows)])
        filtered = [r for r in rows if kind=="All messages" or r["message"]==kind]
        inspector(filtered,(t["frame"]["camera_id"],i,kind,len(rows)))
    st.subheader("Communication record")
    st.dataframe(flat(filtered),hide_index=True,width="stretch")
    st.caption("Times are milliseconds from admission at dispatch or observed reply. HTTP and included server durations appear once on the reply. "
               "JPEG, metadata and framing describe offered bodies. Blank body sizes have no confirmed transfer.")
    res = t.get("result",{})
    m = measure(t)
    timing = rates(samples,run.elapsed)[1] if run else None
    metrics = dict(**m,preview_transmissions=int(m["mode"]!="B0" and any(e["path"]=="/frames" and e.get("up") for e in t["events"])),
        crop_transmissions=sum(1 for e in t["events"] if e["path"]=="/crops" and e.get("up") and e.get("jpeg")),
        skipped=sum(r["state"].endswith("_skipped") for r in res.get("regions",[])),
        expired=sum(r["state"]=="expired" for r in res.get("regions",[])),
        camera_at_capture=t.get("camera",{}),admission_fps=timing,
        history_session_B=sum(p.get("bytes",0) for p in polls)+sum(s.report.get("retention",{}).get("bytes",0) for s in samples))
    # Upload/download keys in the metrics row refer to live traffic alone.
    metrics["post_totals"] = stats
    metrics["unassigned_poll_B"] = idle_bytes
    with st.expander("Processing steps and networking statistics"):
        st.write("Current main API", "Connected" if server else "Offline","· queued jobs",server.get("jobs","—"))
        for line in stages(t,polls):
            st.write("• "+line)
        st.json(metrics)
        st.json(t["frame"]["policy"])
        if polls:
            st.caption("All session polls, including idle polls without a frame grant")
            st.json(polls,expanded=False)
    with st.expander("Compare camera and server information"):
        left,right = st.columns(2)
        left.image(sample.media["original"],caption="Camera only · saved original view",width="stretch")
        left.image(sample.media["preview"],caption="Prepared JPEG · camera",width="stretch")
        if any(e["path"]=="/frames" and e.get("status")==200 for e in t["events"]):
            right.image(sample.media["preview"],caption="Received JPEG",width="stretch")
            right.image(draw(sample,"initial"),caption="Initial boxes on a camera-side rendering",width="stretch")
            if "delivered" in t:
                right.image(draw(sample),caption="Final boxes on a camera-side rendering",width="stretch")
        for name,data in sample.media.items():
            if name.startswith("r") and name[1:].isdigit():
                left.image(data,caption=f"{name} · camera crop")
            if name.startswith("retained_"):
                left.image(data,caption=name+" · recorded thumbnail at acknowledgement")
            if any(e.get("roi_id")==name and e.get("jpeg") and e.get("status")==200 for e in t["events"]):
                right.image(data,caption=f"{name} · received high-quality JPEG")
        if run:
            for index,p in enumerate(polls):
                if p.get("frame_id")==t["frame"]["frame_id"] and index in run.history_media:
                    right.image(run.history_media[index],caption="Historical JPEG · "+p["roi_id"])
        if "history" in sample.media:
            right.image(sample.media["history"],caption="Historical JPEG")
        st.json(dict(requests=res.get("requests",[]),final=res.get("detections",[])),expanded=False)
    with st.expander("Protocol reference"):
        for path,(method,ask,answer) in ENDPOINTS.items():
            suffix = "/{camera_id}/{frame_id}" if method=="GET" else ""
            st.markdown(f"**{method} {path}{suffix}** · {ask} → {answer}")
    if rows:
        cols = st.columns(5)
        with cols[0]:
            download("Event CSV",csv_bytes(flat(rows)),"communication.csv","text/csv")
        with cols[1]:
            download("Transaction",json.dumps(dict(report=t,messages=rows,polls=polls)),"transaction.json","application/json")
        with cols[2]:
            download("Metrics",json.dumps(metrics),"network.json","application/json")
        with cols[3]:
            download("Flow PNG",diagram(rows),"transaction.png","image/png")
        with cols[4]:
            download("Annotated PNG",png(draw(sample)),"result.png","image/png")
