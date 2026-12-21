
import pandas as pd
import streamlit as st

from exoscope import plots, ui
from exoscope.data import load_observation

result = ui.require_analysis()
meta, s = result.meta, result.settings

# ================= OBSERVATION EXPLORER =================

st.markdown("""
<style>
.stApp {
    background: #030304;
    color: #eee8ef;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.obs-kicker {
    color: #a98ba5;
    font-size: 10px;
    letter-spacing: 5px;
    text-transform: uppercase;
    margin-bottom: 12px;
}

.obs-title {
    color: #f5eff6;
    font-size: clamp(2.4rem, 5vw, 4.2rem);
    font-weight: 300;
    letter-spacing: -2px;
    line-height: 1.05;
    margin-bottom: 12px;
}

.obs-title span {
    color: #bd8eb9;
}

.obs-lede {
    color: #928995;
    font-size: 14px;
    max-width: 700px;
    line-height: 1.8;
    margin-bottom: 35px;
}

.obs-section {
    color: #e9dce9;
    font-size: 19px;
    font-weight: 400;
    letter-spacing: .5px;
    margin-top: 35px;
    margin-bottom: 16px;
}

.obs-panel {
    background: linear-gradient(135deg, rgba(35,25,38,.72), rgba(10,9,13,.8));
    border: 1px solid rgba(185,140,185,.16);
    border-radius: 12px;
    padding: 20px 22px;
    margin: 12px 0 22px 0;
}

.obs-label {
    color: #927f94;
    font-size: 9px;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.obs-value {
    color: #f0e8f2;
    font-size: 23px;
    font-weight: 300;
    letter-spacing: .3px;
}

.obs-note {
    color: #827987;
    font-size: 11px;
    line-height: 1.6;
    margin-top: 7px;
}

.obs-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(190,145,190,.3), transparent);
    margin: 30px 0;
}

.stDataFrame, [data-testid="stDataFrame"] {
    border: 1px solid rgba(185,140,185,.15);
    border-radius: 10px;
    overflow: hidden;
}

[data-testid="stMetric"] {
    background: rgba(25,19,29,.55);
    border: 1px solid rgba(185,140,185,.14);
    border-radius: 10px;
    padding: 15px;
}

[data-testid="stMetricLabel"] {
    color: #a895aa;
}

[data-testid="stMetricValue"] {
    color: #f1e9f3;
}

[data-testid="stExpander"] {
    background: rgba(20,15,23,.65);
    border: 1px solid rgba(185,140,185,.16);
    border-radius: 10px;
}

[data-testid="stCaptionContainer"] {
    color: #8c818f;
}

a {
    color: #c59ac4 !important;
    text-decoration: none;
}

a:hover {
    color: #f0c9ef !important;
}

hr {
    border-color: rgba(185,140,185,.18);
}

@media (max-width: 700px) {
    .obs-title {
        letter-spacing: -1px;
    }
    .obs-panel {
        padding: 15px;
    }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="obs-kicker">EXO-SCOPE / MISSION DATA</div>
<div class="obs-title">Observation <span>Explorer</span></div>
<div class="obs-lede">
The telescope's record of a distant star. Explore the observations,
inspect data quality, and see what survived the journey from space to analysis.
</div>
""", unsafe_allow_html=True)

# ================= LOAD OBSERVATION =================

observation = load_observation(result.tic)
frame = observation.frame

# ================= TARGET =================

st.markdown('<div class="obs-section">01 / Target identification</div>',
            unsafe_allow_html=True)

fmt = lambda v, d=0, u="": "not listed" if v is None else f"{v:.{d}f}{u}"

ui.readout([
    ("TESS Input Catalog ID", f"TIC {result.tic}", "Identifier used to query the MAST archive."),
    ("Position (J2000)", f"{fmt(meta.get('ra_deg'), 4)}°, {fmt(meta.get('dec_deg'), 4)}°", "Right ascension and declination."),
    ("TESS magnitude", fmt(meta.get('tmag'), 2), "Smaller values indicate brighter stars."),
    ("Effective temperature", fmt(meta.get('teff_k'), 0, " K"), "Stellar effective temperature."),
    ("Surface gravity", fmt(meta.get('logg'), 2), "log g (cgs), from the TESS Input Catalog."),
    ("Stellar radius", fmt(meta.get('radius_rsun'), 2, " R☉"), "Radius relative to the Sun."),
    ("Data origin", meta.get('data_origin', 'unknown'),
     f"Retrieved {meta.get('fetched_utc', 'at an unknown time')}."),
])

st.markdown(
    f'<div class="obs-panel">'
    f'<div class="obs-label">External mission archives</div>'
    f'<a href="https://exofop.ipac.caltech.edu/tess/target.php?id={result.tic}" target="_blank">EXoFOP target record ↗</a>'
    f'　·　'
    f'<a href="https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html" target="_blank">MAST archive ↗</a>'
    f'</div>',
    unsafe_allow_html=True
)

# ================= DATA AVAILABILITY =================

st.markdown('<div class="obs-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="obs-section">02 / Sector coverage</div>',
            unsafe_allow_html=True)

sectors = pd.DataFrame(meta.get("sectors", [])).rename(columns={
    "sector": "Sector",
    "camera": "Camera",
    "ccd": "CCD",
    "crowdsap": "Crowding metric",
    "flfrcsap": "Flux fraction",
    "cdpp_1hr_ppm": "1-hour CDPP (ppm)"
}).drop(columns=["cadences"], errors="ignore")

quality = result.quality.rename(columns={
    "sector": "Sector",
    "cadences": "Cadences",
    "nan_flux": "No flux",
    "flagged": "Flagged",
    "kept": "Usable",
    "kept_percent": "Usable (%)",
    "start_btjd": "Start (BTJD)",
    "end_btjd": "End (BTJD)",
    "median_cadence_min": "Cadence (min)"
})

combined = quality.merge(sectors, on="Sector", how="left")

if not combined.empty:
    st.dataframe(
        combined,
        hide_index=True,
        width="stretch",
        column_config={
            c: st.column_config.NumberColumn(c, format="%.2f")
            for c in (
                "Usable (%)",
                "Start (BTJD)",
                "End (BTJD)",
                "Cadence (min)"
            )
        }
    )
else:
    st.info("No sector quality information is available for this observation.")

st.caption(
    "BTJD = BJD − 2457000. The crowding metric estimates the fraction of aperture "
    "flux originating from the target. Nearby stars can dilute transit depths; "
    "PDCSAP flux includes pipeline corrections."
)

# ================= COVERAGE =================

st.markdown('<div class="obs-section">03 / Observation timeline</div>',
            unsafe_allow_html=True)

st.plotly_chart(
    plots.coverage(frame, s.quality_bitmask),
    width="stretch",
    config={"displaylogo": False, "responsive": True}
)

# ================= QUALITY FLAGS =================

st.markdown('<div class="obs-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="obs-section">04 / Quality control</div>',
            unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="obs-panel">
        <div class="obs-label">Pipeline quality mask</div>
        <div class="obs-value">{s.quality_bitmask}</div>
        <div class="obs-note">
            Each cadence carries a quality bit-mask describing known observational
            problems. The Lightkurve quality mask determines which measurements
            are retained. Cadences without valid flux are rejected as well.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.plotly_chart(
    plots.flag_bars(result.flags),
    width="stretch",
    config={"displaylogo": False, "responsive": True}
)

# ================= BACKGROUND CHECK =================

st.markdown('<div class="obs-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="obs-section">05 / Background inspection</div>',
            unsafe_allow_html=True)

with st.expander("SCATTERED LIGHT & BACKGROUND SIGNAL", expanded=False):
    st.markdown(
        """
        Background flux can introduce instrumental trends, false dips,
        or sharp ramps in a measured light curve.

        Compare the background signal with the calibrated light curves
        in the following analysis pages.
        """
    )

    st.plotly_chart(
        plots.background(frame),
        width="stretch",
        config={"displaylogo": False, "responsive": True}
    )

st.markdown(
    """
    <div class="obs-divider"></div>
    <div style="text-align:center; padding:20px 0 5px 0;">
        <div style="color:#a98ba5; font-size:9px; letter-spacing:4px;">
            END OF OBSERVATION RECORD
        </div>
        <div style="color:#625866; font-size:10px; margin-top:9px;">
            EXO-SCOPE · TESS PHOTOMETRY
        </div>
    </div>
    """,
    unsafe_allow_html=True
)
