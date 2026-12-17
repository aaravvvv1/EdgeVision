"""A camera-side review of live evidence and historical revisions."""
import json

from PIL import Image, ImageDraw
import streamlit as st

from .scenarios import FOLDER, LESSONS, fixture_server, run, scene
from ..common.inspection import COLORS

KEY = {
    "preview":("#087E72","Accepted preview","The model accepted this prediction. It can be wrong."),
    "requested":("#A87900","Selected","The server asked for a sharper look."),
    "recovered":("#1964C7","Recovered","A crop prediction survived fusion. Accuracy needs labels."),
    "inconclusive":("#7453BD","Inconclusive","The crop produced no accepted new prediction."),
    "bytes":("#B54B12","Byte limit","Remaining bytes could not cover this crop."),
    "deadline_skipped":("#C03055","Time limit","The estimated work would exceed a time allowance."),
    "count":("#8E4C25","Request limit","The frame already reached its request count."),
    "retained":("#007B94","Retained","The camera acknowledged local pixels for later use."),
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


def faculty():
    st.markdown("""<div class="banner"><span>EDGEVISION &nbsp; / &nbsp; FACULTY DEMO</span>
    <br><b>What did the camera keep?</b>
    <p>Follow one region from a compressed preview to a live decision and a separate historical review.</p>
    </div>""",unsafe_allow_html=True)
    st.caption("SYNTHETIC TEST CARD  ·  Scripted detector  ·  Real HTTP exchanges on this laptop  ·  No accuracy claim")
    left,right = st.columns([4,1])
    choice = left.selectbox("Guided scenario",list(LESSONS),format_func=lambda k:k+"   ·   "+LESSONS[k],
                            index=3,label_visibility="collapsed")
    go = right.button("Run scenario",type="primary",width="stretch")
    files = sorted(FOLDER.glob(choice+"-*.json"))
    if go:
        try:
            with st.spinner("Running the local camera and scripted server…"), fixture_server() as port:
                record = run(choice,port)
        except Exception as exc:
            st.error(str(exc))
            return
        st.success("New exchange completed and recorded.")
    elif files:
        record = json.loads(files[-1].read_text())
    else:
        st.info("Run this scenario to collect a local example.")
        legend()
        return
    t = record["report"]
    result = t["result"]
    row = result["regions"][0]
    log = t.get("retention",{})
    revisions = record["history"]["revisions"]
    last = revisions[-1] if revisions else None
    live_state = KEY[state(row)]
    historical = choice in ("C","D","E")
    metrics = st.columns(4)
    metrics[0].metric("Live traffic",f'{t["total"]:,} B')
    metrics[1].metric("Live decision",f'{t["transaction_ns"]/1e6:.0f} ms')
    metrics[2].metric("Retained pixels",f'{log.get("pixel_bytes",0)/1024:.0f} KiB')
    metrics[3].metric("Historical traffic",f'{record["historical_bytes"]:,} B')
    a,b = st.columns(2)
    card = Image.fromarray(scene()[:,:,::-1])
    with a:
        st.markdown("**Live decision · version 0**")
        st.image(draw(card,row["rect"],live_state[1],live_state[0],result["detections"]),width="stretch")
        st.caption(f'{t["frame"]["policy"]["link"]["up_mbps"]:g} Mbps up · {len(result["detections"])} accepted '
                   f'· {row["reason"].replace("_"," ")} · 1,000 ms deadline')
    with b:
        if last:
            color,label,_ = KEY[last["status"]]
            st.markdown(f'**Historical review · revision {last["revision"]}**')
            st.image(draw(card,row["rect"],label,color,last["detections"]),width="stretch")
            st.caption(f'5 Mbps restored · {len(last["detections"])} accepted · {last["detail"]}')
        else:
            st.markdown("**Server request**" if result["requests"] else "**Admission check**")
            st.image(draw(card,row["rect"],"Selected for inspection" if result["requests"] else "Insufficient bytes",
                          KEY["requested"][0] if result["requests"] else live_state[0]),width="stretch")
            st.caption(f'Estimated JPEG {row["estimated_jpeg"]:,} B · Live budget {t["frame"]["policy"]["budget"]:,} B')
    if historical:
        evicted = "available" if record["original_available"] else "evicted"
        stored = "Retained" if log.get("available") else "Unavailable"
        pending = "Awaiting recovery" if record["before"]["pending"] else "No pending job"
        st.markdown(f'**{stored}** → {pending} → original {evicted} → '
                    f'**{last["status"] if last else "no revision"}**')
        st.caption("The outlines use the saved test card for illustration. An expired camera entry cannot supply pixels. "
                   "Version 0 was checked again after polling and stayed unchanged.")
    else:
        st.caption(live_state[2]+" The outline marks a candidate. Teal inner outlines are model predictions.")
    if choice == "A":
        columns = st.columns(3)
        columns[0].image(card, caption="Camera original · 800 × 480", width="stretch")
        for col, name, label in zip(columns[1:], ("preview", "r0"),
                                    ("Received preview", "Requested high-quality crop")):
            path = FOLDER / f'{t["frame"]["camera_id"]}-{name}.jpg'
            if path.is_file():
                col.image(str(path), caption=f"{label} · {path.stat().st_size:,} B", width="stretch")
    if historical and log.get("plan"):
        sent = sum(e.get("up", 0) for e in record["poll"]["events"] if e["path"] == "/deferred/crops")
        st.caption(f'Server retention instruction · frame 0 / r0 · {row["rect"]} · '
                   f'camera ACK {log["queued"]} · historical crop POST {sent:,} B')
    st.caption(f'{len(result["regions"])} candidate · {len(result["requests"])} selected live · '
               f'{result["inspection"]["unresolved"]} unresolved live. Scripted detections can be wrong.')
    legend()
    with st.expander("Inspect the region and recorded messages"):
        describe(t,row,[record["poll"]])
        st.json(record,expanded=False)
    st.caption(f'Saved local event · {t["frame"]["camera_id"]}  /  frame 0  /  r0')
