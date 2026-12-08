"""Screen frozen snapshots for apparent gaps, without asserting completeness.

Observed dates and counts cannot establish that BPD reported every event.
``screen_pass`` means the month lies inside the observed span, exceeds the
volume screen, and has no run of more than seven days without observations.
``reporting_complete`` remains unknown pending independent source evidence.
These are review flags; genuine declines must not be relabeled reporting gaps.
"""

from __future__ import annotations

import pandas as pd

from berkeley_traffic.sources import REPO_ROOT, load_snapshot

STUDY_START = "2024-01"
STUDY_END = "2025-12"
LOCAL_TZ = "America/Los_Angeles"
COVERAGE_AUDIT_PATH = REPO_ROOT / "outputs" / "audits" / "source_monthly_coverage.csv"

REQUIRED_COLUMNS: dict[str, list[str]] = {
    "stops": [
        "LEA_Record_ID", "PersonNum", "StopDate", "StopTime", "TypeOfStopDesc",
        "LocationType", "Latitude", "Longitude", "BlockNumber", "StreetName",
        "CrossStreet1", "CrossStreet2", "City",
    ],
    "collisions": ["ObjectId", "DateTime", "Date", "Time", "Accident_Location", "geometry"],
    "calls": [
        "Incident Number", "CreateDatetime", "Call Type", "Source",
        "Block Address", "NonBerkeley Address",
    ],
}


def validate_schema(frame: pd.DataFrame, source: str) -> None:
    """Check that a snapshot contains every column the project relies on.

    Parameters
    ----------
    frame : pandas.DataFrame
        Snapshot as returned by :func:`berkeley_traffic.sources.load_snapshot`.
    source : str
        Source key (``"stops"``, ``"collisions"``, or ``"calls"``).

    Returns
    -------
    None

    Raises
    ------
    KeyError
        If ``source`` has no registered schema.
    ValueError
        If any required column is missing; the message lists them all.
    """
    missing = [column for column in REQUIRED_COLUMNS[source] if column not in frame.columns]
    if missing:
        raise ValueError(f"{source} snapshot is missing required columns: {missing}")


def parse_event_times(frame: pd.DataFrame, source: str) -> pd.Series:
    """Return each record's event time as a naive Pacific local timestamp.

    Parameters
    ----------
    frame : pandas.DataFrame
        Snapshot with the source's required columns.
    source : str
        ``"stops"`` combines ``StopDate`` (MM/DD/YYYY) and ``StopTime``
        (HH:MM); ``"collisions"`` combines ``Date`` and ``Time``, which are
        already local; ``"calls"`` converts ``CreateDatetime`` (with UTC
        offset) to America/Los_Angeles.

    Returns
    -------
    pandas.Series
        ``datetime64[ns]`` values aligned to ``frame.index``; unparseable or
        missing values become ``NaT`` rather than raising.

    Raises
    ------
    KeyError
        If ``source`` is not recognized.
    """
    if source == "stops":
        text = frame["StopDate"].fillna("") + " " + frame["StopTime"].fillna("")
        return pd.to_datetime(text.str.strip(), format="%m/%d/%Y %H:%M", errors="coerce")
    if source == "collisions":
        date = pd.to_datetime(frame["Date"], errors="coerce").dt.strftime("%Y-%m-%d")
        text = date.fillna("") + " " + frame["Time"].fillna("").astype(str)
        return pd.to_datetime(text.str.strip(), format="%Y-%m-%d %H:%M:%S", errors="coerce")
    if source == "calls":
        instant = pd.to_datetime(frame["CreateDatetime"], utc=True, errors="coerce", format="ISO8601")
        return instant.dt.tz_convert(LOCAL_TZ).dt.tz_localize(None)
    raise KeyError(source)


def assess_monthly_coverage(
    times: pd.Series,
    start: str = STUDY_START,
    end: str = STUDY_END,
    min_share: float = 0.5,
) -> pd.DataFrame:
    """Screen monthly record patterns for apparent gaps.

    Parameters
    ----------
    times : pandas.Series
        Event timestamps for every record of one source (``NaT`` allowed and
        ignored). Records outside the window still define the source's span.
    start, end : str
        First and last study months, ``YYYY-MM``, inclusive.
    min_share : float, optional
        Minimum ratio of a month's records to the window's median monthly
        count for the month to pass the volume screen.

    Returns
    -------
    pandas.DataFrame
        One row per study month with columns ``month`` (``YYYY-MM``),
        ``records`` (int; 0 when no records), ``share_of_median`` (float),
        ``within_span`` (bool), ``screen_pass`` (bool), ``max_empty_days``
        (int), ``reporting_complete`` (unknown), and a screening reason.

    Raises
    ------
    ValueError
        If ``times`` has no valid timestamps or ``start`` is after ``end``.
    """
    if not 0 < min_share <= 1:
        raise ValueError("min_share must be in (0, 1].")
    valid = times.dropna()
    if valid.empty:
        raise ValueError("No valid timestamps; coverage cannot be assessed.")
    months = pd.period_range(start, end, freq="M")
    if len(months) == 0:
        raise ValueError(f"Empty study window {start} to {end}.")
    counts = valid.dt.to_period("M").value_counts().reindex(months, fill_value=0)
    median = float(counts.median())
    first_day, last_day = valid.min().normalize(), valid.max().normalize()

    rows = []
    for month, records in counts.items():
        within = first_day <= month.start_time.normalize() and last_day >= month.end_time.normalize()
        share = records / median if median > 0 else 0.0
        days = pd.date_range(month.start_time.normalize(), month.end_time.normalize())
        observed = set(valid.dt.normalize())
        longest = current = 0
        for day in days:
            current = 0 if day in observed else current + 1
            longest = max(longest, current)
        reasons = []
        if longest > 7:
            reasons.append("more than 7 consecutive days without records; review required")
        if not within:
            reasons.append("outside or at edge of source date span")
        if share < min_share:
            reasons.append(f"records below {min_share:.0%} of window median")
        rows.append(
            {
                "month": str(month),
                "records": int(records),
                "share_of_median": round(share, 3),
                "within_span": bool(within),
                "screen_pass": not reasons,
                "max_empty_days": longest,
                "reporting_complete": "unknown",
                "reason": "; ".join(reasons),
            }
        )
    return pd.DataFrame(rows)


def build_coverage_audit(start: str = STUDY_START, end: str = STUDY_END) -> pd.DataFrame:
    """Validate each frozen source's schema and assess its monthly coverage.

    Parameters
    ----------
    start, end : str
        Study window, ``YYYY-MM``, inclusive.

    Returns
    -------
    pandas.DataFrame
        Rows of :func:`assess_monthly_coverage` for every source, with a
        leading ``source`` column plus the source's first and last valid
        event dates and its count of records without a valid time.
    """
    tables = []
    for source in ("stops", "collisions", "calls"):
        frame = load_snapshot(source)
        validate_schema(frame, source)
        times = parse_event_times(frame, source)
        table = assess_monthly_coverage(times, start, end)
        table.insert(0, "source", source)
        table["source_first_date"] = times.min().date().isoformat()
        table["source_last_date"] = times.max().date().isoformat()
        table["source_invalid_times"] = int(times.isna().sum())
        tables.append(table)
    return pd.concat(tables, ignore_index=True)


def main() -> int:
    """Write the coverage audit and print a per-source summary."""
    audit = build_coverage_audit()
    COVERAGE_AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    audit.to_csv(COVERAGE_AUDIT_PATH, index=False)
    summary = audit.groupby("source").agg(
        screen_pass_months=("screen_pass", "sum"),
        months=("month", "size"),
        min_records=("records", "min"),
        first=("source_first_date", "first"),
        last=("source_last_date", "first"),
        invalid_times=("source_invalid_times", "first"),
    )
    print(summary.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
