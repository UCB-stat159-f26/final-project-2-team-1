"""Screen the frozen snapshots for months that look like reporting gaps.

- Dates and counts alone cannot prove BPD reported every event.
- ``screen_pass``: the month is inside the source's date span, has enough
  records, and has no run of more than 7 days without records.
- ``reporting_complete`` stays ``unknown`` without outside evidence.
- These are review flags; a real drop in activity must not be relabeled
  as a reporting gap.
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
    """Check that a snapshot has every column the project uses.

    - ``frame`` (DataFrame): snapshot from ``sources.load_snapshot``.
    - ``source`` (str): ``"stops"``, ``"collisions"`` or ``"calls"``.
    - Returns None.
    - Raises ``KeyError`` for an unknown source and ``ValueError`` listing
      every missing column.
    """
    missing = [column for column in REQUIRED_COLUMNS[source] if column not in frame.columns]
    if missing:
        raise ValueError(f"{source} snapshot is missing required columns: {missing}")


def parse_event_times(frame: pd.DataFrame, source: str) -> pd.Series:
    """Return each record's event time in Pacific local time (no time zone attached).

    - ``frame`` (DataFrame): snapshot with the source's required columns.
    - ``source`` (str):
      - ``"stops"``: joins ``StopDate`` (MM/DD/YYYY) and ``StopTime`` (HH:MM).
      - ``"collisions"``: joins ``Date`` and ``Time`` (already local).
      - ``"calls"``: converts ``CreateDatetime`` (has a UTC offset) to
        America/Los_Angeles.
    - Returns (Series): timestamps aligned to ``frame.index``; bad or missing
      values become ``NaT`` instead of raising.
    - Raises ``KeyError`` for an unknown source.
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
    """Flag study months whose record pattern looks like a gap.

    - ``times`` (Series): event times for one source; ``NaT`` is ignored, and
      records outside the window still set the source's date span.
    - ``start``, ``end`` (str): first and last study months, ``YYYY-MM``.
    - ``min_share`` (float): minimum share of the window's median monthly
      count needed to pass the volume check (default 0.5).
    - Returns (DataFrame), one row per month: ``month``, ``records`` (0 if
      none), ``share_of_median``, ``within_span``, ``screen_pass``,
      ``max_empty_days``, ``reporting_complete`` (``unknown``) and ``reason``.
    - Raises ``ValueError`` if ``min_share`` is not in (0, 1], there are no
      valid times, or the window is empty.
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

    observed = set(valid.dt.normalize())
    rows = []
    for month, records in counts.items():
        within = first_day <= month.start_time.normalize() and last_day >= month.end_time.normalize()
        share = records / median if median > 0 else 0.0
        days = pd.date_range(month.start_time.normalize(), month.end_time.normalize())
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
    """Check every source's columns and screen its study months.

    - ``start``, ``end`` (str): study window, ``YYYY-MM``, inclusive.
    - Returns (DataFrame): ``assess_monthly_coverage`` rows for all sources,
      plus ``source``, each source's first and last valid dates, and its
      count of records without a valid time.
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
    """Write the coverage audit CSV and print a summary per source."""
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
