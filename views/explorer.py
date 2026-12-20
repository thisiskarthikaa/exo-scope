import pandas as pd
import streamlit as st

from exoscope import plots, ui
from exoscope.data import load_observation

result = ui.require_analysis()
meta, s = result.meta, result.settings

st.title("Observation Explorer")
st.markdown('<p class="lede">The raw material: what TESS recorded for this star, and how much of it survives quality control.</p>',
            unsafe_allow_html=True)

st.markdown("## Target")
fmt = lambda v, d=0, u="": "not listed" if v is None else f"{v:.{d}f}{u}"
ui.readout([
    ("TESS Input Catalog ID", f"TIC {result.tic}", "Identifier used to query the MAST archive."),
    ("Position (J2000)", f"{fmt(meta.get('ra_deg'), 4)}°, {fmt(meta.get('dec_deg'), 4)}°", "Right ascension and declination."),
    ("TESS magnitude", fmt(meta.get("tmag"), 2), "Brightness in the TESS band; smaller is brighter."),
    ("Effective temperature", fmt(meta.get("teff_k"), 0, " K"), "From the TESS Input Catalog."),
    ("Surface gravity", fmt(meta.get("logg"), 2), "log g (cgs), from the TESS Input Catalog."),
    ("Stellar radius", fmt(meta.get("radius_rsun"), 2, " R☉"), "From the TESS Input Catalog."),
    ("Data origin", meta.get("data_origin", "unknown"), f"Retrieved {meta.get('fetched_utc', 'at an unknown time')}."),
])
st.markdown(f"[ExoFOP page for this target](https://exofop.ipac.caltech.edu/tess/target.php?id={result.tic}) · "
            f"[MAST portal](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html)")

st.markdown("## Sectors and data availability")
sectors = pd.DataFrame(meta.get("sectors", [])).rename(columns={
    "sector": "Sector", "camera": "Camera", "ccd": "CCD", "crowdsap": "Crowding metric",
    "flfrcsap": "Flux fraction", "cdpp_1hr_ppm": "1-hour CDPP (ppm)"}).drop(columns=["cadences"], errors="ignore")
quality = result.quality.rename(columns={
    "sector": "Sector", "cadences": "Cadences", "nan_flux": "No flux", "flagged": "Flagged",
    "kept": "Usable", "kept_percent": "Usable (%)", "start_btjd": "Start (BTJD)", "end_btjd": "End (BTJD)",
    "median_cadence_min": "Cadence (min)"})
st.dataframe(quality.merge(sectors, on="Sector", how="left"), hide_index=True, width="stretch",
             column_config={c: st.column_config.NumberColumn(c, format="%.2f") for c in
                            ("Usable (%)", "Start (BTJD)", "End (BTJD)", "Cadence (min)")})
st.caption("BTJD = BJD − 2457000. The crowding metric is the fraction of aperture flux that comes from the target; "
           "values below 1 mean nearby stars contribute light, which dilutes transit depths (already corrected in PDCSAP).")
st.plotly_chart(plots.coverage(load_observation(result.tic).frame, s.quality_bitmask), width="stretch")

st.markdown("## Quality flags")
st.markdown(f"Each cadence carries a bit-mask of known problems. The mask used here is {s.quality_bitmask}, the "
            f"Lightkurve default; amber bars are rejected and blue bars are kept. Cadences without a flux value are "
            f"rejected as well.")
st.plotly_chart(plots.flag_bars(result.flags), width="stretch")

with st.expander("Scattered-light and background check"):
    st.markdown("Background flux that rises sharply can create false dips or ramps. Compare this curve with the "
                "light curves on the next page.")
    st.plotly_chart(plots.background(load_observation(result.tic).frame), width="stretch")
