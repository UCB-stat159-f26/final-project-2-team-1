"""Freeze public geographic references; routine builds use only these snapshots."""

from __future__ import annotations
import argparse
import gzip
import json
from datetime import datetime, timezone
import requests
from berkeley_traffic.sources import REPO_ROOT, gzip_deterministic, sha256_bytes

DIRECTORY = REPO_ROOT / "data/reference"
CITY_BASE = "https://services1.arcgis.com/IYiCpZoSIq9lAxi8/arcgis/rest/services/"
LAYERS = {
    "city": (CITY_BASE + "City_of_Berkeley_Boundary/FeatureServer/0", "1=1", "*"),
    "streets": (
        CITY_BASE + "Street_Centerline/FeatureServer/0",
        "1=1",
        "OBJECTID,FULLNAME,F_ADDR,T_ADDR,F_ADDL,T_ADDL,block_addr",
    ),
    "intersections": (
        CITY_BASE + "StreetIntersection/FeatureServer/0",
        "1=1",
        "FID,STREETS,STREET1O8,STREET2O8,STREET3O8,STREET4O8,STREET5O8,STREET6O8,STREET7O8,STREET8O8",
    ),
    "tracts2020": (
        "https://tigerweb.geo.census.gov/arcgis/rest/services/Census2020/tigerWMS_Census2020/MapServer/6",
        "STATE='06' AND COUNTY IN ('001','013')",
        "OBJECTID,GEOID,NAME,STATE,COUNTY,TRACT",
    ),
}


def get_json(session, url, params):
    """GET JSON with bounded timeout, raising on HTTP and ArcGIS errors."""
    response = session.get(url, params=params, timeout=120)
    response.raise_for_status()
    result = response.json()
    if "error" in result:
        raise RuntimeError(result["error"])
    return result


def refresh_references():
    """Freeze four official layers and metadata with ID-set verification.

    Returns a manifest dict. Raises on incomplete/duplicate feature IDs or HTTP
    failure. Census tracts use the fixed Census2020 service; city street data
    are a current reference snapshot, not historical road-network evidence.
    """
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    manifest = {}
    with requests.Session() as session:
        for name, (url, where, fields) in LAYERS.items():
            meta = get_json(session, url, {"f": "json"})
            ids = sorted(
                get_json(
                    session,
                    url + "/query",
                    {"f": "json", "where": where, "returnIdsOnly": "true"},
                )["objectIds"]
            )
            features = []
            for start in range(0, len(ids), 100):
                page = get_json(
                    session,
                    url + "/query",
                    {
                        "f": "geojson",
                        "objectIds": ",".join(map(str, ids[start : start + 100])),
                        "outFields": fields,
                        "outSR": 4326,
                        "returnGeometry": "true",
                    },
                )
                features.extend(page["features"])
            found = [f["id"] for f in features]
            if len(found) != len(set(found)) or set(found) != set(ids):
                raise ValueError(f"{name}: incomplete or duplicated feature IDs")
            content = json.dumps(
                {
                    "type": "FeatureCollection",
                    "features": sorted(features, key=lambda f: f["id"]),
                },
                sort_keys=True,
            ).encode()
            stored = gzip_deterministic(content)
            filename = name + ".geojson.gz"
            (DIRECTORY / filename).write_bytes(stored)
            metadata_file = name + "-metadata.json"
            (DIRECTORY / metadata_file).write_text(json.dumps(meta, indent=2) + "\n")
            manifest[name] = {
                "url": url,
                "where": where,
                "fields": fields,
                "file": filename,
                "records": len(features),
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "stored_sha256": sha256_bytes(stored),
                "content_sha256": sha256_bytes(content),
                "metadata_file": metadata_file,
                "metadata_sha256": sha256_bytes(
                    (DIRECTORY / metadata_file).read_bytes()
                ),
            }
            print(name, len(features), flush=True)
    (DIRECTORY / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify_references():
    """Raise ValueError if any frozen reference or metadata checksum differs."""
    manifest = json.loads((DIRECTORY / "manifest.json").read_text())
    for name, entry in manifest.items():
        raw = (DIRECTORY / entry["file"]).read_bytes()
        if (
            sha256_bytes(raw) != entry["stored_sha256"]
            or sha256_bytes(gzip.decompress(raw)) != entry["content_sha256"]
            or sha256_bytes((DIRECTORY / entry["metadata_file"]).read_bytes())
            != entry["metadata_sha256"]
        ):
            raise ValueError(f"{name}: reference checksum mismatch")
    if set(manifest) != set(LAYERS):
        raise ValueError("Reference manifest does not contain all required layers")
    return manifest


def load_reference(name):
    """Read a frozen GeoJSON layer as an EPSG:4326 GeoDataFrame."""
    import geopandas as gpd

    doc = json.loads(gzip.decompress((DIRECTORY / (name + ".geojson.gz")).read_bytes()))
    return gpd.GeoDataFrame.from_features(doc["features"], crs=4326)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    if parser.parse_args().refresh:
        refresh_references()
    print("Reference checksums verified:", ", ".join(verify_references()))
