"""Box-least-squares transit search and validation statistics."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from astropy.timeseries import BoxLeastSquares

DURATION_GRID_DAYS = np.array([0.02, 0.04, 0.06, 0.08, 0.10, 0.13, 0.17, 0.22, 0.30])
HARMONICS = {0.5: "P/2", 2.0: "2P", 1 / 3: "P/3", 3.0: "3P", 2 / 3: "2P/3", 1.5: "3P/2"}


@dataclass(frozen=True)
class BlsResult:
    periods: np.ndarray
    power: np.ndarray
    period: float
    t0: float
    duration: float
    depth: float
    depth_err: float
    sde: float
    stats: dict

    @property
    def snr(self) -> float:
        return self.depth / self.depth_err if self.depth_err > 0 else np.inf


def signal_detection_efficiency(power: np.ndarray) -> float:
    """SDE = (peak - mean) / standard deviation of the periodogram (Kovacs et al. 2002)."""
    return float((np.max(power) - np.mean(power)) / np.std(power))


def run_bls(time, flux, flux_err, min_period: float, max_period: float,
            periods: np.ndarray | None = None, with_stats: bool = True,
            frequency_factor: float = 4.0) -> BlsResult:
    """Search for the strongest periodic box-shaped dip."""
    time, flux, flux_err = (np.asarray(a, float) for a in (time, flux, flux_err))
    baseline = time.max() - time.min()
    max_period = min(max_period, 0.5 * baseline)
    durations = DURATION_GRID_DAYS[DURATION_GRID_DAYS < 0.5 * min_period]
    if max_period <= min_period or len(durations) == 0:
        raise ValueError("Observation baseline is too short for the requested period range.")

    bls = BoxLeastSquares(time, flux, dy=flux_err)
    if periods is None:
        periods = bls.autoperiod(durations, minimum_period=min_period, maximum_period=max_period,
                                 frequency_factor=frequency_factor)
    result = bls.power(periods, durations, objective="likelihood", oversample=3)
    best = int(np.argmax(result.power))
    stats = (bls.compute_stats(result.period[best], result.duration[best], result.transit_time[best])
             if with_stats else {})
    return BlsResult(
        periods=np.asarray(result.period), power=np.asarray(result.power),
        period=float(result.period[best]), t0=float(result.transit_time[best]),
        duration=float(result.duration[best]), depth=float(result.depth[best]),
        depth_err=float(result.depth_err[best]),
        sde=signal_detection_efficiency(result.power), stats=stats,
    )


def top_peaks(result: BlsResult, count: int = 5, separation: float = 0.03) -> list[dict]:
    """Strongest distinct periodogram peaks, labelled by their relation to the best period."""
    order = np.argsort(result.power)[::-1]
    chosen: list[int] = []
    for i in order:
        if all(abs(result.periods[i] / result.periods[j] - 1) > separation for j in chosen):
            chosen.append(int(i))
        if len(chosen) == count:
            break
    peaks = []
    for rank, i in enumerate(chosen):
        ratio = result.periods[i] / result.period
        relation = "best peak" if rank == 0 else "unrelated peak"
        for factor, label in HARMONICS.items():
            if rank and abs(ratio / factor - 1) < separation:
                relation = f"alias ({label})"
        peaks.append({"period_days": float(result.periods[i]), "power": float(result.power[i]),
                      "relative_power": float(result.power[i] / result.power[chosen[0]]),
                      "relation": relation})
    return peaks


def permutation_false_alarm(time, flux, flux_err, periods: np.ndarray,
                            n_trials: int = 100, seed: int = 0) -> tuple[float, float, np.ndarray]:
    """Empirical false-alarm probability from searching randomly shuffled fluxes.

    The search is repeated on a coarse period grid (to keep the run time reasonable), for the
    real data and for each shuffled copy, so the SDE values are directly comparable.
    Shuffling destroys any real periodicity but also any correlated noise, so this is a
    white-noise estimate and understates the false-alarm rate for systematics-dominated data.
    The smallest probability it can return is 1 / (n_trials + 1).

    Returns (false-alarm probability, observed SDE on the coarse grid, null SDE values).
    """
    flux, flux_err = np.asarray(flux, float), np.asarray(flux_err, float)
    args = dict(min_period=periods[0], max_period=periods[-1], periods=periods, with_stats=False)
    observed = run_bls(time, flux, flux_err, **args).sde
    rng = np.random.default_rng(seed)
    null_sde = np.empty(n_trials)
    for k in range(n_trials):
        order = rng.permutation(len(flux))
        null_sde[k] = run_bls(time, flux[order], flux_err[order], **args).sde
    probability = (np.sum(null_sde >= observed) + 1) / (n_trials + 1)
    return float(probability), float(observed), null_sde
