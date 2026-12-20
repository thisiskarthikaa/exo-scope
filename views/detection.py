import pandas as pd
import streamlit as st

from exoscope import detection, plots, ui

result = ui.require_analysis()
bls, s = result.bls, result.settings
sectors = sorted(result.good["sector"].unique())

st.title("Transit Detection")
st.markdown('<p class="lede">Searching the flattened light curve for a dip that repeats.</p>', unsafe_allow_html=True)

st.markdown("## Method")
st.markdown(f"""
The search uses **Box Least Squares** (BLS; Kovács, Zucker & Mazeh 2002) as implemented in Astropy. For each trial
period between {s.min_period:g} and {min(s.max_period, 0.5 * (result.good['time'].max() - result.good['time'].min())):.1f} days,
and for each trial duration in a grid of {len(detection.DURATION_GRID_DAYS[detection.DURATION_GRID_DAYS < 0.5 * s.min_period])}
values, BLS fits a box-shaped dip and records how much it improves the fit over a flat line. The light curve is binned to
{s.bin_minutes:g} minutes first to keep the search fast. The best peak is then refined by fitting a trapezoid to the unbinned data
(see Scientific Results).
""")

st.markdown("## Periodogram")
st.plotly_chart(plots.periodogram(result), width="stretch")
st.caption("Dotted lines mark the best period and its half and double. A real periodic signal also produces weaker peaks at "
           "integer multiples and fractions of its period; these aliases are not separate planets.")
peaks = pd.DataFrame(result.peaks).rename(columns={
    "period_days": "Period (d)", "power": "BLS power", "relative_power": "Relative power", "relation": "Relation to best peak"})
st.dataframe(peaks, hide_index=True, width="stretch", column_config={
    "Period (d)": st.column_config.NumberColumn(format="%.5f"), "BLS power": st.column_config.NumberColumn(format="%.0f"),
    "Relative power": st.column_config.NumberColumn(format="%.2f")})

st.markdown("## Best candidate from the search")
ui.readout([
    ("Period", f"{bls.period:.5f} d", "Grid resolution limits this; the fit refines it."),
    ("Mid-transit time", f"BTJD {bls.t0:.4f}", "Centre of one transit of the box model."),
    ("Box duration", f"{24 * bls.duration:.2f} h", "Best of the trial durations."),
    ("Box depth", f"{1e6 * bls.depth:.0f} ± {1e6 * bls.depth_err:.0f} ppm", "Mean dip depth in the box; the fit is more accurate."),
    ("Signal detection efficiency", f"{bls.sde:.1f}", "Peak height above the periodogram mean in standard deviations."),
])

st.markdown("## Transit events in the data")
sector = st.selectbox("Sector", sectors, format_func=lambda x: f"Sector {x}", key="det_sector")
st.plotly_chart(plots.highlighted_transits(result, sector), width="stretch")
st.caption(f"{len(result.transit_times)} transits are covered well enough to measure individually across all sectors. "
           "Violet bands show where the fitted ephemeris predicts a transit.")

st.markdown("### Six best-covered transits")
st.plotly_chart(plots.transit_gallery(result), width="stretch")
st.caption("Dots are 2-minute cadences; the line is the global trapezoid fit. Individual transits are noisy, and the "
           "detection relies on adding them together.")

st.markdown("### Measured transit times")
times = result.transit_times.rename(columns={
    "epoch": "Epoch", "t_mid": "Mid-time (BTJD)", "t_err": "Uncertainty (d)", "n_points": "Points"})
st.dataframe(times, hide_index=True, width="stretch", column_config={
    "Mid-time (BTJD)": st.column_config.NumberColumn(format="%.5f"), "Uncertainty (d)": st.column_config.NumberColumn(format="%.5f")})
st.download_button("Download transit times (CSV)", times.to_csv(index=False), f"TIC{result.tic}_transit_times.csv", "text/csv")
