"""Run every page through Streamlit's AppTest against a SYNTHETIC cache (never real observations)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from exoscope import config, data
from synthetic import SYNTHETIC_META, TRUTH, make_frame

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["views/home.py", "views/explorer.py", "views/lightcurve.py", "views/detection.py",
         "views/results.py", "views/methodology.py", "views/about.py"]


@pytest.fixture(scope="module")
def synthetic_cache(tmp_path_factory):
    folder = tmp_path_factory.mktemp("synthetic_cache")
    frame = make_frame(noise=8e-4, n_days=52,
                       truth={**TRUTH, "period": 0.94145, "duration": 0.09, "depth": 0.0095, "t0": 1325.5})
    data.save_observation(999000001, frame, SYNTHETIC_META, folder)
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", folder)
    yield folder
    patch.undo()


def run_page(page):
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=300).run().switch_page(page).run()


@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders_without_exceptions(synthetic_cache, page):
    at = run_page(page)
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.title) >= 1 or page == "views/home.py"


def test_synthetic_data_is_loudly_labelled_as_not_real(synthetic_cache):
    for page in ("views/home.py", "views/results.py"):
        text = " ".join(m.value for m in run_page(page).markdown)
        assert "Not real observations" in text


def test_results_page_shows_computed_values(synthetic_cache):
    at = run_page("views/results.py")
    text = " ".join(m.value for m in at.markdown)
    assert "0.94" in text and "ppm" in text           # period and depth rendered from the fit
    assert "Periodic transit-like signal" in text


def test_lightcurve_interactive_controls_work(synthetic_cache):
    at = run_page("views/lightcurve.py")
    at.slider[0].set_value(0.5).run()
    at.checkbox[0].uncheck().run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.metric) == 2


def test_missing_cache_shows_setup_instructions(tmp_path):
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", tmp_path)
    try:
        at = run_page("views/results.py")
        text = " ".join(m.value for m in at.markdown)
        assert "No observations downloaded yet" in text and not at.exception
        assert at.code[0].value.strip().endswith("python scripts/fetch_data.py")
    finally:
        patch.undo()


def test_corrupt_data_shows_error_not_traceback(tmp_path):
    (tmp_path / "TIC5.csv.gz").write_bytes(b"garbage")
    (tmp_path / "TIC5.json").write_text("{}")
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", tmp_path)
    try:
        at = run_page("views/results.py")
        assert not at.exception and len(at.error) == 1
        assert "cannot be analysed" in at.error[0].value
    finally:
        patch.undo()
