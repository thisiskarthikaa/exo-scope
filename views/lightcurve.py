import streamlit as st

from exoscope import pipeline, plots, preprocessing as pp, transit_model as tm, ui

result = ui.require_analysis()
s, fit = result.settings, result.fit
sectors = sorted(result.good["sector"].unique())

st.title("Light-curve Analysis")
st.markdown('<p class="lede">From raw photometry to a flat light curve in which transits are the only structure left.</p>',
            unsafe_allow_html=True)

st.markdown("## Processing workflow")
st.markdown(f"""
1. **Quality filtering.** Reject cadences with flag bits in mask {s.quality_bitmask} and cadences without a valid flux.
2. **Normalisation.** Divide each sector by its median flux.
3. **First detrending pass.** Remove slow trends with a {s.window_days:g}-day {'running median' if s.detrend_method == 'median' else 'Savitzky-Golay filter'}, clip positive outliers above {s.clip_sigma:g}σ, and search for a periodic dip.
4. **Second detrending pass.** Mask {s.mask_factor:g} transit durations around each detected transit, interpolate the trend across them, and detrend again so the transit does not shape its own baseline.
""")
total = int(result.quality["cadences"].sum())
st.markdown(f"Of {total:,} cadences, {len(result.good):,} pass quality control and {len(result.final):,} remain after "
            f"outlier clipping ({100 * len(result.final) / total:.1f}%).")

st.markdown("## Raw and processed photometry")
sector = st.selectbox("Sector", sectors, format_func=lambda x: f"Sector {x}", key="lc_sector")
st.plotly_chart(plots.flux_with_trend(result, sector), width="stretch")
st.caption("SAP is the simple aperture sum and still contains pointing and thermal systematics. PDCSAP is SAP after the "
           "SPOC pipeline fits and removes systematics shared by many stars and corrects for crowding. The violet line is "
           "this project’s trend, fitted to PDCSAP with transits masked.")

st.markdown("## Detrended light curve")
st.plotly_chart(plots.flattened(result, sector), width="stretch")
st.caption("Violet bands mark the predicted transits from the fitted ephemeris. Amber points are rejected upward outliers.")

st.markdown("## Does the detrending method matter?")
st.markdown("Each method is applied to the same data, and the transit depth and out-of-transit scatter are measured "
            "with the same ephemeris. The dotted line is the depth from the final fit. A filter that follows the transit "
            "makes the dip shallower; masking prevents that.")
st.plotly_chart(plots.detrend_comparison(result), width="stretch")
table = result.detrend_comparison.rename(columns={
    "method": "Method", "transits_masked": "Transits masked", "depth_ppm": "Depth (ppm)", "scatter_ppm": "Scatter (ppm)"})
st.dataframe(table, hide_index=True, width="stretch", column_config={
    "Depth (ppm)": st.column_config.NumberColumn(format="%.0f"), "Scatter (ppm)": st.column_config.NumberColumn(format="%.0f")})

st.markdown("## Try your own settings")
c1, c2, c3 = st.columns(3)
method = c1.radio("Method", pp.DETREND_METHODS, format_func=lambda m: {"median": "Running median", "savgol": "Savitzky-Golay"}[m])
window = c2.slider("Window (days)", 0.1, 3.0, float(s.window_days), 0.1)
masked = c3.checkbox("Mask transits", value=True)
part = result.good[result.good["sector"] == sector]
in_transit = tm.transit_mask(part["time"], fit.value("period"), fit.value("t_ref"), fit.value("duration"), s.mask_factor)
trend = pp.compute_trend(part["time"], part["flux"], method, window, in_transit if masked else None)
flat = (part["flux"] / trend).to_numpy()
depth, scatter = pipeline.depth_and_scatter(part["time"].to_numpy(), flat, fit.value("period"), fit.value("t_ref"), fit.value("duration"))
m1, m2 = st.columns(2)
m1.metric("Measured depth", f"{depth:.0f} ppm", f"{depth - fit.depth_ppm:+.0f} vs final fit", delta_color="off")
m2.metric("Out-of-transit scatter", f"{scatter:.0f} ppm")
st.plotly_chart(plots.flux_with_trend(result, sector, trend), width="stretch")
