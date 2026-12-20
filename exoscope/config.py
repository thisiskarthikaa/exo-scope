"""Paths, defaults and the small reference list used for catalogue cross-matching."""
import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
# Override with EXOSCOPE_DATA_DIR (used by the test-suite to point at synthetic fixtures).
DATA_DIR = Path(os.environ.get("EXOSCOPE_DATA_DIR", PROJECT_ROOT / "data" / "cache"))

DEFAULT_TIC = 100100827          # WASP-18
DEFAULT_SECTORS = (2, 3)         # 2-minute SPOC cadence, first TESS observations of the target

REAL_DATA_ORIGIN = "NASA TESS SPOC light curves (MAST)"
TESS_DEFAULT_BITMASK = 175       # same default as Lightkurve: bits 1, 2, 4, 8, 32, 128


@dataclass(frozen=True)
class KnownSystem:
    name: str
    status: str
    period_days: float
    reference: str


# Used only to label a detected signal. It is never used to tune the analysis.
KNOWN_SYSTEMS = {
    DEFAULT_TIC: KnownSystem(
        name="WASP-18 b",
        status="confirmed planet",
        period_days=0.94145,
        reference="Hellier et al. 2009, Nature 460, 1098",
    ),
}
