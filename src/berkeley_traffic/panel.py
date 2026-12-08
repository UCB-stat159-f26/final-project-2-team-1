"""Build comparable monthly panels of geographically assigned recorded events.

Coverage flags express an explicit snapshot-activity assumption, not verified
complete police reporting. Counts describe the matched subset; zero means no
assigned records, not proof that no event occurred in the neighborhood.
"""

from __future__ import annotations
import json
import pandas as pd
from berkeley_traffic.sources import REPO_ROOT, sha256_bytes

COUNTS = {
    "stops": "stop_count",
    "collisions": "collision_count",
    "calls": "calls_total",
}
FLAGS = {
    "stops": "stop_coverage",
    "collisions": "collision_coverage",
    "calls": "calls_coverage",
}


def build_monthly_panel(
    events: dict[str, pd.DataFrame],
    tract_ids,
    coverage: pd.DataFrame,
    start="2024-01",
    end="2025-12",
    exclude_boundary=False,
) -> pd.DataFrame:
    """Return a complete tract-month grid of nullable nonnegative event counts.

    Parameters
    ----------
    events : dict[str, DataFrame]
        Spatial event tables for stops/collisions/calls. Require unique event_id,
        tract_id, month, assignment_status, and boundary_ambiguous columns.
    tract_ids : iterable[str]
        Unique, fixed study tract identifiers, independent of observed events.
    coverage : DataFrame
        Source/month/screen_pass audit. Missing audit rows are not covered.
    start, end : str
        Inclusive ISO YYYY-MM study bounds.
    exclude_boundary : bool
        If true, exclude locations whose uncertainty intersects tract boundaries.

    Returns
    -------
    DataFrame
        One row per tract-month. Counts are null for failed/unknown screening;
        true flags mean accepting the documented snapshot-activity assumption.
        Public non-collision calls stay unknown until classification is verified.
    Raises
    ------
    ValueError
        Duplicate identifiers, duplicate coverage keys, unexpected source keys,
        or assigned events referencing unknown tracts.
    """
    ids = list(tract_ids)
    if len(ids) != len(set(ids)) or set(events) != set(COUNTS):
        raise ValueError("Duplicate tract IDs or incorrect source keys")
    if coverage.duplicated(["source", "month"]).any():
        raise ValueError("Duplicate source-month coverage rows")
    months = pd.period_range(start, end, freq="M").astype(str)
    if not len(months):
        raise ValueError("Empty study window")
    grid = pd.MultiIndex.from_product(
        [sorted(ids), months], names=["tract_id", "month"]
    )
    result = pd.DataFrame(index=grid)
    for source, count_name in COUNTS.items():
        table = events[source]
        if table.event_id.duplicated().any():
            raise ValueError(f"{source}: duplicate event IDs")
        assigned = table[
            table.assignment_status.eq("assigned") & table.month.isin(months)
        ]
        if not assigned.tract_id.isin(ids).all():
            raise ValueError(f"{source}: unknown assigned tract")
        if exclude_boundary:
            assigned = assigned[~assigned.boundary_ambiguous]
        counts = (
            assigned.groupby(["tract_id", "month"])
            .size()
            .reindex(grid, fill_value=0)
            .astype("Int64")
        )
        month_flags = (
            coverage[coverage.source.eq(source)].set_index("month").screen_pass
        )
        flags = (
            pd.Series(
                result.index.get_level_values("month").map(month_flags),
                index=grid,
                dtype="boolean",
            )
            .fillna(False)
            .astype(bool)
        )
        result[count_name] = counts.where(flags, pd.NA)
        result[FLAGS[source]] = flags
    result["calls_public_noncollision"] = pd.Series(pd.NA, index=grid, dtype="Int64")
    result["primary_eligible"] = result[list(FLAGS.values())].all(axis=1)
    result["coverage_basis"] = "snapshot_activity_assumption"
    return result.reset_index()


def build_panel_artifacts():
    """Write primary and strict-location panels, reconciliation, and provenance."""
    dest = REPO_ROOT / "data/processed"
    audit_dir = REPO_ROOT / "outputs/audits"
    import geopandas as gpd

    tracts = gpd.read_file(dest / "study_tracts.geojson")
    events = {s: pd.read_parquet(dest / f"{s}_spatial.parquet") for s in COUNTS}
    coverage = pd.read_csv(audit_dir / "source_monthly_coverage.csv")
    primary = build_monthly_panel(events, tracts.tract_id, coverage)
    strict = build_monthly_panel(
        events, tracts.tract_id, coverage, exclude_boundary=True
    )
    primary.to_parquet(dest / "tract_month_panel.parquet", index=False)
    primary.to_csv(dest / "tract_month_panel.csv", index=False)
    strict.to_parquet(dest / "tract_month_panel_strict.parquet", index=False)
    rows = []
    for source, d in events.items():
        for month, group in d.groupby("month"):
            assigned = group.assignment_status.eq("assigned")
            observed = int(assigned.sum())
            panel_value = primary.loc[primary.month.eq(month), COUNTS[source]].sum(
                min_count=1
            )
            covered = bool(primary.loc[primary.month.eq(month), FLAGS[source]].all())
            if covered and observed != panel_value:
                raise ValueError(f"{source} {month}: panel does not reconcile")
            rows.append(
                {
                    "source": source,
                    "month": month,
                    "prepared_events": len(group),
                    "assigned_events": observed,
                    "unassigned_events": len(group) - observed,
                    "assigned_fraction": observed / len(group),
                    "boundary_ambiguous_events": int(
                        (assigned & group.boundary_ambiguous).sum()
                    ),
                    "panel_count": panel_value,
                    "snapshot_coverage_assumed": covered,
                }
            )
    pd.DataFrame(rows).to_csv(audit_dir / "panel_reconciliation.csv", index=False)
    paths = list((REPO_ROOT / "data/raw").glob("manifest.json")) + list(
        (REPO_ROOT / "data/reference").glob("manifest.json")
    )
    paths += sorted(dest.glob("*.parquet")) + sorted(dest.glob("*.geojson"))
    paths += sorted((REPO_ROOT / "src/berkeley_traffic").glob("*.py"))
    provenance = {
        str(p.relative_to(REPO_ROOT)): sha256_bytes(p.read_bytes()) for p in paths
    }
    (dest / "artifact_manifest.json").write_text(
        json.dumps(
            {
                "sha256": provenance,
                "study_start": "2024-01",
                "study_end": "2025-12",
                "coverage_basis": "snapshot_activity_assumption",
                "geography": "2020 tracts with >=50% area within Berkeley",
            },
            indent=2,
        )
        + "\n"
    )
    print(
        f"Panel: {len(tracts)} tracts x 24 months = {len(primary)} rows; {primary.primary_eligible.sum()} eligible under stated assumption"
    )
    print(
        pd.DataFrame(rows)
        .groupby("source")
        .agg(
            assigned=("assigned_events", "sum"),
            prepared=("prepared_events", "sum"),
            minimum_month_fraction=("assigned_fraction", "min"),
            maximum_month_fraction=("assigned_fraction", "max"),
        )
        .to_string()
    )
    return primary


if __name__ == "__main__":
    build_panel_artifacts()
