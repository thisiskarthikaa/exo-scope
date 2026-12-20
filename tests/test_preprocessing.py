import numpy as np
import pandas as pd
import pytest
from scipy.ndimage import median_filter

from exoscope import preprocessing as pp
from exoscope.transit_model import transit_mask
from synthetic import TRUTH, make_frame, make_light_curve


def test_quality_mask_counts_are_exact():
    frame = make_frame()
    kept = pp.select_good_cadences(frame, "pdcsap_flux", bitmask=175)
    flagged = (frame["quality"] & 175 > 0).sum()          # 100 cadences flagged with bit 128
    missing = frame["pdcsap_flux"].isna().sum()           # 50 cadences without flux
    assert flagged == 100 and missing == 50
    assert len(kept) == len(frame) - flagged - missing
    summary = pp.quality_summary(frame, "pdcsap_flux", 175)
    assert summary["kept"].sum() == len(kept)
    assert summary["flagged"].sum() == 100 and summary["nan_flux"].sum() == 50


def test_flag_counts_marks_rejected_bits():
    table = pp.flag_counts(make_frame(), 175).set_index("bit")
    assert table.loc[128, "cadences"] == 100 and table.loc[128, "rejected"]
    assert not table.loc[1024, "rejected"]


def test_normalise_gives_unit_median_per_sector():
    good = pp.select_good_cadences(make_frame(), "pdcsap_flux")
    out = pp.normalise(good, "pdcsap_flux")
    assert np.allclose(out.groupby("sector")["flux"].median(), 1.0)


def test_rolling_median_matches_scipy_on_uniform_cadence():
    rng = np.random.default_rng(0)
    time = np.arange(0, 10, 2 / 1440)
    flux = 1 + rng.normal(0, 1e-3, len(time))
    n = 361                                              # window of 361 cadences = 0.5014 d
    window_days = (n - 0.5) * 2 / 1440
    ours = pp.compute_trend(time, flux, "median", window_days)
    reference = median_filter(flux, size=n, mode="nearest")
    interior = slice(n, -n)
    assert np.allclose(ours[interior], reference[interior], atol=1e-12)


@pytest.mark.parametrize("method", pp.DETREND_METHODS)
def test_detrending_removes_stellar_variability(method):
    time, flux = make_light_curve(variability=0.01, noise=2e-4)
    in_transit = transit_mask(time, TRUTH["period"], TRUTH["t0"], TRUTH["duration"], 1.5)
    flat = flux / pp.compute_trend(time, flux, method, 1.0, in_transit)
    # A 1% sinusoid (rms 0.7%) is reduced by more than a factor of six; the remainder is the
    # unavoidable smoothing bias of a 1-day window on a 3.7-day signal.
    assert np.std(flat[~in_transit]) < 0.0012


@pytest.mark.parametrize("method", pp.DETREND_METHODS)
def test_masking_transits_preserves_depth_that_unmasked_detrending_suppresses(method):
    time, flux = make_light_curve(variability=0.0, noise=2e-4)
    in_transit = transit_mask(time, TRUTH["period"], TRUTH["t0"], TRUTH["duration"], 1.5)
    centre = transit_mask(time, TRUTH["period"], TRUTH["t0"], TRUTH["duration"] * 0.4, 1.0)

    def measured_depth(mask):
        flat = flux / pp.compute_trend(time, flux, method, 0.15, mask)   # window barely longer than the transit
        return 1 - np.mean(flat[centre])

    assert measured_depth(in_transit) == pytest.approx(TRUTH["depth"], rel=0.05)
    assert measured_depth(None) < 0.9 * TRUTH["depth"]


def test_unknown_detrend_method_is_rejected():
    with pytest.raises(ValueError):
        pp.compute_trend([0, 1, 2], [1, 1, 1], "spline")


def test_trend_handles_short_segments_and_nan():
    time = np.concatenate([np.arange(0, 3, 0.01), [10.0, 10.01, 10.02]])
    flux = np.ones(len(time))
    flux[5] = np.nan
    trend = pp.compute_trend(time, flux, "savgol", 0.5)
    assert np.allclose(trend, 1.0)


def test_upper_clip_keeps_transits_and_removes_flares():
    flat = np.random.default_rng(1).normal(1, 1e-3, 5000)
    flat[10] = 1.05      # flare
    flat[20] = 0.95      # deep dip: must survive
    keep = pp.clip_upper_outliers(flat, 4.0)
    assert not keep[10] and keep[20]


def test_binning_averages_and_reports_standard_error():
    time = np.arange(0, 1, 1 / 1440 * 2)                 # 2-minute cadence
    flux = np.tile([1.0, 3.0], len(time) // 2)
    bt, bf, be = pp.bin_light_curve(time, flux, 10)      # 5 points per bin
    assert np.allclose(bf[:3], [(1 + 3 + 1 + 3 + 1) / 5, (3 + 1 + 3 + 1 + 3) / 5, (1 + 3 + 1 + 3 + 1) / 5])
    assert np.all(np.isfinite(be)) and len(bt) == len(bf) == len(be)


def test_segments_split_at_gaps():
    time = np.array([0, 0.1, 0.2, 5.0, 5.1])
    assert list(pp.segment_ids(time, 0.5)) == [0, 0, 0, 1, 1]
