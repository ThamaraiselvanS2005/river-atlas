"""Equal-month comparisons of historical samples."""
from operator import index

from .core import TARGETS


def _integer(value):
    """Normalize pandas and NumPy integer scalars before exporting JSON."""
    if isinstance(value, bool):
        raise ValueError("Station IDs and years must be integers")
    try:
        return index(value)
    except TypeError as exc:
        raise ValueError("Station IDs and years must be integers") from exc


def compare_months(frame, station, other, indicator, start=2000, end=2021, *, same_dates=False):
    """Average each site's observations within month before pairing by year-month."""
    if not isinstance(same_dates, bool):
        raise ValueError("same_dates must be True or False")
    station, other, start, end = map(_integer, (station, other, start, end))
    if station == other or start > end or indicator not in TARGETS:
        raise ValueError("Choose different stations, a supported indicator and ordered years")
    df = frame[frame.id.isin([station, other]) & frame.date.dt.year.between(start, end)]
    df = df.dropna(subset=[indicator])
    # Count distinct calendar days, even when the comparison uses whole months.
    days = df.date.dt.date
    shared = days[df.id == station].unique()
    shared = set(shared).intersection(days[df.id == other])
    if same_dates:
        both = days.isin(shared)
        df = df.loc[both]
        if df.empty:
            raise ValueError("No shared dates for this selection")
    groups = df.groupby([df.date.dt.to_period('M'), 'id'])[indicator]
    means = groups.mean().unstack().reindex(columns=[station, other]).dropna()
    if means.empty:
        raise ValueError("No shared months for this selection")
    counts = groups.size().unstack().loc[means.index]
    delta = means[station] - means[other]
    offset = delta.abs().idxmax()
    return {
        "station": station, "other": other, "indicator": indicator, "start": start, "end": end,
        "same_dates": bool(same_dates), "shared_dates": len(shared),
        "shared_months": len(delta),
        "readings": [int(counts[i].sum()) for i in [station, other]],
        "equal_month_means": [float(means[i].mean()) for i in [station, other]],
        "mean_difference": float(delta.mean()),
        "median_difference": float(delta.median()),
        "largest_absolute_gap_month": str(offset),
        "difference_that_month": float(delta.loc[offset]),
        "mean_without_that_month": float(delta.drop(offset).mean()) if len(delta)>1 else None,
    }


def station_matches(frame, station, indicator, start=2000, end=2021, *, rank="months"):
    """Count overlap among valid samples in an inclusive range, including zeroes."""
    station, start, end = map(_integer, (station, start, end))
    if indicator not in TARGETS or start > end or rank not in ("months", "dates"):
        raise ValueError("Choose a valid indicator, period and ranking")
    sites = set(map(int, frame.id.unique()))
    if station not in sites:
        raise KeyError("Unknown station")
    valid = frame.loc[frame.date.dt.year.between(start, end) & frame[indicator].notna()]
    dates = {int(i): set(group.date.dt.date) for i, group in valid.groupby("id")}
    own = dates.get(station, set())
    months = {(d.year, d.month) for d in own}
    matches = []
    for other in sites - {station}:
        days = dates.get(other, set())
        paired = own & days
        shared = months & {(d.year, d.month) for d in days}
        matches.append({
            "station": other,
            "shared_months": len(shared),
            "shared_dates": len(paired),
            "months_with_shared_dates": len({(d.year, d.month) for d in paired}),
        })
    matches.sort(key=lambda r: (-r["shared_" + rank], -r["shared_months"],
                                -r["shared_dates"], r["station"]))
    return matches
