"""Road analogy backed by actual scripted results. The photograph never enters the test."""
import json
import streamlit as st

from . import scenarios
from .teaching import street, timeline, bars
from .walkthrough import reason

CASES = {
    "A": ("Inspect now","The server needs a clearer look at a pedestrian beside a bus. Can it get one in time?"),
    "B": ("Too little data","The camera can send a preview. Will the remaining data allowance cover a closer look?"),
    "C": ("Try again later","A slow link delays a check. Can we revisit that moment after the connection improves?"),
    "D": ("Save only what matters","The bus moves on and the next frame replaces the old one. Can we still inspect the pedestrian from that exact moment?"),
    "E": ("Evidence expired","The original and the saved detail have expired. Should the camera send a newer picture instead?"),
}


def latest(letter):
    files = sorted(scenarios.FOLDER.glob(letter+"-*.json"))
    if files:
        return json.loads(files[-1].read_text(encoding="utf8"))


def run_example(letter):
    with scenarios.fixture_server() as port:
        return scenarios.run(letter,port)


def story(record):
    t = record["report"]
    row = t["result"]["regions"][0]
    policy = t["frame"]["policy"]
    log = t.get("retention",{})
    polls = record["poll"].get("events",[])
    link = next((e["request"]["link"] for e in polls if e["path"]=="/deferred/poll" and e.get("status")==200),None)
    revisions = record["history"]["revisions"]
    last = revisions[-1] if revisions else {}
    outcome = last.get("status",row["state"])
    steps = [("Original",f'{record["original_bytes"]:,} bytes of local pixels.'),
             ("Preview",f'{policy["link"]["up_mbps"]:g} Mbps upload. The server flagged an uncertain area.')]
    if t["result"]["requests"]:
        steps.append(("Server reply","The coordinates tell the camera where to look."))
        cost = sum(e.get("up",0) for e in t["events"] if e["path"]=="/crops" and e.get("jpeg"))
        if cost:
            steps.append(("Camera crop",f"{cost:,} bytes sent for a closer look."))
    steps.append(("First decision",reason(row)))
    if log.get("queued"):
        steps.append(("Save detail","The server replied with an area to keep. The camera confirmed it saved the pixels."))
    if log:
        steps.append(("Full image","Still in memory." if record["original_available"] else "Replaced in the camera cache."))
        steps.append(("Saved area","Still available before polling." if record["retained_before_poll"] else "No longer available before polling."))
    later = []
    if link:
        later.append(("Camera checks in",f'{link["up_mbps"]:g} Mbps upload. The idle camera asked for work.'))
    if any(e.get("reply",{}).get("grant") for e in polls if e["path"]=="/deferred/poll" and e.get("reply")):
        later.append(("Server reply","The server requested the earlier region."))
    cost = sum(e.get("up",0) for e in polls if e["path"]=="/deferred/crops" and e.get("jpeg"))
    if cost:
        later.append(("Earlier pixels",f"The camera sent a {cost:,}-byte crop message."))
    if last:
        later.append((f'Historical result {last["revision"]}',outcome.replace("_"," ").capitalize()))
    if outcome=="expired":
        conclusion = "The saved evidence expired. No newer picture was substituted. This protects the integrity of the record."
    elif outcome=="recovered" and last:
        conclusion = "The earlier patch produced a separate historical prediction."
    elif outcome=="recovered":
        conclusion = "The requested patch added a prediction before the live check closed."
    else:
        conclusion = reason(row) if not last else "The later review produced no confirmed recovery."
    if last and record["immutable"]:
        conclusion += " The original answer was checked again and stayed unchanged."
    return steps,later,conclusion


def storage(record):
    full = record["original_bytes"]
    kept = record["report"].get("retention",{}).get("pixel_bytes",0)
    if full and kept:
        st.markdown(f"**{1-kept/full:.1%} less pixel storage** for this saved region than for the complete image.")
        bars([("Whole frame",full),("Saved patch",kept)],"bytes")
        st.caption("Local raw pixels at acknowledgement. The camera can later discard the whole frame. Sending a JPEG has a separate cost.")


def visual_story(record,part="all"):
    t = record["report"]
    steps,later,conclusion = story(record)
    key = record["lesson"]
    st.caption("The street scene illustrates the idea. All measurements come from a scripted detector using real local HTTP.")
    if part!="later":
        with st.container(border=True):
            cols = st.columns(3)
            cols[0].html(street("focus"))
            cols[0].markdown("**Before · original in memory**")
            if record["original_available"]:
                cols[1].html(street())
                cols[1].markdown("**Full image still available**")
            else:
                cols[1].html('<div class="ev-empty">Full frame removed<br>New frame in its place</div>')
                cols[1].markdown("**After · original evicted**")
            if record["retained_before_poll"]:
                cols[2].html(street("patch"))
                cols[2].markdown("**Saved patch survives**")
            elif key=="A" and t["result"]["requests"]:
                cols[2].html(street("patch"))
                cols[2].markdown("**Detail requested now**")
            else:
                cols[2].html('<div class="ev-empty">No saved patch available</div>')
                cols[2].markdown("**No later image to use**")
        if key=="D":
            storage(record)
        if part=="early":
            rate = t["frame"]["policy"]["link"]["up_mbps"]
            st.write(f'{rate:g} Mbps upload · {reason(t["result"]["regions"][0])} '
                     f'Live traffic was {t["total"]:,} bytes.')
            st.write("**Exact pixels verified.** The camera kept the original patch before replacing the frame. A newer picture could show a different pedestrian."
                     if record["exact_pixels"] else "Exact pixel equality could not be confirmed.")
            return
        timeline(steps[:3] if len(steps)>4 else steps)
        if len(steps)>4:
            timeline(steps[3:],4)
        if record["exact_pixels"]:
            st.write("**Exact pixels verified.** The stored copy matched the original slice before polling. "
                     "A later image could show a different road user in the same place.")
    if part!="early":
        if later:
            st.markdown("**Later · the camera asks for work**")
            timeline(later,len(steps)+1)
        if any(e.get("up") and e.get("jpeg") for e in record["poll"].get("events",[])):
            st.caption("The camera sent a JPEG made from the saved pixels. The live deadline stayed fixed.")
        if record["history"]["revisions"] or t["result"]["regions"][0]["state"]=="recovered":
            st.info(conclusion)
        else:
            st.warning(conclusion)
    cost = f'Live traffic · {t["total"]:,} bytes. '
    if part!="early":
        cost += f'Later messages including control traffic · {record["historical_bytes"]:,} bytes.'
    if key=="B":
        cost += f' Live allowance · {t["frame"]["policy"]["budget"]:,} bytes. This refusal was about the byte limit, even with a fast link.'
    st.caption(cost)
