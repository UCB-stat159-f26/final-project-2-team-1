"""Deterministic local location matching and explicit spatial uncertainty.

No external geocoder is called during reproduction. Street/intersection matching
uses only the frozen official city layers; there is no fuzzy address matching.
"""

from __future__ import annotations
from itertools import combinations
import re
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from shapely.ops import unary_union

METRIC_CRS = 32610  # WGS84 / UTM zone 10N; avoids optional NAD83 datum grids
SUFFIXES = {
    "STREET": "ST",
    "AVENUE": "AVE",
    "ROAD": "RD",
    "BOULEVARD": "BLVD",
    "DRIVE": "DR",
    "COURT": "CT",
    "PLACE": "PL",
    "LANE": "LN",
    "TERRACE": "TER",
    "CIRCLE": "CIR",
    "HIGHWAY": "HWY",
}


def normalize_street(value: str) -> str:
    """Normalize spelling format only: case, whitespace, suffixes, punctuation.

    Input/output are strings. No fuzzy or inferred street-name correction is
    performed; ordinal digit suffixes are normalized (6TH and 6 become 6).
    """
    value = re.sub(r"[^A-Z0-9 ]", " ", str(value).upper())
    value = re.sub(r"\b(\d+)(ST|ND|RD|TH)\b", r"\1", value)
    ordinals = {
        "FIRST": "1",
        "SECOND": "2",
        "THIRD": "3",
        "FOURTH": "4",
        "FIFTH": "5",
        "SIXTH": "6",
        "SEVENTH": "7",
        "EIGHTH": "8",
        "NINTH": "9",
        "TENTH": "10",
    }
    value = " ".join(
        SUFFIXES.get(word, ordinals.get(word, word)) for word in value.split()
    )
    # Equivalent published labels across BPD and city reference layers.
    value = re.sub(r"^(?:MARTIN LUTHER KING JR|M L KING JR|MLK)(?= |$)", "MLK", value)
    return value


def street_base(value):
    """Canonical intersection key; reject ambiguous locations after lookup."""
    words = normalize_street(value).split()
    if words and words[-1] in set(SUFFIXES.values()):
        words.pop()
    return " ".join(words)


def study_tracts(tracts, city):
    """Return 2020 tracts with a majority of their area inside the city.

    Inputs are polygon GeoDataFrames with CRS; tracts require GEOID. This removes
    boundary-touch-only artifacts. Geometry is clipped to the city boundary;
    all intersecting tracts and their inclusion fractions are audited separately.
    """
    tracts = tracts.to_crs(METRIC_CRS).copy()
    boundary = city.to_crs(METRIC_CRS).geometry.union_all()
    clipped = tracts.geometry.intersection(boundary)
    selected = clipped.area.div(tracts.geometry.area).ge(0.5)
    tracts.geometry = clipped
    tracts = tracts[selected].copy()
    tracts["tract_id"] = tracts.GEOID.astype(str)
    if not tracts.tract_id.is_unique or not tracts.geometry.is_valid.all():
        raise ValueError("Invalid or duplicate tract geometry")
    return (
        tracts[["tract_id", "geometry"]].sort_values("tract_id").reset_index(drop=True)
    )


def _point_tract(point, tracts):
    indices = tracts.sindex.query(point, predicate="intersects")
    return tracts.iloc[indices].tract_id.tolist()


def build_location_cache(locations, streets, intersections, tracts, city):
    """Resolve unique published locations using exact city reference matches.

    Inputs: iterable of strings and reference GeoDataFrames. Returns a DataFrame
    with normalized-location key, status, coordinates, uncertainty radius and
    method. Block matches use the midpoint of candidate street segments whose
    published address ranges overlap the hundred-block. Distinct candidate
    tract assignments or intersection points >30 m apart are rejected.
    Block uncertainty spans every matched segment, not just the midpoint.
    """
    streets = streets.to_crs(METRIC_CRS).copy()
    intersections = intersections.to_crs(METRIC_CRS)
    boundary = city.to_crs(METRIC_CRS).geometry.union_all()
    streets["key"] = streets.FULLNAME.map(normalize_street)
    by_street = {k: g for k, g in streets.groupby("key")}
    pairs = {}
    for _, r in intersections.iterrows():
        names = sorted(
            {
                street_base(r.get(f"STREET{i}O8", ""))
                for i in range(1, 3)
                if pd.notna(r.get(f"STREET{i}O8"))
                and str(r.get(f"STREET{i}O8")).strip()
            }
        )
        for pair in combinations(names, 2):
            pairs.setdefault(pair, []).append(r.geometry)
    rows = []
    for original in sorted(set(str(x).strip() for x in locations)):
        row = {
            "location": original,
            "match_status": "unmatched",
            "method": "none",
            "longitude": np.nan,
            "latitude": np.nan,
            "uncertainty_m": np.nan,
        }
        parts = re.split(r"\s*(?:&|/)\s*", original)
        points = []
        radius = 20.0
        method = "intersection"
        extent = None
        if len(parts) == 2:
            points = pairs.get(tuple(sorted(map(street_base, parts))), [])
            if points and max(p.distance(points[0]) for p in points) > 30:
                row["match_status"] = "ambiguous_intersection"
                rows.append(row)
                continue
        else:
            match = re.fullmatch(r"\s*(\d+)\s+(.+?)\s*", original)
            if match:
                number = int(match[1])
                block = number // 100 * 100
                group = by_street.get(normalize_street(match[2]))
                if group is not None:
                    ranges = group[["F_ADDR", "T_ADDR", "F_ADDL", "T_ADDL"]].apply(
                        pd.to_numeric, errors="coerce"
                    )
                    selected = group[
                        (ranges.max(axis=1) >= block)
                        & (ranges.min(axis=1) <= block + 99)
                        & (ranges.max(axis=1) > 0)
                    ]
                    points = [
                        g.interpolate(0.5, normalized=True)
                        for g in selected.geometry
                        if not g.is_empty
                    ]
                    if points:
                        extent = unary_union(selected.geometry.tolist())
                        method = "hundred_block_segment"
        if not points:
            rows.append(row)
            continue
        point = unary_union(points).centroid
        candidate_tracts = [_point_tract(p, tracts) for p in points]
        if (
            any(len(t) != 1 for t in candidate_tracts)
            or len({t[0] for t in candidate_tracts}) != 1
        ):
            row["match_status"] = "ambiguous_tract"
            rows.append(row)
            continue
        if not boundary.covers(point):
            row["match_status"] = "outside_city"
            rows.append(row)
            continue
        if extent is not None:
            bounds = extent.bounds
            radius = (
                max(
                    point.distance(Point(x, y))
                    for x in [bounds[0], bounds[2]]
                    for y in [bounds[1], bounds[3]]
                )
                + 20
            )
        point_ll = gpd.GeoSeries([point], crs=METRIC_CRS).to_crs(4326).iloc[0]
        row.update(
            match_status="matched",
            method=method,
            longitude=round(point_ll.x, 8),
            latitude=round(point_ll.y, 8),
            uncertainty_m=round(radius, 6),
        )
        rows.append(row)
    return pd.DataFrame(rows)


def assign_tracts(
    events: pd.DataFrame, tracts, city, cache: pd.DataFrame, source: str
) -> pd.DataFrame:
    """Return all events with tract ID, assignment status, and uncertainty flag.

    Inputs: standardized event table, metric study tracts, city polygons, cached
    matches, and source key. Output preserves every event; only status 'assigned'
    contributes to counts. Valid published points outside the city are excluded
    rather than relocated. Missing/invalid points may use cached address matches.
    Rounded stop coordinates use 75 m uncertainty; collision points use 20 m
    as an operational sensitivity distance, not a measured error bound.
    """
    d = events.copy()
    valid = (
        d.latitude.between(-90, 90)
        & d.longitude.between(-180, 180)
        & ~(d.latitude.eq(0) & d.longitude.eq(0))
    )
    d["location_method"] = np.where(valid, "published_coordinates", "none")
    d["uncertainty_m"] = np.where(valid, 75.0 if source == "stops" else 20.0, np.nan)
    indexed = cache.set_index("location")
    for i in d.index[~valid]:
        loc = d.at[i, "location"]
        if loc in indexed.index and indexed.at[loc, "match_status"] == "matched":
            for field in ["latitude", "longitude", "uncertainty_m"]:
                d.at[i, field] = indexed.at[loc, field]
            d.at[i, "location_method"] = indexed.at[loc, "method"]
    usable = (
        d.latitude.between(-90, 90)
        & d.longitude.between(-180, 180)
        & ~(d.latitude.eq(0) & d.longitude.eq(0))
    )
    d["tract_id"] = pd.Series(pd.NA, index=d.index, dtype="string")
    d["assignment_status"] = "unmatched_location"
    d["boundary_ambiguous"] = False
    boundary = city.to_crs(METRIC_CRS).geometry.union_all()
    points = gpd.GeoSeries(
        gpd.points_from_xy(d.loc[usable, "longitude"], d.loc[usable, "latitude"]),
        index=d.index[usable],
        crs=4326,
    ).to_crs(METRIC_CRS)
    resolved = {}
    tract_geometries = tracts.set_index("tract_id").geometry.to_dict()
    for i, point in points.items():
        key = (point.x, point.y, float(d.at[i, "uncertainty_m"]))
        if key in resolved:
            status, tract_id, ambiguous = resolved[key]
            d.at[i, "assignment_status"] = status
            d.at[i, "tract_id"] = tract_id
            d.at[i, "boundary_ambiguous"] = ambiguous
            continue
        if not boundary.covers(point):
            d.at[i, "assignment_status"] = "outside_city"
            resolved[key] = ("outside_city", pd.NA, False)
            continue
        hits = _point_tract(point, tracts)
        if len(hits) != 1:
            d.at[i, "assignment_status"] = "ambiguous_or_missing_tract"
            resolved[key] = ("ambiguous_or_missing_tract", pd.NA, False)
            continue
        d.at[i, "tract_id"] = hits[0]
        d.at[i, "assignment_status"] = "assigned"
        tract = tract_geometries[hits[0]]
        d.at[i, "boundary_ambiguous"] = not tract.contains(
            point.buffer(d.at[i, "uncertainty_m"])
        )
        resolved[key] = ("assigned", hits[0], bool(d.at[i, "boundary_ambiguous"]))
    return d


def build_geographic_artifacts():
    """Match prepared events and write a reusable local cache and spatial audits.

    Verifies all reference hashes. Returns per-source/status counts; preserves
    every prepared event in the spatial tables, including unmatched records.
    """
    from berkeley_traffic.references import load_reference, verify_references
    from berkeley_traffic.sources import REPO_ROOT

    verify_references()
    dest = REPO_ROOT / "data/processed"
    audit_dir = REPO_ROOT / "outputs/audits"
    city = load_reference("city")
    all_tracts = load_reference("tracts2020")
    tracts = study_tracts(all_tracts, city)
    from shapely import set_precision
    published_tracts = tracts.to_crs(4326)
    published_tracts.geometry = published_tracts.geometry.map(lambda g: set_precision(g, 1e-9))
    published_tracts.to_file(dest / "study_tracts.geojson", driver="GeoJSON")
    metric = all_tracts.to_crs(METRIC_CRS)
    fraction = (
        metric.intersection(city.to_crs(METRIC_CRS).geometry.union_all()).area
        / metric.area
    )
    inclusion = pd.DataFrame(
        {
            "tract_id": all_tracts.GEOID,
            "city_area_fraction": fraction.clip(0, 1).round(9),
            "included": fraction.ge(0.5),
        }
    )
    inclusion[inclusion.city_area_fraction.gt(0)].to_csv(
        audit_dir / "tract_inclusion.csv", index=False
    )
    events = {
        s: pd.read_parquet(dest / f"{s}_events.parquet")
        for s in ["stops", "collisions", "calls"]
    }
    cache = build_location_cache(
        pd.concat([d.location for d in events.values()]),
        load_reference("streets"),
        load_reference("intersections"),
        tracts,
        city,
    )
    cache.to_parquet(dest / "location_cache.parquet", index=False)
    print(
        "Cached",
        len(cache),
        "locations:",
        cache.match_status.value_counts().to_dict(),
        flush=True,
    )
    audits = []
    for source, d in events.items():
        assigned = assign_tracts(d, tracts, city, cache, source)
        assigned.to_parquet(dest / f"{source}_spatial.parquet", index=False)
        audit = (
            assigned.groupby(
                ["month", "assignment_status", "boundary_ambiguous"], dropna=False
            )
            .size()
            .reset_index(name="events")
        )
        audit.insert(0, "source", source)
        audits.append(audit)
        print(source, assigned.assignment_status.value_counts().to_dict(), flush=True)
    audit = pd.concat(audits, ignore_index=True)
    audit.to_csv(audit_dir / "geographic_assignment.csv", index=False)
    cache.groupby(["match_status", "method"]).size().reset_index(
        name="locations"
    ).to_csv(audit_dir / "location_cache_summary.csv", index=False)
    return audit


if __name__ == "__main__":
    build_geographic_artifacts()
