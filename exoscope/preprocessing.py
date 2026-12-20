"""Quality filtering, normalisation, detrending and binning of light curves."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from .config import TESS_DEFAULT_BITMASK

# TESS SPOC quality flags (bit value -> meaning), as used by Lightkurve.
TESS_FLAGS = {
    1: "Attitude tweak",
    2: "Safe mode",
    4: "Coarse pointing",
    8: "Earth point",
    16: "Argabrightening",
    32: "Reaction wheel desaturation",
    64: "Cosmic ray in aperture",
    128: "Manual exclude",
    256: "Discontinuity",
    512: "Impulsive outlier",
    1024: "Cosmic ray in collateral",
    2048: "Straylight",
}

DETREND_METHODS = ("median", "savgol")


def flag_counts(frame: pd.DataFrame, bitmask: int = TESS_DEFAULT_BITMASK) -> pd.DataFrame:
    """Number of cadences carrying each quality flag, and whether the flag is rejected."""
    rows = [
        {"bit": bit, "flag": label, "cadences": int((frame["quality"] & bit > 0).sum()),
         "rejected": bool(bitmask & bit)}
        for bit, label in TESS_FLAGS.items()
    ]
    return pd.DataFrame(rows)


def quality_summary(frame: pd.DataFrame, flux_column: str, bitmask: int = TESS_DEFAULT_BITMASK) -> pd.DataFrame:
    """Per-sector accounting of how many cadences survive each filter."""
    rows = []
    for sector, part in frame.groupby("sector"):
        nan_flux = ~np.isfinite(part[flux_column])
        flagged = (part["quality"] & bitmask) > 0
        kept = ~nan_flux & ~flagged
        time = part["time"].to_numpy()
        rows.append({
            "sector": int(sector),
            "cadences": len(part),
            "nan_flux": int(nan_flux.sum()),
            "flagged": int(flagged.sum()),
            "kept": int(kept.sum()),
            "kept_percent": 100 * kept.mean(),
            "start_btjd": time.min(),
            "end_btjd": time.max(),
            "median_cadence_min": 1440 * float(np.median(np.diff(time))) if len(time) > 1 else np.nan,
        })
    return pd.DataFrame(rows)


def select_good_cadences(frame: pd.DataFrame, flux_column: str, bitmask: int = TESS_DEFAULT_BITMASK) -> pd.DataFrame:
    """Drop flagged cadences and cadences with non-finite time, flux or flux error."""
    err_column = f"{flux_column}_err"
    ok = (
        ((frame["quality"] & bitmask) == 0)
        & np.isfinite(frame["time"])
        & np.isfinite(frame[flux_column])
        & np.isfinite(frame[err_column])
        & (frame[flux_column] > 0)
    )
    return frame[ok].reset_index(drop=True)


def normalise(frame: pd.DataFrame, flux_column: str) -> pd.DataFrame:
    """Divide flux and error by the per-sector median; also normalise SAP for comparison."""
    out = frame.copy()
    sector_median = out.groupby("sector")[flux_column].transform("median")
    out["flux"] = out[flux_column] / sector_median
    out["flux_err"] = out[f"{flux_column}_err"] / sector_median
    sap_median = out.groupby("sector")["sap_flux"].transform("median")
    out["sap_norm"] = out["sap_flux"] / sap_median
    return out


def segment_ids(time: np.ndarray, max_gap: float = 0.5) -> np.ndarray:
    """Label continuous stretches of observation; a new segment starts after a gap > max_gap days."""
    if len(time) == 0:
        return np.array([], dtype=int)
    return np.concatenate([[0], np.cumsum(np.diff(time) > max_gap)])


def _rolling_median(time: np.ndarray, flux: np.ndarray, window_days: float) -> np.ndarray:
    """Median of all points within +/- window/2 of each timestamp (a true time window)."""
    start = np.searchsorted(time, time - 0.5 * window_days, side="left")
    stop = np.searchsorted(time, time + 0.5 * window_days, side="right")
    return np.array([np.median(flux[a:b]) for a, b in zip(start, stop)])


def _savgol(time: np.ndarray, flux: np.ndarray, window_days: float, polyorder: int = 2) -> np.ndarray:
    cadence = np.median(np.diff(time)) if len(time) > 1 else window_days
    window = int(round(window_days / cadence)) | 1          # force odd
    window = min(window, (len(flux) - 1) | 1)
    if window <= polyorder + 1:
        return np.full_like(flux, np.median(flux))
    return savgol_filter(flux, window, polyorder, mode="interp")


def compute_trend(time, flux, method: str = "median", window_days: float = 1.0,
                  in_transit: np.ndarray | None = None, max_gap: float = 0.5) -> np.ndarray:
    """Estimate the slow trend of a light curve, segment by segment.

    Points flagged in `in_transit` are left out of the fit and the trend is interpolated
    across them, so that a transit does not drag its own baseline down.
    """
    if method not in DETREND_METHODS:
        raise ValueError(f"Unknown detrending method '{method}'. Choose from {DETREND_METHODS}.")
    time = np.asarray(time, dtype=float)
    flux = np.asarray(flux, dtype=float)
    use = np.ones(len(time), bool) if in_transit is None else ~np.asarray(in_transit, bool)
    use &= np.isfinite(flux)
    trend = np.full(len(time), np.nan)
    segments = segment_ids(time, max_gap)
    smooth = _rolling_median if method == "median" else _savgol
    for seg in np.unique(segments):
        in_seg = segments == seg
        fit = in_seg & use
        if fit.sum() < 10:
            trend[in_seg] = np.nanmedian(flux[in_seg])
            continue
        fitted = smooth(time[fit], flux[fit], window_days)
        trend[in_seg] = np.interp(time[in_seg], time[fit], fitted)
    return trend


def clip_upper_outliers(flat_flux: np.ndarray, sigma: float = 4.0) -> np.ndarray:
    """Boolean keep-mask that rejects only positive outliers (flares, cosmic rays).

    Negative excursions are kept on purpose: transits are negative excursions.
    """
    centre = np.nanmedian(flat_flux)
    scatter = 1.4826 * np.nanmedian(np.abs(flat_flux - centre))
    return flat_flux < centre + sigma * scatter


def robust_scatter(values: np.ndarray) -> float:
    """Median-absolute-deviation estimate of the standard deviation."""
    values = values[np.isfinite(values)]
    return float(1.4826 * np.median(np.abs(values - np.median(values))))


def bin_light_curve(time, flux, minutes: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Average into fixed-width time bins. Returns (time, flux, standard error of the mean)."""
    time, flux = np.asarray(time, float), np.asarray(flux, float)
    width = minutes / 1440.0
    index = np.floor((time - time[0]) / width).astype(np.int64)
    grouped = pd.DataFrame({"i": index, "t": time, "f": flux}).groupby("i")
    count = grouped["f"].count().to_numpy()
    std = grouped["f"].std(ddof=1).fillna(np.nan).to_numpy()
    # Bins with a single point have no scatter; use the median scatter of the others.
    fallback = np.nanmedian(std) if np.isfinite(std).any() else np.nan
    std = np.where(np.isfinite(std), std, fallback)
    return grouped["t"].mean().to_numpy(), grouped["f"].mean().to_numpy(), std / np.sqrt(count)
