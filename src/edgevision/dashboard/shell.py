"""Navigation, system health and the two teaching diagrams."""
from pathlib import Path
from html import escape
import requests
import streamlit as st

from edgevision import __version__
from . import session

PAGES = {"Home":"home", "Image Analysis":"image", "Video Analysis":"videocam",
         "Network Communication":"lan", "Faculty demo":"cast_for_education",
         "Research Results":"bar_chart"}
LABEL = {"Faculty demo": "Project Demonstration"}


def health():
    try:
        with requests.Session() as http:
            http.trust_env = False
            response = http.get(f"http://127.0.0.1:{session.PORT}/health",
                                timeout=1, allow_redirects=False)
            response.raise_for_status()
            info = response.json()
            if isinstance(info, dict) and isinstance(info.get("detector"), dict):
                return info
    except (requests.RequestException, ValueError):
        pass
    return {}


def go(page):
    st.session_state.workspace = page
    st.session_state.review_mode = False


def action(label, page, primary=False):
    st.button(label, icon=f":material/{PAGES[page]}:", on_click=go, args=(page,),
              type="primary" if primary else "secondary", width="stretch")


def navigation(server):
    st.html("<style>" + Path(__file__).with_name("theme.css").read_text(encoding="utf8") + "</style>")
    with st.sidebar:
        st.html(f"""<div class="brand"><span>◈</span> EdgeVision <small>v{__version__}</small></div>
                <div class="eyebrow">WORKSPACE</div>""")
        page = st.segmented_control("Workspace", list(PAGES), key="workspace", default="Home",
            required=True, label_visibility="collapsed", width="stretch",
            format_func=lambda p: f":material/{PAGES[p]}:  {LABEL.get(p,p)}")
        d = server.get("detector", {})
        camera = getattr(st.session_state.get("video_run"), "state", "Ready")
        status = [("FastAPI", "Connected" if server else "Offline"),
                  ("Detector", d.get("model", "Unavailable")),
                  ("GPU", d.get("tensor_device", "Unavailable")), ("Camera", camera)]
        rows = "".join(f"<div><span>{key}</span><b>{escape(str(value))}</b></div>" for key,value in status)
        st.html(f"""<div class="system"><div class="eyebrow">LOCAL SYSTEM</div>{rows}
            <small>{escape(d.get("device", "Check your launcher"))}</small></div>""")
        st.caption("Local HTTP · Emulated network")
    if page!="Home" and "tour" in st.session_state:
        from .tour import leave
        leave()
    return page


def heading(label, title, text):
    st.html(f'<div class="eyebrow">{label}</div><h1>{title}</h1><p class="intro">{text}</p>')


def flow(items, title):
    nodes = " <i>→</i> ".join(f"<span>{item}</span>" for item in items)
    st.html(f'<div class="flow"><b>{title}</b>{nodes}</div>')


def home(server):
    from .teaching import road_problem, routes, backend
    road_problem()
    left,right = st.columns([1,2])
    if left.button("Start Faculty Demo",type="primary",icon=":material/play_arrow:",width="stretch"):
        st.session_state.tour = 0
        st.rerun()
    right.markdown("**5–7 minute guided presentation**  \nSee a real detection, follow the messages and explore what survives when a frame is replaced.")
    if not server:
        st.warning("Detection server unavailable. Check the launcher. Scripted lessons still work locally.")
        st.button("Start",disabled=True)
    routes()
    st.markdown("**YOLO finds objects. EdgeVision decides which pixels to send and which to keep.** "
                "If time runs out, the camera can keep just the uncertain patch. Even after the full image leaves memory, "
                "that patch can support a later review without changing the first answer.")
    with st.expander("Explore the application"):
        for col,page,label in zip(st.columns(3),list(PAGES)[1:4],
                                  ["Analyze an Image","Analyze a Video","View Network Communication"]):
            with col:
                action(label,page)
        action("Start Project Demonstration","Faculty demo")
        action("Explore Research Results","Research Results")
    backend()
