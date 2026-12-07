"""Retrieve, freeze, and verify the official BPD source snapshots.

Routine reproduction never downloads data: it reads the frozen files in
``data/raw/`` and verifies them against ``data/raw/manifest.json``. Refreshing
the snapshots is an explicit operation (``make data-refresh``), because a
refresh changes the analysis inputs.

Each snapshot is stored gzip-compressed with a fixed header timestamp so the
compressed bytes are deterministic. The manifest records the SHA-256 of both
the bytes served by the source (``source_sha256``) and the stored file
(``stored_sha256``).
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
    """An official BPD dataset registered in the research design.

    Attributes
    ----------
    name : str
        Short key used throughout the package (``stops``, ``collisions``,
        ``calls``).
    item_id : str
        ArcGIS Online item identifier of the official source.
    kind : str
        ``"csv_item"`` for a CSV file item downloaded as published, or
        ``"feature_layer"`` for a hosted feature service layer that is paged
        into GeoJSON.
    filename : str
        Stored file name inside ``data/raw/``.
    layer_url : str or None
        Feature service layer URL, required when ``kind == "feature_layer"``.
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
    """Return the hexadecimal SHA-256 digest of ``data``.

    Parameters
    ----------
    data : bytes
        Content to hash.

    Returns
    -------
    str
        64-character lowercase hexadecimal digest.
    """
    return hashlib.sha256(data).hexdigest()


def gzip_deterministic(data: bytes) -> bytes:
    """Compress ``data`` with gzip using a fixed timestamp and no file name.

    Fixing the header makes identical input produce identical output, so the
    stored checksum depends only on the content.

    Parameters
    ----------
    data : bytes
        Uncompressed content.

    Returns
    -------
    bytes
        Gzip-compressed content.
    """
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0, filename="") as handle:
        handle.write(data)
    return buffer.getvalue()


def _request_json(session: requests.Session, url: str, data: dict | None = None) -> dict:
    """POST (or GET when ``data`` is None) and decode an ArcGIS JSON reply.

    Retries transient failures up to five times. ArcGIS reports some errors
    inside an HTTP 200 body, so those raise as well.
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
    """Return provenance fields for an ArcGIS Online item.

    Parameters
    ----------
    session : requests.Session
        HTTP session.
    item_id : str
        ArcGIS item identifier.

    Returns
    -------
    dict
        Title, type, owner, created/modified timestamps (UTC ISO 8601),
        published size, and the published license/access text (empty when
        the publisher supplied none).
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
    """Download a CSV file item exactly as published.

    Parameters
    ----------
    session : requests.Session
        HTTP session.
    item_id : str
        ArcGIS item identifier of a CSV item.

    Returns
    -------
    bytes
        Raw file content.

    Raises
    ------
    requests.HTTPError
        If the download fails.
    """
    response = session.get(ITEM_API.format(item_id=item_id) + "/data", timeout=600)
    response.raise_for_status()
    return response.content


def download_feature_layer(session: requests.Session, layer_url: str) -> tuple[bytes, int]:
    """Download every feature of a hosted layer as one GeoJSON document.

    All object IDs are listed first and then requested in pages of
    ``PAGE_SIZE``, so the result does not depend on the server's maximum
    record count. Geometry is requested in WGS 84 (EPSG:4326). Attribute
    values are kept as served (dates remain epoch milliseconds).

    Parameters
    ----------
    session : requests.Session
        HTTP session.
    layer_url : str
        Feature service layer URL ending in the layer index.

    Returns
    -------
    tuple of (bytes, int)
        UTF-8 GeoJSON FeatureCollection sorted by object ID, and the number
        of object IDs the server reported.

    Raises
    ------
    RuntimeError
        If the number of downloaded features differs from the reported count.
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
    """Count data records in uncompressed snapshot content.

    CSV records are counted with a CSV parser (quoted fields may contain
    newlines); GeoJSON records are features.
    """
    if source.kind == "feature_layer":
        return len(json.loads(data)["features"])
    import csv

    reader = csv.reader(io.StringIO(data.decode("utf-8-sig")))
    return sum(1 for _ in reader) - 1


def refresh_snapshots(names: list[str] | None = None) -> dict:
    """Download, freeze, and register fresh snapshots of the official sources.

    This replaces the frozen inputs and rewrites ``data/raw/manifest.json``.
    It is intended only for deliberate refreshes, never routine reproduction.

    Parameters
    ----------
    names : list of str, optional
        Subset of ``SOURCES`` keys to refresh; all sources by default.

    Returns
    -------
    dict
        The updated manifest.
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

    Parameters
    ----------
    path : pathlib.Path, optional
        Manifest location; defaults to ``data/raw/manifest.json``.

    Returns
    -------
    dict
        Parsed manifest.

    Raises
    ------
    FileNotFoundError
        If no snapshots have been frozen.
    """
    return json.loads(Path(path).read_text())


def verify_snapshots(manifest: dict | None = None, root: Path = REPO_ROOT) -> dict[str, bool]:
    """Check every frozen snapshot against its recorded checksums.

    Parameters
    ----------
    manifest : dict, optional
        Parsed manifest; read from disk when omitted.
    root : pathlib.Path, optional
        Repository root that manifest file paths are relative to.

    Returns
    -------
    dict of str to bool
        For each source, True when both the stored file and its decompressed
        content match the manifest.

    Raises
    ------
    FileNotFoundError
        If a registered snapshot file is missing.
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
    """Load a frozen snapshot without altering any value.

    Parameters
    ----------
    name : str
        A key of ``SOURCES``: ``"stops"``, ``"collisions"``, or ``"calls"``.
    root : pathlib.Path, optional
        Repository root containing ``data/raw``.

    Returns
    -------
    pandas.DataFrame or geopandas.GeoDataFrame
        CSV sources are read with every column as string so identifiers keep
        their leading zeros. The collision layer is returned as a
        GeoDataFrame in EPSG:4326.

    Raises
    ------
    KeyError
        If ``name`` is not a registered source.
    FileNotFoundError
        If the snapshot has not been frozen.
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
    """Command-line entry point: verify (default) or refresh the snapshots."""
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
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
