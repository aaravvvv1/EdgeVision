"""Plain-language review of a completed live decision."""
from collections import Counter
from io import BytesIO
import json
from PIL import Image
import streamlit as st

from edgevision.camera.maps import overlay
from edgevision.camera.visual import picture
from .analysis import measure, draw, png, comparison, csv_bytes, montage
from .inspection import legend, KEY, state


def transfer_summary(samples):
    rows = comparison(samples)
    return "\n".join(f'{r["mode"]} · frame {r["frame"]} · {r["bytes"]:,} live B · '
                     f'{r["duration_ms"]} ms · {r["objects"]} server predictions · '
                     f'{r["inspected"]} inspected · {r["unresolved"]} unresolved · '
                     + ("on time" if r["timely"] else "no timely delivery") for r in rows)


def download(label,data,name,mime):
    st.download_button(label,data,name,mime,on_click="ignore",width="stretch")


def compare_view(samples):
    rows = comparison(samples)
    from .walkthrough import compare_chart
    st.subheader("Transmission comparison")
    compare_chart(samples)
    with st.expander("Side-by-side predictions and detailed measurements"):
        comparison_details(samples,rows)


def comparison_details(samples,rows):
    cols = st.columns(len(rows))
    for col,sample,row in zip(cols,samples,rows):
        with col:
            st.metric(row["mode"],f'{row["bytes"]:,} B')
            st.image(draw(sample),width="stretch")
            diff = row["fewer_B_vs_B0_pct"]
            st.caption("Comparison unavailable" if diff is None else
                       f'{abs(diff):.2f}% {"fewer" if diff>=0 else "more"} bytes vs B0')
    st.dataframe(rows,hide_index=True,width="stretch")
    st.caption("Only timely pairs qualify for savings. HTTP includes server processing. Emulated delay is separate. More predictions do not establish accuracy.")
    a,b,c,d = st.columns(4)
    with a:
        download("Comparison PNG",montage(samples),"comparison.png","image/png")
    with b:
        download("CSV measurements",csv_bytes(rows),"comparison.csv","text/csv")
    with c:
        download("JSON results",json.dumps([s.report for s in samples]),"comparison.json","application/json")
    with d:
        download("Analysis summary",transfer_summary(samples),"summary.txt","text/plain")


def panels(sample):
    t = sample.report
    frame = t["frame"]
    sent = any(e.get("up") and e["path"]=="/frames" for e in t["events"])
    label = "Full-resolution server JPEG" if frame["variant"]=="B0" else "Compressed server input"
    if not sent:
        label = "Prepared JPEG · transfer unconfirmed"
    columns = st.columns(3)
    images = [sample.media["original"],sample.media["preview"],draw(sample)]
    for col,title,img in zip(columns,["Original camera image",label,"Final detection result"],images):
        col.markdown(f"**{title}**")
        col.image(img,width="stretch")
    m = measure(t)
    metrics = [("Objects detected",m["objects"]),("Data transferred",f'{m["bytes"]:,} B'),
               ("Total analysis time",f'{m["duration_ms"]:.0f} ms'),("Regions inspected",m["inspected"]),
               ("Unresolved regions",m["unresolved"]),("Result delivered on time","Yes" if m["timely"] else "No")]
    for col,(title,value) in zip(st.columns(6),metrics):
        col.metric(title,"—" if value is None else value)
    if not m["timely"]:
        st.warning(m["error"] or "No on-time decision. Any server predictions are for diagnosis only.")
    st.caption("Live POST bodies in both directions. Analysis time includes emulated waits. Predictions may be incorrect. Unassessed areas can contain missed objects.")


def region_view(sample,polls=()):
    t = sample.report
    res = t.get("result",{})
    rows = res.get("regions",[])
    if not rows:
        st.info("No recovery candidates were proposed." if res.get("complete") else "Region evidence unavailable.")
        return
    if not res["inspection"]["states"].get("recovered"):
        st.info("No qualifying additional detection survived live recovery.")
    number = st.selectbox("Inspect a region",range(len(rows)),format_func=lambda i:
        rows[i]["roi_id"]+" · "+KEY[state(rows[i])][1],key="region_"+t["frame"]["camera_id"]+str(t["frame"]["frame_id"]))
    row = rows[number]
    roi = row["roi_id"]
    a,b = st.columns(2)
    a.image(draw(sample,"requests",selected=row),caption="Selected region · camera coordinates",width="stretch")
    with b:
        st.markdown(f'**{KEY[state(row)][1]}** · {row.get("detail") or KEY[state(row)][2]}')
        st.write("Trigger",row["reason"].replace("_"," "))
        st.write(f'Original bounds {row["rect"]} · Priority {row["priority"]:.6f}')
        st.write(f'Estimated {row["estimated_jpeg"]:,} B · Granted cap {row.get("cap",0):,} B')
        cost = sum(e.get("up",0)+e.get("down",0) for e in t["events"] if e.get("roi_id")==roi)
        st.write(f'Actual crop exchange {cost:,} B · {row.get("selection","No live grant")}')
        log = t.get("retention",{})
        if log:
            st.write("At acknowledgement", "Queued" if roi in log["queued"] else "No confirmed job")
        for poll in polls:
            if poll.get("roi_id")==roi and poll.get("admitted_ns")==t["frame"]["admitted_ns"]:
                st.write("Historical outcome",poll["status"],"· revision",poll.get("revision"))
    if roi in sample.media:
        left,top,right,bottom = row["rect"]
        a,b = st.columns(2)
        a.image(sample.media[roi],caption="Camera crop · prepared JPEG",width="stretch")
        b.image(picture(BytesIO(sample.media[roi]),(right-left,bottom-top),res["crops"].get(roi,[]),
                        t["config"]["settings"]["accept"],origin=(left,top),canvas=(460,245)),
                caption=f'Crop predictions · {len(res["crops"].get(roi,[]))}',width="stretch")
    st.dataframe([{k:r.get(k) for k in ("roi_id","reason","state","detail","priority","cap","crop_exchange_bytes")}
                  for r in rows],hide_index=True)


def detail(sample,polls=()):
    t = sample.report
    res = t.get("result",{})
    tabs = st.tabs(["Detections","Requested regions","Inspection map","Motion evidence","Technical record"])
    with tabs[0]:
        boxes = res.get("detections",[])
        if boxes:
            st.dataframe([dict(object_class=b["label"],confidence=f'{b["confidence"]:.2%}',
                               source="High-quality crop" if b["source"].startswith("r") else b["source"],
                               region=b["source"] if b["source"].startswith("r") else "—") for b in boxes],
                         hide_index=True,width="stretch")
        else:
            st.caption("No accepted server predictions recorded.")
        a,b = st.columns(2)
        a.image(draw(sample,"initial"),caption="Initial scores including uncertain detections",width="stretch")
        b.image(draw(sample),caption="Fused server output",width="stretch")
    with tabs[1]:
        st.image(draw(sample,"requests"),caption="Live requests · camera view",width="stretch")
        region_view(sample,polls)
    with tabs[2]:
        if "inspection" in t:
            st.image(overlay(Image.open(BytesIO(sample.media["original"])).convert("RGB"),t))
            legend()
        else:
            st.info("Mapping was disabled for this transaction.")
        st.caption("Diagonal stripes mark an inconclusive inspection. Purple inner borders mark regions queued at acknowledgement. "
                   "The requested-regions tab shows the individual outcomes.")
        st.caption("Candidate completion measures inspections. A recovered prediction still needs an independent label to verify it.")
    with tabs[3]:
        if t["frame"].get("motion_grid") is None:
            st.info("No temporal evidence for this frame. Motion needs an earlier sample.")
        else:
            st.image(overlay(Image.open(BytesIO(sample.media["original"])).convert("RGB"),t,motion=True))
            st.caption(f'Paired with frame {t["frame"]["previous_id"]} · grid {t["motion_grid_bytes"]} B')
    with tabs[4]:
        st.json(t,expanded=False)
