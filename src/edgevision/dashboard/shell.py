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
    return page


def heading(label, title, text):
    st.html(f'<div class="eyebrow">{label}</div><h1>{title}</h1><p class="intro">{text}</p>')


def flow(items, title):
    nodes = " <i>→</i> ".join(f"<span>{item}</span>" for item in items)
    st.html(f'<div class="flow"><b>{title}</b>{nodes}</div>')


def home(server):
    st.html("""<section class="hero">
    <div><div class="eyebrow">EDGE COMPUTING &nbsp; / &nbsp; OBJECT DETECTION</div>
    <h1>EdgeVision</h1>
    <p>EdgeVision reduces unnecessary image transmission between remote cameras and AI servers.
    Instead of sending every high-resolution image, it sends compressed previews and selectively
    requests clearer image regions. When communication resources are insufficient, the system
    identifies unresolved regions and can retain and investigate them later.</p></div>
    <svg viewBox="0 0 360 222" role="img" aria-label="Diagram of a camera focusing on a small region of a street">
    <defs><pattern id="grid" width="19" height="19" patternUnits="userSpaceOnUse">
    <path d="M19 0H0V19" fill="none" stroke="#376078"/></pattern></defs>
    <rect x="8" y="9" width="344" height="204" rx="15" fill="url(#grid)" stroke="#44778c"/>
    <path fill="#214962" d="M10 165V86H44V49H83V97H120V74H168V108H240V68H315V102H350V165Z"/>
    <path d="M10 165H350M26 185H330" stroke="#84b2c6" stroke-dasharray="22 9"/>
    <g fill="#bfe8f1"><path d="M128 140h18l15-18h39l17 18h16v17H128Z"/>
    <circle cx="149" cy="157" r="8"/><circle cx="213" cy="157" r="8"/></g>
    <path d="M154 139l11-13h14v13Zm30 0v-13h14l12 13Z" fill="#163c51"/>
    <path d="M120 129v-17h18m86 0h18v17m0 23v18h-18m-86 0h-18v-18" stroke="#43f3c5" stroke-width="3" fill="none"/>
    <path d="M243 111l37-38" stroke="#43f3c5" stroke-dasharray="4 3"/>
    <rect x="232" y="30" width="100" height="44" rx="7" fill="#074754" stroke="#43f3c5"/>
    <text x="282" y="57" fill="#98ffe4" text-anchor="middle" font-size="14">Crop request</text>
    </svg></section>""")
    if not server:
        st.warning("Detection server unavailable. Check the launcher and refresh. Guided lessons work offline.")
        st.button("Start", disabled=True, help="Start the local service first.")
    left,right = st.columns(2)
    with left:
        action("Analyze an Image","Image Analysis",True)
    with right:
        action("Analyze a Video","Video Analysis",True)
    with st.container(border=True):
        st.subheader("How it works")
        flow(["CCTV camera","Compressed image","AI server","Region request","High-quality crop","Final result"],"LIVE")
        flow(["Unresolved region","Selective camera-side retention","Network capacity restored","Historical recovery"],"LATER")
        st.markdown("**YOLO detects objects.** EdgeVision decides what visual information should be transmitted, when it should be transmitted and which historical information should be retained.")
    for col, page, label in zip(st.columns(3),list(PAGES)[3:],
             ["View Network Communication","Start Project Demonstration","Explore Research Results"]):
        with col:
            action(label,page)
