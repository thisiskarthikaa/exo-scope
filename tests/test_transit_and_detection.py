import numpy as np
import pandas as pd
import pytest
from astropy.timeseries import BoxLeastSquares

from exoscope import detection, preprocessing as pp, transit_model as tm
from synthetic import TRUTH, make_light_curve


def test_trapezoid_area_matches_analytic_value():
    # Area of the dip = depth * (T14 - T12) for a trapezoid with ingress T12.
    t = np.linspace(-0.5, 0.5, 2_000_001)
    depth, T14, f = 0.01, 0.2, 0.4
    dip = 1 - tm.trapezoid_model(t, 0.0, 10.0, depth, T14, f)
    T12 = f * T14 / 2
    area = np.sum(dip) * (t[1] - t[0])
    assert area == pytest.approx(depth * (T14 - T12), rel=1e-4)


def test_trapezoid_geometry():
    model = tm.trapezoid_model(np.array([0.0, 0.04, 0.09, 0.12]), 0.0, 5.0, 0.01, 0.2, 0.5)
    # half = 0.1, ingress = 0.05 -> flat below 0.05, ramp to 0.1
    assert model[0] == pytest.approx(0.99) and model[1] == pytest.approx(0.99)
    assert model[2] == pytest.approx(1 - 0.01 * 0.01 / 0.05)
    assert model[3] == 1.0


def test_phase_offset_matches_astropy_fold():
    from astropy.time import Time
    from astropy.timeseries import TimeSeries
    t = np.linspace(1325, 1360, 500)
    ts = TimeSeries(time=Time(t, format="jd"), data={"x": np.zeros_like(t)})
    folded = ts.fold(period=2.5 * __import__("astropy.units", fromlist=["d"]).d,
                     epoch_time=Time(1327.31, format="jd"))
    ours = tm.phase_offset(t, 2.5, 1327.31)
    assert np.allclose(np.sort(ours), np.sort(folded.time.to_value("d")), atol=1e-9)


def test_bls_recovers_injected_period_and_depth():
    time, flux = make_light_curve(noise=5e-4, variability=0.0)
    bt, bf, be = pp.bin_light_curve(time, flux, 10)
    result = detection.run_bls(bt, bf, be, 0.5, 15)
    assert result.period == pytest.approx(TRUTH["period"], rel=2e-3)
    assert result.depth == pytest.approx(TRUTH["depth"], rel=0.15)
    assert result.sde > 10
    assert (result.t0 - TRUTH["t0"] + 0.5 * TRUTH["period"]) % TRUTH["period"] - 0.5 * TRUTH["period"] \
        == pytest.approx(0, abs=0.02)


def test_bls_wrapper_agrees_with_astropy_directly():
    time, flux = make_light_curve(noise=5e-4, variability=0.0)
    bt, bf, be = pp.bin_light_curve(time, flux, 10)
    ours = detection.run_bls(bt, bf, be, 0.5, 15)
    direct = BoxLeastSquares(bt, bf, dy=be).power(ours.periods, detection.DURATION_GRID_DAYS[detection.DURATION_GRID_DAYS < 0.25],
                                                  objective="likelihood", oversample=3)
    assert ours.period == pytest.approx(direct.period[np.argmax(direct.power)])


def test_no_signal_gives_low_sde_and_high_false_alarm_probability():
    time, flux = make_light_curve(noise=5e-4, variability=0.0, truth={**TRUTH, "depth": 0.0})
    bt, bf, be = pp.bin_light_curve(time, flux, 10)
    result = detection.run_bls(bt, bf, be, 0.5, 15)
    fap, _, null = detection.permutation_false_alarm(bt, bf, be, result.periods[::10], n_trials=20, seed=3)
    assert result.sde < 9
    assert fap > 0.05
    assert len(null) == 20


def test_permutation_test_flags_real_signal():
    time, flux = make_light_curve(noise=5e-4, variability=0.0)
    bt, bf, be = pp.bin_light_curve(time, flux, 10)
    result = detection.run_bls(bt, bf, be, 0.5, 15)
    fap, observed, null = detection.permutation_false_alarm(bt, bf, be, result.periods[::10], n_trials=20)
    assert fap == pytest.approx(1 / 21) and observed > null.max()


def test_top_peaks_label_aliases():
    time, flux = make_light_curve(noise=5e-4, variability=0.0)
    bt, bf, be = pp.bin_light_curve(time, flux, 10)
    peaks = detection.top_peaks(detection.run_bls(bt, bf, be, 0.5, 15))
    assert peaks[0]["relation"] == "best peak"
    assert any(p["relation"].startswith("alias") for p in peaks[1:])


def test_bls_rejects_too_short_baseline():
    t = np.linspace(0, 0.8, 300)
    with pytest.raises(ValueError):
        detection.run_bls(t, np.ones_like(t), np.full_like(t, 1e-3), 0.5, 15)


def fit_synthetic(**kwargs):
    time, flux = make_light_curve(noise=5e-4, variability=0.0, **kwargs)
    return time, flux, tm.fit_transit(time, flux, 2.501, TRUTH["t0"] + 0.01, 0.10, 0.003, n_bootstrap=30, seed=5)


def test_fit_recovers_injected_parameters_within_errors():
    _, _, fit = fit_synthetic()
    truth = {"period": TRUTH["period"], "depth": TRUTH["depth"], "duration": TRUTH["duration"],
             "ingress_fraction": TRUTH["ingress_fraction"]}
    for name, expected in truth.items():
        p = fit.parameters[name]
        assert abs(p.value - expected) < 3 * max(p.error, p.bootstrap_error), name
    assert fit.depth_snr > 20 and fit.delta_bic > 100
    assert fit.reduced_chi2 == pytest.approx(1.0, abs=0.15)
    assert fit.n_bootstrap_used >= 25


def test_covariance_and_bootstrap_errors_agree():
    _, _, fit = fit_synthetic()
    for name in ("depth", "duration", "period"):
        p = fit.parameters[name]
        assert p.bootstrap_error / p.error == pytest.approx(1.0, abs=0.5), name


def test_fit_rejects_data_without_transit_coverage():
    t = np.linspace(0, 3, 40)
    with pytest.raises(ValueError):
        tm.fit_transit(t, np.ones(40), 2.5, 1.0, 0.1, 0.01)


def test_transit_times_and_ephemeris_recover_period():
    time, flux, fit = fit_synthetic()
    times = tm.measure_transit_times(time, flux, fit)
    assert len(times) >= 12
    eph = tm.fit_linear_ephemeris(times)
    assert abs(eph.period - TRUTH["period"]) < 3 * eph.period_err
    reference = np.polyfit(times["epoch"], times["t_mid"], 1)[0]     # unweighted cross-check
    assert eph.period == pytest.approx(reference, abs=5 * eph.period_err)
    assert 0.3 < eph.reduced_chi2 < 3


def test_linear_ephemeris_exact_on_noiseless_times():
    epochs = np.arange(10)
    times = pd.DataFrame({"epoch": epochs, "t_mid": 100 + 1.234 * epochs, "t_err": 1e-4})
    eph = tm.fit_linear_ephemeris(times)
    assert eph.period == pytest.approx(1.234, abs=1e-12) and eph.t0 == pytest.approx(100, abs=1e-9)
    with pytest.raises(ValueError):
        tm.fit_linear_ephemeris(times.head(2))


def test_odd_even_test_distinguishes_equal_from_unequal_depths():
    _, _, fit_eq = fit_synthetic()
    time, flux = make_light_curve(noise=5e-4, variability=0.0)
    odd, odd_err = tm.scaled_depth(time, flux, fit_eq, epoch_parity=1)
    even, even_err = tm.scaled_depth(time, flux, fit_eq, epoch_parity=0)
    assert abs(odd - even) / np.hypot(odd_err, even_err) < 3

    time, flux = make_light_curve(noise=5e-4, variability=0.0, odd_even_ratio=0.6)
    odd, odd_err = tm.scaled_depth(time, flux, fit_eq, epoch_parity=1)
    even, even_err = tm.scaled_depth(time, flux, fit_eq, epoch_parity=0)
    assert abs(odd - even) / np.hypot(odd_err, even_err) > 10


def test_secondary_eclipse_depth_is_zero_when_absent_and_recovered_when_injected():
    time, flux, fit = fit_synthetic()
    depth, err = tm.scaled_depth(time, flux, fit, phase_shift=0.5)
    assert abs(depth) < 4 * err
    shifted = flux - 0.0006 * (1 - tm.trapezoid_model(time, TRUTH["t0"] + 1.25, 2.5, 1.0, 0.11, 0.25))
    depth, err = tm.scaled_depth(time, shifted, fit, phase_shift=0.5)
    assert depth == pytest.approx(0.0006, abs=4 * err)
