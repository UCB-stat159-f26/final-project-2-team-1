import pandas as pd
import pytest
from berkeley_traffic.panel import build_monthly_panel, COUNTS


def inputs():
    events = {
        s: pd.DataFrame(
            {
                "event_id": ["01"],
                "tract_id": ["001"],
                "month": ["2024-01"],
                "assignment_status": ["assigned"],
                "boundary_ambiguous": [True],
            }
        )
        for s in COUNTS
    }
    coverage = pd.DataFrame(
        [
            {"source": s, "month": m, "screen_pass": m == "2024-01"}
            for s in COUNTS
            for m in ["2024-01", "2024-02"]
        ]
    )
    return events, coverage


def test_complete_grid_distinguishes_observed_zero_and_unknown():
    events, coverage = inputs()
    p = build_monthly_panel(events, ["001", "002"], coverage, "2024-01", "2024-02")
    assert len(p) == 4
    assert p.loc[p.month.eq("2024-01"), "stop_count"].tolist() == [1, 0]
    assert p.loc[p.month.eq("2024-02"), "stop_count"].isna().all()
    assert p.calls_public_noncollision.isna().all()
    assert not p.duplicated(["tract_id", "month"]).any()


def test_strict_panel_excludes_boundary_uncertainty():
    events, coverage = inputs()
    p = build_monthly_panel(events, ["001"], coverage, "2024-01", "2024-01", True)
    assert p.stop_count.iloc[0] == 0


def test_missing_coverage_row_never_becomes_true_zero():
    events, coverage = inputs()
    coverage = coverage[coverage.source.ne("calls")]
    p = build_monthly_panel(events, ["001"], coverage, "2024-01", "2024-01")
    assert p.calls_total.isna().all() and not p.primary_eligible.any()


def test_duplicate_event_ids_raise():
    events, coverage = inputs()
    events["stops"] = pd.concat([events["stops"]] * 2)
    with pytest.raises(ValueError, match="duplicate event"):
        build_monthly_panel(events, ["001"], coverage, "2024-01", "2024-01")


def test_saved_panels_reconcile_to_assigned_events():
    from berkeley_traffic.sources import REPO_ROOT

    dest = REPO_ROOT / "data/processed"
    p = pd.read_parquet(dest / "tract_month_panel.parquet")
    strict = pd.read_parquet(dest / "tract_month_panel_strict.parquet")
    assert len(p) == 34 * 24
    assert not p.duplicated(["tract_id", "month"]).any()
    for source, col in COUNTS.items():
        d = pd.read_parquet(dest / f"{source}_spatial.parquet")
        assigned = d.assignment_status.eq("assigned")
        assert p[col].sum() == assigned.sum()
        assert strict[col].sum() == (assigned & ~d.boundary_ambiguous).sum()
        assert (p[col] >= strict[col]).all()
