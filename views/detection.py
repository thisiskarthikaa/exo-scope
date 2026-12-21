
import pandas as pd
import streamlit as st

from exoscope import detection, plots, ui

# ===================== ANALYSIS DATA =====================

result = ui.require_analysis()
bls, s = result.bls, result.settings
sectors = sorted(result.good["sector"].unique())

max_search_period = min(
    s.max_period,
    0.5 * (result.good["time"].max() - result.good["time"].min())
)

duration_count = len(
    detection.DURATION_GRID_DAYS[
        detection.DURATION_GRID_DAYS < 0.5 * s.min_period
    ]
)

# ===================== PAGE STYLING =====================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');

.detection-hero {
    position: relative;
    padding: 34px;
    min-height: 210px;
    margin: 8px 0 28px;
    border-radius: 24px;
    overflow: hidden;
    background:
        radial-gradient(circle at 86% 35%, rgba(255,130,210,.35), transparent 25%),
        radial-gradient(circle at 70% 100%, rgba(104,214,255,.25), transparent 35%),
        linear-gradient(120deg, #3c1d64, #392253 55%, #203b68);
    border: 1px solid rgba(222,188,255,.35);
    box-shadow: 0 15px 45px rgba(12,5,35,.25);
}

.detection-hero::after {
    content: "✦";
    position: absolute;
    right: 8%;
    top: 10px;
    font-size: 150px;
    color: rgba(255,255,255,.10);
    text-shadow: 0 0 45px rgba(255,170,238,.6);
}

.detection-kicker {
    color: #e6b8ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 4px;
    margin-bottom: 13px;
}

.detection-title {
    color: #fff5ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.5rem);
    font-weight: 700;
    letter-spacing: -2px;
    line-height: 1.1;
    margin: 0;
}

.detection-title span {
    background: linear-gradient(90deg, #ff9bdc, #c7a5ff, #83eaff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.detection-subtitle {
    color: #e0d1f3;
    font-size: 14px;
    line-height: 1.7;
    max-width: 680px;
    margin-top: 13px;
}

.detection-chip {
    display: inline-block;
    padding: 7px 12px;
    margin-top: 15px;
    border-radius: 30px;
    background: rgba(255,255,255,.10);
    border: 1px solid rgba(228,194,255,.3);
    color: #f4dcff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
}

.detection-section {
    margin: 32px 0 12px;
}

.detection-section .eyebrow {
    color: #d5a5ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 5px;
}

.detection-section .heading {
    color: #fff4ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 700;
    letter-spacing: -.7px;
}

.detection-section .description {
    color: #cbbdde;
    font-size: 13px;
    margin-top: 5px;
}

.method-card {
    padding: 21px 23px;
    margin: 12px 0 18px;
    border-radius: 18px;
    background: linear-gradient(130deg, rgba(190,145,255,.15), rgba(111,205,255,.08));
    border: 1px solid rgba(220,185,255,.24);
    color: #e9ddf7;
    font-size: 13px;
    line-height: 1.85;
}

.method-card strong {
    color: #ffd0ee;
}

.candidate-card {
    padding: 20px;
    border-radius: 18px;
    background: linear-gradient(120deg, rgba(255,142,212,.11), rgba(147,124,255,.13));
    border: 1px solid rgba(235,180,255,.25);
    margin: 12px 0 18px;
}

.plot-note {
    color: #cbbdde;
    font-size: 12px;
    line-height: 1.7;
    padding: 12px 15px;
    border-left: 3px solid #c49aff;
    background: rgba(193,146,255,.08);
    border-radius: 0 10px 10px 0;
    margin: 8px 0 20px;
}

.detection-footer {
    text-align: center;
    padding: 30px 10px 5px;
    color: #cbb4e6;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
}
</style>
""")

# ===================== HERO =====================

st.html("""
<div class="detection-hero">
    <div class="detection-kicker">✦ MISSION 03 / PLANET HUNTING</div>
    <h1 class="detection-title">Transit <span>Detection</span></h1>
    <div class="detection-subtitle">
        A planet crossing its host star creates a tiny, repeating shadow.
        Search the stellar brightness record for that signature,
        identify promising periodic signals, and investigate individual transits.
    </div>
    <div class="detection-chip">BOX LEAST SQUARES &nbsp; • &nbsp; PERIODIC SIGNAL SEARCH</div>
</div>
""")

# ===================== METHOD =====================

st.html("""
<div class="detection-section">
    <div class="eyebrow">01 / DETECTION ALGORITHM</div>
    <div class="heading">How do we find a planet?</div>
    <div class="description">A periodic search through the flattened stellar light curve.</div>
</div>
""")

st.html(f"""
<div class="method-card">
    The search uses <strong>Box Least Squares (BLS)</strong>
    (Kovács, Zucker & Mazeh 2002) as implemented in Astropy.
    <br><br>
    For each trial period between <strong>{s.min_period:g}</strong> and
    <strong>{max_search_period:.1f} days</strong>, and for each trial duration
    in a grid of <strong>{duration_count} values</strong>, BLS fits a box-shaped
    dip and records how much it improves the fit over a flat line.
    <br><br>
    The light curve is binned to <strong>{s.bin_minutes:g} minutes</strong>
    first to keep the search fast. The best peak is then refined by fitting
    a trapezoid to the unbinned data (see Scientific Results).
</div>
""")

# ===================== PERIODOGRAM =====================

st.html("""
<div class="detection-section">
    <div class="eyebrow">02 / PERIODICITY SEARCH</div>
    <div class="heading">The periodogram</div>
    <div class="description">
        Which orbital period best explains the repeating dips in brightness?
    </div>
</div>
""")

st.plotly_chart(
    plots.periodogram(result),
    width="stretch"
)

st.html("""
<div class="plot-note">
    <strong>Reading the periodogram:</strong> Dotted lines mark the best period
    and its half and double. A real periodic signal can also produce weaker peaks
    at integer multiples and fractions of its period. These aliases are not
    necessarily separate planets.
</div>
""")

peaks = pd.DataFrame(result.peaks).rename(columns={
    "period_days": "Period (d)",
    "power": "BLS power",
    "relative_power": "Relative power",
    "relation": "Relation to best peak"
})

st.markdown("**Strongest periodogram peaks**")

st.dataframe(
    peaks,
    hide_index=True,
    width="stretch",
    column_config={
        "Period (d)": st.column_config.NumberColumn(format="%.5f"),
        "BLS power": st.column_config.NumberColumn(format="%.0f"),
        "Relative power": st.column_config.NumberColumn(format="%.2f")
    }
)

# ===================== BEST CANDIDATE =====================

st.html("""
<div class="detection-section">
    <div class="eyebrow">03 / TOP SIGNAL</div>
    <div class="heading">Best candidate from the search</div>
    <div class="description">
        The strongest periodic signal identified by the BLS search.
    </div>
</div>
""")

st.html("""
<div class="candidate-card">
    <div style="color:#e5b9ff;font-family:'DM Mono',monospace;
    font-size:10px;letter-spacing:3px;">
        ✦ BLS CANDIDATE PARAMETERS
    </div>
</div>
""")

ui.readout([
    ("Period", f"{bls.period:.5f} d", "Grid resolution limits this; the fit refines it."),
    ("Mid-transit time", f"BTJD {bls.t0:.4f}", "Centre of one transit of the box model."),
    ("Box duration", f"{24 * bls.duration:.2f} h", "Best of the trial durations."),
    ("Box depth", f"{1e6 * bls.depth:.0f} ± {1e6 * bls.depth_err:.0f} ppm", "Mean dip depth in the box; the fit is more accurate."),
    ("Signal detection efficiency", f"{bls.sde:.1f}", "Peak height above the periodogram mean in standard deviations.")
])

# ===================== TRANSIT EVENTS =====================

st.html("""
<div class="detection-section">
    <div class="eyebrow">04 / OBSERVED EVENTS</div>
    <div class="heading">Transit events in the data</div>
    <div class="description">
        Inspect where the predicted planetary transits appear in the observations.
    </div>
</div>
""")

sector = st.selectbox(
    "Select observation sector",
    sectors,
    format_func=lambda x: f"Sector {x}",
    key="det_sector"
)

st.plotly_chart(
    plots.highlighted_transits(result, sector),
    width="stretch"
)

st.html(f"""
<div class="plot-note">
    <strong>{len(result.transit_times)} measurable transit events</strong>
    are covered well enough to measure individually across all sectors.
    Violet bands show where the fitted ephemeris predicts a transit.
</div>
""")

# ===================== TRANSIT GALLERY =====================

st.html("""
<div class="detection-section">
    <div class="eyebrow">05 / INDIVIDUAL TRANSITS</div>
    <div class="heading">Six best-covered transits</div>
    <div class="description">
        Compare individual events and see how the combined signal emerges.
    </div>
</div>
""")

st.plotly_chart(
    plots.transit_gallery(result),
    width="stretch"
)

st.html("""
<div class="plot-note">
    Dots are 2-minute cadences; the line is the global trapezoid fit.
    Individual transits are noisy, and the detection relies on adding them together.
</div>
""")

# ===================== TRANSIT TIMINGS =====================

st.html("""
<div class="detection-section">
    <div class="eyebrow">06 / TIMING MEASUREMENTS</div>
    <div class="heading">Measured transit times</div>
    <div class="description">
        Individual transit mid-times and their measurement uncertainties.
    </div>
</div>
""")

times = result.transit_times.rename(columns={
    "epoch": "Epoch",
    "t_mid": "Mid-time (BTJD)",
    "t_err": "Uncertainty (d)",
    "n_points": "Points"
})

st.dataframe(
    times,
    hide_index=True,
    width="stretch",
    column_config={
        "Mid-time (BTJD)": st.column_config.NumberColumn(format="%.5f"),
        "Uncertainty (d)": st.column_config.NumberColumn(format="%.5f")
    }
)

st.download_button(
    "✦ Download transit times (CSV)",
    times.to_csv(index=False),
    f"TIC{result.tic}_transit_times.csv",
    "text/csv"
)

# ===================== FOOTER =====================

st.html("""
<div class="detection-footer">
    ✦ SIGNAL FOUND IN THE STARLIGHT &nbsp; / &nbsp; EXO-SCOPE ✦
</div>
""")
