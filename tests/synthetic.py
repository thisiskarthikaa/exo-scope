"""SYNTHETIC TEST DATA. These light curves are generated numbers with injected signals.

They exist only so the analysis code can be tested against known truth. They are never
astronomical observations and must never be presented as such.
"""
import numpy as np
import pandas as pd

from exoscope.transit_model import trapezoid_model

TRUTH = {"period": 2.5, "t0": 1327.31, "depth": 0.004, "duration": 0.11, "ingress_fraction": 0.25}


def make_light_curve(n_days=40.0, cadence_min=2.0, noise=3e-4, seed=1, variability=0.002,
                     truth=TRUTH, odd_even_ratio=1.0, gap=(1340.0, 1341.2)):
    rng = np.random.default_rng(seed)
    time = np.arange(1325.0, 1325.0 + n_days, cadence_min / 1440)
    if gap:
        time = time[(time < gap[0]) | (time > gap[1])]
    flux = trapezoid_model(time, truth["t0"], truth["period"], truth["depth"],
                           truth["duration"], truth["ingress_fraction"])
    if odd_even_ratio != 1.0:
        epoch = np.round((time - truth["t0"]) / truth["period"]).astype(int)
        flux = np.where(epoch % 2 == 1, 1 - (1 - flux) * odd_even_ratio, flux)
    flux = flux * (1 + variability * np.sin(2 * np.pi * time / 3.7)) + rng.normal(0, noise, len(time))
    return time, flux


def make_frame(sectors=(1, 2), seed=1, **kwargs):
    """A frame with the same columns as a real cache file, split into two 'sectors'."""
    time, flux = make_light_curve(seed=seed, **kwargs)
    rng = np.random.default_rng(seed + 100)
    frame = pd.DataFrame({
        "time": time,
        "sector": np.where(time < np.median(time), sectors[0], sectors[1]),
        "sap_flux": 1e4 * flux * (1 + 0.01 * rng.normal(size=len(time))),
        "pdcsap_flux": 1e4 * flux,
        "pdcsap_flux_err": np.full(len(time), 1e4 * 3e-4),
        "sap_bkg": 50 + rng.normal(0, 2, len(time)),
        "quality": 0,
    })
    flagged = rng.choice(len(frame), 200, replace=False)
    frame.loc[flagged[:100], "quality"] = 128          # manual exclude: rejected by default mask
    frame.loc[flagged[100:150], "quality"] = 4096      # not in default mask: kept
    frame.loc[flagged[150:], "pdcsap_flux"] = np.nan   # missing flux
    return frame


SYNTHETIC_META = {
    "tic": 999000001, "name": "SYNTHETIC-1", "ra_deg": 0.0, "dec_deg": 0.0, "tmag": 10.0,
    "teff_k": 5800, "logg": 4.4, "radius_rsun": 1.0, "exposure_s": 120,
    "sectors": [{"sector": 1, "camera": 1, "ccd": 1, "cadences": 0, "crowdsap": 1.0},
                {"sector": 2, "camera": 1, "ccd": 1, "cadences": 0, "crowdsap": 1.0}],
    "data_origin": "SYNTHETIC TEST DATA - NOT AN OBSERVATION",
}
