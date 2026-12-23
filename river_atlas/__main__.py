"""Compare two station calendars from a local CSV, without a server."""
import argparse
import json
import sys

from . import TARGETS, compare_months, read_data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="Path to the original-format semicolon-separated CSV")
    parser.add_argument("station", type=int)
    parser.add_argument("other", type=int)
    parser.add_argument("indicator", choices=TARGETS)
    parser.add_argument("--start", type=int, default=2000)
    parser.add_argument("--end", type=int, default=2021)
    args = parser.parse_args(argv)
    try:
        frame = read_data(args.csv)
    except (OSError, ValueError, OverflowError):
        parser.error("Check CSV access, columns, dates, unique station days and numeric values.")
    try:
        pair = (frame, args.station, args.other, args.indicator, args.start, args.end)
        monthly = compare_months(*pair)
        exact = compare_months(*pair, same_dates=True) if monthly["shared_dates"] else None
        report = {"shared_months": monthly, "same_dates": exact}
        print(json.dumps(report, indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
