"""Trapezoid transit model, least-squares fitting and per-transit timing."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from .preprocessing import robust_scatter

PARAM_NAMES = ("t_ref", "period", "depth", "duration", "ingress_fraction")


def phase_offset(time, period: float, t0: float) -> np.ndarray:
    """Signed time (days) from the nearest transit centre, in [-P/2, P/2)."""
    return (np.asarray(time, float) - t0 + 0.5 * period) % period - 0.5 * period


def transit_mask(time, period: float, t0: float, duration: float, factor: float = 1.5) -> np.ndarray:
    """True where a point lies within `factor * duration / 2` of a transit centre."""
    return np.abs(phase_offset(time, period, t0)) < 0.5 * factor * duration


def trapezoid_model(time, t0: float, period: float, depth: float, duration: float,
                    ingress_fraction: float) -> np.ndarray:
    """Normalised flux of a periodic trapezoid transit.

    `duration` is the first-to-fourth contact time (T14). `ingress_fraction` is the ingress
    time divided by T14/2, so 1 gives a V shape and values near 0 give a box.
    """
    offset = np.abs(phase_offset(time, period, t0))
    half = 0.5 * duration
    ingress = max(ingress_fraction * half, 1e-9)
    flux = np.ones_like(offset)
    flux[offset <= half - ingress] = 1.0 - depth
    ramp = (offset > half - ingress) & (offset < half)
    flux[ramp] = 1.0 - depth * (half - offset[ramp]) / ingress
    return flux


@dataclass(frozen=True)
class Parameter:
    value: float
    error: float             # from the least-squares covariance, scaled by sqrt(reduced chi^2)
    bootstrap_error: float   # standard deviation over residual-bootstrap refits


@dataclass(frozen=True)
class TransitFit:
    parameters: dict
    n_points: int
    n_bootstrap_used: int
    rms_ppm: float
    reduced_chi2: float
    delta_bic: float         # BIC(flat line) - BIC(transit model); positive favours the transit

    def value(self, name: str) -> float:
        return self.parameters[name].value

    @property
    def depth_ppm(self) -> float:
        return 1e6 * self.value("depth")

    @property
    def depth_snr(self) -> float:
        p = self.parameters["depth"]
        return p.value / p.error if p.error > 0 else np.inf

    @property
    def rp_over_rs(self) -> tuple[float, float]:
        """sqrt(depth): an approximation that ignores limb darkening and impact parameter."""
        depth, err = self.parameters["depth"].value, self.parameters["depth"].error
        radius = np.sqrt(max(depth, 0.0))
        return radius, err / (2 * radius) if radius > 0 else np.nan


def fit_transit(time, flux, period: float, t0: float, duration: float, depth: float,
                n_bootstrap: int = 100, seed: int = 0, window_factor: float = 2.0) -> TransitFit:
    """Fit a trapezoid transit to detrended flux near the predicted transits.

    The reference epoch is moved to the middle of the data so that period and epoch are
    nearly uncorrelated. Errors are reported twice: from the covariance matrix and from a
    residual bootstrap (which assumes white noise).
    """
    time, flux = np.asarray(time, float), np.asarray(flux, float)
    t_ref0 = t0 + period * np.round((np.median(time) - t0) / period)
    near = np.abs(phase_offset(time, period, t0)) < window_factor * duration
    t, f = time[near], flux[near]
    if len(t) < 50:
        raise ValueError("Too few points near the predicted transits to fit a model.")
    sigma = robust_scatter(flux[~near]) if (~near).sum() > 50 else robust_scatter(f)

    start = np.array([0.0, 0.0, depth, duration, 0.3])
    lower = np.array([-0.5 * duration, -0.005 * period, 0.0, 0.2 * duration, 0.02])
    upper = np.array([0.5 * duration, 0.005 * period, 0.5, 3.0 * duration, 1.0])

    def model(p, tt=t):
        return trapezoid_model(tt, t_ref0 + p[0], period + p[1], p[2], p[3], p[4])

    def fit_once(target, x0):
        return least_squares(lambda p: (model(p) - target) / sigma, x0, bounds=(lower, upper),
                             x_scale=[0.002, 1e-5, 0.001, 0.005, 0.2], diff_step=1e-6)

    best = fit_once(f, start)
    dof = len(f) - len(start)
    chi2 = float(np.sum(best.fun ** 2))
    reduced = chi2 / dof
    jac = best.jac
    covariance = np.linalg.pinv(jac.T @ jac) * max(reduced, 1.0)
    errors = np.sqrt(np.diag(covariance))

    rng = np.random.default_rng(seed)
    best_model = model(best.x)
    residuals = f - best_model
    draws = []
    for _ in range(n_bootstrap):
        trial = best_model + rng.choice(residuals, size=len(residuals), replace=True)
        refit = fit_once(trial, best.x)
        if refit.success:
            draws.append(refit.x)
    boot = np.std(draws, axis=0, ddof=1) if len(draws) > 2 else np.full(len(start), np.nan)

    values = best.x.copy()
    values[0] += t_ref0
    values[1] += period
    parameters = {
        name: Parameter(float(values[i]), float(errors[i]), float(boot[i]))
        for i, name in enumerate(PARAM_NAMES)
    }
    n = len(f)
    chi2_flat = float(np.sum(((f - np.median(f)) / sigma) ** 2))
    bic_transit = chi2 + len(start) * np.log(n)
    bic_flat = chi2_flat + np.log(n)
    return TransitFit(
        parameters=parameters, n_points=n, n_bootstrap_used=len(draws),
        rms_ppm=1e6 * float(np.std(residuals)), reduced_chi2=reduced,
        delta_bic=float(bic_flat - bic_transit),
    )


def model_from_fit(time, fit: TransitFit) -> np.ndarray:
    p = fit.parameters
    return trapezoid_model(time, p["t_ref"].value, p["period"].value, p["depth"].value,
                           p["duration"].value, p["ingress_fraction"].value)


def measure_transit_times(time, flux, fit: TransitFit, min_coverage: float = 0.6) -> pd.DataFrame:
    """Fit the mid-time of each individual transit with the shape fixed to the global fit.

    Returns one row per well-covered transit: epoch, mid-time (BTJD), its uncertainty (days)
    and the number of points used.
    """
    time, flux = np.asarray(time, float), np.asarray(flux, float)
    p = {k: v.value for k, v in fit.parameters.items()}
    period, duration = p["period"], p["duration"]
    cadence = np.median(np.diff(time))
    expected_in_transit = duration / cadence
    sigma = robust_scatter(flux[~transit_mask(time, period, p["t_ref"], duration, 2.0)])

    first = int(np.ceil((time.min() - p["t_ref"]) / period - 0.5))
    last = int(np.floor((time.max() - p["t_ref"]) / period + 0.5))
    rows = []
    for epoch in range(first, last + 1):
        centre = p["t_ref"] + epoch * period
        window = np.abs(time - centre) < 1.5 * duration
        covered = (np.abs(time - centre) < 0.5 * duration).sum()
        if covered < min_coverage * expected_in_transit:
            continue
        tt, ff = time[window], flux[window]

        def residual(x):
            shape = trapezoid_model(tt, centre + x[0], period, p["depth"], duration, p["ingress_fraction"])
            return (shape - ff) / sigma

        sol = least_squares(residual, [0.0], bounds=([-0.5 * duration], [0.5 * duration]), diff_step=1e-6)
        dof = max(len(tt) - 1, 1)
        reduced = max(np.sum(sol.fun ** 2) / dof, 1.0)
        variance = np.linalg.pinv(sol.jac.T @ sol.jac)[0, 0] * reduced
        if not np.isfinite(variance) or variance <= 0:
            continue
        rows.append({"epoch": epoch, "t_mid": centre + sol.x[0], "t_err": float(np.sqrt(variance)),
                     "n_points": int(window.sum())})
    return pd.DataFrame(rows, columns=["epoch", "t_mid", "t_err", "n_points"])


@dataclass(frozen=True)
class Ephemeris:
    period: float
    period_err: float
    t0: float
    t0_err: float
    reduced_chi2: float
    n_transits: int


def fit_linear_ephemeris(times: pd.DataFrame) -> Ephemeris:
    """Weighted straight-line fit t_mid = t0 + P * epoch. Errors are inflated if chi2_red > 1."""
    if len(times) < 3:
        raise ValueError("At least three transit times are needed for an ephemeris fit.")
    epoch = times["epoch"].to_numpy(float)
    t_mid = times["t_mid"].to_numpy(float)
    weights = 1.0 / times["t_err"].to_numpy(float)
    design = np.column_stack([np.ones_like(epoch), epoch])
    coeffs, *_ = np.linalg.lstsq(design * weights[:, None], t_mid * weights, rcond=None)
    residual = (t_mid - design @ coeffs) * weights
    reduced = float(np.sum(residual ** 2) / (len(epoch) - 2))
    cov = np.linalg.inv((design * weights[:, None]).T @ (design * weights[:, None])) * max(reduced, 1.0)
    return Ephemeris(period=float(coeffs[1]), period_err=float(np.sqrt(cov[1, 1])),
                     t0=float(coeffs[0]), t0_err=float(np.sqrt(cov[0, 0])),
                     reduced_chi2=reduced, n_transits=len(epoch))


def scaled_depth(time, flux, fit: TransitFit, epoch_parity: int | None = None,
                 phase_shift: float = 0.0) -> tuple[float, float]:
    """Linear-least-squares depth (and error) of the fitted transit shape at a chosen position.

    `epoch_parity` restricts the measurement to odd (1) or even (0) transits and `phase_shift`
    (in units of the period) moves the template, e.g. 0.5 for a secondary eclipse. The shape,
    period and duration come from the global fit; only the amplitude is free.
    """
    time, flux = np.asarray(time, float), np.asarray(flux, float)
    p = {k: v.value for k, v in fit.parameters.items()}
    centre = p["t_ref"] + phase_shift * p["period"]
    template = 1.0 - trapezoid_model(time, centre, p["period"], 1.0, p["duration"], p["ingress_fraction"])
    use = template > 0
    if epoch_parity is not None:
        epoch = np.round((time - centre) / p["period"]).astype(int)
        use &= (epoch % 2) == epoch_parity
    # Baseline and noise come from points away from both the primary and the template position.
    away = ((np.abs(phase_offset(time, p["period"], centre)) > 1.5 * p["duration"])
            & (np.abs(phase_offset(time, p["period"], p["t_ref"])) > 1.5 * p["duration"]))
    if away.sum() < 20 or not use.any():
        return np.nan, np.nan
    sigma = robust_scatter(flux[away])
    baseline = np.median(flux[away])
    m, r = template[use], baseline - flux[use]
    norm = np.sum(m * m)
    return float(np.sum(m * r) / norm), float(sigma / np.sqrt(norm))
