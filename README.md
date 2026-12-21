# EXO-SCOPE
### Exoplanet Transit Detection & Light-Curve Analysis

**Looking beyond the light.**

🌐 **Live Application:** [Launch EXO-SCOPE](https://exo-scope.streamlit.app/)

EXO-SCOPE is an independent astronomy project focused on analysing stellar brightness variations to identify potential exoplanet transits using real observational data from NASA's Transiting Exoplanet Survey Satellite (TESS).

The project brings together astronomical data processing, signal detection, transit modelling, statistical analysis, and scientific visualisation in one interactive research platform.

---

## Project Overview

When a planet passes in front of its host star, it causes a small, measurable decrease in the star's observed brightness. This phenomenon, known as a **transit**, provides a way to detect and study planets beyond our Solar System.

EXO-SCOPE explores this process through a complete light-curve analysis workflow, from raw photometric observations to transit candidates and their statistical interpretation.

## Key Features

- **Observation Explorer** — Explore target information, observation sectors, data coverage, and photometric measurements.
- **Light-Curve Analysis** — Examine stellar brightness variations, compare flux measurements, and explore detrending methods.
- **Transit Detection** — Search for periodic transit signals and visualise potential transit events.
- **Scientific Results** — Investigate transit parameters, uncertainty estimates, statistical tests, and transit timing variations.
- **Methodology** — Understand the scientific reasoning, analytical decisions, and limitations behind the pipeline.
- **About & References** — Explore project background, scientific references, and data acknowledgements.

## Scientific Workflow

EXO-SCOPE follows a structured analytical pipeline:

1. **Data Acquisition** — Retrieve real TESS photometric observations.
2. **Quality Filtering** — Remove unreliable measurements and invalid data points.
3. **Normalisation & Detrending** — Correct instrumental and stellar variability.
4. **Period Search** — Use the Box Least Squares (BLS) algorithm to identify periodic transit-like signals.
5. **Transit Modelling** — Fit transit profiles and estimate relevant parameters.
6. **Uncertainty Estimation** — Evaluate parameter uncertainties using statistical techniques.
7. **Signal Validation** — Apply statistical checks to assess the reliability of detected candidates.

## Data Source

The project uses observational data from:

- **Mission:** NASA Transiting Exoplanet Survey Satellite (TESS)
- **Archive:** Mikulski Archive for Space Telescopes (MAST)
- **Data Products:** Science Processing Operations Center (SPOC) light curves
- **Cadence:** 120 seconds

The default analysis target is **WASP-18 (TIC 100100827)**, a star with a known hot Jupiter.

All scientific results are interpreted cautiously. A detected transit-like signal is treated as a candidate rather than automatically classified as a confirmed planet.

## Technologies

Python · NumPy · Pandas · SciPy · Astropy · Lightkurve · Plotly · Streamlit

## Limitations

Transit detection alone cannot establish the existence of a planet with certainty. Correlated noise, stellar variability, nearby eclipsing binaries, and instrumental effects can produce misleading signals.

The project uses statistical validation techniques but does not replace independent observational confirmation or a complete false-positive analysis.

## Acknowledgements

This project uses data from NASA's TESS mission, obtained through the Mikulski Archive for Space Telescopes (MAST) at the Space Telescope Science Institute.

Built as an independent project exploring exoplanet detection, astronomical photometry, and scientific data analysis.

---

*EXO-SCOPE · Looking Beyond the Light*