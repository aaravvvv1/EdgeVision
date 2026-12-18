"""A camera-side review of live evidence and historical revisions."""
import json

from PIL import Image, ImageDraw
import streamlit as st

from . import scenarios
from .scenarios import fixture_server, run, scene
from ..common.inspection import COLORS

KEY = {
    "preview":("#087E72","Accepted preview","The model accepted this prediction. It can be wrong."),
    "requested":("#A87900","Selected","The server asked for a sharper look."),
    "recovered":("#1964C7","Recovered","A crop prediction survived fusion. Accuracy needs labels."),
    "inconclusive":("#7453BD","Inconclusive · stripes","The crop produced no accepted new prediction."),
    "bytes":("#B54B12","Data allowance exceeded","Remaining bytes could not cover this crop."),
    "deadline_skipped":("#C03055","Insufficient time","The estimated work would exceed a time allowance."),
    "count":("#8E4C25","Request limit","The frame already reached its request count."),
    "retained":("#9333ea","Retained · purple border","The camera acknowledged local pixels for later use."),
    "pending":("#7A4C98","Awaiting recovery","The server has a pending historical job."),
    "expired":("#9A3241","Expired or unavailable","The pixels, time or queue space ran out."),
    "error":("#AB247A","Error","See the event details for the exact cause."),
    "unassessed":("#536878","Not assessed","No candidate evidence here. Objects may still be present."),
}


for name,code in {"bytes":"budget_skipped","count":"request_limit","preview":"accepted_preview",
                  "recovered":"recovered","inconclusive":"inconclusive","deadline_skipped":"deadline_skipped",
                  "requested":"requested","expired":"expired","unassessed":"not_assessed"}.items():
    KEY[name] = (COLORS[code],*KEY[name][1:])


def state(row):
    if row["state"]=="budget_skipped":
        return "count" if row.get("detail")=="request limit" else "bytes"
    return row["state"]


def legend():
    with st.expander("How to read the inspection map"):
        cols = st.columns(2)
        for i,(color,label,detail) in enumerate(KEY.values()):
            cols[i%2].markdown(f'<span style="color:{color}">■</span> **{label}** · {detail}',
                                unsafe_allow_html=True)


def describe(t, row, polls=()):
    roi = row["roi_id"]
    log = t.get("retention",{})
    events = [e for e in polls if e.get("frame_id")==t["frame"]["frame_id"]
              and e.get("roi_id")==roi and e.get("camera_id")==t["frame"]["camera_id"]
              and e.get("admitted_ns")==t["frame"]["admitted_ns"]]
    stored = roi in log.get("available",[])
    queued = roi in log.get("queued",[])
    title = KEY[state(row)][1]
    if events:
        history = "Revision "+str(events[-1].get("revision","—"))+" · "+events[-1]["status"]
    elif queued:
        history = "Retained · awaiting recovery at acknowledgement"
    elif stored:
        history = "Available at offer · queue declined"
    else:
        history = "No acknowledged job"
    st.markdown(f"**{roi} · {title}**  —  {row.get('detail') or KEY[state(row)][2]}")
    charge = f"{row['crop_exchange_bytes']:,} B" if "crop_exchange_bytes" in row else "unrecorded"
    st.caption(f"Original pixels {row['rect']} · Trigger {row['reason'].replace('_',' ')} · "
               f"Live crop exchange {charge}")
    st.write(history)
    with st.expander("Communication history for "+roi):
        st.json(dict(live=row,frame_retention=log,historical=events),expanded=False)


def draw(image,rect,label,color,boxes=()):
    im = image.copy()
    d = ImageDraw.Draw(im)
    d.rectangle(rect,outline=color,width=6)
    for box in boxes:
        d.rectangle(box["rect"],outline="#32E1BC",width=4)
    d.rectangle((0,422,800,480),fill=color)
    d.text((22,435),label,font_size=25,fill="#142A41" if color in ("#fcd34d","#f97316","#a78bfa") else "white")
    return im



LESSONS = {
    "A": ("Selective recovery","A small detail is hard to read. Can the server request just that area?","crop_free"),
    "B": ("Limited resources","The preview fits. Will the remaining data allowance cover a closer look?","speed"),
    "C": ("Recover an earlier region","The link improves after the live deadline. Can we review the past?","history"),
    "D": ("Keep only the region","A new frame replaces the original. Can the exact selected pixels survive?","layers"),
    "E": ("Historical expiry","The evidence expires. Will the system reject a stale request?","timer_off"),
}


def faculty():
    from .protocol import flat, messages
    from .shell import heading, flow, action
    heading("GUIDED LAB  /  SYNTHETIC","Project Demonstration",
            "Scripted detector on a test card · real local HTTP exchanges · no detection accuracy claim.")
    app = st.session_state
    choice = app.get("lesson_id","D")
    left,right = st.columns([3,1])
    with right:
        go = st.button("Run Demonstration",type="primary",width="stretch")
    with left:
        st.markdown(f"**{choice} · {LESSONS[choice][0]}**  —  {LESSONS[choice][1]}")
    for col,(letter,(name,problem,icon)) in zip(st.columns(5),LESSONS.items()):
        with col:
            if st.button(f"{letter} · {name}",icon=f":material/{icon}:",width="stretch",
                         type="primary" if letter==choice else "secondary",help=problem):
                app.lesson_id = letter
                app.pop("lesson",None)
                st.rerun()
    if go:
        try:
            with st.spinner("Sending the test card to the scripted server…"), fixture_server() as port:
                app.lesson = run(choice,port)
                app.last_source = "Scripted demo"
        except Exception as exc:
            st.error(f"Lesson interrupted. {exc}")
            return
    record = app.get("lesson")
    if not record:
        files = sorted(scenarios.FOLDER.glob(choice+"-*.json"))
        if not files:
            st.info("Choose a card, then run the demonstration. D shows retention after eviction.")
            return
        record = app.lesson = json.loads(files[-1].read_text())
        st.caption("Previously recorded example · run again for a fresh transaction.")
    t = record["report"]
    result = t["result"]
    row = result["regions"][0]
    log = t.get("retention",{})
    revisions = record["history"]["revisions"]
    last = revisions[-1] if revisions else None
    m = st.columns(4)
    m[0].metric("Live data",f'{t["total"]:,} B')
    m[1].metric("Original storage",f'{record["original_bytes"]:,} B')
    m[2].metric("Retained pixels",f'{log.get("pixel_bytes",0):,} B')
    m[3].metric("Historical data",f'{record["historical_bytes"]:,} B')
    a,b = st.columns(2)
    card = Image.fromarray(scene()[:,:,::-1])
    shade,title,detail = KEY[state(row)]
    a.image(draw(card,row["rect"],title,shade,result["detections"]),width="stretch",
            caption=f'Original live result · {len(result["detections"])} accepted · archived illustration')
    if last:
        color,label,_ = KEY[last["status"]]
        b.image(draw(card,row["rect"],label,color,last["detections"]),width="stretch",
                caption=f'Historical revision {last["revision"]} · {last["detail"]} · {len(last["detections"])} accepted')
    else:
        selected = bool(result["requests"])
        b.image(draw(card,row["rect"],"Selected for inspection" if selected else title,KEY["requested"][0] if selected else shade),
                width="stretch",caption=f'Candidate r0 · estimated {row["estimated_jpeg"]:,} B · {len(result["requests"])} selected')
    steps = ["Camera original","Compressed preview","Uncertain region"]
    steps += ["Server request","Exact crop",title] if result["requests"] else [title]
    flow(steps,"LIVE")
    st.caption(f'{t["frame"]["policy"]["link"]["up_mbps"]:g} Mbps up · {t["frame"]["policy"]["budget"]:,} B budget · '
               f'{t["transaction_ns"]/1e6:.1f} ms · {result["inspection"]["unresolved"]} unresolved · {row.get("detail") or detail}')
    if log:
        seen = "Full frame present" if record["original_available"] else "Full frame evicted"
        alive = "Region available" if record["retained_before_poll"] else "Region unavailable"
        steps = ["Retention instruction","Camera ACK"] if log.get("queued") else ["No acknowledged job"]
        flow(steps+[seen,alive,"5 Mbps restored",last["status"] if last else "No revision"],"LATER")
        cost = sum(e.get("up",0) for e in record["poll"]["events"] if e["path"]=="/deferred/crops")
        st.write(f'Frame 0 · region r0 · bounds {row["rect"]} · historical crop upload {cost:,} B')
        if record["exact_pixels"]:
            st.success("Camera, frame, admission and region keys matched. Stored pixels equalled the original slice before polling.")
        if choice=="D":
            st.caption("Storage at acknowledgement · full frame versus selected pixels")
            for name,value in (("Full frame",record["original_bytes"]),("Region",log["pixel_bytes"])):
                st.progress(value/record["original_bytes"],text=f"{name} · {value:,} B")
        if record["immutable"]:
            st.caption("Verified by fetching the original decision again after polling. Every field stayed identical. The illustrated card is a recorded view outside the active cache.")
    cols = st.columns(3)
    cols[0].image(card,caption="Recorded camera original")
    for col,name,text in [(cols[1],"preview","Server preview"),(cols[2],"r0" if choice=="A" else "history","Received crop")]:
        path = scenarios.FOLDER/f'{t["frame"]["camera_id"]}-{name}.jpg'
        if path.exists():
            col.image(str(path),caption=f"{text} · {path.stat().st_size:,} B")
    if choice=="A" and row["state"]=="recovered":
        st.info("A sharper crop contributed a prediction. The server needed only a preview and that rectangle.")
    elif choice=="B":
        st.info("The data allowance blocked inspection. A request-count limit, time refusal and failed exchange are separate outcomes.")
    elif last:
        st.info("Expired evidence produced no substitute pixels." if last["status"]=="expired" else
                f'The earlier evidence produced a separate historical outcome · {last["status"]}.')
    with st.expander("Recorded HTTP messages and exact region details"):
        st.dataframe(flat(messages(t,[record["poll"]],record["diagnostics"])),hide_index=True)
        describe(t,row,[record["poll"]])
        st.json(record,expanded=False)
    action("View Network Communication","Network Communication")
    action("Try actual YOLO on an image","Image Analysis")
