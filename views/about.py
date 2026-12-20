import streamlit as st

st.title("About and References")
st.markdown('<p class="lede">EXO-SCOPE is an undergraduate portfolio project that reproduces a transit-detection '
            'workflow on public NASA data, with every step visible.</p>', unsafe_allow_html=True)

st.markdown("## Purpose")
st.markdown("The project shows how raw telescope photometry becomes a measured planetary signal: filtering, detrending, "
            "searching, fitting, and testing the result. It is an educational and portfolio resource. It is not a "
            "discovery tool, and results here are not substitutes for peer-reviewed analysis.")

st.markdown("## Technology")
st.markdown("""
| Role | Library |
|---|---|
| Numerics and tables | NumPy, pandas |
| Fitting and filtering | SciPy (`least_squares`, `savgol_filter`) |
| Period search | Astropy (`BoxLeastSquares`) |
| Data access | Lightkurve, Astroquery (via Lightkurve), used only to download |
| Visualisation | Plotly |
| Application | Streamlit |
| Testing | pytest |
""")

st.markdown("## Data attribution")
st.markdown(
    "All observations come from the Transiting Exoplanet Survey Satellite (TESS), a NASA Astrophysics Explorer mission. "
    "Light curves were produced by the TESS Science Processing Operations Center at NASA Ames Research Center and are "
    "distributed by the Mikulski Archive for Space Telescopes (MAST), operated by the Space Telescope Science Institute. "
    "This work made use of data from the TESS mission, publicly available through MAST.")
st.markdown("The default target is WASP-18 (TIC 100100827). Literature values are quoted only for comparison.")

st.markdown("## References")
st.markdown("""
- Ricker, G. R. et al. 2015, *Transiting Exoplanet Survey Satellite (TESS)*, Journal of Astronomical Telescopes, Instruments, and Systems, 1, 014003.
- Jenkins, J. M. et al. 2016, *The TESS science processing operations center*, Proc. SPIE 9913, 99133E.
- Smith, J. C. et al. 2012, *Kepler Presearch Data Conditioning II*, PASP 124, 1000.
- Stumpe, M. C. et al. 2012, *Kepler Presearch Data Conditioning I*, PASP 124, 985.
- Kovács, G., Zucker, S., & Mazeh, T. 2002, *A box-fitting algorithm in the search for periodic transits*, A&A 391, 369.
- Savitzky, A., & Golay, M. J. E. 1964, *Smoothing and differentiation of data by simplified least squares procedures*, Analytical Chemistry 36, 1627.
- Pont, F., Zucker, S., & Queloz, D. 2006, *The effect of red noise on planetary transit detection*, MNRAS 373, 231.
- Schwarz, G. 1978, *Estimating the dimension of a model*, Annals of Statistics 6, 461.
- Twicken, J. D. et al. 2018, *Kepler Data Validation I*, PASP 130, 064502.
- Lightkurve Collaboration 2018, *Lightkurve: Kepler and TESS time series analysis in Python*, Astrophysics Source Code Library, ascl:1812.013.
- Astropy Collaboration 2013, A&A 558, A33; 2018, AJ 156, 123; 2022, ApJ 935, 167.
- Hellier, C. et al. 2009, *An orbital period of 0.94 days for the hot-Jupiter planet WASP-18b*, Nature 460, 1098.
- Shporer, A. et al. 2019, *TESS full orbital phase curve of the WASP-18b system*, AJ 157, 178.
""")
st.caption("Verify page and volume numbers against the publisher before citing them.")
