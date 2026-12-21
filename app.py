
import streamlit as st
from exoscope import ui

st.set_page_config(
    page_title="EXO-SCOPE",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="expanded",
)

ui.apply_theme()


# ================= APPLICATION PAGES =================

pages = [
    st.Page("views/home.py", title="Home"),
    st.Page("views/universe.py", title="Universe Explorer"),
    st.Page("views/explorer.py", title="Observation Explorer"),
    st.Page("views/lightcurve.py", title="Light-curve Analysis"),
    st.Page("views/detection.py", title="Transit Detection"),
    st.Page("views/results.py", title="Scientific Results"),
    st.Page("views/methodology.py", title="Methodology"),
    st.Page("views/about.py", title="About and References"),
]

navigation = st.navigation(pages, position="hidden")


# ================= SIDEBAR STYLING =================

st.markdown(
    """
    <style>

    section[data-testid="stSidebar"] {
        background:
            radial-gradient(
                circle at 15% 5%,
                rgba(174, 93, 255, .20),
                transparent 35%
            ),
            radial-gradient(
                circle at 90% 65%,
                rgba(68, 183, 218, .09),
                transparent 35%
            ),
            linear-gradient(180deg, #191329 0%, #100e1c 100%) !important;

        border-right: 1px solid rgba(195,145,255,.18);
    }

    section[data-testid="stSidebar"] > div {
        visibility: visible !important;
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #d9cce9;
    }

    /* BRAND */

    .sidebar-brand {
        padding: 22px 10px 20px 10px;
        position: relative;
    }

    .sidebar-eyebrow {
        font-size: 9px;
        letter-spacing: 3px;
        color: #b99bd8;
        margin-bottom: 9px;
        font-weight: 700;
    }

    .sidebar-logo {
        font-size: 29px;
        font-weight: 900;
        letter-spacing: 2px;
        color: #fff5ff;
        line-height: 1.15;
        text-shadow: 0 0 22px rgba(196, 126, 255, .25);
    }

    .sidebar-logo span {
        background: linear-gradient(
            100deg,
            #e6a6ff,
            #a98bff,
            #77d9ef
        );
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .sidebar-tagline {
        font-size: 9px;
        letter-spacing: 2.2px;
        color: #a99abf;
        margin-top: 9px;
    }

    .sidebar-orbit {
        width: 48px;
        height: 2px;
        margin-top: 16px;
        background: linear-gradient(
            90deg,
            #d77bff,
            #6ed9ec,
            transparent
        );
        border-radius: 10px;
    }

    /* NAVIGATION HEADING */

    .nav-heading {
        font-size: 9px;
        letter-spacing: 2.5px;
        font-weight: 800;
        color: #aa91c9;
        padding: 8px 10px 10px 10px;
    }

    /* NAVIGATION LINKS */

    section[data-testid="stSidebar"] a {
        border-radius: 10px !important;
        padding: 8px 10px !important;
        margin: 3px 0 !important;
        border: 1px solid transparent !important;
        transition: all .2s ease !important;
    }

    section[data-testid="stSidebar"] a:hover {
        background: rgba(174,115,235,.13) !important;
        border-color: rgba(195,145,255,.18) !important;
        transform: translateX(3px);
    }

    section[data-testid="stSidebar"] a[aria-current="page"] {
        background: linear-gradient(
            100deg,
            rgba(169, 105, 225, .22),
            rgba(91, 157, 190, .10)
        ) !important;

        border: 1px solid rgba(202, 150, 255, .25) !important;
    }

    section[data-testid="stSidebar"] a[aria-current="page"] p {
        color: #f1d8ff !important;
        font-weight: 700 !important;
    }

    /* DIVIDER */

    section[data-testid="stSidebar"] hr {
        border-color: rgba(195,145,255,.15) !important;
        margin: 12px 0 16px 0 !important;
    }

    /* FOOTER */

    .sidebar-footer {
        margin: 35px 8px 10px 8px;
        padding-top: 15px;
        border-top: 1px solid rgba(195,145,255,.14);
        font-size: 9px;
        color: #9585a9;
        line-height: 1.9;
        letter-spacing: 1px;
    }

    .sidebar-footer span {
        color: #d49cff;
        letter-spacing: 1.5px;
    }

    .sidebar-footer .footer-version {
        color: #716580;
        font-size: 8px;
        margin-top: 5px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ================= SIDEBAR CONTENT =================

with st.sidebar:

    st.html("""
        <div class="sidebar-brand">
            <div class="sidebar-eyebrow">
                ✦ DEEP SPACE RESEARCH
            </div>

            <div class="sidebar-logo">
                EXO<span>-SCOPE</span>
            </div>

            <div class="sidebar-tagline">
                EXOPLANET OBSERVATORY
            </div>

            <div class="sidebar-orbit"></div>
        </div>
    """)

    st.divider()

    st.html("""
        <div class="nav-heading">
            ✦ EXPLORE THE OBSERVATORY
        </div>
    """)

    for page in pages:
        st.page_link(page)

    st.html("""
        <div class="sidebar-footer">
            <span>✦ LOOKING BEYOND THE LIGHT</span><br>
            INDEPENDENT EXOPLANET RESEARCH

            <div class="footer-version">
                EXO-SCOPE · 2026
            </div>
        </div>
    """)


# ================= RUN NAVIGATION =================

navigation.run()
