
import json

import streamlit as st

from exoscope import interpret, pipeline, plots, ui

# ===================== ANALYSIS DATA =====================

result = ui.require_analysis()
fit, v, eph = result.fit, result.validation, result.ephemeris
verdict = interpret.classify(result)

rp, rp_err = fit.rp_over_rs
P, T = fit.parameters["period"], fit.parameters["duration"]
D, F = fit.parameters["depth"], fit.parameters["ingress_fraction"]

# ===================== PAGE STYLING =====================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600;700&display=swap');

.results-hero {
    position: relative;
    overflow: hidden;
    padding: 34px;
    margin: 8px 0 26px;
    border-radius: 25px;
    background:
        radial-gradient(circle at 88% 25%, rgba(255,145,214,.35), transparent 27%),
        radial-gradient(circle at 70% 100%, rgba(111,213,255,.25), transparent 35%),
        linear-gradient(120deg, #38205e, #3d235c 52%, #24416c);
    border: 1px solid rgba(228,190,255,.35);
    box-shadow: 0 15px 45px rgba(12,5,35,.25);
}

.results-kicker {
    color: #e8bcff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 4px;
    margin-bottom: 13px;
}

.results-title {
    color: #fff5ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.5rem);
    font-weight: 700;
    letter-spacing: -2px;
    line-height: 1.1;
    margin: 0;
}

.results-title span {
    background: linear-gradient(90deg, #ff9bdc, #c7a5ff, #83eaff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.results-subtitle {
    color: #e0d1f3;
    font-size: 14px;
    line-height: 1.7;
    max-width: 690px;
    margin-top: 13px;
}

.results-chip {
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

.results-section {
    margin: 32px 0 13px;
}

.results-section .eyebrow {
    color: #d5a5ff;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    margin-bottom: 5px;
}

.results-section .heading {
    color: #fff4ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 700;
    letter-spacing: -.7px;
}

.results-section .description {
    color: #cbbdde;
    font-size: 13px;
    margin-top: 5px;
}

.result-note {
    padding: 16px 19px;
    margin: 12px 0 20px;
    border-radius: 15px;
    background: linear-gradient(120deg, rgba(191,144,255,.13), rgba(112,210,255,.07));
    border: 1px solid rgba(220,185,255,.23);
    color: #e6d9f4;
    font-size: 13px;
    line-height: 1.75;
}

.result-note strong {
    color: #ffc9eb;
}

.result-caveat {
    padding: 16px 19px;
    margin: 12px 0;
    border-radius: 14px;
    background: rgba(255,180,120,.07);
    border: 1px solid rgba(255,190,140,.23);
    color: #ead9c9;
    font-size: 13px;
    line-height: 1.8;
}

.result-caveat strong {
    color: #ffd0a6;
}

.download-panel {
    padding: 19px;
    border-radius: 18px;
    background: linear-gradient(120deg, rgba(255,142,212,.10), rgba(147,124,255,.11));
    border: 1px solid rgba(235,180,255,.25);
    margin: 12px 0;
}

.results-footer {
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
<div class="results-hero">
    <div class="results-kicker">✦ MISSION 04 / SCIENTIFIC INVESTIGATION</div>
    <h1 class="results-title">Scientific <span>Results</span></h1>
    <div class="results-subtitle">
        From a tiny dip in starlight to a measurable planetary candidate.
        Examine the fitted parameters, evaluate statistical evidence,
        and understand what the observations can — and cannot — establish.
    </div>
    <div class="results-chip">MODEL FITTING &nbsp; • &nbsp; STATISTICAL VALIDATION</div>
</div>
""")

# ===================== VERDICT =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">01 / INVESTIGATION OUTCOME</div>
    <div class="heading">Candidate assessment</div>
    <div class="description">The overall interpretation of the analysis and validation tests.</div>
</div>
""")

ui.status_box(verdict.headline, verdict.status, verdict.detected)

# ===================== MEASURED PARAMETERS =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">02 / PLANETARY PARAMETERS</div>
    <div class="heading">Measured parameters</div>
    <div class="description">Best-fit transit properties and their estimated uncertainties.</div>
</div>
""")

st.html(f"""
<div class="result-note">
    Values come from a trapezoid fit to the unbinned detrended flux.
    The first uncertainty is from the least-squares covariance, scaled if the fit
    is imperfect; the second is the spread over <strong>{fit.n_bootstrap_used}
    residual-bootstrap refits</strong>.
</div>
""")

rows = [
    (
        "Orbital period",
        f"{P.value:.6f} d",
        f"± {P.error:.6f} (covariance), ± {P.bootstrap_error:.6f} (bootstrap)."
    ),
]

if eph is not None:
    rows.append((
        "Period from transit times",
        f"{eph.period:.6f} ± {eph.period_err:.6f} d",
        f"Straight-line fit to {eph.n_transits} individual transit times; independent of the global fit."
    ))

rows += [
    (
        "Reference mid-transit time",
        f"BTJD {fit.value('t_ref'):.5f}",
        f"± {fit.parameters['t_ref'].error:.5f} d; epoch near the middle of the data."
    ),
    (
        "Transit depth",
        f"{fit.depth_ppm:,.0f} ± {1e6 * D.error:,.0f} ppm",
        f"{fit.depth_ppm / 1e4:.3f}% of the star’s flux; bootstrap ± {1e6 * D.bootstrap_error:,.0f} ppm."
    ),
    (
        "Radius ratio, Rp/R★",
        f"{rp:.4f} ± {rp_err:.4f}",
        "√depth. Ignores limb darkening and impact parameter, so approximate."
    ),
    (
        "Total duration (T14)",
        f"{24 * T.value:.3f} ± {24 * T.error:.3f} h",
        f"First to last contact; bootstrap ± {24 * T.bootstrap_error:.3f} h."
    ),
    (
        "Ingress duration",
        f"{24 * T.value * F.value / 2:.2f} h",
        "Shape parameter; poorly constrained when the transit is short compared with the cadence."
    ),
    (
        "Transits measured",
        f"{v['n_transits_with_data']}",
        "Transits with enough in-transit cadences for an individual timing."
    ),
]

ui.readout(rows)

# ===================== PHASE FOLDED LIGHT CURVE =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">03 / TRANSIT PROFILE</div>
    <div class="heading">The combined planetary signal</div>
    <div class="description">
        Individual transit events aligned and stacked using the fitted orbital period.
    </div>
</div>
""")

st.plotly_chart(
    plots.phase_folded(result, hours=4 * 24 * T.value),
    width="stretch"
)

st.html("""
<div class="result-note">
    <strong>Phase-folded light curve:</strong> All transits are stacked on the fitted
    period. Blue points are 10-minute averages of the grey cadences.
    Combining repeated events makes the transit profile easier to inspect.
</div>
""")

# ===================== STATISTICAL EVIDENCE =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">04 / STATISTICAL VALIDATION</div>
    <div class="heading">How strong is the evidence?</div>
    <div class="description">
        Multiple statistical diagnostics help distinguish a real periodic signal from noise.
    </div>
</div>
""")

ui.readout([
    (
        "Signal detection efficiency",
        f"{v['sde']:.1f}",
        f"BLS peak height in standard deviations of the periodogram. Threshold used here: {interpret.SDE_THRESHOLD:g}."
    ),
    (
        "False-alarm probability",
        f"{'< ' if v['false_alarm_probability'] <= 1 / (v['n_permutations'] + 1) + 1e-12 else ''}{v['false_alarm_probability']:.3f}",
        f"Fraction of {v['n_permutations']} shuffled light curves with an SDE as high. Smallest value possible: {1 / (v['n_permutations'] + 1):.3f}."
    ),
    (
        "Depth signal-to-noise",
        f"{v['fit_snr']:.1f}",
        "Fitted depth divided by its uncertainty."
    ),
    (
        "ΔBIC (flat − transit)",
        f"{v['delta_bic']:,.0f}",
        "Above 10 is very strong evidence for the transit model over a flat line."
    ),
    (
        "Reduced χ²",
        f"{fit.reduced_chi2:.2f}",
        "Near 1 means the model and noise estimate are consistent."
    ),
    (
        "Residual scatter",
        f"{fit.rms_ppm:,.0f} ppm",
        "Per 2-minute cadence, after subtracting the model."
    ),
])

# ===================== VALIDATION PLOTS =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">05 / ROBUSTNESS TESTS</div>
    <div class="heading">Independent validation checks</div>
    <div class="description">
        Additional tests examine whether the signal behaves like a planetary transit.
    </div>
</div>
""")

c1, c2 = st.columns(2)

with c1:
    st.markdown("**Shuffled-flux test**")
    st.plotly_chart(
        plots.permutation_histogram(result),
        width="stretch"
    )

with c2:
    st.markdown("**Odd, even and secondary depths**")
    st.plotly_chart(
        plots.odd_even(result),
        width="stretch"
    )

if eph is not None:
    st.markdown("**Transit timing residuals**")

    st.plotly_chart(
        plots.observed_minus_calculated(result),
        width="stretch"
    )

    st.caption(
        f"Each point is one transit’s measured mid-time minus the straight-line prediction. "
        f"χ²ᵣ = {eph.reduced_chi2:.2f}. A flat scatter around zero supports a constant period."
    )

# ===================== INTERPRETATION =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">06 / SCIENTIFIC INTERPRETATION</div>
    <div class="heading">What does the evidence tell us?</div>
    <div class="description">The key findings generated by the analysis pipeline.</div>
</div>
""")

for point in verdict.points:
    st.markdown(f"- {point}")

# ===================== SCIENTIFIC LIMITATIONS =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">07 / LIMITATIONS & UNCERTAINTY</div>
    <div class="heading">What these results cannot prove</div>
    <div class="description">
        Important limitations that must be considered before interpreting a candidate as a confirmed planet.
    </div>
</div>
""")

st.html("""
<div class="result-caveat">
    <strong>Scientific limitations</strong>
    <ul>
        <li>The shuffled-flux probability assumes white noise. Correlated noise that survives detrending can produce spurious
        peaks that this test would not catch, so it is evidence against random noise only.</li>
        <li>Rp/R★ is derived from a trapezoid, not a limb-darkened transit model, and no stellar radius uncertainty is propagated.</li>
        <li>Depth and duration depend on the detrending window. A planet’s phase-curve variation is partly removed.</li>
        <li>Centroid motion and difference imaging were not examined, so contamination from a nearby eclipsing binary is not excluded.</li>
    </ul>
</div>
""")

# ===================== DOWNLOADS =====================

st.html("""
<div class="results-section">
    <div class="eyebrow">08 / EXPORT YOUR FINDINGS</div>
    <div class="heading">Download research results</div>
    <div class="description">
        Export the analysis summary and measured transit timings for further investigation.
    </div>
</div>
""")

col1, col2 = st.columns(2)

col1.download_button(
    "✦ Results (JSON)",
    json.dumps(
        pipeline.summary_dict(result),
        indent=2,
        default=float
    ),
    f"TIC{result.tic}_results.json",
    "application/json",
    use_container_width=True
)

col2.download_button(
    "✦ Transit times (CSV)",
    result.transit_times.to_csv(index=False),
    f"TIC{result.tic}_transit_times.csv",
    "text/csv",
    use_container_width=True
)

# ===================== FOOTER =====================

st.html("""
<div class="results-footer">
    ✦ EVERY SIGNAL TELLS A STORY &nbsp; / &nbsp; EXO-SCOPE ✦
</div>
""")
