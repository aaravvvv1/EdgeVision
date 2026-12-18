"""Explain completed camera transactions without changing their decisions."""
from io import BytesIO
from PIL import Image, ImageOps
import streamlit as st

from .analysis import draw, comparison
from .teaching import bars

METHODS = {
    "B0": "Full-image transmission",
    "B1": "Compressed preview only",
    "B2": "Confidence-based recovery",
    "P": "Proposed EdgeVision method",
    "A1": "Motion only", "A2": "First come, first served", "A3": "First come, no cost ranking",
}


def reason(region):
    state = region["state"]
    if state=="budget_skipped" and region.get("detail")=="request limit":
        return "The limit on requests was reached."
    return {
        "inconclusive":"The crop added no qualifying prediction. This area is still unresolved.",
        "recovered":"A crop prediction survived the final check. It may still be wrong.",
        "deadline_skipped":"A closer look was expected to take too long.",
        "budget_skipped":"The remaining data allowance was too small.",
        "error":"The check failed. The region remains unresolved.",
        "expired":"The opportunity to inspect this region expired.",
        "requested":"The server asked for detail. Completion is unconfirmed.",
    }.get(state,"No completed inspection was recorded.")


def no_crop(t):
    res = t.get("result",{})
    if not res.get("complete"):
        if "budget" in t.get("error",""):
            return "The data allowance could not cover the transfer."
        if "allowance" in t.get("error","") or "deadline" in t.get("error",""):
            return "The transfer would exceed the time allowance."
        return "The server decision could not be confirmed."
    if t["frame"]["variant"] in ("B0","B1"):
        return "This method uses one image and never asks for a crop."
    reasons = dict.fromkeys(reason(r) for r in res.get("regions",[]))
    return " ".join(reasons) or "No region met the rules for a closer look."


def photo(data,title,caption):
    st.markdown("**"+title+"**")
    if data is not None:
        image = Image.open(BytesIO(data)) if isinstance(data,bytes) else data
        st.image(ImageOps.pad(image.convert("RGB"),(640,396),color="#102e49"),width="stretch")
    else:
        st.html('<div class="ev-empty">No confirmed image</div>')
    st.write(caption)


def scores(boxes):
    return ", ".join(f'{b["label"]} {b["confidence"]:.0%}' for b in boxes[:3]) or "none"


def image_steps(s,compact=False):
    t = s.report
    f,res = t["frame"],t.get("result",{})
    first = next((e for e in t["events"] if e["path"]=="/frames"),{})
    sent = first.get("status")==200
    kind = "Full JPEG" if f["variant"]=="B0" else "Small preview"
    a,b,c = st.columns(3)
    with a:
        w,h = f["original_size"]
        photo(s.media["original"],"1 · Camera keeps the original",f"{w} × {h} pixels available locally for precise crops.")
    with b:
        photo(s.media.get("preview") if sent else None,"2 · "+kind,
              f'{first["up"]:,} bytes sent with instructions. The server sees this JPEG.'
              if sent else "No successful upload confirmed. Check the network and allowance.")
    with c:
        seen = "initial" in res
        photo(draw(s,"initial") if seen else None,"3 · Server looks for objects",
              f'Initial scores include {scores(res["initial"])}. Boxes shown on the camera view.'
              if seen else "No initial scores available.")
    if compact:
        return
    requests = res.get("requests",[])
    if len(requests)>1:
        selected = st.selectbox("Which request should we follow?",range(len(requests)),
                                format_func=lambda i:f"Request {i+1} of {len(requests)}")
    else:
        selected = 0
    roi = requests[selected]["roi_id"] if requests else None
    region = next((r for r in res.get("regions",[]) if r["roi_id"]==roi),None)
    crop = next((e for e in t["events"] if e["path"]=="/crops" and e.get("roi_id")==roi),{})
    a,b,c = st.columns(3)
    with a:
        if region:
            why = {"low_confidence":"An uncertain prediction","motion_without_detection":"Unexplained movement",
                   "both":"Uncertain prediction and movement"}.get(region["reason"],"A candidate")
            x,y,right,bottom = region["rect"]
            inside = [b for b in res.get("initial",[]) if x<=b["rect"][0] and y<=b["rect"][1]
                      and right>=b["rect"][2] and bottom>=b["rect"][3]]
            preview_scores = f"Preview inside this box · {scores(inside)}. " if inside else ""
            photo(draw(s,selected=region),"4 · Server selects the blue box",
                  preview_scores + f'{why} prompted a {first.get("down",0):,}-byte reply with coordinates.')
        else:
            st.markdown("**4 · No crop request confirmed**")
            st.info(no_crop(t))
    with b:
        if crop.get("up") and crop.get("jpeg"):
            detail = (f'Crop scores · {scores(res["crops"][roi])}. ' if roi in res.get("crops",{}) else "")
            photo(s.media.get(roi),"5 · Camera sends the crop",
                  f'{crop["up"]:,} bytes from the original area. '+detail+
                  (reason(region) if region else ""))
        else:
            st.markdown("**5 · No confirmed crop upload**")
            st.write(reason(region) if region else "No additional image transfer was confirmed.")
    with c:
        label = f'{len(res.get("detections",[]))} predictions delivered on time.' if t["client_timely"] else "No timely live result."
        photo(draw(s) if res.get("complete") else None,"6 · Server combines results",
              f'{label} {t["total"]:,} bytes in both directions for the live decision.')
    st.caption("Scores belong to individual predictions. Different boxes may describe different objects. Unassessed areas can hide missed objects.")


def compare_chart(samples):
    rows = comparison(samples)
    st.write("B0 sends the whole JPEG. B1 sends just a smaller view. B2 asks for detail on uncertain predictions. "
             "P ranks regions against the cost and can also use motion on video.")
    names = [f'{r["mode"]} · {METHODS[r["mode"]]}' for r in rows]
    bars([(n,r["bytes"]) for n,r in zip(names,rows)],"B")
    st.dataframe([{"Method":r["mode"],"Transfer + waits (ms)":round(r["http_ms"]+r["emulated_ms"],1),
                   "Total (ms)":r["duration_ms"],"Delivered":"On time" if r["timely"] else "Missed",
                   "Predictions":r["objects"],"Inspected":r["inspected"],"Unresolved":r["unresolved"]}
                  for r in rows],hide_index=True,width="stretch")
    p = rows[-1]
    pct = p["fewer_B_vs_B0_pct"]
    if pct is None:
        st.warning("No valid full-image comparison. A blocked transfer cannot count as savings.")
    else:
        st.write(f'EdgeVision used {abs(pct):.2f}% {"fewer" if pct>=0 else "more"} bytes than B0. '
                 + ("Preview alone cost less here. Extra inspections cost data. " if rows[1]["timely"] and rows[1]["bytes"]<p["bytes"] else "")
                 + "Prediction counts cannot establish accuracy.")
    st.caption("Transfer time includes local HTTP, server work and emulated waits. Total time also includes camera work.")

def sample_story(sample,polls):
    from .protocol import same_frame
    from .teaching import timeline
    t = sample.report
    f = t["frame"]
    log = t.get("retention",{})
    jobs = log.get("queued",[])
    requested = t.get("result",{}).get("requests",[])
    steps = [("Captured",f'{f["source_timestamp_ms"]/1000:.2f} s into the source video.'),
             ("Live check",f'{len(requested)} requests. '+
              ("Delivered on time." if t["client_timely"] else "Timely delivery unconfirmed."))]
    if jobs:
        ack = next((e for e in log.get("events",[]) if e["path"]=="/deferred/availability"),{})
        elapsed = ack.get("received_ns")
        when = f'+{(elapsed-f["admitted_ns"])/1e9:.2f} s · ' if elapsed else ""
        steps.append(("Deferred",when+f"{len(jobs)} areas queued."))
    elif f["policy"]["deferred"]:
        steps.append(("Later review","No confirmed retention job for this sample."))
    for p in polls:
        if same_frame(f,p) and "revision" in p:
            when = (p["updated_ns"]-f["admitted_ns"])/1e9
            steps.append((f'History {p["revision"]}',f'+{when:.2f} s · {p["status"]}'))
    timeline(steps)
    st.caption("Times marked + start at camera admission. Saved views show what was available then. The live answer stays fixed.")
    if requested or jobs:
        a,b = st.columns([1,2])
        if requested:
            a.image(draw(sample,"requests"),caption="Requested areas in blue",width="stretch")
        else:
            a.caption("No live crop granted.")
        retained = [sample.media["retained_"+roi] for roi in jobs if "retained_"+roi in sample.media]
        if retained:
            b.image(retained[:4],width=100)
            b.caption("Saved at acknowledgement · up to four patches. These review copies cannot answer a request.")
        else:
            b.caption("No separate saved patch thumbnail for this sample.")


def link_changes(samples):
    changes = []
    previous = None
    for j,s in enumerate(samples,1):
        link = s.report["frame"]["policy"]["link"]
        if link!=previous:
            changes.append(f'Sample {j} · {link["up_mbps"]:g} Mbps up / {link["rtt_ms"]:g} ms round trip')
        previous = link
    if len(changes)>1:
        st.info("Link changes recorded  ·  "+"  →  ".join(changes[-4:]))
