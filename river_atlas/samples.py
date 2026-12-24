"""Local, single-indicator CSV input for station comparisons."""
import csv
import math
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

from .core import TARGETS


def read_samples(source, indicator):
    """Read one series without requiring the five unrelated indicator columns."""
    if indicator not in TARGETS:
        raise ValueError("Unknown indicator")
    path = Path(source)
    if not path.is_file() or path.stat().st_size > 2_000_000:
        raise ValueError("Choose a local CSV up to 2 MB")
    records, seen, stations = [], set(), set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        # A quoted heading may itself contain a separator or doubled quotes.
        first = re.sub(r'"[^"]*"', "", stream.readline())
        stream.seek(0)
        reader = csv.reader(stream, delimiter=";" if ";" in first else ",", strict=True)
        names = [s.strip() for s in next(reader, [])]
        if len(set(names)) != len(names) or not {"id", "date", indicator}.issubset(names):
            raise ValueError("Use unique columns including id, date and the selected indicator")
        for row in reader:
            if not row:
                continue
            if len(records) >= 10_000:
                raise ValueError("Limit the file to 10,000 samples")
            if len(row) != len(names):
                raise ValueError(f"Wrong number of columns on line {reader.line_num}")
            fields = dict(zip(names, (s.strip() for s in row)))
            try:
                if not re.fullmatch(r"[0-9]+", fields["id"]):
                    raise ValueError
                site = int(fields["id"])
                if not 0 < site <= 9007199254740991:
                    raise ValueError
                day = fields["date"]
                fmt = "%Y-%m-%d" if "-" in day else "%d.%m.%Y"
                date = datetime.strptime(day, fmt)
                if not 1900 <= date.year <= 2099 or date.strftime(fmt) != day:
                    raise ValueError
                raw = fields[indicator]
                value = None
                if raw:
                    if not re.fullmatch(r"[+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", raw):
                        raise ValueError
                    value = float(raw)
                    # A nonzero reading must never silently become a measured zero.
                    mantissa = raw.lower().partition("e")[0]
                    if not math.isfinite(value) or (value == 0 and re.search(r"[1-9]", mantissa)):
                        raise ValueError
            except ValueError:
                raise ValueError(f"Invalid station, date or reading on line {reader.line_num}") from None
            if (site, date) in seen:
                raise ValueError(f"Duplicate station and date on line {reader.line_num}")
            seen.add((site, date))
            stations.add(site)
            if len(stations) > 250:
                raise ValueError("Limit the file to 250 stations")
            records.append((site, date, value))
    if not records:
        raise ValueError("No sample rows")
    return pd.DataFrame(records, columns=["id", "date", indicator]).astype({indicator: float})
