import json

import streamlit as st

from exoscope import interpret, pipeline, plots, ui

result = ui.require_analysis()
fit, v, eph = result.fit, result.validation, result.ephemeris
verdict = interpret.classify(result)
rp, rp_err = fit.rp_over_rs
P, T = fit.parameters["period"], fit.parameters["duration"]
D, F = fit.parameters["depth"], fit.parameters["ingress_fraction"]

st.title("Scientific Results")
ui.status_box(verdict.headline, verdict.status, verdict.detected)

st.markdown("## Measured parameters")
st.markdown("Values come from a trapezoid fit to the unbinned detrended flux. The first uncertainty is from the "
            "least-squares covariance, scaled if the fit is imperfect; the second is the spread over "
            f"{fit.n_bootstrap_used} residual-bootstrap refits.")
rows = [
    ("Orbital period", f"{P.value:.6f} d", f"± {P.error:.6f} (covariance), ± {P.bootstrap_error:.6f} (bootstrap)."),
]
if eph is not None:
    rows.append(("Period from transit times", f"{eph.period:.6f} ± {eph.period_err:.6f} d",
                 f"Straight-line fit to {eph.n_transits} individual transit times; independent of the global fit."))
rows += [
    ("Reference mid-transit time", f"BTJD {fit.value('t_ref'):.5f}", f"± {fit.parameters['t_ref'].error:.5f} d; epoch near the middle of the data."),
    ("Transit depth", f"{fit.depth_ppm:,.0f} ± {1e6 * D.error:,.0f} ppm", f"{fit.depth_ppm / 1e4:.3f}% of the star’s flux; bootstrap ± {1e6 * D.bootstrap_error:,.0f} ppm."),
    ("Radius ratio, Rp/R★", f"{rp:.4f} ± {rp_err:.4f}", "√depth. Ignores limb darkening and impact parameter, so approximate."),
    ("Total duration (T14)", f"{24 * T.value:.3f} ± {24 * T.error:.3f} h", f"First to last contact; bootstrap ± {24 * T.bootstrap_error:.3f} h."),
    ("Ingress duration", f"{24 * T.value * F.value / 2:.2f} h", "Shape parameter; poorly constrained when the transit is short compared with the cadence."),
    ("Transits measured", f"{v['n_transits_with_data']}", "Transits with enough in-transit cadences for an individual timing."),
]
ui.readout(rows)

st.plotly_chart(plots.phase_folded(result, hours=4 * 24 * T.value), width="stretch")
st.caption("All transits stacked on the fitted period. Blue points are 10-minute averages of the grey cadences.")

st.markdown("## Statistical evidence")
ui.readout([
    ("Signal detection efficiency", f"{v['sde']:.1f}", f"BLS peak height in standard deviations of the periodogram. Threshold used here: {interpret.SDE_THRESHOLD:g}."),
    ("False-alarm probability", f"{'< ' if v['false_alarm_probability'] <= 1 / (v['n_permutations'] + 1) + 1e-12 else ''}{v['false_alarm_probability']:.3f}",
     f"Fraction of {v['n_permutations']} shuffled light curves with an SDE as high. Smallest value possible: {1 / (v['n_permutations'] + 1):.3f}."),
    ("Depth signal-to-noise", f"{v['fit_snr']:.1f}", "Fitted depth divided by its uncertainty."),
    ("ΔBIC (flat − transit)", f"{v['delta_bic']:,.0f}", "Above 10 is very strong evidence for the transit model over a flat line."),
    ("Reduced χ²", f"{fit.reduced_chi2:.2f}", "Near 1 means the model and noise estimate are consistent."),
    ("Residual scatter", f"{fit.rms_ppm:,.0f} ppm", "Per 2-minute cadence, after subtracting the model."),
])
c1, c2 = st.columns(2)
with c1:
    st.markdown("**Shuffled-flux test**")
    st.plotly_chart(plots.permutation_histogram(result), width="stretch")
with c2:
    st.markdown("**Odd, even and secondary depths**")
    st.plotly_chart(plots.odd_even(result), width="stretch")
if eph is not None:
    st.markdown("**Transit timing residuals**")
    st.plotly_chart(plots.observed_minus_calculated(result), width="stretch")
    st.caption(f"Each point is one transit’s measured mid-time minus the straight-line prediction. "
               f"χ²ᵣ = {eph.reduced_chi2:.2f}. A flat scatter around zero supports a constant period.")

st.markdown("## Interpretation")
for point in verdict.points:
    st.markdown(f"- {point}")
st.markdown("### Limits of these numbers")
st.markdown("""
- The shuffled-flux probability assumes white noise. Correlated noise that survives detrending can produce spurious
  peaks that this test would not catch, so it is evidence against random noise only.
- Rp/R★ is derived from a trapezoid, not a limb-darkened transit model, and no stellar radius uncertainty is propagated.
- Depth and duration depend on the detrending window. A planet’s phase-curve variation is partly removed.
- Centroid motion and difference imaging were not examined, so contamination from a nearby eclipsing binary is not excluded.
""")

st.markdown("## Download")
col1, col2 = st.columns(2)
col1.download_button("Results (JSON)", json.dumps(pipeline.summary_dict(result), indent=2, default=float),
                     f"TIC{result.tic}_results.json", "application/json")
col2.download_button("Transit times (CSV)", result.transit_times.to_csv(index=False),
                     f"TIC{result.tic}_transit_times.csv", "text/csv")
