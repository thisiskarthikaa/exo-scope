import streamlit as st

from exoscope import interpret, plots, ui

result = ui.require_analysis()
fit, verdict = result.fit, interpret.classify(result)

st.markdown('<p class="hero-title">EXO-<span>SCOPE</span></p>', unsafe_allow_html=True)
if verdict.detected:
    st.markdown(
        f'<p class="lede">Every {24 * fit.value("period"):.1f} hours, TIC {result.tic} loses about '
        f'{fit.depth_ppm / 1e4:.2f}% of its light for {24 * fit.value("duration"):.1f} hours. '
        f'This is that dip, measured in NASA TESS photometry and folded on the fitted period.</p>',
        unsafe_allow_html=True)
else:
    st.markdown(f'<p class="lede">No significant transit-like dip was found in the TESS photometry of '
                f'TIC {result.tic}. The analysis pages show how that conclusion was reached.</p>', unsafe_allow_html=True)

st.plotly_chart(plots.phase_folded(result, hours=4 * 24 * fit.value("duration")), width="stretch")
ui.status_box(verdict.headline, verdict.status, verdict.detected)

st.markdown("## How a transit reveals a planet")
st.markdown(
    "When a planet crosses the face of its star, it blocks a small fraction of the light. The fraction is roughly "
    "the planet’s area divided by the star’s area, so a Jupiter-sized planet in front of a Sun-like star dims it "
    "by about one percent. The dip repeats once per orbit.")
st.markdown(
    "TESS measures the brightness of tens of thousands of stars every two minutes. Detecting a transit means "
    "removing instrumental and stellar trends, searching for repeating dips, and then testing whether the dip is "
    "statistically real, shaped like a transit, and not explained by an eclipsing binary star or a systematic effect.")
st.markdown(
    "EXO-SCOPE runs that workflow on public data and shows every step. Results are labelled as candidate signals "
    "unless the literature already confirms a planet, and in that case the page says where the confirmation comes from.")

st.markdown("## Explore the analysis")
links = [
    ("views/explorer.py", "Observation Explorer", "What was observed, when, and how much of it is usable."),
    ("views/lightcurve.py", "Light-curve Analysis", "Raw and processed photometry, and a comparison of detrending methods."),
    ("views/detection.py", "Transit Detection", "The period search, the individual transits, and their timing."),
    ("views/results.py", "Scientific Results", "Measured parameters with uncertainties, and what they mean."),
    ("views/methodology.py", "Methodology", "Every processing step, the decisions behind it, and its limits."),
]
for path, label, blurb in links:
    st.page_link(path, label=label, help=blurb)
    st.caption(blurb)
