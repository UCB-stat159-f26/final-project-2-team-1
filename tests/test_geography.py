import pandas as pd
import geopandas as gpd
from shapely.geometry import box
from berkeley_traffic.geography import assign_tracts, normalize_street, METRIC_CRS


def test_street_normalization_is_format_only():
    assert normalize_street("  Sixth Street ") == "6 ST"
    assert normalize_street("6th STREET") == "6 ST"
    assert normalize_street("New Road") == "NEW RD"


def test_inside_outside_missing_and_uncertain_locations():
    polygons = gpd.GeoDataFrame(
        {"tract_id": ["001", "002"]},
        geometry=[
            box(-122.28, 37.86, -122.27, 37.88),
            box(-122.27, 37.86, -122.26, 37.88),
        ],
        crs=4326,
    )
    city = gpd.GeoDataFrame(geometry=[box(-122.28, 37.86, -122.26, 37.88)], crs=4326)
    events = pd.DataFrame(
        {
            "event_id": ["a", "b", "c", "d"],
            "location": [""] * 4,
            "longitude": [-122.275, -122.3, float("nan"), -122.2701],
            "latitude": [37.87] * 4,
        }
    )
    cache = pd.DataFrame(
        columns=[
            "location",
            "match_status",
            "latitude",
            "longitude",
            "method",
            "uncertainty_m",
        ]
    )
    result = assign_tracts(events, polygons.to_crs(METRIC_CRS), city, cache, "stops")
    assert result.assignment_status.tolist() == [
        "assigned",
        "outside_city",
        "unmatched_location",
        "assigned",
    ]
    assert result.tract_id.iloc[0] == "001"
    assert not result.boundary_ambiguous.iloc[0]
    assert result.boundary_ambiguous.iloc[3]


def test_published_mlk_labels_are_equivalent():
    assert normalize_street("MARTIN LUTHER KING JR WAY") == normalize_street(
        "M L KING JR WAY"
    )


def test_block_matching_rejects_candidates_in_different_tracts():
    from shapely.geometry import LineString
    from berkeley_traffic.geography import build_location_cache

    tracts = gpd.GeoDataFrame(
        {"tract_id": ["a", "b"]},
        geometry=[box(0, 0, 100, 100), box(100, 0, 200, 100)],
        crs=METRIC_CRS,
    )
    city = gpd.GeoDataFrame(geometry=[box(0, 0, 200, 100)], crs=METRIC_CRS)
    streets = gpd.GeoDataFrame(
        {
            "FULLNAME": ["TEST ST"] * 2,
            "F_ADDR": [100, 150],
            "T_ADDR": [148, 198],
            "F_ADDL": [101, 151],
            "T_ADDL": [149, 199],
        },
        geometry=[LineString([(10, 50), (90, 50)]), LineString([(110, 50), (190, 50)])],
        crs=METRIC_CRS,
    )
    intersections = gpd.GeoDataFrame(
        {"STREET1O8": [], "STREET2O8": []}, geometry=[], crs=METRIC_CRS
    )
    cache = build_location_cache(["100 TEST ST"], streets, intersections, tracts, city)
    assert cache.match_status.iloc[0] == "ambiguous_tract"
