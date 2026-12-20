import streamlit as st

from exoscope import config, detection, interpret, pipeline

s = pipeline.Settings()

st.title("Methodology")
st.markdown('<p class="lede">The complete pipeline, the decision behind each step, and what it cannot tell you.</p>',
            unsafe_allow_html=True)

st.markdown("## Data")
st.markdown(
    "Light curves are the 2-minute cadence Science Processing Operations Center (SPOC) products for TESS, downloaded "
    "from the Mikulski Archive for Space Telescopes with Lightkurve. Both aperture photometry (SAP) and "
    "systematics-corrected photometry (PDCSAP) are kept. PDCSAP is analysed because it removes instrumental trends shared "
    "between stars and corrects for dilution by neighbouring stars. SAP is shown for comparison. A compact copy of each "
    "target’s columns is cached locally so the website does not depend on a live archive connection.")

st.markdown("## Pipeline")
st.markdown("### 1. Quality control")
st.markdown(f"Cadences are rejected if a quality flag in the mask {s.quality_bitmask} is set (attitude tweaks, safe mode, "
            "coarse pointing, Earth pointing, reaction wheel desaturation, manual exclusion) or if time, flux or flux error is "
            "missing or non-positive. Other flags, such as scattered light, are kept and displayed so the effect is visible. "
            "Each sector is divided by its median flux.")
st.markdown("### 2. Detrending")
st.markdown(f"Two filters are implemented. A **running median** takes the median flux within ±{s.window_days / 2:g} days of each "
            "cadence, using true time windows so gaps do not distort it. A **Savitzky-Golay filter** fits a "
            "second-order polynomial in a sliding window. The data are split into segments at gaps longer than 0.5 days and "
            "each segment is filtered separately. The filter window must be several times longer than a transit; "
            f"{s.window_days:g} day is about ten transit durations for the default target.")
st.markdown("The pipeline detrends twice. The first pass has no knowledge of the transits and only needs to be good enough "
            f"to find them. In the second pass, points within {s.mask_factor:g} transit durations of each detected transit are "
            "excluded from the filter and the trend is interpolated across them. This prevents the filter from absorbing "
            "part of the transit, which the Light-curve Analysis page demonstrates. Outliers more than "
            f"{s.clip_sigma:g} robust standard deviations *above* the trend are removed. Points below the trend are never clipped, "
            "because transits are downward excursions.")
st.markdown("### 3. Transit search")
st.markdown(f"The flattened data are averaged into {s.bin_minutes:g}-minute bins and searched with Astropy’s "
            f"`BoxLeastSquares` between {s.min_period:g} and {s.max_period:g} days (or half the observing baseline if shorter), "
            "using a likelihood objective and a frequency grid that oversamples the shortest trial duration. The signal "
            "detection efficiency is")
st.latex(r"\mathrm{SDE} = \frac{p_{\max} - \langle p \rangle}{\sigma_p}")
st.markdown("where *p* is the BLS power across all trial periods. The strongest peak and its aliases at P/2, 2P, P/3 and 3P are "
            "reported.")
st.markdown("### 4. Transit model and uncertainties")
st.markdown("A trapezoid with five parameters is fitted to the unbinned data within two durations of each predicted "
            "transit: reference epoch, period, depth, total duration T14, and ingress fraction. The epoch is placed in the "
            "middle of the data so that it and the period are almost uncorrelated. Fitting uses bounded non-linear least "
            "squares. Errors come from the Jacobian covariance matrix, multiplied by the reduced χ² if it exceeds 1, and from "
            "a residual bootstrap in which the best-fit residuals are resampled with replacement and the model is refitted.")
st.markdown("Each transit’s mid-time is then fitted separately with the shape fixed, and a straight line "
            "*t* = *t*₀ + *P* × epoch is fitted to those times. This gives a period that does not depend on the global fit "
            "and an observed-minus-calculated diagram that shows whether the orbit is regular.")
st.markdown("### 5. Statistical validation")
st.markdown(f"""
- **Shuffled-flux false-alarm probability.** The fluxes are shuffled {s.n_permutations} times and the same search is repeated on a
  coarser period grid; the probability is the fraction of shuffles whose SDE equals or exceeds the real data’s.
- **Model comparison.** The Bayesian information criterion of a flat line minus that of the transit model, *ΔBIC = χ²ₓ − χ²ₜ − 4 ln N*.
- **Depth signal-to-noise.** Fitted depth divided by its error.
- **Odd–even test.** The fitted shape’s amplitude is measured separately on odd and even transits. An eclipsing binary at twice
  the true period shows alternating depths.
- **Secondary eclipse.** The same shape is fitted half a period away from the transit.
""")
st.markdown(
    f"A signal is called a detection only if SDE ≥ {interpret.SDE_THRESHOLD:g}, false-alarm probability ≤ {interpret.FAP_THRESHOLD:g}, "
    f"depth S/N ≥ {interpret.FIT_SNR_THRESHOLD:g} and ΔBIC > 10. These thresholds are conventions, not laws of nature.")
st.markdown("### 6. Cross-match")
st.markdown("The fitted period is compared with a short list of published systems (currently "
            f"{', '.join(k.name for k in config.KNOWN_SYSTEMS.values())}). The list only labels the result; it is never used to set any "
            "analysis parameter. Planet status is always attributed to the publication, not to this pipeline.")

st.markdown("## Limitations")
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

st.markdown("## Sources of false positives")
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
