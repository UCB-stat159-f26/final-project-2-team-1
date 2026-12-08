import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from berkeley_traffic.events import (
    prepare_stop_events,
    prepare_call_events,
    prepare_collision_events,
)
from berkeley_traffic.coverage import REQUIRED_COLUMNS


def stops():
    d = pd.DataFrame("", index=range(3), columns=REQUIRED_COLUMNS["stops"])
    d["LEA_Record_ID"] = ["A", "A", "B"]
    d["PersonNum"] = ["1", "2", "1"]
    d["StopDate"] = "01/05/2024"
    d["StopTime"] = "10:00"
    d["TypeOfStopDesc"] = "Vehicular Stop"
    d["City"] = "BERKELEY"
    d["Latitude"] = "37.87"
    d["Longitude"] = "-122.27"
    return d


def test_people_are_not_stop_events():
    events, audit = prepare_stop_events(stops())
    assert events.event_id.tolist() == ["A", "B"]
    assert audit.records.sum() == 3


def test_conflicting_stop_location_excludes_entire_stop():
    d = stops()
    d.loc[1, "Latitude"] = "37.88"
    events, audit = prepare_stop_events(d)
    assert events.event_id.tolist() == ["B"]
    assert audit.set_index("reason").loc["conflicting_event_identifier", "records"] == 2


def test_nonvehicle_invalid_and_outside_window_are_distinct():
    d = stops()
    d["LEA_Record_ID"] = ["A", "B", "C"]
    d.loc[0, "TypeOfStopDesc"] = "Pedestrian Stop"
    d.loc[1, "StopDate"] = "bad"
    d.loc[2, "StopDate"] = "01/01/2026"
    events, audit = prepare_stop_events(d)
    assert events.empty
    assert set(audit.reason) == {
        "not_vehicular_stop",
        "invalid_time",
        "outside_study_window",
    }


def test_outside_call_never_uses_police_station_placeholder():
    d = pd.DataFrame(
        {
            "Incident Number": ["001", "002"],
            "CreateDatetime": ["2024-01-01T10:00:00-08:00"] * 2,
            "Call Type": ["unknown"] * 2,
            "Source": ["Telephone"] * 2,
            "Block Address": ["2100 MARTIN LUTHER KING JR WAY"] * 2,
            "NonBerkeley Address": ["ALBANY", ""],
        }
    )
    events, audit = prepare_call_events(d)
    assert events.event_id.tolist() == ["002"]
    assert events.public_noncollision.isna().all()
    assert audit.records.sum() == 2


def test_collision_ids_at_same_place_and_time_remain_separate():
    d = gpd.GeoDataFrame(
        {
            "ObjectId": [1, 2],
            "Date": ["2024-01-02"] * 2,
            "Time": ["10:00:00"] * 2,
            "DateTime": [0, 0],
            "Accident_Location": ["A & B"] * 2,
        },
        geometry=[Point(-122.27, 37.87)] * 2,
        crs=4326,
    )
    events, _ = prepare_collision_events(d)
    assert len(events) == 2
