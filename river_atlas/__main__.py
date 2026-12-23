"""Compare two stations from an offline CSV, writing one JSON result."""
import argparse
import csv
import json

from . import TARGETS, compare_months, read_samples


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("station", type=int)
    parser.add_argument("other", type=int)
    parser.add_argument("indicator", choices=TARGETS)
    parser.add_argument("--same-dates", action="store_true")
    parser.add_argument("--start", type=int)
    parser.add_argument("--end", type=int)
    args = parser.parse_args(argv)
    try:
        frame = read_samples(args.csv, args.indicator)
        years = frame.date.dt.year
        start = int(years.min()) if args.start is None else args.start
        end = int(years.max()) if args.end is None else args.end
        if not 1900 <= start <= end <= 2099:
            raise ValueError("Choose ordered years within 1900–2099")
        result = compare_months(frame, args.station, args.other, args.indicator,
                                start, end, same_dates=args.same_dates)
        print(json.dumps(result, allow_nan=False))
    except (OSError, csv.Error, UnicodeError):
        parser.error("Could not read the local CSV. Check permissions, quoting and UTF-8 encoding.")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
