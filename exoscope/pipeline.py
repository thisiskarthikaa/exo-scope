"""End-to-end analysis: quality filtering -> detrending -> BLS search -> transit fit -> validation."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import config, detection, preprocessing as pp, transit_model as tm
from .data import InvalidDataError, Observation

MIN_CADENCES = 500


@dataclass(frozen=True)
class Settings:
    flux_column: str = "pdcsap_flux"
    quality_bitmask: int = config.TESS_DEFAULT_BITMASK
    detrend_method: str = "median"
    window_days: float = 1.0
    clip_sigma: float = 4.0
    bin_minutes: float = 10.0
    min_period: float = 0.5
    max_period: float = 15.0
    mask_factor: float = 1.5
    n_permutations: int = 100
    n_bootstrap: int = 100
    permutation_grid_stride: int = 10
    seed: int = 42


@dataclass
class AnalysisResult:
    tic: int
    name: str
    meta: dict
    settings: Settings
    quality: pd.DataFrame
    flags: pd.DataFrame
    good: pd.DataFrame            # quality-filtered, normalised, with trend / flat / keep columns
    detrend_comparison: pd.DataFrame
    bls: detection.BlsResult
    peaks: list
    fit: tm.TransitFit
    transit_times: pd.DataFrame
    ephemeris: tm.Ephemeris | None
    validation: dict
    reference: dict | None
    notes: list = field(default_factory=list)

    @property
    def final(self) -> pd.DataFrame:
        """Cadences used for the search and fit (outliers removed, detrended)."""
        return self.good[self.good["keep"]]


def _binned(time, flat, err, minutes):
    bt, bf, be = pp.bin_light_curve(time, flat, minutes)
    ok = np.isfinite(bf) & np.isfinite(be) & (be > 0)
    return bt[ok], bf[ok], be[ok]


def depth_and_scatter(time, flat, period, t0, duration):
    """Mean depth in the central half of the transit and out-of-transit scatter (both ppm)."""
    offset = np.abs(tm.phase_offset(time, period, t0))
    centre = offset < 0.25 * duration
    outside = offset > 1.5 * duration
    depth = 1.0 - np.mean(flat[centre]) / np.median(flat[outside]) if centre.any() else np.nan
    return 1e6 * depth, 1e6 * pp.robust_scatter(flat[outside])


def _compare_detrending(good, ephemeris, settings) -> pd.DataFrame:
    rows = []
    period, t0, duration = ephemeris
    in_transit = tm.transit_mask(good["time"], period, t0, duration, settings.mask_factor)
    rows.append({"method": "none (normalised only)", "transits_masked": False,
                 **dict(zip(("depth_ppm", "scatter_ppm"),
                            depth_and_scatter(good["time"].to_numpy(), good["flux"].to_numpy(), *ephemeris)))})
    for method in pp.DETREND_METHODS:
        for masked in (False, True):
            trend = pp.compute_trend(good["time"], good["flux"], method, settings.window_days,
                                     in_transit if masked else None)
            flat = (good["flux"] / trend).to_numpy()
            depth, scatter = depth_and_scatter(good["time"].to_numpy(), flat, *ephemeris)
            rows.append({"method": {"median": "running median", "savgol": "Savitzky-Golay"}[method],
                         "transits_masked": masked, "depth_ppm": depth, "scatter_ppm": scatter})
    return pd.DataFrame(rows)


def run_analysis(obs: Observation, settings: Settings = Settings()) -> AnalysisResult:
    s = settings
    frame = obs.frame
    if s.flux_column not in frame or f"{s.flux_column}_err" not in frame:
        raise InvalidDataError(f"Flux column '{s.flux_column}' is not available.")

    quality = pp.quality_summary(frame, s.flux_column, s.quality_bitmask)
    flags = pp.flag_counts(frame, s.quality_bitmask)
    good = pp.normalise(pp.select_good_cadences(frame, s.flux_column, s.quality_bitmask), s.flux_column)
    if len(good) < MIN_CADENCES:
        raise InvalidDataError(
            f"Only {len(good)} usable cadences remain after quality filtering (need {MIN_CADENCES}).")
    time = good["time"].to_numpy()
    flux = good["flux"].to_numpy()

    # Pass 1: detrend without knowledge of the transits, then search.
    trend1 = pp.compute_trend(time, flux, s.detrend_method, s.window_days)
    keep1 = pp.clip_upper_outliers(flux / trend1, s.clip_sigma)
    bt, bf, be = _binned(time[keep1], (flux / trend1)[keep1], good["flux_err"].to_numpy()[keep1], s.bin_minutes)
    first = detection.run_bls(bt, bf, be, s.min_period, s.max_period, frequency_factor=8.0, with_stats=False)

    # Pass 2: mask the detected transits, re-detrend, and search again on the cleaner curve.
    in_transit = tm.transit_mask(time, first.period, first.t0, first.duration, s.mask_factor)
    trend = pp.compute_trend(time, flux, s.detrend_method, s.window_days, in_transit)
    flat = flux / trend
    keep = pp.clip_upper_outliers(flat, s.clip_sigma)
    good = good.assign(trend=trend, flat=flat, keep=keep)
    final = good[keep]
    bt, bf, be = _binned(final["time"], final["flat"], final["flux_err"], s.bin_minutes)
    bls = detection.run_bls(bt, bf, be, s.min_period, s.max_period)
    peaks = detection.top_peaks(bls)

    comparison = _compare_detrending(good, (bls.period, bls.t0, bls.duration), s)

    fit = tm.fit_transit(final["time"], final["flat"], bls.period, bls.t0, bls.duration,
                         max(bls.depth, 1e-4), n_bootstrap=s.n_bootstrap, seed=s.seed)
    times = tm.measure_transit_times(final["time"], final["flat"], fit)
    notes = []
    try:
        ephemeris = tm.fit_linear_ephemeris(times)
    except ValueError:
        ephemeris = None
        notes.append("Fewer than three well-covered transits: no independent ephemeris fit.")

    validation = _validate(bls, bt, bf, be, fit, final["time"].to_numpy(), final["flat"].to_numpy(),
                           len(times), s)
    reference = _cross_match(obs.tic, fit)
    return AnalysisResult(
        tic=obs.tic, name=obs.name, meta=obs.meta, settings=s, quality=quality, flags=flags, good=good,
        detrend_comparison=comparison, bls=bls, peaks=peaks, fit=fit, transit_times=times,
        ephemeris=ephemeris, validation=validation, reference=reference, notes=notes,
    )


def _validate(bls, bt, bf, be, fit, time, flux, n_transits, s) -> dict:
    stride = s.permutation_grid_stride
    fap, sde_coarse, null = detection.permutation_false_alarm(
        bt, bf, be, bls.periods[::stride], s.n_permutations, s.seed)
    odd, odd_err = tm.scaled_depth(time, flux, fit, epoch_parity=1)
    even, even_err = tm.scaled_depth(time, flux, fit, epoch_parity=0)
    secondary, secondary_err = tm.scaled_depth(time, flux, fit, phase_shift=0.5)
    return {
        "sde": bls.sde,
        "sde_coarse_grid": sde_coarse,
        "false_alarm_probability": fap,
        "n_permutations": s.n_permutations,
        "null_sde": null,
        "odd_depth_ppm": 1e6 * odd,
        "even_depth_ppm": 1e6 * even,
        "odd_even_sigma": abs(odd - even) / np.hypot(odd_err, even_err),
        "odd_err_ppm": 1e6 * odd_err,
        "even_err_ppm": 1e6 * even_err,
        "secondary_depth_ppm": 1e6 * secondary,
        "secondary_err_ppm": 1e6 * secondary_err,
        "secondary_sigma": secondary / secondary_err if secondary_err > 0 else np.nan,
        "n_transits_with_data": n_transits,
        "bls_snr": bls.snr,
        "fit_snr": fit.depth_snr,
        "delta_bic": fit.delta_bic,
    }


def _cross_match(tic: int, fit: tm.TransitFit) -> dict | None:
    known = config.KNOWN_SYSTEMS.get(tic)
    if known is None:
        return None
    period = fit.value("period")
    return {
        "name": known.name, "status": known.status, "reference": known.reference,
        "literature_period": known.period_days,
        "fractional_difference": period / known.period_days - 1,
        "matches": abs(period / known.period_days - 1) < 0.005,
    }


def summary_dict(result: AnalysisResult) -> dict:
    """Machine-readable results for download. Contains only computed quantities and provenance."""
    fit, v = result.fit, result.validation
    rp, rp_err = fit.rp_over_rs
    out = {
        "target": {"tic": result.tic, "name": result.name, "data_origin": result.meta.get("data_origin"),
                   "sectors": [s["sector"] for s in result.meta.get("sectors", [])]},
        "settings": result.settings.__dict__,
        "fit": {name: {"value": p.value, "error_covariance": p.error, "error_bootstrap": p.bootstrap_error}
                for name, p in fit.parameters.items()},
        "derived": {"depth_ppm": fit.depth_ppm, "rp_over_rs": rp, "rp_over_rs_error": rp_err,
                    "duration_hours": 24 * fit.value("duration"), "reduced_chi2": fit.reduced_chi2,
                    "delta_bic": fit.delta_bic, "rms_ppm": fit.rms_ppm},
        "bls": {"period": result.bls.period, "t0": result.bls.t0, "duration": result.bls.duration,
                "depth": result.bls.depth, "sde": result.bls.sde},
        "validation": {k: val for k, val in v.items() if k != "null_sde"},
        "reference_match": result.reference,
    }
    if result.ephemeris is not None:
        out["ephemeris"] = result.ephemeris.__dict__
    return out
