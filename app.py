"""EXO-SCOPE entry point: navigation and the shared sidebar."""
import streamlit as st

from exoscope import data, ui

st.set_page_config(page_title="EXO-SCOPE", page_icon="🔭", layout="wide", initial_sidebar_state="expanded")
ui.apply_theme()
ui.sidebar(data.list_cached_targets())

pages = [
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/explorer.py", title="Observation Explorer"),
    st.Page("views/lightcurve.py", title="Light-curve Analysis"),
    st.Page("views/detection.py", title="Transit Detection"),
    st.Page("views/results.py", title="Scientific Results"),
    st.Page("views/methodology.py", title="Methodology"),
    st.Page("views/about.py", title="About and References"),
]
st.navigation(pages).run()
