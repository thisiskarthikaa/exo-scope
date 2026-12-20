"""Download, cache and load TESS light curves.

The app only reads the compact cache written here (a few MB per target). The large
FITS files stay in Lightkurve's own cache outside the repository.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

REQUIRED_COLUMNS = ("time", "sector", "sap_flux", "pdcsap_flux", "pdcsap_flux_err", "quality")
FRAME_COLUMNS = REQUIRED_COLUMNS + ("sap_bkg",)


class DataNotFoundError(FileNotFoundError):
    """No cached observation exists for the requested target."""


class InvalidDataError(ValueError):
    """The data is present but cannot be analysed."""


@dataclass(frozen=True)
class Observation:
    tic: int
    frame: pd.DataFrame
    meta: dict

    @property
    def is_real(self) -> bool:
        return self.meta.get("data_origin") == config.REAL_DATA_ORIGIN

    @property
    def name(self) -> str:
        return self.meta.get("name") or f"TIC {self.tic}"


def _paths(tic: int, data_dir: Path | None = None) -> tuple[Path, Path]:
    folder = Path(data_dir) if data_dir else config.DATA_DIR
    return folder / f"TIC{tic}.csv.gz", folder / f"TIC{tic}.json"


def list_cached_targets(data_dir: Path | None = None) -> list[int]:
    folder = Path(data_dir) if data_dir else config.DATA_DIR
    tics = []
    for path in folder.glob("TIC*.csv.gz"):
        digits = path.name[3:].split(".")[0]
        if digits.isdigit() and path.with_name(f"TIC{digits}.json").exists():
            tics.append(int(digits))
    return sorted(tics)


def validate_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Check required columns, drop unusable timestamps and return a time-sorted copy."""
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise InvalidDataError(f"Light curve is missing columns: {', '.join(missing)}")
    frame = frame.copy()
    if "sap_bkg" not in frame:
        frame["sap_bkg"] = np.nan
    frame = frame[np.isfinite(frame["time"])]
    frame = frame.drop_duplicates(subset=["time", "sector"]).sort_values("time")
    if frame.empty:
        raise InvalidDataError("Light curve contains no valid timestamps.")
    frame["quality"] = frame["quality"].fillna(0).astype(np.int64)
    frame["sector"] = frame["sector"].astype(int)
    return frame.reset_index(drop=True)[list(FRAME_COLUMNS)]


def save_observation(tic: int, frame: pd.DataFrame, meta: dict, data_dir: Path | None = None) -> Path:
    csv_path, json_path = _paths(tic, data_dir)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    validate_frame(frame).to_csv(csv_path, index=False, float_format="%.9g", compression="gzip")
    json_path.write_text(json.dumps(meta, indent=2, default=str))
    return csv_path


def load_observation(tic: int, data_dir: Path | None = None) -> Observation:
    csv_path, json_path = _paths(tic, data_dir)
    if not csv_path.exists() or not json_path.exists():
        raise DataNotFoundError(
            f"No cached data for TIC {tic}. Run: python scripts/fetch_data.py --tic {tic}"
        )
    try:
        frame = validate_frame(pd.read_csv(csv_path))
        meta = json.loads(json_path.read_text())
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        if isinstance(exc, InvalidDataError):
            raise
        raise InvalidDataError(f"Cached data for TIC {tic} is unreadable: {exc}") from exc
    return Observation(tic=tic, frame=frame, meta=meta)


# --- conversion from Lightkurve objects -------------------------------------------------

def _column(lc, *names: str, default=np.nan) -> np.ndarray:
    for name in names:
        if name in lc.colnames:
            values = getattr(lc[name], "value", lc[name])
            return np.ma.filled(np.ma.asarray(values, dtype=float), default)
    return np.full(len(lc), default, dtype=float)


def frame_from_lightcurves(lightcurves) -> pd.DataFrame:
    """Stack per-sector Lightkurve light curves into one table (all cadences, unmasked)."""
    parts = []
    for lc in lightcurves:
        parts.append(pd.DataFrame({
            "time": np.asarray(lc.time.value, dtype=float),
            "sector": int(lc.meta["SECTOR"]),
            "sap_flux": _column(lc, "sap_flux"),
            "pdcsap_flux": _column(lc, "pdcsap_flux", "flux"),
            "pdcsap_flux_err": _column(lc, "pdcsap_flux_err", "flux_err"),
            "sap_bkg": _column(lc, "sap_bkg"),
            "quality": _column(lc, "quality", default=0).astype(np.int64),
        }))
    if not parts:
        raise InvalidDataError("No light curves were supplied.")
    return validate_frame(pd.concat(parts, ignore_index=True))


def build_metadata(lightcurves, tic: int) -> dict:
    first = lightcurves[0].meta
    sectors = []
    for lc in lightcurves:
        m = lc.meta
        sectors.append({
            "sector": int(m["SECTOR"]),
            "camera": m.get("CAMERA"),
            "ccd": m.get("CCD"),
            "cadences": len(lc),
            "crowdsap": m.get("CROWDSAP"),
            "flfrcsap": m.get("FLFRCSAP"),
            "cdpp_1hr_ppm": m.get("CDPP1_0"),
        })
    return {
        "tic": tic,
        "name": first.get("OBJECT"),
        "ra_deg": first.get("RA_OBJ"),
        "dec_deg": first.get("DEC_OBJ"),
        "tmag": first.get("TESSMAG"),
        "teff_k": first.get("TEFF"),
        "logg": first.get("LOGG"),
        "radius_rsun": first.get("RADIUS"),
        "sectors": sectors,
        "exposure_s": 120,
        "data_origin": config.REAL_DATA_ORIGIN,
        "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def fetch_and_cache(tic: int, sectors=None, data_dir: Path | None = None) -> Path:
    """Download SPOC 2-minute light curves from MAST and write the compact cache."""
    try:
        import lightkurve as lk
    except ImportError as exc:
        raise ImportError("Fetching needs Lightkurve: pip install -r requirements-fetch.txt") from exc

    query = {"mission": "TESS", "author": "SPOC", "exptime": 120}
    if sectors:
        query["sector"] = list(sectors)
    found = lk.search_lightcurve(f"TIC {tic}", **query)
    if len(found) == 0:
        raise DataNotFoundError(f"MAST returned no SPOC 2-minute light curves for TIC {tic}.")
    collection = found.download_all(quality_bitmask="none")
    if collection is None or len(collection) == 0:
        raise DataNotFoundError(f"Download failed for TIC {tic}.")
    lightcurves = list(collection)
    meta = build_metadata(lightcurves, tic)
    meta["lightkurve_version"] = lk.__version__
    return save_observation(tic, frame_from_lightcurves(lightcurves), meta, data_dir)
