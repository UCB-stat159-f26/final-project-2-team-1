"""Download, freeze, and verify the official BPD source snapshots.

- Normal runs never download: they read ``data/raw/`` and check it against
  ``data/raw/manifest.json``.
- ``make data-refresh`` downloads new snapshots; use it only on purpose,
  because it changes the analysis inputs.
- Files are gzipped with a fixed header, so the same content always gives
  the same bytes.
- The manifest keeps two SHA-256 checksums: ``source_sha256`` (bytes as
  served) and ``stored_sha256`` (the ``.gz`` file).
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import requests

PORTAL_URL = "https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search"
ITEM_API = "https://www.arcgis.com/sharing/rest/content/items/{item_id}"
REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data" / "raw"
MANIFEST_PATH = RAW_DIR / "manifest.json"
PAGE_SIZE = 1000


@dataclass(frozen=True)
class Source:
    """One official BPD dataset from the research design.

    - ``name`` (str): short key: ``stops``, ``collisions`` or ``calls``.
    - ``item_id`` (str): ArcGIS Online item ID.
    - ``kind`` (str): ``"csv_item"`` (CSV downloaded as published) or
      ``"feature_layer"`` (map layer paged into GeoJSON).
    - ``filename`` (str): stored file name in ``data/raw/``.
    - ``layer_url`` (str or None): layer URL; needed for ``"feature_layer"``.
    """

    name: str
    item_id: str
    kind: str
    filename: str
    layer_url: str | None = None

    @property
    def path(self) -> Path:
        """Absolute path of the frozen snapshot."""
        return RAW_DIR / self.filename


SOURCES: dict[str, Source] = {
    "stops": Source(
        name="stops",
        item_id="078f7d987228453ca30cf7a99311d8de",
        kind="csv_item",
        filename="stops_2024_current.csv.gz",
    ),
    "collisions": Source(
        name="collisions",
        item_id="fcb1720b81844fed9d2212ffe2f35c74",
        kind="feature_layer",
        filename="collisions_2011_current.geojson.gz",
        layer_url=(
            "https://services7.arcgis.com/vIHhVXjE1ToSg0Fz/arcgis/rest/services/"
            "Collision_Data_(2011_to_Current)/FeatureServer/0"
        ),
    ),
    "calls": Source(
        name="calls",
        item_id="272dfb0d5c5144679368fb2f97422a35",
        kind="csv_item",
        filename="calls_2019_current.csv.gz",
    ),
}


def sha256_bytes(data: bytes) -> str:
    """Return the SHA-256 checksum of ``data``.

    - ``data`` (bytes): content to hash.
    - Returns (str): 64-character hex digest.
    """
    return hashlib.sha256(data).hexdigest()


def gzip_deterministic(data: bytes) -> bytes:
    """Gzip ``data`` with a fixed header so the output is repeatable.

    - ``data`` (bytes): uncompressed content.
    - Returns (bytes): compressed content; the same input always gives the
      same bytes, so the checksum depends only on the content.
    """
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0, filename="") as handle:
        handle.write(data)
    return buffer.getvalue()


def _request_json(session: requests.Session, url: str, data: dict | None = None) -> dict:
    """Send an ArcGIS request and return the decoded JSON.

    - Uses GET when ``data`` is None, otherwise POST.
    - Retries up to five times on failure.
    - Raises if ArcGIS hides an error inside a normal (HTTP 200) reply.
    """
    for attempt in range(5):
        try:
            if data is None:
                response = session.get(url, params={"f": "json"}, timeout=120)
            else:
                response = session.post(url, data=data, timeout=120)
            response.raise_for_status()
            payload = response.json()
            if "error" in payload:
                raise RuntimeError(f"ArcGIS error from {url}: {payload['error']}")
            return payload
        except (requests.RequestException, RuntimeError, ValueError):
            if attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


def fetch_item_metadata(session: requests.Session, item_id: str) -> dict:
    """Return provenance details for an ArcGIS Online item.

    - ``session`` (requests.Session): HTTP session.
    - ``item_id`` (str): ArcGIS item ID.
    - Returns (dict): title, type, owner, created/modified times (UTC),
      published size, and license/access text (empty if none was given).
    """
    item = _request_json(session, ITEM_API.format(item_id=item_id))

    def iso(ms: int | None) -> str | None:
        if ms is None:
            return None
        return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat()

    return {
        "item_id": item_id,
        "title": item.get("title"),
        "type": item.get("type"),
        "owner": item.get("owner"),
        "created_utc": iso(item.get("created")),
        "modified_utc": iso(item.get("modified")),
        "published_size_bytes": item.get("size"),
        "license_info": item.get("licenseInfo") or "",
        "access_information": item.get("accessInformation") or "",
        "item_url": f"https://www.arcgis.com/home/item.html?id={item_id}",
    }


def download_csv_item(session: requests.Session, item_id: str) -> bytes:
    """Download a CSV item exactly as published.

    - ``session`` (requests.Session): HTTP session.
    - ``item_id`` (str): ArcGIS ID of a CSV item.
    - Returns (bytes): raw file content.
    - Raises ``requests.HTTPError`` if the download fails.
    """
    response = session.get(ITEM_API.format(item_id=item_id) + "/data", timeout=600)
    response.raise_for_status()
    return response.content


def download_feature_layer(session: requests.Session, layer_url: str) -> tuple[bytes, int]:
    """Download every feature of a map layer as one GeoJSON file.

    - Lists all object IDs first, then fetches them ``PAGE_SIZE`` at a time,
      so the server's record limit cannot cut the download short.
    - Geometry is in WGS 84 (EPSG:4326); attributes are kept as served
      (dates stay in epoch milliseconds).
    - ``session`` (requests.Session): HTTP session.
    - ``layer_url`` (str): layer URL ending in the layer number.
    - Returns (bytes, int): GeoJSON sorted by object ID, and the number of
      object IDs the server reported.
    - Raises ``RuntimeError`` if the downloaded count differs from the
      server's count.
    """
    query_url = f"{layer_url}/query"
    ids = _request_json(
        session, query_url, {"where": "1=1", "returnIdsOnly": "true", "f": "json"}
    )
    object_ids = sorted(ids["objectIds"])
    features: list[dict] = []
    for start in range(0, len(object_ids), PAGE_SIZE):
        chunk = object_ids[start : start + PAGE_SIZE]
        page = _request_json(
            session,
            query_url,
            {
                "objectIds": ",".join(map(str, chunk)),
                "outFields": "*",
                "returnGeometry": "true",
                "outSR": "4326",
                "f": "geojson",
            },
        )
        features.extend(page["features"])
    if len(features) != len(object_ids):
        raise RuntimeError(
            f"Downloaded {len(features)} features but the server listed {len(object_ids)}"
        )
    features.sort(key=lambda feature: feature["id"])
    collection = {"type": "FeatureCollection", "features": features}
    return json.dumps(collection, separators=(",", ":")).encode("utf-8"), len(object_ids)


def count_records(source: Source, data: bytes) -> int:
    """Count the records in uncompressed snapshot content.

    - CSV: counted with a CSV parser, since quoted fields can contain newlines.
    - GeoJSON: counts features.
    """
    if source.kind == "feature_layer":
        return len(json.loads(data)["features"])
    import csv

    reader = csv.reader(io.StringIO(data.decode("utf-8-sig")))
    return sum(1 for _ in reader) - 1


def refresh_snapshots(names: list[str] | None = None) -> dict:
    """Download fresh snapshots and rewrite ``data/raw/manifest.json``.

    - Replaces the frozen inputs; for deliberate refreshes only.
    - ``names`` (list of str, optional): sources to refresh; default is all.
    - Returns (dict): the updated manifest.
    """
    names = names or list(SOURCES)
    manifest = load_manifest() if MANIFEST_PATH.exists() else {"sources": {}}
    manifest["portal"] = PORTAL_URL
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        for name in names:
            source = SOURCES[name]
            retrieved = datetime.now(timezone.utc).isoformat(timespec="seconds")
            metadata = fetch_item_metadata(session, source.item_id)
            if source.kind == "csv_item":
                data = download_csv_item(session, source.item_id)
                download_url = ITEM_API.format(item_id=source.item_id) + "/data"
                server_count = None
            else:
                data, server_count = download_feature_layer(session, source.layer_url)
                download_url = f"{source.layer_url}/query"
            stored = gzip_deterministic(data)
            source.path.write_bytes(stored)
            manifest["sources"][name] = {
                "file": f"data/raw/{source.filename}",
                "kind": source.kind,
                "download_url": download_url,
                "retrieved_utc": retrieved,
                "records": count_records(source, data),
                "server_reported_records": server_count,
                "source_bytes": len(data),
                "source_sha256": sha256_bytes(data),
                "stored_sha256": sha256_bytes(stored),
                "metadata": metadata,
            }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    """Read the snapshot manifest.

    - ``path`` (Path, optional): defaults to ``data/raw/manifest.json``.
    - Returns (dict): the parsed manifest.
    - Raises ``FileNotFoundError`` if no snapshots have been frozen.
    """
    return json.loads(Path(path).read_text())


def verify_snapshots(manifest: dict | None = None, root: Path = REPO_ROOT) -> dict[str, bool]:
    """Check each frozen snapshot against its recorded checksums.

    - ``manifest`` (dict, optional): read from disk if omitted.
    - ``root`` (Path, optional): repository root for the manifest's paths.
    - Returns (dict of str to bool): True for a source when both the stored
      file and its contents match the manifest.
    - Raises ``FileNotFoundError`` if a snapshot file is missing.
    """
    manifest = manifest if manifest is not None else load_manifest()
    results = {}
    for name, entry in manifest["sources"].items():
        stored = (Path(root) / entry["file"]).read_bytes()
        content = gzip.decompress(stored)
        results[name] = (
            sha256_bytes(stored) == entry["stored_sha256"]
            and sha256_bytes(content) == entry["source_sha256"]
        )
    return results


def load_snapshot(name: str, root: Path = REPO_ROOT):
    """Load a frozen snapshot without changing any values.

    - ``name`` (str): ``"stops"``, ``"collisions"`` or ``"calls"``.
    - ``root`` (Path, optional): repository root containing ``data/raw``.
    - Returns: a DataFrame for the CSV sources (every column as text, so IDs
      keep leading zeros), or a GeoDataFrame in EPSG:4326 for collisions.
    - Raises ``KeyError`` for an unknown name and ``FileNotFoundError`` if
      the snapshot has not been frozen.
    """
    source = SOURCES[name]
    path = Path(root) / "data" / "raw" / source.filename
    if source.kind == "feature_layer":
        import geopandas as gpd

        frame = gpd.read_file(io.BytesIO(gzip.decompress(path.read_bytes())))
        return frame.set_crs("EPSG:4326", allow_override=True)
    import pandas as pd

    return pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point: verify the snapshots, or refresh them with ``--refresh``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--refresh", action="store_true", help="download new snapshots")
    parser.add_argument("--only", nargs="*", choices=sorted(SOURCES), help="sources to refresh")
    args = parser.parse_args(argv)
    if args.refresh:
        manifest = refresh_snapshots(args.only)
        for name, entry in manifest["sources"].items():
            print(f"{name}: {entry['records']} records, sha256 {entry['source_sha256'][:12]}")
    results = verify_snapshots()
    for name, ok in results.items():
        print(f"{name}: {'checksum OK' if ok else 'CHECKSUM MISMATCH'}")
    # A registered source absent from the manifest must also fail.
    missing = [name for name in SOURCES if name not in results]
    for name in missing:
        print(f"{name}: MISSING FROM MANIFEST")
    return 0 if all(results.values()) and not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
