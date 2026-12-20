"""Turn computed statistics into cautious, plain-language statements."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .pipeline import AnalysisResult

SDE_THRESHOLD = 9.0
FAP_THRESHOLD = 0.02
FIT_SNR_THRESHOLD = 7.0
SIGMA_FLAG = 3.0


@dataclass(frozen=True)
class Verdict:
    detected: bool
    headline: str
    status: str                 # short label for the signal status box
    points: list[str]           # evidence and caveats, each one sentence or two


def classify(result: AnalysisResult) -> Verdict:
    v, fit = result.validation, result.fit
    checks = {
        f"SDE {v['sde']:.1f} (threshold {SDE_THRESHOLD:g})": v["sde"] >= SDE_THRESHOLD,
        f"false-alarm probability {v['false_alarm_probability']:.3f} (threshold {FAP_THRESHOLD:g})":
            v["false_alarm_probability"] <= FAP_THRESHOLD,
        f"depth S/N {v['fit_snr']:.1f} (threshold {FIT_SNR_THRESHOLD:g})": v["fit_snr"] >= FIT_SNR_THRESHOLD,
        f"ΔBIC {v['delta_bic']:.0f} (threshold 10)": v["delta_bic"] > 10,
    }
    detected = all(checks.values())
    summary = "; ".join(checks)
    points = []
    if detected:
        points.append(f"A periodic, transit-shaped dip passes all four statistical checks: {summary}.")
    else:
        failed = "; ".join(k for k, ok in checks.items() if not ok)
        points.append(f"The strongest periodic dip does not pass every check, so it is not treated as a "
                      f"detection. Failed: {failed}.")

    sigma = v["odd_even_sigma"]
    if np.isfinite(sigma):
        if sigma < SIGMA_FLAG:
            points.append(f"Odd and even transits have consistent depths ({v['odd_depth_ppm']:.0f} ± "
                          f"{v['odd_err_ppm']:.0f} ppm and {v['even_depth_ppm']:.0f} ± {v['even_err_ppm']:.0f} ppm, "
                          f"{sigma:.1f}σ apart). An eclipsing binary at twice the period would usually show a difference.")
        else:
            points.append(f"Odd and even transits differ by {sigma:.1f}σ. This is a warning sign for an eclipsing "
                          f"binary at twice the period and the signal needs further vetting.")

    sec, sec_err = v["secondary_depth_ppm"], v["secondary_err_ppm"]
    if np.isfinite(sec):
        ratio = sec / fit.depth_ppm
        if abs(v["secondary_sigma"]) >= SIGMA_FLAG:
            points.append(f"A dip of {sec:.0f} ± {sec_err:.0f} ppm ({v['secondary_sigma']:.1f}σ) appears at phase 0.5, "
                          f"{100 * ratio:.1f}% of the primary depth. A shallow secondary is compatible with light "
                          f"from a planet; one comparable to the primary would indicate a self-luminous companion. "
                          f"Detrending removes slow phase variations, so this number is only a rough measure.")
        else:
            points.append(f"No significant dip at phase 0.5 ({sec:.0f} ± {sec_err:.0f} ppm).")

    period = fit.value("period")
    p_err = fit.parameters["period"].bootstrap_error
    for peak in result.peaks[1:]:
        if peak["relation"].startswith("alias") and peak["relative_power"] > 0.4:
            points.append(f"The periodogram has a strong peak at the {peak['relation'][7:-1]} alias "
                          f"({peak['period_days']:.4f} d). Aliases are expected for a periodic signal; the best peak "
                          f"is the shortest period consistent with the data.")
            break

    ref = result.reference
    if ref is None:
        status = "Unvetted candidate signal"
        points.append("This target is not in the built-in reference list, so the signal is reported as a candidate "
                      "only. Centroid and difference-image vetting, which would test for contamination from nearby "
                      "stars, were not performed.")
    elif ref["matches"]:
        status = f"Matches the known {ref['status']} {ref['name']}"
        points.append(f"The fitted period {period:.5f} d agrees with the literature value for {ref['name']} "
                      f"({ref['literature_period']} d; {ref['reference']}) to {100 * abs(ref['fractional_difference']):.3f}%. "
                      f"The planet’s status as confirmed rests on that published work, not on this analysis.")
    else:
        status = f"Period differs from the known {ref['status']} {ref['name']}"
        points.append(f"The fitted period {period:.5f} d differs from the literature value for {ref['name']} "
                      f"({ref['literature_period']} d) by {100 * abs(ref['fractional_difference']):.2f}%. "
                      f"Check the processing before drawing conclusions.")

    if result.ephemeris is not None and result.ephemeris.reduced_chi2 > 2:
        points.append(f"Individual transit times scatter more than their uncertainties imply "
                      f"(χ²ᵣ = {result.ephemeris.reduced_chi2:.1f}); timing errors have been inflated accordingly.")

    headline = (f"Periodic transit-like signal at P = {period:.5f} ± {p_err:.5f} d" if detected
                else "No statistically significant transit-like signal")
    return Verdict(detected, headline, status if detected else "No detection", points)
