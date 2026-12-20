import numpy as np
import pytest

from exoscope import interpret, pipeline as pl, plots
from exoscope.data import Observation
from synthetic import SYNTHETIC_META, TRUTH, make_frame

PARAMS = {**TRUTH, "period": 0.94145, "duration": 0.09, "depth": 0.0095, "t0": 1325.5}
# 60 shuffles can reach a false-alarm probability of 1/61 = 0.016, below the 0.02 detection threshold.
FAST = pl.Settings(n_permutations=60, n_bootstrap=20)


@pytest.fixture(scope="module")
def detected():
    return pl.run_analysis(Observation(999000001, make_frame(noise=8e-4, n_days=52, truth=PARAMS), SYNTHETIC_META), FAST)


@pytest.fixture(scope="module")
def undetected():
    frame = make_frame(noise=8e-4, n_days=52, variability=0.0, truth={**PARAMS, "depth": 0.0})
    return pl.run_analysis(Observation(999000001, frame, SYNTHETIC_META), FAST)


def test_detected_signal_is_called_a_candidate_not_a_planet(detected):
    verdict = interpret.classify(detected)
    assert verdict.detected and "Periodic transit-like signal" in verdict.headline
    assert verdict.status == "Unvetted candidate signal"
    assert any("not in the built-in reference list" in p for p in verdict.points)
    assert not any("confirmed" in p for p in verdict.points)


def test_known_system_is_attributed_to_the_literature(detected):
    from dataclasses import replace
    from exoscope import config
    known = replace(detected, tic=config.DEFAULT_TIC, reference=pl._cross_match(config.DEFAULT_TIC, detected.fit))
    verdict = interpret.classify(known)
    assert "confirmed planet" in verdict.status
    assert any("rests on that published work" in p for p in verdict.points)


def test_undetected_signal_is_not_reported_as_a_detection(undetected):
    verdict = interpret.classify(undetected)
    assert not verdict.detected and verdict.headline == "No statistically significant transit-like signal"
    assert verdict.status == "No detection"


def test_odd_even_mismatch_is_flagged(detected):
    v = {**detected.validation, "odd_even_sigma": 8.0}
    from dataclasses import replace
    verdict = interpret.classify(replace(detected, validation=v))
    assert any("warning sign for an eclipsing" in p for p in verdict.points)


def test_folded_plot_contains_the_computed_fit(detected):
    fig = plots.phase_folded(detected, hours=6)
    model = next(t for t in fig.data if t.name == "Trapezoid fit")
    assert np.min(model.y) == pytest.approx(1 - detected.fit.value("depth"), abs=1e-9)
    assert model.x.min() == pytest.approx(-6) and model.x.max() == pytest.approx(6)
    cadences = next(t for t in fig.data if t.name == "2-minute cadences")
    assert len(cadences.x) > 1000 and np.all(np.abs(cadences.x) <= 6)


def test_periodogram_and_oc_plots_use_pipeline_arrays(detected):
    pg = plots.periodogram(detected).data[0]
    assert np.array_equal(pg.x, detected.bls.periods) and np.array_equal(pg.y, detected.bls.power)
    oc = plots.observed_minus_calculated(detected).data[0]
    assert len(oc.x) == len(detected.transit_times)
    assert np.abs(np.asarray(oc.y)).max() < 30        # minutes; synthetic transits have no timing offsets


def test_all_figures_build(detected):
    for fig in (plots.coverage(detected.good.assign(pdcsap_flux=detected.good["flux"]), 175),
                plots.flag_bars(detected.flags), plots.flux_with_trend(detected, 1), plots.flattened(detected, 1),
                plots.detrend_comparison(detected), plots.transit_gallery(detected),
                plots.permutation_histogram(detected), plots.odd_even(detected)):
        assert len(fig.data) > 0


def test_summary_dict_is_serialisable_and_complete(detected):
    import json
    out = json.loads(json.dumps(pl.summary_dict(detected), default=float))
    assert out["target"]["data_origin"].startswith("SYNTHETIC")
    assert {"fit", "derived", "bls", "validation", "ephemeris"} <= out.keys()
    assert out["fit"]["period"]["value"] == pytest.approx(detected.fit.value("period"))
