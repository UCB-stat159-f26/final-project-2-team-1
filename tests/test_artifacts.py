"""Check that the published data artifacts are the outputs being handed over."""
import json
import pandas as pd
from berkeley_traffic.sources import REPO_ROOT, sha256_bytes
from berkeley_traffic.references import verify_references


def test_geographic_reference_files_match_their_manifest():
    assert set(verify_references()) == {'city', 'streets', 'intersections', 'tracts2020'}


def test_processed_manifest_matches_code_inputs_and_outputs():
    manifest = json.loads((REPO_ROOT / 'data/processed/artifact_manifest.json').read_text())
    for relative, expected in manifest['sha256'].items():
        assert sha256_bytes((REPO_ROOT / relative).read_bytes()) == expected, relative


def test_preparation_and_geographic_audits_partition_the_records():
    source_manifest = json.loads((REPO_ROOT / 'data/raw/manifest.json').read_text())
    prepared = pd.read_csv(REPO_ROOT / 'outputs/audits/event_preparation.csv')
    spatial = pd.read_csv(REPO_ROOT / 'outputs/audits/geographic_assignment.csv')
    for source, metadata in source_manifest['sources'].items():
        rows = prepared[prepared.source == source]
        assert rows.records.sum() == metadata['records']
        retained = rows.loc[rows.reason == 'retained', 'records'].sum()
        assert spatial.loc[spatial.source == source, 'events'].sum() == retained
