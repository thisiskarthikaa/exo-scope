
"""Shared Streamlit pieces: theme, data loading, and small HTML helpers."""

from __future__ import annotations

import html

import numpy as np
import streamlit as st

from . import config, data, pipeline


def _starfield(count: int = 260, seed: int = 24) -> str:
    """Generate a static CSS starfield."""
    rng = np.random.default_rng(seed)
    stars = []

    for _ in range(count):
        x, y = rng.uniform(0, 100, 2)
        size = rng.choice([1, 1, 1.5, 2, 2.5])
        opacity = rng.uniform(0.45, 1.0)
        tint = rng.choice([
            "255,255,255",
            "220,210,255",
            "235,190,235",
            "190,205,255",
        ])

        stars.append(
            f"radial-gradient({size}px {size}px at {x:.2f}% {y:.2f}%, "
            f"rgba({tint},{opacity:.2f}) 0, "
            f"rgba({tint},0) {size + 1.5}px)"
        )

    return ",\n".join(stars)


STARFIELD = _starfield()


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&family=Playfair+Display:ital,wght@0,400;0,500;1,400&display=swap');

:root {
    --void: #030304;
    --surface: rgba(15, 12, 20, 0.82);
    --surface2: rgba(25, 18, 30, 0.72);
    --rule: rgba(185, 140, 185, 0.16);
    --ink: #f0eaf2;
    --dim: #a095a5;
    --blue: #a99acb;
    --violet: #bd8eb9;
    --cyan: #d1b2d2;
    --gold: #e5c69c;
}

/* GLOBAL BACKGROUND AND STARFIELD */
.stApp {
    background-color: #030304 !important;
    background-image:
        STARFIELD_PLACEHOLDER,
        radial-gradient(ellipse at 15% 10%, rgba(83,48,93,.22), transparent 45%),
        radial-gradient(ellipse at 90% 35%, rgba(103,52,100,.15), transparent 45%),
        radial-gradient(ellipse at 50% 100%, rgba(60,35,70,.13), transparent 50%) !important;
    background-attachment: fixed;
    color: var(--ink);
    font-family: 'DM Sans', sans-serif;
}

/* HEADER */
[data-testid="stHeader"] {
    background: transparent;
}

/* SIDEBAR BASE */
[data-testid="stSidebar"] {
    background: rgba(5, 4, 9, .94);
    border-right: 1px solid var(--rule);
    backdrop-filter: blur(20px);
}

[data-testid="stSidebar"] > div:first-child {
    background: transparent;
}

/* MAIN CONTENT ALIGNMENT */
[data-testid="stMain"] {
    min-width: 0 !important;
    width: 100% !important;
}

[data-testid="stMainBlockContainer"] {
    width: 100% !important;
    max-width: 1500px !important;
    margin: 0 auto !important;
    padding: 2.8rem clamp(1rem, 3vw, 2.5rem) 6rem !important;
    box-sizing: border-box !important;
}

/* PREVENT HORIZONTAL OVERFLOW */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    overflow-x: hidden !important;
}

/* TYPOGRAPHY */
h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--ink) !important;
    letter-spacing: -.035em;
    font-weight: 500 !important;
}

h1 {
    font-size: 3.1rem !important;
    line-height: 1.12 !important;
}

h2 {
    font-size: 2rem !important;
    margin-top: 2.5rem !important;
}

h3 {
    font-size: 1.35rem !important;
}

p, li {
    line-height: 1.75;
    color: #c4bacb;
}

a {
    color: var(--cyan) !important;
}

/* HOMEPAGE HERO */
.hero-title {
    font-family: 'Playfair Display', serif;
    font-weight: 400;
    font-size: clamp(3.5rem, 7vw, 6.5rem);
    line-height: 1;
    letter-spacing: -.04em;
    color: #f3edf5;
    margin: 0;
    text-shadow: 0 0 45px rgba(189, 142, 185, .22);
}

.hero-title span {
    color: var(--violet);
}

.lede {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    line-height: 1.6;
    color: #d0bfd2;
    max-width: 65ch;
}

/* DATA READOUT */
.readout {
    width: 100%;
    border-collapse: collapse;
    margin: .8rem 0 1.6rem;
}

.readout td {
    padding: .85rem .65rem;
    border-bottom: 1px solid var(--rule);
    vertical-align: top;
}

.readout td:first-child {
    color: var(--dim);
    width: 30%;
}

.readout td:nth-child(2) {
    font-weight: 600;
    color: var(--ink);
    width: 28%;
    white-space: nowrap;
}

.readout td:last-child {
    color: var(--dim);
    font-size: .9rem;
}

/* STATUS BOXES */
.status {
    border: 1px solid rgba(189, 142, 185, .28);
    border-left: 3px solid var(--violet);
    border-radius: 12px;
    padding: 1.1rem 1.3rem;
    margin: 1.2rem 0 1.6rem;
    background: linear-gradient(110deg, rgba(113,80,110,.14), rgba(13,10,17,.55));
}

.status.none {
    border-left-color: var(--gold);
}

.status .big {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.65rem;
    color: var(--ink);
}

.status .small {
    color: var(--dim);
}

/* WARNING BANNER */
.banner {
    border: 1px solid rgba(229, 198, 156, .45);
    color: var(--gold);
    padding: .9rem 1.1rem;
    margin-bottom: 1.4rem;
    border-radius: 10px;
    background: rgba(229, 198, 156, .06);
}

.origin {
    color: var(--dim);
    font-size: .82rem;
}

/* TABS */
.stTabs [data-baseweb="tab"] {
    color: var(--dim);
}

.stTabs [aria-selected="true"] {
    color: var(--cyan);
}

/* BUTTONS */
.stButton > button {
    border: 1px solid rgba(189, 142, 185, .35);
    border-radius: 10px;
    background: linear-gradient(110deg, rgba(77,55,85,.28), rgba(115,65,110,.22));
    color: var(--ink);
    transition: all .25s ease;
}

.stButton > button:hover {
    border-color: var(--cyan);
    box-shadow: 0 0 22px rgba(209,178,210,.16);
    transform: translateY(-2px);
}

/* METRICS */
[data-testid="stMetric"] {
    background: rgba(25, 18, 30, .55);
    border: 1px solid var(--rule);
    border-radius: 14px;
    padding: 1rem 1.2rem;
}

[data-testid="stMetricValue"] {
    color: var(--cyan);
    font-family: 'Space Grotesk', sans-serif;
}

/* CHARTS */
[data-testid="stPlotlyChart"] {
    border: 1px solid var(--rule);
    border-radius: 14px;
    padding: .35rem;
    background: rgba(8, 5, 12, .4);
}

/* SELECT BOXES */
.stSelectbox > div > div {
    background: rgba(15, 10, 20, .8);
    border-color: var(--rule);
}

/* DIVIDERS AND FOCUS */
hr {
    border-color: var(--rule);
}

:focus-visible {
    outline: 2px solid var(--cyan) !important;
    outline-offset: 3px;
}

/* HIDE STREAMLIT BRANDING */
footer, #MainMenu {
    visibility: hidden;
}

/* MOBILE */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding: 1.5rem 1rem 4rem !important;
    }

    h1 {
        font-size: 2.3rem !important;
    }

    .hero-title {
        font-size: clamp(3rem, 12vw, 4.5rem);
    }
}
</style>
"""


def apply_theme() -> None:
    css = CSS.replace("STARFIELD_PLACEHOLDER", STARFIELD)
    st.markdown(css, unsafe_allow_html=True)


def readout(rows: list[tuple[str, str, str]]) -> None:
    body = "".join(
        f"<tr><td>{html.escape(a)}</td><td>{b}</td>"
        f"<td>{html.escape(c)}</td></tr>"
        for a, b, c in rows
    )
    st.markdown(
        f'<table class="readout">{body}</table>',
        unsafe_allow_html=True,
    )


def status_box(headline: str, label: str, detected: bool) -> None:
    css = "status" if detected else "status none"
    st.markdown(
        f'<div class="{css}"><div class="small">{html.escape(label)}</div>'
        f'<div class="big">{html.escape(headline)}</div></div>',
        unsafe_allow_html=True,
    )


def setup_instructions() -> None:
    st.markdown("## No observations downloaded yet")
    st.markdown(
        "EXO-SCOPE reads real TESS light curves from a small local cache. "
        "Create it once, then reload this page."
    )
    st.code(
        "pip install -r requirements-fetch.txt\npython scripts/fetch_data.py",
        language="bash",
    )
    st.caption(
        "The download needs internet access to NASA’s MAST archive "
        "and takes a minute or two."
    )


@st.cache_data(show_spinner=False, max_entries=4)
def _analyse(tic: int, file_stamp: float) -> pipeline.AnalysisResult:
    return pipeline.run_analysis(data.load_observation(tic))


def selected_tic(tics: list[int]) -> int:
    chosen = st.session_state.get("tic")
    return chosen if chosen in tics else tics[0]


def require_analysis() -> pipeline.AnalysisResult:
    tics = data.list_cached_targets()

    if not tics:
        setup_instructions()
        st.stop()

    tic = selected_tic(tics)
    csv_path, _ = data._paths(tic)

    try:
        with st.spinner(
            "Running the analysis pipeline. The first run takes about "
            "a minute; later visits are instant."
        ):
            result = _analyse(tic, csv_path.stat().st_mtime)

    except data.InvalidDataError as exc:
        st.error(f"The data for TIC {tic} cannot be analysed: {exc}")
        st.stop()

    except ValueError as exc:
        st.error(f"The analysis could not complete for TIC {tic}: {exc}")
        st.stop()

    if result.meta.get("data_origin") != config.REAL_DATA_ORIGIN:
        st.markdown(
            f'<div class="banner"><b>Not real observations.</b> This data is labelled '
            f'“{html.escape(str(result.meta.get("data_origin")))}”. '
            f'Nothing on these pages is an astronomical result.</div>',
            unsafe_allow_html=True,
        )

    return result


def sidebar(tics: list[int]) -> None:
    with st.sidebar:
        st.markdown("### EXO-SCOPE")

        if len(tics) > 1:
            st.selectbox(
                "Target",
                tics,
                key="tic",
                format_func=lambda t: f"TIC {t}",
            )

        elif tics:
            st.markdown(f"Target: **TIC {tics[0]}**")

        st.markdown(
            '<p class="origin">Data: NASA TESS, SPOC pipeline, via MAST.<br>'
            'Candidate signals are not confirmed planets.</p>',
            unsafe_allow_html=True,
        )


def fmt(
    value: float,
    err: float | None = None,
    digits: int = 2,
    unit: str = "",
) -> str:
    if err is None or not np.isfinite(err):
        return f"{value:.{digits}f}{unit}"

    return f"{value:.{digits}f} ± {err:.{digits}f}{unit}"
