
import streamlit as st

from exoscope import pipeline, plots, preprocessing as pp, transit_model as tm, ui

# ===================== ANALYSIS DATA =====================

result = ui.require_analysis()
s, fit = result.settings, result.fit
sectors = sorted(result.good["sector"].unique())

# ===================== PAGE STYLING =====================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');

.analysis-hero {
    position: relative;
    padding: 30px 34px;
    margin: 8px 0 28px;
    border-radius: 24px;
    overflow: hidden;
    background:
        radial-gradient(circle at 85% 20%, rgba(255,142,212,.28), transparent 30%),
        radial-gradient(circle at 65% 100%, rgba(105,211,255,.22), transparent 35%),
        linear-gradient(120deg, #34205d, #30204d 55%, #24345f);
    border: 1px solid rgba(218,185,255,.35);
    box-shadow: 0 15px 45px rgba(12,5,35,.22);
}

.analysis-kicker {
    color: #e5b9ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 4px;
    margin-bottom: 12px;
}

.analysis-title {
    color: #fff7ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2rem, 5vw, 3.3rem);
    font-weight: 700;
    letter-spacing: -2px;
    line-height: 1.1;
    margin: 0;
}

.analysis-title span {
    background: linear-gradient(90deg, #ff9cdb, #c5a4ff, #83eaff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.analysis-subtitle {
    color: #dfd1f3;
    font-size: 14px;
    line-height: 1.7;
    max-width: 700px;
    margin-top: 13px;
}

.analysis-chip {
    display: inline-block;
    margin-top: 16px;
    padding: 7px 12px;
    border-radius: 30px;
    background: rgba(255,255,255,.10);
    border: 1px solid rgba(228,194,255,.3);
    color: #f4dcff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
}

.analysis-section {
    margin: 32px 0 12px;
}

.analysis-section .eyebrow {
    color: #d5a5ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 5px;
}

.analysis-section .heading {
    color: #fff4ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 700;
    letter-spacing: -.7px;
}

.analysis-section .description {
    color: #cbbdde;
    font-size: 13px;
    margin-top: 5px;
}

.workflow-card {
    background: linear-gradient(135deg, rgba(190,145,255,.14), rgba(111,205,255,.08));
    border: 1px solid rgba(220,185,255,.22);
    border-radius: 18px;
    padding: 20px 22px;
    margin: 12px 0;
    color: #e9ddf7;
    font-size: 13px;
    line-height: 1.85;
}

.workflow-card strong {
    color: #ffd0ee;
}

.workflow-card ol {
    padding-left: 22px;
    margin-bottom: 0;
}

.data-summary {
    padding: 15px 19px;
    margin: 18px 0;
    border-radius: 15px;
    background: rgba(119,207,255,.09);
    border: 1px solid rgba(131,222,255,.25);
    color: #e2f6ff;
    font-size: 13px;
}

.data-summary strong {
    color: #8ce8ff;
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

.experiment-card {
    padding: 20px;
    border-radius: 18px;
    background: linear-gradient(135deg, rgba(255,142,212,.10), rgba(147,124,255,.10));
    border: 1px solid rgba(235,180,255,.23);
    margin: 12px 0 20px;
}

.metric-label {
    color: #d5b4f2;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
}
</style>
""")

# ===================== HERO =====================

st.html("""
<div class="analysis-hero">
    <div class="analysis-kicker">✦ MISSION 02 / STELLAR PHOTOMETRY</div>
    <h1 class="analysis-title">Light-Curve <span>Analysis</span></h1>
    <div class="analysis-subtitle">
        A star may look constant from millions of kilometres away.
        But hidden in its changing brightness are clues to distant worlds.
        Process the telescope observations and reveal the signal beneath the noise.
    </div>
    <div class="analysis-chip">TESS PHOTOMETRY &nbsp; • &nbsp; SIGNAL PROCESSING</div>
</div>
""")

# ===================== PROCESSING WORKFLOW =====================

st.html("""
<div class="analysis-section">
    <div class="eyebrow">01 / DATA PREPARATION</div>
    <div class="heading">The processing pipeline</div>
    <div class="description">How raw telescope measurements become a usable transit signal.</div>
</div>
""")

st.html(f"""
<div class="workflow-card">
    <ol>
        <li><strong>Quality filtering.</strong> Reject cadences with flag bits in mask {s.quality_bitmask} and cadences without valid flux.</li>
        <li><strong>Normalisation.</strong> Divide each sector by its median flux.</li>
        <li><strong>First detrending pass.</strong> Remove slow trends with a {s.window_days:g}-day {"running median" if s.detrend_method == "median" else "Savitzky-Golay filter"}, clip positive outliers above {s.clip_sigma:g}σ, and search for a periodic dip.</li>
        <li><strong>Second detrending pass.</strong> Mask {s.mask_factor:g} transit durations around each detected transit, interpolate the trend across them, and detrend again so the transit does not shape its own baseline.</li>
    </ol>
</div>
""")

total = int(result.quality["cadences"].sum())
good_count = len(result.good)
final_count = len(result.final)
retained = 100 * final_count / total if total else 0

st.html(f"""
<div class="data-summary">
    <strong>✦ DATA RETENTION</strong><br>
    {total:,} initial cadences &nbsp; → &nbsp;
    {good_count:,} passed quality control &nbsp; → &nbsp;
    {final_count:,} after outlier clipping
    <br>
    <strong>{retained:.1f}%</strong> of the original cadences remain in the final dataset.
</div>
""")

# ===================== RAW PHOTOMETRY =====================

st.html("""
<div class="analysis-section">
    <div class="eyebrow">02 / OBSERVATION DATA</div>
    <div class="heading">Raw & processed photometry</div>
    <div class="description">Compare the observed stellar brightness with the estimated instrumental trend.</div>
</div>
""")

sector = st.selectbox(
    "Select observation sector",
    sectors,
    format_func=lambda x: f"Sector {x}",
    key="lc_sector"
)

st.plotly_chart(
    plots.flux_with_trend(result, sector),
    width="stretch"
)

st.html("""
<div class="plot-note">
    <strong>Reading the plot:</strong> SAP is the simple aperture sum and still contains pointing
    and thermal systematics. PDCSAP is SAP after the SPOC pipeline fits and removes systematics
    shared by many stars and corrects for crowding. The violet line is this project's trend,
    fitted to PDCSAP with transits masked.
</div>
""")

# ===================== FLATTENED LIGHT CURVE =====================

st.html("""
<div class="analysis-section">
    <div class="eyebrow">03 / SIGNAL EXTRACTION</div>
    <div class="heading">The detrended light curve</div>
    <div class="description">After removing long-term stellar and instrumental variations, inspect the remaining signal.</div>
</div>
""")

st.plotly_chart(
    plots.flattened(result, sector),
    width="stretch"
)

st.html("""
<div class="plot-note">
    <strong>What to look for:</strong> Violet bands mark the predicted transits from the fitted
    ephemeris. Amber points are rejected upward outliers. Repeated brightness dips can indicate
    a planet passing in front of its host star.
</div>
""")

# ===================== DETRENDING COMPARISON =====================

st.html("""
<div class="analysis-section">
    <div class="eyebrow">04 / METHOD VALIDATION</div>
    <div class="heading">Does the detrending method matter?</div>
    <div class="description">Compare how different filters affect the measured transit signal.</div>
</div>
""")

st.markdown(
    "Each method is applied to the same data, and the transit depth and out-of-transit scatter "
    "are measured with the same ephemeris. The dotted line is the depth from the final fit. "
    "A filter that follows the transit makes the dip shallower; masking prevents that."
)

st.plotly_chart(
    plots.detrend_comparison(result),
    width="stretch"
)

table = result.detrend_comparison.rename(columns={
    "method": "Method",
    "transits_masked": "Transits masked",
    "depth_ppm": "Depth (ppm)",
    "scatter_ppm": "Scatter (ppm)"
})

st.dataframe(
    table,
    hide_index=True,
    width="stretch",
    column_config={
        "Depth (ppm)": st.column_config.NumberColumn(format="%.0f"),
        "Scatter (ppm)": st.column_config.NumberColumn(format="%.0f")
    }
)

# ===================== INTERACTIVE EXPERIMENT =====================

st.html("""
<div class="analysis-section">
    <div class="eyebrow">05 / INTERACTIVE LABORATORY</div>
    <div class="heading">Experiment with the signal</div>
    <div class="description">
        Change the detrending parameters and observe how the recovered transit changes.
        The original analysis remains untouched.
    </div>
</div>
""")

st.html("""
<div class="experiment-card">
    <div class="metric-label">YOUR EXPERIMENT / CUSTOM DETRENDING</div>
    <p style="color:#e5d7f5;font-size:13px;margin:9px 0 0;">
        Try different filters and window sizes. Compare the measured depth and scatter
        against the final fitted result.
    </p>
</div>
""")

c1, c2, c3 = st.columns(3)

method = c1.radio(
    "Detrending method",
    pp.DETREND_METHODS,
    format_func=lambda m: {
        "median": "Running median",
        "savgol": "Savitzky-Golay"
    }[m]
)

window = c2.slider(
    "Window (days)",
    0.1,
    3.0,
    float(s.window_days),
    0.1
)

masked = c3.checkbox(
    "Mask transits",
    value=True
)

part = result.good[result.good["sector"] == sector]

in_transit = tm.transit_mask(
    part["time"],
    fit.value("period"),
    fit.value("t_ref"),
    fit.value("duration"),
    s.mask_factor
)

trend = pp.compute_trend(
    part["time"],
    part["flux"],
    method,
    window,
    in_transit if masked else None
)

flat = (part["flux"] / trend).to_numpy()

depth, scatter = pipeline.depth_and_scatter(
    part["time"].to_numpy(),
    flat,
    fit.value("period"),
    fit.value("t_ref"),
    fit.value("duration")
)

m1, m2 = st.columns(2)

m1.metric(
    "Measured depth",
    f"{depth:.0f} ppm",
    f"{depth - fit.depth_ppm:+.0f} vs final fit",
    delta_color="off"
)

m2.metric(
    "Out-of-transit scatter",
    f"{scatter:.0f} ppm"
)

st.plotly_chart(
    plots.flux_with_trend(result, sector, trend),
    width="stretch"
)

st.html("""
<div style="text-align:center;padding:28px 10px;color:#cbb4e6;
font-family:'DM Mono',monospace;font-size:10px;letter-spacing:3px;">
    ✦ END OF ANALYSIS MODULE &nbsp; / &nbsp; EXO-SCOPE ✦
</div>
""")
