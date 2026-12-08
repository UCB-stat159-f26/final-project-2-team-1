"""Prepare minimally identifying event tables from frozen BPD records.

Functions return (events, audit). Audit rows partition input records by reason.
Only published location/date fields are retained; personal attributes are omitted.
"""

from __future__ import annotations

import pandas as pd
from berkeley_traffic.coverage import parse_event_times, validate_schema

START, END = pd.Timestamp("2024-01-01"), pd.Timestamp("2026-01-01")


def _finish(frame, source, ids, location, lat, lon, city, extra_reasons=None):
    """Apply disjoint exclusions and reconcile repeated IDs without guessing."""
    times = parse_event_times(frame, source)
    events = pd.DataFrame(
        {
            "event_id": ids.astype("string"),
            "timestamp": times,
            "location": location.fillna(""),
            "latitude": pd.to_numeric(lat, errors="coerce"),
            "longitude": pd.to_numeric(lon, errors="coerce"),
            "city": city.fillna(""),
        }
    )
    events["month"] = events.timestamp.dt.strftime("%Y-%m")
    reason = pd.Series("retained", index=frame.index)
    reason.loc[times.isna()] = "invalid_time"
    reason.loc[times.notna() & ~times.between(START, END, inclusive="left")] = (
        "outside_study_window"
    )
    reason.loc[
        reason.eq("retained") & (ids.isna() | ids.astype("string").str.strip().eq(""))
    ] = "missing_identifier"
    for label, mask in (extra_reasons or {}).items():
        reason.loc[reason.eq("retained") & mask] = label
    # Conflicting event-level values are never resolved by keeping the first row.
    candidate = events[reason.eq("retained")]
    fields = ["timestamp", "location", "latitude", "longitude", "city"]
    conflict = (
        candidate.groupby("event_id")[fields].nunique(dropna=False).gt(1).any(axis=1)
    )
    bad_ids = conflict[conflict].index
    reason.loc[reason.eq("retained") & events.event_id.isin(bad_ids)] = (
        "conflicting_event_identifier"
    )
    duplicate = events[reason.eq("retained")].duplicated("event_id")
    reason.loc[duplicate[duplicate].index] = "additional_record_same_event"
    result = events[reason.eq("retained")].copy().reset_index(drop=True)
    audit = reason.value_counts().rename_axis("reason").reset_index(name="records")
    audit.insert(0, "source", source)
    assert audit.records.sum() == len(frame)
    assert result.event_id.is_unique
    return result, audit


def prepare_stop_events(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return vehicular-stop events and disjoint input-row exclusion counts.

    Parameters: frame is the raw stop DataFrame with published string fields.
    Returns: event DataFrame (ID, timestamp, month, location, coordinates, city)
    and an audit DataFrame (source, reason, records). Multiple people in one
    stop count once. Conflicting types or event locations exclude that ID.
    Raises ValueError for missing required fields; does not mutate frame.
    """
    validate_schema(frame, "stops")
    d = frame.copy().reset_index(drop=True)
    ids = d.LEA_Record_ID
    type_conflict = (
        d.groupby("LEA_Record_ID").TypeOfStopDesc.nunique(dropna=False).gt(1)
    )
    location = d.BlockNumber.fillna("") + " " + d.StreetName.fillna("")
    intersection = d.CrossStreet1.notna() & d.CrossStreet2.notna()
    location.loc[intersection] = (
        d.loc[intersection, "CrossStreet1"]
        + " & "
        + d.loc[intersection, "CrossStreet2"]
    )
    return _finish(
        d,
        "stops",
        ids,
        location.str.strip(),
        d.Latitude,
        d.Longitude,
        d.City,
        {
            "conflicting_stop_type": ids.isin(type_conflict[type_conflict].index),
            "not_vehicular_stop": d.TypeOfStopDesc.ne("Vehicular Stop"),
            "reported_outside_berkeley": d.City.fillna("").str.upper().ne("BERKELEY"),
        },
    )


def prepare_collision_events(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return collision-record events and audit, preserving distinct layer IDs.

    Input is the frozen collision GeoDataFrame in EPSG:4326. One layer record
    is used as the collision unit: Involved_Objects already summarizes parties.
    No case identifier is published, so this remains an explicit assumption.
    Distinct IDs at the same location/time are not collapsed. Missing schema
    raises ValueError; coordinates outside Berkeley are audited downstream.
    """
    validate_schema(frame, "collisions")
    d = frame.reset_index(drop=True)
    lat = d.geometry.apply(
        lambda g: g.y if g is not None and g.geom_type == "Point" else float("nan")
    )
    lon = d.geometry.apply(
        lambda g: g.x if g is not None and g.geom_type == "Point" else float("nan")
    )
    return _finish(
        d,
        "collisions",
        d.ObjectId,
        d.Accident_Location,
        lat,
        lon,
        pd.Series("BERKELEY", index=d.index),
    )


def prepare_call_events(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return incident-level service calls and disjoint input-row audit.

    Input is the raw calls DataFrame. Rows with NonBerkeley Address are excluded:
    their Block Address is a Berkeley administrative placeholder, not the event
    location. Calls are deduplicated by Incident Number; conflicting locations
    or times are excluded. The output retains source/type labels for audit only.
    Public/non-collision eligibility remains nullable until definitions are
    independently supported. Total calls are the available demand measure.
    """
    validate_schema(frame, "calls")
    d = frame.copy().reset_index(drop=True)
    empty = pd.Series(float("nan"), index=d.index)
    events, audit = _finish(
        d,
        "calls",
        d["Incident Number"],
        d["Block Address"],
        empty,
        empty,
        pd.Series("BERKELEY", index=d.index),
        {
            "reported_outside_berkeley": d["NonBerkeley Address"]
            .fillna("")
            .str.strip()
            .ne("")
        },
    )
    labels = d.drop_duplicates("Incident Number").set_index("Incident Number")
    events["call_source"] = events.event_id.map(labels.Source)
    events["call_type"] = events.event_id.map(labels["Call Type"])
    events["public_noncollision"] = pd.Series(
        pd.NA, index=events.index, dtype="boolean"
    )
    return events, audit


def prepare_all_events():
    """Verify frozen sources and write standardized event tables and audits.

    Returns an audit DataFrame; raises on any snapshot mismatch. Outputs are
    deterministic parquet tables in data/processed and a CSV partition audit.
    """
    from berkeley_traffic.sources import REPO_ROOT, load_snapshot, verify_snapshots

    checks = verify_snapshots()
    if set(checks) != {"stops", "collisions", "calls"} or not all(checks.values()):
        raise ValueError("Required raw snapshot checksums do not match")
    dest = REPO_ROOT / "data/processed"
    dest.mkdir(parents=True, exist_ok=True)
    audits = []
    for source, prepare in [
        ("stops", prepare_stop_events),
        ("collisions", prepare_collision_events),
        ("calls", prepare_call_events),
    ]:
        events, audit = prepare(load_snapshot(source))
        events.sort_values(["timestamp", "event_id"]).to_parquet(
            dest / f"{source}_events.parquet", index=False
        )
        audits.append(audit)
    audit = pd.concat(audits, ignore_index=True)
    audit.to_csv(REPO_ROOT / "outputs/audits/event_preparation.csv", index=False)
    return audit


if __name__ == "__main__":
    print(prepare_all_events().to_string(index=False))
