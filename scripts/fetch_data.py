"""Download TESS SPOC light curves from MAST into the compact EXO-SCOPE cache.

    python scripts/fetch_data.py                       # WASP-18, sectors 2 and 3
    python scripts/fetch_data.py --tic 100100827 --sectors 2 3
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from exoscope import config, data  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tic", type=int, default=config.DEFAULT_TIC, help="TESS Input Catalog ID")
    parser.add_argument("--sectors", type=int, nargs="*", default=list(config.DEFAULT_SECTORS),
                        help="TESS sectors (omit the values to fetch every 2-minute sector)")
    args = parser.parse_args()

    print(f"Querying MAST for TIC {args.tic}, sectors {args.sectors or 'all'} ...")
    try:
        path = data.fetch_and_cache(args.tic, args.sectors)
    except (data.DataNotFoundError, ImportError) as exc:
        print(f"Error: {exc}")
        return 1
    except Exception as exc:  # network and MAST failures surface as many exception types
        print(f"Download failed: {exc}\nCheck your internet connection and try again.")
        return 1
    print(f"Saved {path} ({path.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
