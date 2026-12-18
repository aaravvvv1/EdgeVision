"""One visual step per recorded message, with no simulated replies."""
from html import escape
from time import monotonic

import streamlit as st

from .protocol import route, messages, same_frame
from .walkthrough import no_crop


def explanation(row,t):
    path = route(row["endpoint"])
    camera = row["sender"]=="Camera"
    data = row["metadata"] or {}
    if not row["status"]:
        return "The link allowance blocked this attempt." if row["reason"]=="Link allowance exceeded" else "No transfer could be confirmed."
    if camera:
        if path=="/frames":
            what = "the full JPEG" if t["frame"]["variant"]=="B0" else "a smaller preview"
            motion = " and a grid of movement" if data.get("motion_grid") is not None else ""
            return f"I’m sending {what}{motion} so you can look for objects."
        if path in ("/crops","/deferred/crops"):
            if not row["jpeg_B"]:
                return "I can’t supply these pixels. Here is the failure notice."
            return ("Here is the requested patch from the earlier frame." if path.startswith("/deferred")
                    else "Here is the sharper patch from the original frame.")
        if path=="/deferred/availability":
            return f'I can keep {len(data.get("available",[]))} of the selected regions for later.'
        return {"/deferred/retain":"Which unresolved areas should I save?",
                "/deferred/poll":"I’m idle now. Is an earlier region ready for review?"}[path]
    if row["status"]>=400:
        return "The request expired." if row["status"]==410 else "The server refused this request."
    if path=="/frames":
        count = len(data[0].get("requests",[])) if isinstance(data,list) and data else 0
        if count:
            return f"Please send a closer view of {count} selected area{'s' if count!=1 else ''}. My reply gives the coordinates."
        return no_crop(t)
    if path=="/crops":
        if row["outcome"]!="accepted":
            return "The crop receipt reports "+str(row["outcome"]).replace("_"," ")+"."
        return ("I received this patch. My reply includes the live decision." if "live decision" in row["message"]
                else "I received this patch. This is a receipt for the camera.")
    if path=="/deferred/retain":
        return f'Keep these {len(data.get("regions",[]))} selected areas for possible review.'
    if path=="/deferred/availability":
        return f'I queued {len(data.get("queued",[]))} earlier areas for review.'
    if path=="/deferred/poll":
        return ("Please send the earlier region identified in this reply." if data.get("grant")
                else "No historical grant was returned.")
    return "Historical review · "+str(data.get("status","outcome unknown")).replace("_"," ")+". The live result stays separate."


def conversation(t,polls):
    rows = []
    link = t["frame"]["policy"]["link"]
    for row in messages(t,polls):
        if row["scope"]=="diagnostic":
            continue
        if row["endpoint"]=="/deferred/poll" and row["sender"]=="Camera":
            link = (row["metadata"] or {}).get("link",{})
        rows.append(dict(row,explanation=explanation(row,t),link=link))
    return rows


def image_for(sample,row,polls,media):
    if row["sender"]!="Camera" or not row["status"] or not row["jpeg_B"]:
        return None
    if row["endpoint"]=="/frames":
        return sample.media.get("preview")
    if row["endpoint"]=="/crops":
        return sample.media.get(row["region"])
    for i,p in enumerate(polls):
        if same_frame(sample.report["frame"],p) and p.get("roi_id")==row["region"]:
            if any(e.get("jpeg")==row["jpeg_B"] and
                   round((e["dispatch_ns"]-p["admitted_ns"])/1e6,3)==row["at_ms"]
                   for e in p["events"] if e.get("dispatch_ns")):
                return media.get(i,sample.media.get("history"))
    return None


def scene(sample,row,polls,media):
    t = sample.report
    up = row["sender"]=="Camera"
    confirmed = bool(row["status"] and row["body_B"] is not None)
    size = f'{row["body_B"]:,} bytes' if confirmed else "Transfer unconfirmed"
    direction = ("outbound" if up else "inbound") if confirmed else "blocked"
    arrow = ("→" if up else "←") if confirmed else "×"
    link = row["link"]
    rate = link.get("up_mbps" if up else "down_mbps")
    speed = f"{rate:g} Mbps" if rate else "No pacing" if rate==0 else "Rate unknown"
    latency = f' · {link["rtt_ms"]:g} ms round trip' if link else ""
    speaker = "Camera request" if up else "Server reply"
    if not confirmed:
        speaker = "Camera attempt"
    st.html(f"""<div class="ev-wire">
    <div class="{'active' if up else ''}"><small>01 · CAMERA</small><strong>Camera client</strong>Starts each request</div>
    <section><b>{size}</b><div class="ev-track {direction}"><span>{arrow}</span></div>
    {speed}{latency}</section>
    <div class="{'active' if not up else ''}"><small>02 · SERVER</small><strong>Detection server</strong>Replies to the camera</div>
    </div><div class="ev-speech"><b>{speaker}</b> &nbsp; {escape(row["explanation"])}</div>""")
    data = image_for(sample,row,polls,media)
    if data is not None and not t["synthetic"]:
        a,b = st.columns([1,2])
        a.image(data,width=165)
        b.markdown("**Transmitted image**")
        b.write(f'This JPEG accounts for {row["jpeg_B"]:,} of the {row["body_B"]:,} bytes. The rest carries instructions and message framing.')
    elif confirmed:
        st.caption("Scripted exchange · the original test imagery is in Technical Mode." if t["synthetic"]
                   else "This message carries instructions or results. No image is attached.")
    if row["status"] and row["status"]>=400:
        st.warning("The server rejected this exchange. Its traffic still counts.")
    elif not confirmed:
        st.warning("No reply recorded. No movement is shown.")
    elif "live decision" in row["message"] and not up:
        st.write("Live result delivered on time." if t["client_timely"] else "Timely delivery was not confirmed.")
        result = t.get("result",{})
        if result.get("requests"):
            inspected = result.get("inspection",{})
            st.caption(f'{inspected.get("inspected",0)} areas inspected · '
                       f'{inspected.get("states",{}).get("recovered",0)} added qualifying predictions. '
                       'Only independent labels can verify accuracy.')


def playback(sample,polls=(),media=None,key="network"):
    rows = conversation(sample.report,polls)
    if not rows:
        st.info(no_crop(sample.report))
        return
    f = sample.report["frame"]
    identity = (f["camera_id"],f["admitted_ns"],len(rows))
    if st.session_state.get(key+"_id")!=identity:
        st.session_state[key+"_id"] = identity
        st.session_state[key+"_player"] = dict(at=0,playing=False,due=0.)
    player = st.session_state[key+"_player"]

    def move(target,playing=False):
        player.update(at=target,playing=playing,due=monotonic()+2.8)

    @st.fragment(run_every=3.0 if player["playing"] else None)
    def show():
        if player["playing"] and monotonic()>=player["due"]:
            if player["at"]==len(rows)-1:
                move(player["at"])
                st.rerun()
            move(player["at"]+1,True)
        i = player["at"]
        st.caption(f'Message {i+1} of {len(rows)} · Completed exchanges replayed at teaching speed · The camera always starts the conversation.')
        scene(sample,rows[i],polls,media or {})
        a,b,c,d = st.columns(4)
        if a.button("Previous Step",disabled=i==0,width="stretch",key=key+"_back"):
            move(i-1)
            st.rerun()
        if b.button("Pause" if player["playing"] else "Play",disabled=len(rows)<2,width="stretch",key=key+"_play"):
            move(0 if i==len(rows)-1 and not player["playing"] else i,not player["playing"])
            st.rerun()
        if c.button("Next Step",disabled=i==len(rows)-1,width="stretch",type="primary",key=key+"_next"):
            move(i+1)
            st.rerun()
        if d.button("Replay",width="stretch",key=key+"_replay"):
            move(0,True)
            st.rerun()
    show()
