
import streamlit as st

from exoscope import config, detection, interpret, pipeline

# ===================== PIPELINE SETTINGS =====================

s = pipeline.Settings()

# ===================== PAGE STYLING =====================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');

.method-hero {
    position: relative;
    overflow: hidden;
    padding: 36px;
    margin: 8px 0 30px;
    border-radius: 25px;
    background:
        radial-gradient(circle at 88% 20%, rgba(255,145,214,.34), transparent 27%),
        radial-gradient(circle at 65% 100%, rgba(111,213,255,.24), transparent 35%),
        linear-gradient(120deg, #38205e, #3d235c 52%, #24416c);
    border: 1px solid rgba(228,190,255,.35);
    box-shadow: 0 15px 45px rgba(12,5,35,.25);
}

.method-kicker {
    color: #e8bcff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 4px;
    margin-bottom: 13px;
}

.method-title {
    color: #fff5ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.5rem);
    font-weight: 700;
    letter-spacing: -2px;
    line-height: 1.1;
    margin: 0;
}

.method-title span {
    background: linear-gradient(90deg, #ff9bdc, #c7a5ff, #83eaff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.method-subtitle {
    color: #e0d1f3;
    font-size: 14px;
    line-height: 1.7;
    max-width: 720px;
    margin-top: 13px;
}

.method-chip {
    display: inline-block;
    padding: 7px 12px;
    margin-top: 16px;
    border-radius: 30px;
    background: rgba(255,255,255,.10);
    border: 1px solid rgba(228,194,255,.3);
    color: #f4dcff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
}

.method-section {
    margin: 35px 0 14px;
}

.method-section .eyebrow {
    color: #d5a5ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 5px;
}

.method-section .heading {
    color: #fff4ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 700;
    letter-spacing: -.7px;
}

.method-section .description {
    color: #cbbdde;
    font-size: 13px;
    margin-top: 5px;
}

.method-card {
    padding: 20px 23px;
    margin: 12px 0 18px;
    border-radius: 18px;
    background: linear-gradient(130deg, rgba(190,145,255,.14), rgba(111,205,255,.07));
    border: 1px solid rgba(220,185,255,.23);
    color: #e9ddf7;
    font-size: 13px;
    line-height: 1.85;
}

.method-card strong {
    color: #ffd0ee;
}

.step-card {
    padding: 20px 22px;
    margin: 15px 0;
    border-radius: 17px;
    background: rgba(255,255,255,.055);
    border: 1px solid rgba(220,185,255,.18);
    border-left: 3px solid #c59aff;
    color: #e6d9f4;
    font-size: 13px;
    line-height: 1.85;
}

.step-card strong {
    color: #ffc9eb;
}

.step-number {
    color: #cba7ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 8px;
}

.method-callout {
    padding: 17px 20px;
    margin: 15px 0;
    border-radius: 15px;
    background: linear-gradient(120deg, rgba(255,142,212,.10), rgba(147,124,255,.11));
    border: 1px solid rgba(235,180,255,.22);
    color: #eadcf6;
    font-size: 13px;
    line-height: 1.8;
}

.method-callout strong {
    color: #ffc9eb;
}

.method-equation {
    padding: 18px;
    margin: 15px 0;
    border-radius: 15px;
    background: rgba(135,195,255,.08);
    border: 1px solid rgba(131,222,255,.22);
    text-align: center;
}

.method-table-note {
    color: #cbbdde;
    font-size: 12px;
    line-height: 1.7;
    margin: 10px 0;
}

.method-footer {
    text-align: center;
    padding: 32px 10px 5px;
    color: #cbb4e6;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
}
</style>
""")

# ===================== HERO =====================

st.html("""
<div class="method-hero">
    <div class="method-kicker">✦ MISSION 05 / SCIENTIFIC FRAMEWORK</div>
    <h1 class="method-title">The <span>Methodology</span></h1>
    <div class="method-subtitle">
        Every detection has a process behind it. Explore how EXO-SCOPE
        transforms raw telescope observations into measurable transit
        candidates, evaluates the evidence, and accounts for scientific uncertainty.
    </div>
    <div class="method-chip">DATA ENGINEERING &nbsp; • &nbsp; ASTROPHYSICAL METHODS</div>
</div>
""")

# ===================== DATA =====================

st.html("""
<div class="method-section">
    <div class="eyebrow">01 / DATA ACQUISITION</div>
    <div class="heading">The observations</div>
    <div class="description">Where the astronomical measurements come from.</div>
</div>
""")

st.markdown(
    "Light curves are the 2-minute cadence Science Processing Operations Center "
    "(SPOC) products for TESS, downloaded from the Mikulski Archive for Space "
    "Telescopes with Lightkurve. Both aperture photometry (SAP) and "
    "systematics-corrected photometry (PDCSAP) are kept. PDCSAP is analysed "
    "because it removes instrumental trends shared between stars and corrects "
    "for dilution by neighbouring stars. SAP is shown for comparison. "
    "A compact copy of each target’s columns is cached locally so the website "
    "does not depend on a live archive connection."
)

# ===================== PIPELINE OVERVIEW =====================

st.html("""
<div class="method-section">
    <div class="eyebrow">02 / PROCESSING FRAMEWORK</div>
    <div class="heading">The complete pipeline</div>
    <div class="description">Six stages take the observations from raw photometry to candidate assessment.</div>
</div>
""")

st.html("""
<div class="method-card">
    <strong>THE EXO-SCOPE WORKFLOW</strong>
    <br><br>
    ① Data quality control
    &nbsp; → &nbsp;
    ② Detrending
    &nbsp; → &nbsp;
    ③ Transit search
    <br>
    ↓
    <br>
    ⑥ Cross-match
    &nbsp; ← &nbsp;
    ⑤ Statistical validation
    &nbsp; ← &nbsp;
    ④ Transit modelling
</div>
""")

# ===================== STEP 1 =====================

st.html("""
<div class="step-card">
    <div class="step-number">STAGE 01</div>
    <strong>Quality control</strong>
</div>
""")

st.markdown(
    f"Cadences are rejected if a quality flag in the mask **{s.quality_bitmask}** "
    "is set (attitude tweaks, safe mode, coarse pointing, Earth pointing, "
    "reaction wheel desaturation, manual exclusion) or if time, flux or flux "
    "error is missing or non-positive. Other flags, such as scattered light, "
    "are kept and displayed so the effect is visible. Each sector is divided "
    "by its median flux."
)

# ===================== STEP 2 =====================

st.html("""
<div class="step-card">
    <div class="step-number">STAGE 02</div>
    <strong>Detrending</strong>
</div>
""")

st.markdown(
    f"Two filters are implemented. A **running median** takes the median flux "
    f"within ±{s.window_days / 2:g} days of each cadence, using true time "
    "windows so gaps do not distort it. A **Savitzky-Golay filter** fits a "
    "second-order polynomial in a sliding window. The data are split into "
    "segments at gaps longer than 0.5 days and each segment is filtered "
    "separately. The filter window must be several times longer than a transit; "
    f"**{s.window_days:g} days** is about ten transit durations for the default target."
)

st.markdown(
    "The pipeline detrends twice. The first pass has no knowledge of the "
    "transits and only needs to be good enough to find them. In the second pass, "
    f"points within **{s.mask_factor:g} transit durations** of each detected "
    "transit are excluded from the filter and the trend is interpolated across "
    "them. This prevents the filter from absorbing part of the transit, which "
    "the Light-curve Analysis page demonstrates. Outliers more than "
    f"**{s.clip_sigma:g} robust standard deviations above the trend** are removed. "
    "Points below the trend are never clipped, because transits are downward excursions."
)

st.html("""
<div class="method-callout">
    <strong>Why two detrending passes?</strong><br>
    The first pass makes the signal searchable. The second pass uses the
    detected transit locations to protect the transit shape from being
    accidentally removed by the filter.
</div>
""")

# ===================== STEP 3 =====================

st.html("""
<div class="step-card">
    <div class="step-number">STAGE 03</div>
    <strong>Transit search</strong>
</div>
""")

st.markdown(
    f"The flattened data are averaged into **{s.bin_minutes:g}-minute bins** "
    f"and searched with Astropy’s `BoxLeastSquares` between "
    f"**{s.min_period:g} and {s.max_period:g} days** (or half the observing "
    "baseline if shorter), using a likelihood objective and a frequency grid "
    "that oversamples the shortest trial duration. The signal detection "
    "efficiency is:"
)

st.html('<div class="method-equation"><span style="color:#d9b9ff;font-family:DM Mono,monospace;font-size:10px;letter-spacing:2px;">SIGNAL DETECTION EFFICIENCY</span></div>')

st.latex(r"\mathrm{SDE} = \frac{p_{\max} - \langle p \rangle}{\sigma_p}")

st.markdown(
    "where *p* is the BLS power across all trial periods. The strongest peak "
    "and its aliases at P/2, 2P, P/3 and 3P are reported."
)

st.html("""
<div class="method-callout">
    <strong>What is BLS looking for?</strong><br>
    A repeating, box-shaped decrease in stellar brightness. The algorithm
    compares many possible orbital periods and transit durations to find
    the combination that best explains the observed dips.
</div>
""")

# ===================== STEP 4 =====================

st.html("""
<div class="step-card">
    <div class="step-number">STAGE 04</div>
    <strong>Transit model and uncertainties</strong>
</div>
""")

st.markdown(
    "A trapezoid with five parameters is fitted to the unbinned data within "
    "two durations of each predicted transit: reference epoch, period, depth, "
    "total duration T14, and ingress fraction. The epoch is placed in the "
    "middle of the data so that it and the period are almost uncorrelated. "
    "Fitting uses bounded non-linear least squares. Errors come from the "
    "Jacobian covariance matrix, multiplied by the reduced χ² if it exceeds 1, "
    "and from a residual bootstrap in which the best-fit residuals are "
    "resampled with replacement and the model is refitted."
)

st.markdown(
    "Each transit’s mid-time is then fitted separately with the shape fixed, "
    "and a straight line *t* = *t*₀ + *P* × epoch is fitted to those times. "
    "This gives a period that does not depend on the global fit and an "
    "observed-minus-calculated diagram that shows whether the orbit is regular."
)

# ===================== STEP 5 =====================

st.html("""
<div class="step-card">
    <div class="step-number">STAGE 05</div>
    <strong>Statistical validation</strong>
</div>
""")

st.markdown(f"""
- **Shuffled-flux false-alarm probability.** The fluxes are shuffled {s.n_permutations} times and the same search is repeated on a
  coarser period grid; the probability is the fraction of shuffles whose SDE equals or exceeds the real data’s.
- **Model comparison.** The Bayesian information criterion of a flat line minus that of the transit model, *ΔBIC = χ²ₓ − χ²ₜ − 4 ln N*.
- **Depth signal-to-noise.** Fitted depth divided by its error.
- **Odd–even test.** The fitted shape’s amplitude is measured separately on odd and even transits. An eclipsing binary at twice
  the true period shows alternating depths.
- **Secondary eclipse.** The same shape is fitted half a period away from the transit.
""")

st.html("""
<div class="method-callout">
    <strong>Detection criteria</strong><br>
    A candidate must pass multiple independent checks. A strong periodogram
    peak alone is not enough to establish a planetary transit.
</div>
""")

st.markdown(
    f"A signal is called a detection only if **SDE ≥ {interpret.SDE_THRESHOLD:g}**, "
    f"**false-alarm probability ≤ {interpret.FAP_THRESHOLD:g}**, "
    f"**depth S/N ≥ {interpret.FIT_SNR_THRESHOLD:g}** and **ΔBIC > 10**. "
    "These thresholds are conventions, not laws of nature."
)

# ===================== STEP 6 =====================

st.html("""
<div class="step-card">
    <div class="step-number">STAGE 06</div>
    <strong>Cross-match with known systems</strong>
</div>
""")

st.markdown(
    "The fitted period is compared with a short list of published systems "
    f"(currently {', '.join(k.name for k in config.KNOWN_SYSTEMS.values())}). "
    "The list only labels the result; it is never used to set any analysis "
    "parameter. Planet status is always attributed to the publication, not "
    "to this pipeline."
)

# ===================== LIMITATIONS =====================

st.html("""
<div class="method-section">
    <div class="eyebrow">03 / SCIENTIFIC UNCERTAINTY</div>
    <div class="heading">Limitations of the pipeline</div>
    <div class="description">What the analysis cannot fully resolve.</div>
</div>
""")

st.markdown("""
- **Correlated noise.** Stellar variability and instrumental systematics that survive detrending can mimic transit signals. The
  shuffled-flux test cannot detect this because shuffling removes the correlation.
- **Detrending bias.** Any filter trades residual trends against distortion of the transit. The window length and masking are
  choices that affect depth and duration at the few-percent level.
- **Simple transit shape.** A trapezoid has no limb darkening and no explicit impact parameter, so Rp/R★ is approximate.
- **Single-pixel-aperture photometry.** Contamination from a blended eclipsing binary needs centroid or difference-image analysis,
  which is not done here.
- **Short baseline.** Two sectors give about 50 days. Periods beyond about 25 days cannot show two transits and are not searched.
- **No ephemeris reliability beyond the data.** Predicting future transit times requires more than the uncertainty quoted here.
""")

# ===================== FALSE POSITIVES =====================

st.html("""
<div class="method-section">
    <div class="eyebrow">04 / SIGNAL RELIABILITY</div>
    <div class="heading">Sources of false positives</div>
    <div class="description">Other astrophysical or instrumental effects that can imitate a planetary transit.</div>
</div>
""")

st.markdown("""
| Source | Signature | Tested here |
|---|---|---|
| Eclipsing binary at 2P | Odd and even depths differ; secondary eclipse | Yes |
| Eclipsing binary behind or near the target | Centroid shifts in transit; depth varies with aperture | No |
| Grazing or V-shaped stellar eclipse | Very large or V-shaped signal, large Rp/R★ | Partly (ingress fraction, depth) |
| Instrumental systematics | Dips coincide with momentum dumps, scattered light, pointing changes | Partly (quality flags, background plot) |
| Stellar variability or spots | Quasi-periodic, not strictly periodic, no sharp edges | Partly (O−C, shape) |
| Aliasing | Peaks at P/2, 2P, 3P | Yes (reported) |
""")

st.html("""
<div class="method-footer">
    ✦ TRANSPARENT METHODS. REPRODUCIBLE SCIENCE. ✦
    <br><br>
    EXO-SCOPE &nbsp; / &nbsp; METHODOLOGY
</div>
""")
