"""Tests for coverage.py.

- Required-column checks.
- Time parsing, including UTC offsets and bad dates.
- Monthly screen: missing, partial, out-of-range, low-volume and
  half-empty months fail; passing never claims complete reporting.
- The committed snapshots pass for all 24 study months.
"""

import pandas as pd
import pytest

from berkeley_traffic import coverage


def _daily(start, end):
    return pd.Series(pd.date_range(start, end, freq="D"))


def test_validate_schema_lists_all_missing_columns():
    frame = pd.DataFrame({"Incident Number": ["1"]})
    with pytest.raises(ValueError, match="CreateDatetime.*Block Address"):
        coverage.validate_schema(frame, "calls")


def test_validate_schema_accepts_complete_frame():
    frame = pd.DataFrame(columns=coverage.REQUIRED_COLUMNS["stops"])
    coverage.validate_schema(frame, "stops")


def test_parse_stop_times_marks_bad_dates_missing():
    frame = pd.DataFrame({"StopDate": ["01/31/2024", "13/45/2024", None], "StopTime": ["23:59", "10:00", "10:00"]})
    times = coverage.parse_event_times(frame, "stops")
    assert times.iloc[0] == pd.Timestamp("2024-01-31 23:59")
    assert times.iloc[1:].isna().all()


def test_parse_call_times_converts_offsets_to_pacific():
    frame = pd.DataFrame({"CreateDatetime": ["2024-07-01 00:30:00-07:00", "2024-07-01 08:30:00+00:00", None]})
    times = coverage.parse_event_times(frame, "calls")
    assert times.iloc[0] == pd.Timestamp("2024-07-01 00:30")
    # 08:30 UTC = 01:30 Pacific (daylight time).
    assert times.iloc[1] == pd.Timestamp("2024-07-01 01:30")
    assert pd.isna(times.iloc[2])


def test_missing_month_is_not_covered_and_not_hidden():
    times = pd.concat([_daily("2024-01-01", "2024-01-31"), _daily("2024-03-01", "2024-03-31")])
    table = coverage.assess_monthly_coverage(times, "2024-01", "2024-03").set_index("month")
    assert table.loc["2024-02", "records"] == 0
    assert not table.loc["2024-02", "screen_pass"]
    assert table.loc[["2024-01", "2024-03"], "screen_pass"].all()


def test_partial_edge_months_are_not_covered():
    times = _daily("2024-01-15", "2024-03-10")
    table = coverage.assess_monthly_coverage(times, "2024-01", "2024-03").set_index("month")
    assert table["screen_pass"].tolist() == [False, True, False]
    assert (table.loc[["2024-01", "2024-03"], "reason"].str.contains("span")).all()


def test_months_beyond_source_range_are_not_covered():
    times = _daily("2024-01-01", "2024-02-29")
    table = coverage.assess_monthly_coverage(times, "2024-01", "2024-04").set_index("month")
    assert not table.loc["2024-04", "within_span"]
    assert not table.loc["2024-04", "screen_pass"]


def test_low_volume_month_is_flagged():
    full = _daily("2024-01-01", "2024-03-31").repeat(10)
    sparse = full[~((full.dt.month == 2) & (full.dt.day > 5))]
    table = coverage.assess_monthly_coverage(sparse.reset_index(drop=True), "2024-01", "2024-03").set_index("month")
    assert table.loc["2024-02", "within_span"]
    assert not table.loc["2024-02", "screen_pass"]
    assert "median" in table.loc["2024-02", "reason"]


def test_coverage_requires_valid_times():
    with pytest.raises(ValueError):
        coverage.assess_monthly_coverage(pd.Series([pd.NaT]), "2024-01", "2024-02")


def test_frozen_sources_cover_study_window():
    """Committed snapshots pass the screen for every study month."""
    audit = coverage.build_coverage_audit()
    assert set(audit["source"]) == {"stops", "collisions", "calls"}
    assert len(audit) == 3 * 24
    assert audit["screen_pass"].all()


def test_high_count_month_with_missing_second_half_is_flagged():
    times = _daily("2023-12-01", "2024-04-01")
    times = times[~((times.dt.month == 2) & (times.dt.day > 16))]
    row = coverage.assess_monthly_coverage(times, "2024-01", "2024-03").iloc[1]
    assert row["share_of_median"] > 0.5
    assert not row["screen_pass"]
    assert row["reporting_complete"] == "unknown"
    assert row["max_empty_days"] == 13


def test_passing_screen_never_asserts_reporting_completeness():
    table = coverage.assess_monthly_coverage(_daily("2024-01-01", "2024-03-31"), "2024-01", "2024-03")
    assert table["screen_pass"].all()
    assert table["reporting_complete"].eq("unknown").all()


def test_parse_collision_times_combines_local_date_and_time():
    frame = pd.DataFrame({"Date": ["2024-03-10", None], "Time": ["02:30:00", "12:00:00"]})
    times = coverage.parse_event_times(frame, "collisions")
    # Collision dates and times are already Pacific local; no conversion.
    assert times.iloc[0] == pd.Timestamp("2024-03-10 02:30:00")
    assert pd.isna(times.iloc[1])


@pytest.mark.parametrize("min_share", [0, -0.1, 1.5])
def test_coverage_rejects_invalid_min_share(min_share):
    with pytest.raises(ValueError, match="min_share"):
        coverage.assess_monthly_coverage(_daily("2024-01-01", "2024-01-31"), "2024-01", "2024-01", min_share)


def test_coverage_rejects_empty_window():
    with pytest.raises(ValueError, match="Empty study window"):
        coverage.assess_monthly_coverage(_daily("2024-01-01", "2024-03-31"), "2024-03", "2024-01")


def test_unknown_source_names_raise_key_error():
    frame = pd.DataFrame({"a": [1]})
    with pytest.raises(KeyError):
        coverage.validate_schema(frame, "arrests")
    with pytest.raises(KeyError):
        coverage.parse_event_times(frame, "arrests")
