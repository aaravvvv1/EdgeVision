"""Faculty console. No source imagery is sent to the detector outside the protocol."""

from heapq import nlargest
from pathlib import Path
import json
import sys

import requests
import streamlit as st

from edgevision import __version__
from edgevision.common.live import VARIANTS, Policy
from edgevision.common.network import Profile
from edgevision.dashboard.session import PORT, Session
from edgevision.dashboard.inspection import faculty, legend, describe as region_details, state as region_state, KEY


st.set_page_config(page_title="EdgeVision · Inspection lab", layout="wide", page_icon="◉")
st.markdown("""<style>
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebarUserContent"]{padding-top:1rem!important}
[data-testid="stMetricLabel"]{color:#415d70}
[data-testid="stToolbar"]{display:none}
.block-container{padding:2rem 2.2rem 3rem;max-width:1720px}
[data-testid="stSidebar"]{background:#eff4f7}
[data-testid="stSidebar"] .block-container,[data-testid="stSidebarUserContent"]{padding-top:1.6rem}
[data-testid="stMetric"]{border:1px solid #d7e2eb;padding:12px 16px;border-radius:12px;background:white}
[data-testid="stMetricValue"]{font-size:1.65rem;font-weight:650;color:#103551}
.banner{padding:20px 24px;background:#102d47;border-radius:16px;color:white;margin-bottom:6px}
.banner b{font-size:27px;letter-spacing:-1px}.banner span{color:#76e3c9;letter-spacing:2px;font-size:12px}
.banner p{color:#d4e5f0;margin:5px 0 0;font-size:15px}
.stButton button[kind="primary"]{background:#08796c;border-color:#08796c}
</style>""", unsafe_allow_html=True)
state = st.session_state
session = state.get("session")
playing = bool(session and session.worker.is_alive())
mode = st.segmented_control("Workspace",["Live replay","Faculty demo"],default="Live replay",
                            disabled=playing,label_visibility="collapsed")
if mode=="Faculty demo":
    faculty()
    st.stop()
try:
    health = None
    with requests.Session() as probe:
        probe.trust_env = False
        response = probe.get(f"http://127.0.0.1:{PORT}/health", timeout=1, allow_redirects=False)
        response.raise_for_status()
        health = response.json()
        if not isinstance(health, dict) or not isinstance(health.get("detector"), dict):
            health = None
except requests.RequestException:
    health = None


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def saved():
    files = Path("runs").glob("cam-*/*/summary.json")
    return [p.parent for p in nlargest(160, files, key=lambda p: p.stat().st_mtime_ns)]


def describe(path):
    return f"{path.parent.name[4:12]}   /   {path.name}"


with st.sidebar:
    st.subheader("Replay controls")
    bus = Path(sys.prefix)/"Lib/site-packages/ultralytics/assets/bus.jpg"
    files = [p for p in Path("data/raw").glob("*") if p.suffix.lower() in
             (".mp4",".avi",".mkv",".mov",".jpg",".png",".jpeg",".webp",".bmp") and p.is_file()]
    if bus.is_file():
        files.append(bus)
    if not files:
        st.warning("Add an authorized image or video to data/raw and refresh.")
    source = st.selectbox("Local source",files,format_func=lambda p:p.name,disabled=playing)
    variant = st.selectbox("Recovery configuration", VARIANTS, index=3)
    stride = st.number_input("Sample every N frames", 1, 120, 15, disabled=playing)
    st.caption("Authorized files in data/raw · target 2 FPS")
    st.markdown("#### Emulated link")
    u,d = st.columns(2)
    up = u.selectbox("Up · Mbps",[.5,1.,2.,5.,0.],2)
    down = d.selectbox("Down · Mbps",[.5,1.,2.,5.,0.],3)
    rtt = u.selectbox("RTT · ms",[0,20,80,150],1)
    deadline = d.selectbox("Live · ms",[300,600,1000,5000],2)
    budget = st.number_input("Live budget · bytes",1000,5000000,600000,1000)
    st.caption("0 Mbps disables pacing. B0 is uncapped.")
    with st.expander("Encoding and jitter"):
        side = st.select_slider("Preview long side", [240,320,480,640,800],480)
        quality = st.slider("JPEG quality",10,95,45)
        jitter = st.slider("Jitter · ms",0,100,0)
    mapping = st.toggle("Inspection overlay", True)
    deferred = st.toggle("Defer unresolved regions", False,disabled=playing)
    retention = st.selectbox("Historical storage",["region","full","legacy"],disabled=playing or not deferred,
                             format_func=lambda x:{"region":"Retain regions","full":"Managed full frames",
                                                   "legacy":"Phase 4 full frames"}[x])
    options = dict(variant=variant, side=side, quality=quality, stride=stride,retention=retention,
                   network=Profile(up_mbps=up,down_mbps=down,rtt_ms=rtt,jitter_ms=jitter),
                   policy=Policy(deadline_ms=deadline, communication_ms=deadline,
                                 processing_ms=deadline,budget=budget,mapping=mapping,deferred=deferred))
    if session:
        session.options = options
    st.caption("Changes apply at the next frame or idle poll.")

status = ("Paused" if session.pause.is_set() else "Playing") if playing else (session.state if session else "Ready")
detector = health["detector"] if health else {}
st.markdown(f"""<div class="banner"><span>EDGEVISION   v{__version__}   /   LOCAL RESEARCH LAB</span>
<br><b>Selective region recovery</b>
<p>Inspect uncertain detections and unexplained motion under a controlled link budget.</p>
<p>Camera · {status} &nbsp; / &nbsp; Server · {'Online' if health else 'Offline'} &nbsp; / &nbsp;
{detector.get('model','No model')} · {detector.get('device','GPU unavailable')} · {detector.get('tensor_device','')}</p></div>""",
            unsafe_allow_html=True)
a,b,c,d,e = st.columns([1,1,1,1,2])
start = a.button("Start", type="primary", disabled=playing or not health or source is None, width="stretch")
again = d.button("Replay", disabled=playing or not health or source is None, width="stretch")
if start or again:
    state.session = Session(source, options)
    st.rerun()
if b.button("Resume" if playing and session.pause.is_set() else "Pause",
            disabled=not playing, width="stretch"):
    session.pause.clear() if session.pause.is_set() else session.pause.set()
    st.rerun()
if c.button("Stop",disabled=not playing,width="stretch"):
    session.stop.set()
    st.rerun()
e.caption(f"Next · {variant}   /   {up:g} ↑   {down:g} ↓ Mbps   /   {rtt} ms")
if not health:
    st.warning("Detection server unavailable. Check the launcher, then refresh this page.")
if session and session.error:
    st.error(session.error)
if st.sidebar.button("Refresh saved evidence") or "saved" not in state:
    state.saved = saved()
paths = state.saved
if session and session.paths:
    current = list(session.paths.copy())
    paths = current[::-1] + [p for p in paths if p not in current]
if not paths and not playing:
    st.info("Start an authorized replay to collect the first measurements.")
    st.stop()
if not playing:
    default = 0 if session else next((i for i,p in enumerate(paths)
                                     if p.name.endswith("-P") and (p.parent/"0-B0").exists()),0)
    selected = st.selectbox("Recorded evidence · camera / frame and configuration",paths,
                            index=default,format_func=describe)
else:
    selected = None


def show_pair(left, right, names, path):
    for column, (name, label) in zip((left,right), names):
        column.markdown("**"+label+"**")
        if (path/name).is_file():
            column.image(str(path/name),width="stretch")
        else:
            column.caption("No artifact for this frame.")


@st.fragment(run_every=.7 if playing else None)
def panel():
    if playing and not session.worker.is_alive():
        st.rerun()
    if playing and not session.paths:
        st.info("Waiting for the first completed transaction…")
        return
    path = session.paths[-1] if playing else selected
    try:
        data = load(path/"summary.json")
    except (OSError, ValueError):
        st.warning("This saved record is unreadable. Refresh saved evidence and choose another frame.")
        return
    f = data["frame"]
    res = data.get("result",{})
    policy = f.get("policy") or {}
    net = policy.get("link",{})
    label = "Synthetic" if data.get("synthetic") or res.get("detector",{}).get("model")=="scripted" else "Recorded"
    st.caption(f"{label} · {f['variant']} · frame {f['frame_id']} · source {f['source_timestamp_ms']} ms"
               f"   |   {net.get('up_mbps',0)} ↑  {net.get('down_mbps',0)} ↓ Mbps · {net.get('rtt_ms',0)} ms RTT"
               f"   |   {policy.get('budget','—')} B · {policy.get('deadline_ms','—')} ms deadline")
    if data.get("inspection_error"):
        st.warning("Server result could not be confirmed. Check Events or the saved summary.")
    if data.get("error"):
        st.warning(data["error"])
    if not res or not res.get("complete"):
        st.warning("No final result. This frame remains unassessed.")
        st.caption(f'Known live POST bodies · {data["total"]:,} B · attempted time {data["transaction_ns"]/1e6:.1f} ms')
        st.json(data)
        return
    same_session = bool(session and session.client and session.client.sequence.camera_id == f["camera_id"])
    metrics = res.get("inspection",{})
    m = st.columns(4)
    m[0].metric("Live bodies",f"{data['total']:,} B")
    m[1].metric("End to end",f"{data['transaction_ns']/1e6:.1f} ms")
    m[2].metric("Inspected / candidates",f"{metrics.get('inspected','—')} / {len(res['regions'])}")
    m[3].metric("Client deadline","Met" if data.get("client_timely") else
                ("Late" if data["transaction_ns"] > policy.get("deadline_ms", 60000)*1e6 else
                 "Undelivered" if data.get("error") or "delivered" in data else "Unverified"))
    view, images, details, history, compare, log = st.tabs(
        ["Inspection","Camera & crops","Link timing","History","Baselines","Events"])
    with view:
        left,right = st.columns(2)
        preview_label = "Server input · full JPEG" if f["variant"] == "B0" else "Server input · compressed preview"
        show_pair(left,right,[("preview.jpg",preview_label),("inspection.png","Inspection status · camera overlay")],path)
        st.caption("Accepted predictions can be wrong. Unassessed space may contain missed objects and implies no safety guarantee.")
        legend()
        if res["regions"]:
            roi = st.selectbox("Inspect a region",res["regions"],
                   format_func=lambda r:r["roi_id"]+" · "+KEY[region_state(r)][1])
            region_details(data,roi,[load(p) for p in path.parent.glob("history-*.json")])
            control_record = data.get("retention",{})
            if control_record:
                st.caption(f'Retention control · {control_record["bytes"]:,} B · {len(control_record["queued"])} queued at acknowledgement')
                if same_session and not playing and st.button("Check current historical status"):
                    try:
                        client = session.client
                        url = client.base+f'/history/{f["camera_id"]}/{f["frame_id"]}'
                        response = client.http.get(url,timeout=3,allow_redirects=False)
                        response.raise_for_status()
                        current = response.json()["availability"].get(roi["roi_id"],"not selected")
                        st.info(f'{roi["roi_id"]} · {current} · {len(response.content):,} diagnostic bytes')
                    except requests.RequestException:
                        st.warning("This historical record is unavailable or has left the server cache.")
            st.dataframe([{k:r.get(k) for k in ("roi_id","reason","state","priority","estimated_jpeg","crop_exchange_bytes","detail")}
                          for r in res["regions"]],hide_index=True)
    with images:
        show_pair(*st.columns(2),[("original.png","Camera only · original"),("motion.png","Camera · temporal evidence")],path)
        if (path/"comparison.png").exists():
            st.image(str(path/"comparison.png"),width="stretch")
        st.caption(f'Initial detections · {len(res["initial"])} before thresholding   /   '
                   f'Final live detections · {len(res["detections"])} at server closure. '
                   'Only timely client deliveries count in evaluation.')
        for roi in res["requests"]:
            name = roi["roi_id"]
            sent = any(e.get("roi_id") == name and e.get("up") and e.get("jpeg") for e in data["events"])
            label = "high-quality JPEG sent" if sent else "no confirmed JPEG transfer"
            show_pair(*st.columns(2),[(name+".jpg",name+" · "+label),(name+"-detections.png","Crop predictions")],path)
    posts = [x for x in data["events"] if x["path"] in ("/frames","/crops")]
    with details:
        a,b,c = st.columns(3)
        a.metric("Uplink",f"{data['uplink']:,} B")
        b.metric("Downlink",f"{data['downlink']:,} B")
        c.metric("Deferred · session",f"{session.client.history.budget.total:,} B" if same_session else "—")
        st.caption("Measured HTTP and server times overlap. Emulated delay is added separately. Missing times indicate no confirmed response.")
        st.dataframe([dict(endpoint=x["path"],jpeg_B=x.get("jpeg"),metadata_B=x.get("metadata"),
                          localhost_ms=x["http_ns"]/1e6 if "http_ns" in x else None,
                          server_ms=x["server_ns"]/1e6 if "server_ns" in x else None,
                          emulated_ms=x.get("up_wait_ms",0)+x.get("down_wait_ms",0)) for x in posts])
        st.write("Server stages (ms)",{k:round(v/1e6,3) for k,v in res["timings_ns"].items()})
        st.caption(f"Motion {data.get('motion_ns',0)/1e6:.2f} ms · grid {data.get('motion_grid_bytes',0)} B. HTTP includes server time. Emulation excludes packet overhead.")
    with history:
        st.markdown("#### Historical revisions only")
        st.caption("Finish or stop live replay before polling. Restore the link and poll using the same camera session.")
        if st.button("Poll historical queue",disabled=playing or not same_session or not session.deferred or not health):
            try:
                session.recover()
            except Exception as exc:
                st.error(str(exc))
        if same_session and session.history:
            st.write("Latest poll",session.history[-1]["status"],"·",session.history[-1]["bytes"],"bytes")
        archives = sorted([*path.parent.glob("history-*.json"), *path.parent.glob("expiry.json")],
                          key=lambda p: p.stat().st_mtime_ns)
        control = sum(load(p).get("retention",{}).get("bytes",0) for p in path.parent.glob("*/summary.json"))
        st.caption(f"Captured historical communication · {control+sum(load(p).get('bytes',0) for p in archives):,} B including {control:,} B retention control")
        if archives:
            choice = st.selectbox("Historical event",archives,format_func=lambda p:p.name,index=len(archives)-1)
            revision = load(choice)
            old = next(path.parent.glob(str(revision.get("frame_id"))+"-*/original.png"),None)
            if old and "revision" in revision:
                prior = load(old.parent/"summary.json")
                first, second = st.columns([1,2])
                first.image(str(old),width="stretch",caption="Historical camera frame")
                second.markdown(f"**Historical revision {revision.get('revision','—')} · {revision.get('status')}**")
                second.write("Live outcome",revision.get("original_state"),"· ROI",revision.get("roi_id"))
                second.write("Original time (ms)",prior["frame"]["source_timestamp_ms"])
                second.caption("This revision cannot change the original live decision.")
                second.write("Historical detections", revision.get("detections", []))
            st.json(revision)
        else:
            st.info("No saved historical polls for this camera.")
    with compare:
        st.caption("Same source pixels within this run. No ground-truth evaluation.")
        rows = []
        for other in path.parent.glob("*/summary.json"):
            record = load(other)
            if data.get("source_pixels_sha256") and record.get("source_pixels_sha256") == data["source_pixels_sha256"]:
                rows.append(dict(mode=record["frame"]["variant"],live_B=record["total"],
                                 latency_ms=round(record["transaction_ns"]/1e6,2),
                                 requests=len(record.get("result",{}).get("requests",[]))))
        st.dataframe(rows,hide_index=True)
        if rows:
            st.bar_chart(rows,x="mode",y="live_B",color="#137a71")
    with log:
        st.dataframe(data["events"],hide_index=True)
        st.json(res["regions"],expanded=False)
        st.download_button("Export frame summary",json.dumps(data,indent=2),"summary.json")
        st.download_button("Export communication log",json.dumps(data["events"],indent=2),"events.json")


panel()
