
import streamlit as st

st.markdown("""
<style>
.about-hero {
    position: relative;
    overflow: hidden;
    padding: 2.5rem 2.7rem;
    margin: 0 0 2rem 0;
    border-radius: 25px;
    border: 1px solid rgba(205, 151, 255, .28);
    background:
        radial-gradient(ellipse at 85% 15%, rgba(229, 75, 196, .25), transparent 38%),
        radial-gradient(ellipse at 10% 100%, rgba(85, 110, 255, .25), transparent 45%),
        linear-gradient(120deg, rgba(36, 23, 66, .96), rgba(24, 20, 53, .92));
    box-shadow: 0 15px 55px rgba(110, 55, 190, .13);
}
.about-kicker {
    color: #e6a5ff;
    font-size: .7rem;
    font-weight: 800;
    letter-spacing: .25em;
    text-transform: uppercase;
    margin-bottom: .8rem;
}
.about-title {
    font-size: clamp(2.3rem, 5vw, 3.8rem);
    line-height: 1.05;
    font-weight: 900;
    letter-spacing: -.055em;
    color: #fff;
    margin: 0 0 1rem 0;
}
.about-title span {
    background: linear-gradient(90deg, #f5a4ed, #b8a4ff, #8de7ed);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.about-lede {
    color: #d5c8e9;
    font-size: 1.02rem;
    line-height: 1.8;
    max-width: 760px;
    margin: 0;
}
.about-section {
    margin: 2.4rem 0 1rem 0;
}
.about-section-label {
    color: #d79aff;
    font-size: .68rem;
    font-weight: 800;
    letter-spacing: .22em;
    text-transform: uppercase;
    margin-bottom: .45rem;
}
.about-section h3 {
    color: #f6edff;
    font-size: 1.45rem;
    font-weight: 800;
    margin: 0 0 .8rem 0;
}
.about-card {
    padding: 1.25rem 1.4rem;
    border-radius: 17px;
    border: 1px solid rgba(193, 155, 239, .19);
    background: linear-gradient(135deg, rgba(70, 48, 104, .30), rgba(34, 32, 70, .38));
    color: #d9d0e7;
    line-height: 1.8;
    margin-bottom: .8rem;
}
.about-card strong {
    color: #f1c5ff;
}
.about-note {
    padding: 1rem 1.25rem;
    border-left: 3px solid #c18aff;
    border-radius: 0 13px 13px 0;
    background: rgba(159, 103, 220, .09);
    color: #d8c9e8;
    line-height: 1.75;
    margin: 1rem 0;
}
.reference-card {
    padding: 1rem 1.2rem;
    margin: .55rem 0;
    border-radius: 13px;
    border: 1px solid rgba(181, 151, 220, .15);
    background: rgba(48, 37, 72, .35);
    color: #d8d0e5;
    line-height: 1.75;
    font-size: .9rem;
}
.reference-number {
    color: #dca5ff;
    font-weight: 800;
    margin-right: .45rem;
}
.about-footer {
    text-align: center;
    padding: 1.8rem 1rem;
    margin-top: 2.5rem;
    border-top: 1px solid rgba(191, 151, 231, .18);
    color: #aa9cbd;
    font-size: .82rem;
    line-height: 1.8;
}
div[data-testid="stDataFrame"] {
    border: 1px solid rgba(193, 155, 239, .2);
    border-radius: 14px;
    overflow: hidden;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="about-hero">
    <div class="about-kicker">✦ Mission archive · Project documentation</div>
    <h1 class="about-title">BEHIND THE <span>UNIVERSE</span></h1>
    <p class="about-lede">
        EXO-SCOPE is an undergraduate portfolio project that reproduces
        a transit-detection workflow on public NASA data, with every
        step visible.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="about-section">
    <div class="about-section-label">01 · Mission objective</div>
    <h3>Why EXO-SCOPE exists</h3>
</div>
<div class="about-card">
    The project shows how raw telescope photometry becomes a measured
    planetary signal: filtering, detrending, searching, fitting, and
    testing the result. It is an educational and portfolio resource.
    It is <strong>not a discovery tool</strong>, and results here are
    not substitutes for peer-reviewed analysis.
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="about-section">
    <div class="about-section-label">02 · Mission systems</div>
    <h3>Technology stack</h3>
</div>
""", unsafe_allow_html=True)

st.markdown("""
| Role | Technology |
|---|---|
| Numerics and tables | NumPy, pandas |
| Fitting and filtering | SciPy (`least_squares`, `savgol_filter`) |
| Period search | Astropy (`BoxLeastSquares`) |
| Data access | Lightkurve, Astroquery (via Lightkurve), used only to download |
| Visualisation | Plotly |
| Application | Streamlit |
| Testing | pytest |
""")

st.markdown("""
<div class="about-section">
    <div class="about-section-label">03 · Observation origins</div>
    <h3>Data attribution</h3>
</div>
<div class="about-card">
    All observations come from the <strong>Transiting Exoplanet Survey
    Satellite (TESS)</strong>, a NASA Astrophysics Explorer mission.
    Light curves were produced by the TESS Science Processing Operations
    Center at NASA Ames Research Center and are distributed by the
    Mikulski Archive for Space Telescopes (MAST), operated by the
    Space Telescope Science Institute.
    <br><br>
    This work made use of data from the TESS mission, publicly available
    through MAST.
</div>
<div class="about-note">
    <strong>Default target:</strong> WASP-18 (TIC 100100827).<br>
    Literature values are quoted only for comparison.
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="about-section">
    <div class="about-section-label">04 · Scientific literature</div>
    <h3>References and further reading</h3>
</div>
""", unsafe_allow_html=True)

references = [
    "Ricker, G. R. et al. 2015, <i>Transiting Exoplanet Survey Satellite (TESS)</i>, Journal of Astronomical Telescopes, Instruments, and Systems, 1, 014003.",
    "Jenkins, J. M. et al. 2016, <i>The TESS science processing operations center</i>, Proc. SPIE 9913, 99133E.",
    "Smith, J. C. et al. 2012, <i>Kepler Presearch Data Conditioning II</i>, PASP 124, 1000.",
    "Stumpe, M. C. et al. 2012, <i>Kepler Presearch Data Conditioning I</i>, PASP 124, 985.",
    "Kovács, G., Zucker, S., & Mazeh, T. 2002, <i>A box-fitting algorithm in the search for periodic transits</i>, A&A 391, 369.",
    "Savitzky, A., & Golay, M. J. E. 1964, <i>Smoothing and differentiation of data by simplified least squares procedures</i>, Analytical Chemistry 36, 1627.",
    "Pont, F., Zucker, S., & Queloz, D. 2006, <i>The effect of red noise on planetary transit detection</i>, MNRAS 373, 231.",
    "Schwarz, G. 1978, <i>Estimating the dimension of a model</i>, Annals of Statistics 6, 461.",
    "Twicken, J. D. et al. 2018, <i>Kepler Data Validation I</i>, PASP 130, 064502.",
    "Lightkurve Collaboration 2018, <i>Lightkurve: Kepler and TESS time series analysis in Python</i>, Astrophysics Source Code Library, ascl:1812.013.",
    "Astropy Collaboration 2013, A&A 558, A33; 2018, AJ 156, 123; 2022, ApJ 935, 167.",
    "Hellier, C. et al. 2009, <i>An orbital period of 0.94 days for the hot-Jupiter planet WASP-18b</i>, Nature 460, 1098.",
    "Shporer, A. et al. 2019, <i>TESS full orbital phase curve of the WASP-18b system</i>, AJ 157, 178."
]

for i, reference in enumerate(references, start=1):
    st.markdown(
        f'<div class="reference-card"><span class="reference-number">'
        f'[{i:02d}]</span>{reference}</div>',
        unsafe_allow_html=True
    )

st.markdown("""
<div class="about-note">
    <strong>Citation note:</strong> Verify page and volume numbers against
    the publisher before citing these references in academic work.
</div>
<div class="about-footer">
    EXO-SCOPE · AN EXOPLANET TRANSIT ANALYSIS PROJECT<br>
    <span style="color:#d49bfa;">✦ END ✦</span>
</div>
""", unsafe_allow_html=True)
