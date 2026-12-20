import json

import numpy as np
import pandas as pd
import pytest

from exoscope import config, data, pipeline as pl
from exoscope.data import DataNotFoundError, InvalidDataError, Observation
from synthetic import SYNTHETIC_META, TRUTH, make_frame

HOT_JUPITER_LIKE = {**TRUTH, "period": 0.94145, "duration": 0.09, "depth": 0.0095, "t0": 1325.5}
FAST = pl.Settings(n_permutations=20, n_bootstrap=20)


# ---------------------------------------------------------------- data layer

def test_cache_round_trip(tmp_path):
    frame = make_frame()
    data.save_observation(999000001, frame, SYNTHETIC_META, tmp_path)
    obs = data.load_observation(999000001, tmp_path)
    assert len(obs.frame) == len(frame)
    assert np.allclose(obs.frame["time"], frame["time"])
    assert obs.meta["name"] == "SYNTHETIC-1"
    assert not obs.is_real                       # synthetic data must never be flagged as real
    assert data.list_cached_targets(tmp_path) == [999000001]


def test_real_origin_flag(tmp_path):
    meta = {**SYNTHETIC_META, "data_origin": config.REAL_DATA_ORIGIN}
    data.save_observation(1, make_frame(), meta, tmp_path)
    assert data.load_observation(1, tmp_path).is_real


def test_missing_target_gives_actionable_error(tmp_path):
    with pytest.raises(DataNotFoundError, match="fetch_data.py"):
        data.load_observation(42, tmp_path)
    assert data.list_cached_targets(tmp_path) == []


def test_frame_validation_errors():
    with pytest.raises(InvalidDataError, match="missing columns"):
        data.validate_frame(pd.DataFrame({"time": [1.0, 2.0]}))
    bad = make_frame().assign(time=np.nan)
    with pytest.raises(InvalidDataError, match="no valid timestamps"):
        data.validate_frame(bad)


def test_corrupt_cache_file_is_reported(tmp_path):
    (tmp_path / "TIC7.csv.gz").write_bytes(b"this is not gzip data")
    (tmp_path / "TIC7.json").write_text(json.dumps({}))
    with pytest.raises(InvalidDataError, match="unreadable"):
        data.load_observation(7, tmp_path)


def test_validate_frame_sorts_and_removes_duplicates():
    frame = make_frame().iloc[:100]
    messy = pd.concat([frame.iloc[::-1], frame.iloc[:5]])
    clean = data.validate_frame(messy)
    assert len(clean) == 100 and clean["time"].is_monotonic_increasing


def test_conversion_from_lightkurve_objects():
    lk = pytest.importorskip("lightkurve")
    import astropy.units as u
    from astropy.time import Time

    def sector_lc(sector, start):
        t = start + np.arange(50) * 2 / 1440
        lc = lk.LightCurve(time=Time(t, format="btjd", scale="tdb"), flux=np.ones(50) * u.electron / u.s,
                           flux_err=np.full(50, 0.1) * u.electron / u.s)
        lc["pdcsap_flux"] = lc.flux
        lc["pdcsap_flux_err"] = lc.flux_err
        lc["sap_flux"] = lc.flux * 1.01
        lc["sap_bkg"] = np.full(50, 5.0) * u.electron / u.s
        lc["quality"] = np.zeros(50, dtype=int)
        lc.meta.update({"SECTOR": sector, "OBJECT": "TIC 1", "CAMERA": 1, "CCD": 2, "TESSMAG": 9.0})
        return lc

    lcs = [sector_lc(2, 1325.0), sector_lc(3, 1352.0)]
    frame = data.frame_from_lightcurves(lcs)
    assert len(frame) == 100 and set(frame["sector"]) == {2, 3}
    assert np.allclose(frame["sap_flux"], 1.01) and np.allclose(frame["sap_bkg"], 5.0)
    meta = data.build_metadata(lcs, 1)
    assert [s["sector"] for s in meta["sectors"]] == [2, 3] and meta["tmag"] == 9.0
    assert meta["data_origin"] == config.REAL_DATA_ORIGIN


# ---------------------------------------------------------------- pipeline

@pytest.fixture(scope="module")
def result():
    frame = make_frame(noise=8e-4, n_days=52, truth=HOT_JUPITER_LIKE)
    return pl.run_analysis(Observation(999000001, frame, SYNTHETIC_META), FAST)


def test_pipeline_recovers_injected_transit(result):
    fit = result.fit
    assert fit.value("period") == pytest.approx(HOT_JUPITER_LIKE["period"], abs=5 * fit.parameters["period"].error)
    assert fit.depth_ppm == pytest.approx(1e6 * HOT_JUPITER_LIKE["depth"], rel=0.03)
    assert 24 * fit.value("duration") == pytest.approx(24 * HOT_JUPITER_LIKE["duration"], rel=0.05)
    assert result.ephemeris.period == pytest.approx(fit.value("period"), abs=5 * result.ephemeris.period_err)
    assert len(result.transit_times) > 40


def test_pipeline_validation_statistics(result):
    v = result.validation
    assert v["sde"] > 15 and v["fit_snr"] > 50 and v["delta_bic"] > 1000
    assert v["false_alarm_probability"] == pytest.approx(1 / 21)
    assert v["odd_even_sigma"] < 3
    assert abs(v["secondary_sigma"]) < 4
    assert result.reference is None               # synthetic target is not in the reference list


def test_pipeline_accounting_is_consistent(result):
    frame = make_frame(noise=8e-4, n_days=52, truth=HOT_JUPITER_LIKE)
    assert result.quality["cadences"].sum() == len(frame)
    assert result.quality["kept"].sum() == len(result.good)
    assert result.final["keep"].all() and len(result.final) <= len(result.good)
    assert np.all(np.isfinite(result.good["flat"]))


def test_detrending_comparison_shows_masking_benefit(result):
    table = result.detrend_comparison.set_index(["method", "transits_masked"])
    truth_ppm = 1e6 * HOT_JUPITER_LIKE["depth"]
    assert table.loc[("Savitzky-Golay", True), "depth_ppm"] == pytest.approx(truth_ppm, rel=0.03)
    assert table.loc[("Savitzky-Golay", False), "depth_ppm"] < table.loc[("Savitzky-Golay", True), "depth_ppm"]
    assert table["scatter_ppm"].iloc[0] > 2 * table.loc[("running median", True), "scatter_ppm"]


def test_known_system_cross_match(result):
    match = pl._cross_match(config.DEFAULT_TIC, result.fit)
    assert match["name"] == "WASP-18 b" and match["matches"]
    assert abs(match["fractional_difference"]) < 1e-4


def test_pipeline_on_white_noise_reports_no_significant_signal():
    frame = make_frame(noise=8e-4, n_days=52, variability=0.0, truth={**HOT_JUPITER_LIKE, "depth": 0.0})
    res = pl.run_analysis(Observation(999000001, frame, SYNTHETIC_META), FAST)
    assert res.validation["sde"] < 9
    assert res.validation["false_alarm_probability"] > 1 / 21     # not the minimum attainable value


def test_pipeline_rejects_unusable_data():
    frame = make_frame().assign(quality=128)
    with pytest.raises(InvalidDataError, match="usable cadences"):
        pl.run_analysis(Observation(1, frame, SYNTHETIC_META), FAST)
    with pytest.raises(InvalidDataError, match="not available"):
        pl.run_analysis(Observation(1, make_frame(), SYNTHETIC_META), pl.Settings(flux_column="nope"))
