"""Shared Streamlit pieces: theme, data loading, and small HTML helpers."""
from __future__ import annotations

import html

import numpy as np
import streamlit as st

from . import config, data, pipeline

FONTS = ("https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600"
         "&family=Spectral:ital,wght@0,300;0,400;0,600;1,300&display=swap")


def _starfield(count: int = 70, seed: int = 11) -> str:
    rng = np.random.default_rng(seed)
    layers = []
    for _ in range(count):
        x, y = rng.uniform(0, 100, 2)
        size = rng.choice([1, 1, 1, 1.5, 2])
        alpha = rng.uniform(0.25, 0.8)
        tint = rng.choice(["205,216,255", "170,190,255", "200,175,255"])
        layers.append(f"radial-gradient({size}px {size}px at {x:.1f}% {y:.1f}%, rgba({tint},{alpha:.2f}), transparent)")
    return ",".join(layers)


CSS = f"""
<style>
@import url('{FONTS}');
:root {{ --void:#050816; --surface:#0b1230; --rule:#1b2652; --ink:#e6ebff; --dim:#8b97c7;
        --blue:#4f7dff; --violet:#9b72ff; --warn:#e0a458; }}
.stApp {{ background: {_starfield()}, radial-gradient(ellipse at 80% -10%, #14205a 0%, transparent 55%), var(--void);
          background-attachment: fixed; color: var(--ink); font-family: 'Public Sans', system-ui, sans-serif; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: rgba(8,12,34,.92); border-right: 1px solid var(--rule); }}
.block-container {{ max-width: 1080px; padding-top: 2.2rem; padding-bottom: 5rem; }}
h1, h2, h3 {{ font-family: 'Spectral', Georgia, serif !important; font-weight: 400 !important; letter-spacing: -0.01em; color: var(--ink); }}
h1 {{ font-size: 2.9rem !important; line-height: 1.1 !important; }}
h2 {{ font-size: 1.7rem !important; margin-top: 2.2rem !important; }}
h3 {{ font-size: 1.25rem !important; }}
p, li, .stMarkdown {{ line-height: 1.65; }}
p, li {{ max-width: 72ch; }}
a {{ color: var(--blue) !important; }}
.lede {{ font-family: 'Spectral', Georgia, serif; font-size: 1.35rem; line-height: 1.5; color: #c9d3ff; max-width: 60ch; }}
.hero-title {{ font-family:'Spectral',serif; font-weight:300; font-size:4.2rem; line-height:1; letter-spacing:.02em; margin:0; }}
.hero-title span {{ color: var(--violet); }}
.readout {{ width:100%; border-collapse:collapse; margin:.6rem 0 1.4rem; font-variant-numeric: tabular-nums; }}
.readout td {{ padding:.65rem .5rem; border-bottom:1px solid var(--rule); vertical-align:top; }}
.readout td:first-child {{ color: var(--dim); width:30%; }}
.readout td:nth-child(2) {{ font-weight:600; width:28%; white-space:nowrap; }}
.readout td:last-child {{ color: var(--dim); font-size:.9rem; }}
.status {{ border-left: 3px solid var(--violet); padding:.4rem 0 .4rem 1rem; margin:1rem 0 1.4rem; }}
.status.none {{ border-left-color: var(--warn); }}
.status .big {{ font-family:'Spectral',serif; font-size:1.5rem; }}
.status .small {{ color: var(--dim); }}
.banner {{ border:1px solid var(--warn); color: var(--warn); padding:.7rem 1rem; margin-bottom:1.2rem; border-radius:3px; }}
.origin {{ color: var(--dim); font-size:.85rem; }}
.stTabs [data-baseweb="tab"] {{ color: var(--dim); }}
.stTabs [aria-selected="true"] {{ color: var(--ink); }}
:focus-visible {{ outline: 2px solid var(--blue) !important; outline-offset: 2px; }}
footer, #MainMenu {{ visibility: hidden; }}
</style>
"""


def apply_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def readout(rows: list[tuple[str, str, str]]) -> None:
    """Render (label, value, note) rows as a quiet measurement table."""
    body = "".join(
        f"<tr><td>{html.escape(a)}</td><td>{b}</td><td>{html.escape(c)}</td></tr>" for a, b, c in rows)
    st.markdown(f'<table class="readout">{body}</table>', unsafe_allow_html=True)


def status_box(headline: str, label: str, detected: bool) -> None:
    css = "status" if detected else "status none"
    st.markdown(f'<div class="{css}"><div class="small">{html.escape(label)}</div>'
                f'<div class="big">{html.escape(headline)}</div></div>', unsafe_allow_html=True)


def setup_instructions() -> None:
    st.markdown("## No observations downloaded yet")
    st.markdown("EXO-SCOPE reads real TESS light curves from a small local cache. Create it once, then reload this page.")
    st.code("pip install -r requirements-fetch.txt\npython scripts/fetch_data.py", language="bash")
    st.caption("The download needs internet access to NASA’s MAST archive and takes a minute or two.")


@st.cache_data(show_spinner=False, max_entries=4)
def _analyse(tic: int, file_stamp: float) -> pipeline.AnalysisResult:
    return pipeline.run_analysis(data.load_observation(tic))


def selected_tic(tics: list[int]) -> int:
    chosen = st.session_state.get("tic")
    return chosen if chosen in tics else tics[0]


def require_analysis() -> pipeline.AnalysisResult:
    """Load the selected target and run the pipeline, or stop the page with guidance."""
    tics = data.list_cached_targets()
    if not tics:
        setup_instructions()
        st.stop()
    tic = selected_tic(tics)
    csv_path, _ = data._paths(tic)
    try:
        with st.spinner("Running the analysis pipeline. The first run takes about a minute; later visits are instant."):
            result = _analyse(tic, csv_path.stat().st_mtime)
    except data.InvalidDataError as exc:
        st.error(f"The data for TIC {tic} cannot be analysed: {exc}")
        st.stop()
    except ValueError as exc:
        st.error(f"The analysis could not complete for TIC {tic}: {exc}")
        st.stop()
    if result.meta.get("data_origin") != config.REAL_DATA_ORIGIN:
        st.markdown(f'<div class="banner"><b>Not real observations.</b> This data is labelled '
                    f'“{html.escape(str(result.meta.get("data_origin")))}”. Nothing on these pages is an astronomical result.</div>',
                    unsafe_allow_html=True)
    return result


def sidebar(tics: list[int]) -> None:
    with st.sidebar:
        st.markdown("### EXO-SCOPE")
        if len(tics) > 1:
            st.selectbox("Target", tics, key="tic", format_func=lambda t: f"TIC {t}")
        elif tics:
            st.markdown(f"Target: **TIC {tics[0]}**")
        st.markdown('<p class="origin">Data: NASA TESS, SPOC pipeline, via MAST.<br>'
                    'Candidate signals are not confirmed planets.</p>', unsafe_allow_html=True)


def fmt(value: float, err: float | None = None, digits: int = 2, unit: str = "") -> str:
    if err is None or not np.isfinite(err):
        return f"{value:.{digits}f}{unit}"
    return f"{value:.{digits}f} ± {err:.{digits}f}{unit}"
