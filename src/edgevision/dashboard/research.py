"""Read the two frozen studies without changing or recomputing their measurements."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import pandas as pd
import streamlit as st

from .shell import heading
from .results import download


def checked(path,expected):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest()!=expected:
        raise ValueError("Evidence checksum mismatch")
    return data


def inventory():
    initial = json.loads(checked("runs/phase5/reference.json",
        "412d2c9a94e3bb3a5c879e0eb1897ce8f92f15be8b65b6146013689d39633763"))
    followup = checked("runs/phase5/evidence.sha256",
        "3b1ac3a0b61ef6504a00d8c9aa32a03af35735c5b596e58e042cc7f0aae0c226")
    for line in followup.decode().splitlines():
        digest,name = line.split("  ",1)
        initial[name] = digest
    return initial


def table(name,hashes,index):
    return pd.read_csv(BytesIO(checked(name,hashes[name]))).set_index(index)


def live(hashes):
    df = table("runs/tables/mode.csv",hashes,"mode")
    profiles = table("runs/tables/profile-mode.csv",hashes,["profile","mode"])
    high = profiles.loc["high"]
    low = profiles.loc["low"]
    p,b = high.loc["P"],high.loc["B0"]
    st.subheader("Phase 4 · Live detection")
    st.caption(f'Four held MOT17 sources · {int(df["n"].sum())} attempts · {int(df.loc["P","gt"]):,} pedestrian instances per method')
    a,c,d = st.columns(3)
    if p.timely==b.timely==p.n==b.n:
        a.metric("Fewer bytes · P vs B0 at 5 Mbps",f"{1-p.total_mean/b.total_mean:.2%}")
    c.metric("F1 · P vs B0 at 5 Mbps",f"{p.f1:.4f} / {b.f1:.4f}")
    d.metric("Live gains · FIFO vs P",f'{df.loc["A2","gains"]:.0f} / {df.loc["P","gains"]:.0f}')
    st.write(f'At 5 Mbps, P used {p.total_mean:,.0f} B per frame versus {b.total_mean:,.0f} B for B0. '
             f'The 0.5 Mbps profile delivered {low.timely.sum():.0f} timely results across all methods. '
             f'Motion alone gained {df.loc["A1","gains"]:.0f}. P gained {df.loc["P","motion_gains"]:.0f} through motion-bearing proposals.')
    st.caption("Across all profiles · failed deliveries count as empty predictions. The four profiles used different blocks.")
    cols = ["n","precision","recall","f1","ap50","ap5095","total_mean","client_ms_p50","timely","gains","processed","unresolved","lost","new_false"]
    st.write("F1 balances finding pedestrians against avoiding false alarms. A higher score is better. "
             "FIFO checks candidates in arrival order. P prioritizes them by estimated benefit per byte. Gains count additional correct matches.")
    with st.expander("Advanced View · measurements by method"):
        st.dataframe(df[cols].rename(columns={"total_mean":"Mean B","client_ms_p50":"Median delivery ms",
                 "ap5095":"AP50–95","processed":"Inspected"}).round(4),width="stretch")
        st.caption("B0 full · B1 preview · B2 confidence · P adaptive · A1 motion · A2 FIFO · A3 no cost selection. AP uses the frozen acceptance threshold.")
    return "runs/figures/","01-bytes"


def historical(hashes):
    df = table("runs/phase5/derived/arms.csv",hashes,"arm")
    df = df.loc[["legacy","full","region"]].copy()
    f,r = df.loc["full"],df.loc["region"]
    st.subheader("Phase 5 · Historical recovery")
    st.caption("One additional MOT17 moving-camera video · 24 distinct frames repeated twice. Results pool repeated observations of the same frames.")
    a,b,c = st.columns(3)
    a.metric("Peak cache reduction",f"{1-r.pixels/f.pixels:.1%}")
    b.metric("Inspections · full vs regions",f"{f.inspected:.0f} / {r.inspected:.0f}")
    c.metric("Extra historical traffic",f"{r.history/f.history-1:.1%}")
    st.write(f'Historical gains increased from {f.gains:.0f} to {r.gains:.0f} object-frame matches. '
             f'The {r.gains:.0f} observations can include the same person repeatedly. '
             f'Additional false positives rose from {f.new_fp:.0f} to {r.new_fp:.0f}.')
    df["Cache MiB"] = df.pixels/2**20
    df["Median delay s"] = df.delay_ms/1000
    df.index = ["Original queue","Managed frames","Selected regions"]
    st.write(f'Full frames used {f.pixels/2**20:.2f} MiB of pixel storage versus {r.pixels/2**20:.2f} MiB for selected areas. '
             f'Median time to review rose from {f.delay_ms/1000:.2f} to {r.delay_ms/1000:.2f} seconds.')
    with st.expander("Advanced View · measurements by storage method"):
        st.dataframe(df[["n","timely","hit","grants","inspected","gains","new_fp","pending","Cache MiB","Median delay s","history","fps"]]
                 .rename(columns={"history":"Historical B","fps":"Admissions/s","hit":"Cache hits"}).round(2),width="stretch")
    st.caption("Higher inspection counts came with longer delays and lower admission throughput than the original queue. Live results remain frozen.")
    return "runs/phase5/derived/","historical"


def page():
    heading("MEASURED EVIDENCE  /  MOT17","Research Results","Recorded studies with independent pedestrian labels. No uploaded media or scripted lessons are included.")
    phase = st.radio("Study",["Phase 4 · Live","Phase 5 · Historical"],horizontal=True,label_visibility="collapsed")
    try:
        hashes = inventory()
        prefix,first = (live if phase.startswith("Phase 4") else historical)(hashes)
        figures = sorted(p for p in hashes if p.startswith(prefix) and p.endswith(".png"))
        name = st.selectbox("Research graph",figures,index=figures.index(prefix+first+".png"),
                            format_func=lambda p:Path(p).stem.replace("-"," ").title())
        data = checked(name,hashes[name])
        st.image(data,width="stretch")
        download("Download research graph",data,Path(name).name,"image/png")
        st.caption("Descriptive evidence from emulated links. No significance, universal advantage or worldwide novelty claim. MOTChallenge · CC BY-NC-SA 3.0.")
    except (OSError,KeyError,ValueError,ZeroDivisionError):
        st.warning("Verified local study files are missing or changed. Restore the private evidence before presenting these results.")
