"""Network choices are converted to a fresh policy at each camera admission."""
from dataclasses import dataclass
import streamlit as st

from edgevision.common.live import Policy
from edgevision.common.network import Profile

PRESETS = {"Very Slow Network": (.5,5.,150), "Limited Network": (1.,5.,80),
           "Normal Network": (2.,5.,20), "Fast Network": (5.,5.,20)}
MODES = {"P":"Adaptive · confidence + motion", "B0":"Full-resolution JPEG",
         "B1":"Compressed preview only", "B2":"Confidence only", "A1":"Motion only",
         "A2":"FIFO · confidence + motion", "A3":"FIFO · no cost selection"}
STORES = {"region":"Retain selected regions", "full":"Managed full frames",
          "legacy":"Original full-frame queue"}


@dataclass(frozen=True)
class Options:
    mode: str = "P"
    network: Profile = Profile(up_mbps=2,down_mbps=5,rtt_ms=20)
    deadline: int = 1000
    budget: int = 600000
    side: int = 480
    quality: int = 45
    stride: int = 15
    deferred: bool = False
    storage: str = "region"
    historical: int = 500000
    mapping: bool = True

    def apply(self, client):
        client.link.profile = self.network
        client.policy = Policy(deadline_ms=self.deadline, communication_ms=self.deadline,
                               processing_ms=self.deadline, budget=self.budget,
                               mapping=self.mapping, deferred=self.deferred)


def controls(prefix, video=False, locked=False):
    def key(name):
        return prefix+"_"+name
    # Restore controls when Streamlit removes widgets from an inactive page.
    memory = st.session_state.setdefault(key("choices"), {})
    for name, value in memory.items():
        if name not in st.session_state:
            st.session_state[name] = value
    a,b = st.columns(2)
    preset = a.selectbox("Network preset", [*PRESETS, "Custom Network"], index=2, key=key("link"))
    mode = b.selectbox("Recovery configuration", list(MODES), key=key("method"),
                       format_func=lambda m: m+" · "+MODES[m], disabled=locked)
    stride,deferred,storage,historical = 15,False,"region",500000
    if video:
        deferred = st.toggle("Recover earlier unresolved regions", key=key("defer"), disabled=locked)
    with st.expander("Advanced Settings", expanded=preset=="Custom Network"):
        up,down,rtt = PRESETS.get(preset, PRESETS["Normal Network"])
        if preset == "Custom Network":
            a,b,c = st.columns(3)
            up = a.number_input("Uplink · Mbps",0.,100.,up,.5,key=key("up"))
            down = b.number_input("Downlink · Mbps",0.,100.,down,.5,key=key("down"))
            rtt = c.number_input("Round trip · ms",0,1000,rtt,key=key("rtt"))
            st.caption("Zero Mbps disables pacing in that direction.")
        a,b,c = st.columns(3)
        deadline = a.number_input("Live deadline · ms",100,10000,1000,100,key=key("deadline"))
        budget = b.number_input("Live budget · B",1000,5000000,600000,1000,key=key("budget"))
        jitter = c.number_input("Jitter · ms",0,100,0,key=key("jitter"))
        side = a.selectbox("Preview long side · px",[240,320,480,640,800],index=2,key=key("side"))
        quality = b.slider("Preview JPEG quality",10,95,45,key=key("quality"))
        mapping = c.checkbox("Inspection map", True, key=key("map"))
        if video:
            stride = a.number_input("Sample every N frames",1,300,15,key=key("stride"),disabled=locked)
            storage = b.selectbox("Historical retention",list(STORES),format_func=STORES.get,
                                  key=key("storage"),disabled=locked)
            historical = c.number_input("History budget · B",1000,10000000,500000,1000,
                                        key=key("history"),disabled=locked)
        st.caption("Select P for adaptive priority or A2 for FIFO in Recovery configuration. "
                   "B0 has no byte cap. All live deadlines include waits and processing.")
    for k in ("link","method","defer","up","down","rtt","deadline","budget","jitter",
              "side","quality","map","stride","storage","history"):
        if key(k) in st.session_state:
            memory[key(k)] = st.session_state[key(k)]
    st.caption(f"Emulated · {up:g} Mbps up / {down:g} down · {rtt} ms RTT · {deadline} ms deadline · "
               + ("uncapped" if mode=="B0" else f"{budget:,} B allowance"))
    network = Profile(up_mbps=up,down_mbps=down,rtt_ms=rtt,jitter_ms=jitter)
    return Options(mode,network,deadline,budget,side,quality,stride,deferred,storage,historical,mapping)
