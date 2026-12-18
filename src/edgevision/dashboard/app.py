"""Single Streamlit entry point. The detection worker lives in a separate process."""
from pathlib import Path
import runpy

import streamlit as st

from edgevision.dashboard.shell import navigation, home, health

st.set_page_config(page_title="EdgeVision", page_icon=":material/center_focus_strong:", layout="wide")
server = health()
page = navigation(server)
if page == "Home" and "tour" in st.session_state:
    from edgevision.dashboard.tour import present
    present(server)
elif page == "Home":
    home(server)
elif page == "Faculty demo":
    from edgevision.dashboard.inspection import faculty
    faculty()
elif page == "Video Analysis" and st.session_state.get("review_mode"):
    if st.button("Back to Video Analysis", icon=":material/arrow_back:"):
        st.session_state.review_mode = False
        st.rerun()
    runpy.run_path(str(Path(__file__).with_name("review.py")))
elif page == "Image Analysis":
    from edgevision.dashboard import images
    images.page(server)
elif page == "Video Analysis":
    from edgevision.dashboard import videos
    videos.page(server)
elif page == "Network Communication":
    from edgevision.dashboard import network
    network.page(server)
else:
    from edgevision.dashboard import research
    research.page()
