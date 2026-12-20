# EXO-SCOPE

An interactive website that takes real NASA TESS photometry through a complete transit-detection workflow: quality filtering, detrending, period search, transit fitting, uncertainty estimation and statistical validation. Every number and chart on the site is computed from the downloaded observations when the app runs.

The default target is **WASP-18** (TIC 100100827), a star with a known hot Jupiter whose transit is deep and short-period, so the signal is clear in two TESS sectors. Signals are reported as *candidates*; a planet is described as confirmed only where the published literature says so, and the site names that publication.

## Pages

| Page | Content |
|---|---|
| Home | Hero plot of the folded transit, plain-language explanation of the method |
| Observation Explorer | Target metadata, sectors, data coverage, quality-flag breakdown, background flux |
| Light-curve Analysis | SAP vs PDCSAP, fitted trend, detrending-method comparison, interactive detrending controls |
| Transit Detection | BLS periodogram, aliases, highlighted transits, per-transit gallery and timing table |
| Scientific Results | Period, depth, duration, Rp/R★ with two kinds of uncertainty; SDE, false-alarm probability, ΔBIC, odd-even and secondary tests; O−C diagram; JSON/CSV download |
| Methodology | Every step, decision, limitation and false-positive source |
| About and References | Stack, data attribution, references |

## Quick start (Windows)

Requires Python 3.10 or newer from python.org. In PowerShell:

```powershell
git clone <your-repo-url> exo-scope
cd exo-scope
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-fetch.txt
python scripts\fetch_data.py
streamlit run app.py
```

If PowerShell refuses to run the activation script, run `Set-ExecutionPolicy -Scope Process Bypass` first, then activate again.

On macOS or Linux use `python3 -m venv .venv`, `source .venv/bin/activate` and forward slashes.

`fetch_data.py` downloads the SPOC 2-minute light curves for sectors 2 and 3 from NASA’s MAST archive and stores a compact table (`data/cache/TIC100100827.csv.gz` plus a small JSON file). The large FITS files stay in Lightkurve’s own cache in your home folder, not in this repository.

Other targets: `python scripts\fetch_data.py --tic <TIC ID> --sectors <sector numbers>`. Every cached target appears in the sidebar selector.

The first visit to a page runs the whole pipeline (about a minute on a laptop) and is cached afterwards.

## Data source

* Mission: NASA TESS. Products: SPOC light curves (SAP and PDCSAP flux, quality flags), 120-second cadence.
* Access: MAST via Lightkurve; no account, API key or payment is needed.
* Stored per target: time, sector, SAP flux, PDCSAP flux and error, SAP background, quality flags, plus target metadata. Nothing is simulated.

## Methodology in brief

1. Reject cadences with quality-flag mask 175 or non-finite flux; normalise per sector.
2. Detrend with a running median (or Savitzky-Golay) in two passes; the second pass masks the detected transits so the filter cannot absorb them. Clip only upward outliers.
3. Search 10-minute-binned data with Box Least Squares; report SDE and period aliases.
4. Fit a five-parameter trapezoid; errors from the covariance matrix and a residual bootstrap.
5. Measure every transit time separately, fit a linear ephemeris, and plot O−C.
6. Validate: shuffled-flux false-alarm probability, ΔBIC, depth S/N, odd-even depths, secondary eclipse.

The **Methodology** page documents each choice and lists what is *not* tested (centroid motion, difference imaging, red-noise false alarms).

## Tests

```powershell
pip install -r requirements-dev.txt
python -m pytest
```

63 tests cover the analysis functions against analytic values and injected signals, missing and corrupt data, cache round trips, the Lightkurve conversion, every Streamlit page, and the checks that plots contain the pipeline’s computed arrays. The suite takes about two minutes.

**Synthetic data policy.** The tests use generated light curves with injected transits (`tests/synthetic.py`) because a known truth is needed to verify the code. They are written only to temporary folders, labelled `SYNTHETIC TEST DATA`, and the app shows a warning banner on every page if it is ever pointed at data that is not real TESS data. The test suite cannot check the real WASP-18 numbers; compare them with the literature yourself (see the Scientific Results page).

## Deploying on Streamlit Community Cloud (free)

1. Run the fetch step locally and confirm `data/cache/TIC100100827.csv.gz` exists (check its size; it is a few megabytes at most). Commit it: the cloud app reads this file and does not contact MAST.
2. Create a GitHub repository and push this project.
3. Go to https://share.streamlit.io, sign in with GitHub, choose **Create app**, pick the repository and branch, and set the main file to `app.py`.
4. Under *Advanced settings* choose Python 3.11 or 3.12. Deploy. `requirements.txt` contains only what the app needs; Lightkurve is not installed on the server.

The cloud app runs the analysis on first load per server start (one to a few minutes on shared CPU), then serves cached results.

## Project layout

```
app.py                  navigation and sidebar
views/                  one file per page
exoscope/
  config.py             paths, defaults, reference list
  data.py               download, cache, load, validate
  preprocessing.py      quality mask, normalisation, detrending, binning
  detection.py          BLS search, aliases, shuffled-flux test
  transit_model.py      trapezoid model, fit, transit times, ephemeris
  pipeline.py           end-to-end analysis and result container
  interpret.py          statistics -> cautious plain-language statements
  plots.py              Plotly figures
  ui.py                 theme and shared Streamlit helpers
scripts/fetch_data.py   MAST download
tests/                  pytest suite
```

## Limitations

Correlated noise can survive detrending and mimic a signal; the false-alarm test cannot detect that. The transit model is a trapezoid, so Rp/R★ is approximate. Contamination from a nearby eclipsing binary is not excluded. See the Methodology page.

## Acknowledgements

This work uses data from the TESS mission, obtained from the Mikulski Archive for Space Telescopes (MAST) at the Space Telescope Science Institute. Software: Astropy, Lightkurve, NumPy, pandas, SciPy, Plotly, Streamlit.
