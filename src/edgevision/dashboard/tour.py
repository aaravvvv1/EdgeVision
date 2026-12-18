"""Ten presentation stops. Reuse one real exchange set and two controlled records."""
import streamlit as st

from . import lessons, research
from .analysis import analyze
from .conversation import playback
from .media import decode_image
from .settings import Options, Profile
from .teaching import BUS, bars, road_problem, routes, street
from .walkthrough import image_steps, compare_chart

STOPS = [
    ("A busy road, a limited connection","A useful answer must arrive in time.",
     "Ask the panel what could be missed if we reduce the quality of every frame. The photograph illustrates the problem."),
    ("The conventional camera","Sending every pixel spends bandwidth even on the background.",
     "This is an architecture illustration. Our B0 baseline sends a high-quality JPEG at the original resolution."),
    ("Ask for detail only where needed","The camera starts every exchange. The server can ask for a crop in its reply.",
     "The server gives coordinates. The camera checks the exact frame before cutting out a patch. YOLO supplies predictions."),
    ("What did the detector see?","The server starts with the transmitted image. The full original stays at the camera for selective recovery.",
     "We run four methods on the same packaged image. The selected view is P. Scores can be wrong and a single image has no motion history."),
    ("Follow the conversation","A crop request travels in a reply. A closer look may still be inconclusive.",
     "Play the completed messages. Network waits are emulated locally. The server never opens a connection to the camera."),
    ("Was sending less worthwhile?","Inspect both delivery and cost. Object counts alone cannot establish accuracy.",
     "Explain the extra traffic for crops. Only timely comparable pairs qualify for savings."),
    ("When a closer look costs too much","A refused request leaves the area unresolved.",
     "The controlled example limits bytes. Low bandwidth can also run down the time remaining. These are different reasons for refusal."),
    ("Save only what matters","The camera can evict an entire frame and still keep the exact patch.",
     "Point to the storage bars. A cropped copy has its own lifetime. An archived illustration cannot be used to supply missing pixels."),
    ("Review the past without rewriting it","A later check creates a separate answer. The live decision stays closed.",
     "Use the same D record. The camera polls on the improved link and sends an earlier crop only with a matching grant. Expired pixels cannot be replaced."),
    ("What did the experiments show?","Keeping smaller pieces saved memory here, with a cost in delay and communication.",
     "Explain the small sample, repeated observations and localhost emulation. The contribution is combining unresolved-region reporting, selective retention and separate historical results.")
]


def leave():
    for k in ("tour","tour_samples","tour_B","tour_D","tour_error","guide_id","guide_player"):
        st.session_state.pop(k,None)


def findings():
    try:
        hashes = research.inventory()
        arms = research.table("runs/phase5/derived/arms.csv",hashes,"arm")
        profiles = research.table("runs/tables/profile-mode.csv",hashes,["profile","mode"])
        modes = research.table("runs/tables/mode.csv",hashes,"mode")
        a,b = arms.loc["full"],arms.loc["region"]
        base,p = profiles.loc[("high","B0")],profiles.loc[("high","P")]
        st.markdown("**Measured peak pixel storage · one additional video, 24 frames repeated twice**")
        bars([("Full frames",round(a.pixels/2**20,2)),("Selected regions",round(b.pixels/2**20,2))],"MiB")
        st.write(f'Correct historical gains rose from {a.gains:.0f} to {b.gains:.0f} repeated observations, not distinct people. '
                 f'Extra false positives rose from {a.new_fp:.0f} to {b.new_fp:.0f}. '
                 f'Historical traffic rose {b.history/a.history-1:.1%}. Median delay grew from {a.delay_ms/1000:.2f} to {b.delay_ms/1000:.2f} seconds.')
        if base.timely==base.n==p.timely==p.n:
            st.write(f'In the earlier four-video study at 5 Mbps, EdgeVision used {1-p.total_mean/base.total_mean:.2%} fewer bytes than full images. '
                     f'F1, a detection quality score, fell from {base.f1:.4f} to {p.f1:.4f}.')
        st.caption(f'Across profiles, arrival order won on live gains ({modes.loc["A2","gains"]:.0f} vs {modes.loc["P","gains"]:.0f}). '
                   f'Motion contributed little. At 0.5 Mbps there were {profiles.loc["low"].timely.sum():.0f} timely deliveries. '
                   'These small local studies cannot establish performance on real wide-area networks.')
    except (OSError,ValueError,KeyError):
        st.warning("The verified study files are unavailable. Restore the private evidence to show these findings.")


def real_example(step,server):
    state = st.session_state
    if not state.get("tour_samples"):
        if not server or not BUS.exists() or getattr(state.get("video_run"),"active",False):
            st.warning("The camera, GPU server or sample is unavailable. Finish any video run and check the launcher.")
            return
        if not state.get("tour_error"):
            try:
                with st.spinner("Comparing four transmissions of the same street image…"):
                    options = Options(network=Profile(up_mbps=5,down_mbps=5,rtt_ms=20))
                    state.tour_samples = analyze(decode_image(BUS.name,BUS.read_bytes()),options,True)
            except Exception as exc:
                state.tour_error = type(exc).__name__
        if state.get("tour_error"):
            st.warning("Image analysis interrupted. Check the server and the sample.")
            if st.button("Retry analysis"):
                state.pop("tour_error")
                st.rerun()
            return
    samples = state.tour_samples
    s = samples[-1]
    model = "Scripted detector" if s.report["synthetic"] else "YOLO11n · measured in this presentation"
    st.caption(model+" · bus.jpg · 5 Mbps each way · 1 second deadline")
    if step==3:
        image_steps(s,compact=True)
        st.write(f'The server requested {len(s.report.get("result",{}).get("requests",[]))} closer views. '
                 f'Total live traffic was {s.report["total"]:,} bytes.')
    elif step==4:
        st.markdown("**Press Play** to follow the recorded exchange before advancing to the comparison.")
        playback(s,key="guide")
    else:
        compare_chart(samples)


def controlled(step):
    letter = "B" if step==6 else "D"
    key = "tour_"+letter
    st.write(lessons.CASES[letter][1] if step!=8 else "What happened to that same patch when the link improved?")
    try:
        if not st.session_state.get(key):
            st.session_state[key] = lessons.latest(letter) or lessons.run_example(letter)
        record = st.session_state[key]
        st.caption("Controlled case "+letter+" · replay of a completed test")
        lessons.visual_story(record,("all","early","later")[step-6])
        if step==8:
            lessons.storage(record)
    except (OSError,ValueError,KeyError,RuntimeError):
        st.warning("Controlled example unavailable. Run this case in Project Demonstration.")


def present(server):
    i = st.session_state.tour
    title,takeaway,notes = STOPS[i]
    left,prev,nxt,close = st.columns([3,1,1,1])
    left.progress((i+1)/len(STOPS),text=f"Faculty presentation · {i+1} of {len(STOPS)}")
    if prev.button("Previous",disabled=i==0,width="stretch"):
        st.session_state.tour -= 1
        st.rerun()
    if nxt.button("Next" if i<9 else "Finish",type="primary",width="stretch"):
        if i<9:
            st.session_state.tour += 1
        else:
            leave()
        st.rerun()
    if close.button("Exit demo",width="stretch"):
        leave()
        st.rerun()
    st.title(title)
    if i==0:
        road_problem()
    elif i in (1,2):
        a,b = st.columns([1,2])
        a.html(street("whole" if i==1 else "focus"))
        with b:
            st.caption("Illustration · conventional" if i==1 else "Illustration · selective")
            routes("full" if i==1 else "selective")
            st.write("A full-resolution JPEG includes the road, sky and buildings on every upload." if i==1
                     else "If a crop cannot fit now, the camera can save that area for later. The server only sees what the camera sends.")
    elif i<6:
        real_example(i,server)
    elif i<9:
        controlled(i)
    else:
        findings()
    st.markdown("**Takeaway**  ·  "+takeaway)
    with st.expander("Speaker notes"):
        st.write(notes)
