"""Compare two station calendars from a local CSV, without a server."""
import argparse
import csv
import json
import sys

from . import TARGETS, compare_months, read_data, read_samples


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="Local reference CSV or a field file with --field")
    parser.add_argument("station", type=int)
    parser.add_argument("other", type=int)
    parser.add_argument("indicator", choices=TARGETS)
    parser.add_argument("--field", action="store_true",
                        help="Read only id, date and the requested indicator, using all input years by default")
    parser.add_argument("--start", type=int)
    parser.add_argument("--end", type=int)
    args = parser.parse_args(argv)
    try:
        frame = read_samples(args.csv, args.indicator) if args.field else read_data(args.csv)
        if args.start is None:
            args.start = int(frame.date.dt.year.min()) if args.field else 2000
        if args.end is None:
            args.end = int(frame.date.dt.year.max()) if args.field else 2021
        if args.field and not 1900 <= args.start <= args.end <= 2099:
            parser.error("Choose ordered years within 1900–2099.")
    except (csv.Error, OSError, ValueError, OverflowError):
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
