"""Tests for sources.py.

- Checksums and repeatable gzip output.
- Record counting for CSV and GeoJSON.
- Snapshot verification: matching, changed and missing files.
- The committed snapshots and how they load.
"""

import gzip
import json

import pytest

from berkeley_traffic import sources


def test_sha256_bytes_known_value():
    # Known SHA-256 of an empty input.
    assert sources.sha256_bytes(b"") == (
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    )


def test_gzip_is_deterministic_and_lossless():
    data = b"a,b\n1,2\n"
    first = sources.gzip_deterministic(data)
    assert first == sources.gzip_deterministic(data)
    assert gzip.decompress(first) == data


def test_count_records_handles_quoted_newlines():
    csv_source = sources.SOURCES["stops"]
    data = b'id,note\n1,"line one\nline two"\n2,plain\n'
    assert sources.count_records(csv_source, data) == 2


def test_count_records_counts_geojson_features():
    layer = sources.SOURCES["collisions"]
    data = json.dumps({"type": "FeatureCollection", "features": [{}, {}, {}]}).encode()
    assert sources.count_records(layer, data) == 3


def _write_snapshot(tmp_path, content):
    stored = sources.gzip_deterministic(content)
    (tmp_path / "data" / "raw").mkdir(parents=True)
    (tmp_path / "data" / "raw" / "x.csv.gz").write_bytes(stored)
    return {
        "sources": {
            "x": {
                "file": "data/raw/x.csv.gz",
                "source_sha256": sources.sha256_bytes(content),
                "stored_sha256": sources.sha256_bytes(stored),
            }
        }
    }


def test_verify_snapshots_accepts_matching_file(tmp_path):
    manifest = _write_snapshot(tmp_path, b"a\n1\n")
    assert sources.verify_snapshots(manifest, root=tmp_path) == {"x": True}


def test_verify_snapshots_detects_changed_file(tmp_path):
    manifest = _write_snapshot(tmp_path, b"a\n1\n")
    path = tmp_path / "data" / "raw" / "x.csv.gz"
    path.write_bytes(sources.gzip_deterministic(b"a\n2\n"))
    assert sources.verify_snapshots(manifest, root=tmp_path) == {"x": False}


def test_verify_snapshots_requires_file(tmp_path):
    manifest = _write_snapshot(tmp_path, b"a\n1\n")
    (tmp_path / "data" / "raw" / "x.csv.gz").unlink()
    with pytest.raises(FileNotFoundError):
        sources.verify_snapshots(manifest, root=tmp_path)


def test_frozen_repository_snapshots_match_manifest():
    """Committed snapshots match the manifest."""
    results = sources.verify_snapshots()
    assert set(results) == set(sources.SOURCES)
    assert all(results.values())


def test_load_snapshot_preserves_identifier_text():
    stops = sources.load_snapshot("stops")
    assert stops["LEA_Record_ID"].str.startswith("B").all()
    assert stops["PersonNum"].dtype == object


class _FakeResponse:
    def __init__(self, payload=None, error=None):
        self.payload, self.error = payload, error

    def raise_for_status(self):
        if self.error:
            raise self.error

    def json(self):
        return self.payload


class _FakeSession:
    """Returns queued responses in order and records each call."""

    def __init__(self, responses):
        self.responses, self.calls = list(responses), []

    def get(self, url, **kwargs):
        self.calls.append(("GET", url))
        return self.responses.pop(0)

    def post(self, url, data=None, **kwargs):
        self.calls.append(("POST", data))
        return self.responses.pop(0)


@pytest.fixture
def no_sleep(monkeypatch):
    monkeypatch.setattr(sources.time, "sleep", lambda seconds: None)


def test_request_json_retries_after_failure(no_sleep):
    session = _FakeSession([
        _FakeResponse(error=sources.requests.ConnectionError("down")),
        _FakeResponse({"ok": 1}),
    ])
    assert sources._request_json(session, "https://example.test") == {"ok": 1}
    assert len(session.calls) == 2


def test_request_json_raises_error_inside_ok_reply(no_sleep):
    # ArcGIS can report an error in a normal HTTP 200 reply.
    session = _FakeSession([_FakeResponse({"error": {"code": 400}})] * 5)
    with pytest.raises(RuntimeError, match="ArcGIS error"):
        sources._request_json(session, "https://example.test", {"f": "json"})
    assert len(session.calls) == 5


def _feature(object_id):
    return {"type": "Feature", "id": object_id, "properties": {}, "geometry": None}


def test_download_feature_layer_sorts_complete_download(no_sleep):
    session = _FakeSession([
        _FakeResponse({"objectIds": [2, 1]}),
        _FakeResponse({"features": [_feature(2), _feature(1)]}),
    ])
    data, reported = sources.download_feature_layer(session, "https://example.test/0")
    assert reported == 2
    assert [f["id"] for f in json.loads(data)["features"]] == [1, 2]


def test_download_feature_layer_rejects_missing_features(no_sleep):
    session = _FakeSession([
        _FakeResponse({"objectIds": [1, 2, 3]}),
        _FakeResponse({"features": [_feature(1), _feature(2)]}),
    ])
    with pytest.raises(RuntimeError, match="Downloaded 2 features but the server listed 3"):
        sources.download_feature_layer(session, "https://example.test/0")


def test_verify_command_exit_codes(monkeypatch, capsys):
    assert sources.main([]) == 0
    assert "checksum OK" in capsys.readouterr().out
    # A changed file must make the command (and make data-verify) fail.
    monkeypatch.setattr(sources, "verify_snapshots", lambda: {"stops": True, "calls": False})
    assert sources.main([]) == 1
    assert "calls: CHECKSUM MISMATCH" in capsys.readouterr().out


def test_load_snapshot_rejects_unknown_name():
    with pytest.raises(KeyError):
        sources.load_snapshot("arrests")


def test_verify_command_fails_when_source_missing_from_manifest(monkeypatch, capsys):
    monkeypatch.setattr(sources, "verify_snapshots", lambda: {"stops": True, "calls": True})
    assert sources.main([]) == 1
    assert "collisions: MISSING FROM MANIFEST" in capsys.readouterr().out
