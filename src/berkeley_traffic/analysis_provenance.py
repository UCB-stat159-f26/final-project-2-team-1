"""Record exact inputs, numerical settings, code and saved analysis artifacts."""

import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
from berkeley_traffic.bootstrap import SEED, REPLICATIONS
from berkeley_traffic.sources import REPO_ROOT


def write_analysis_manifest(root=REPO_ROOT):
    """Write and return deterministic analysis provenance for a repository Path.

    Called after notebook 05, this records SHA256 hashes of both panel inputs,
    frozen source manifests, analysis code/notebooks, environment, figures and
    tables. No timestamps or runtime durations enter numerical provenance.
    The manifest intentionally excludes itself and executed notebook copies.
    """
    root = Path(root)
    paths = [root / name for name in [
        'data/raw/manifest.json', 'data/reference/manifest.json',
        'data/processed/tract_month_panel.parquet',
        'data/processed/tract_month_panel_strict.parquet',
        'data/processed/study_tracts.geojson', 'environment.yml',
        'outputs/audits/bootstrap_diagnostics.csv',
        'outputs/audits/sensitivity_bootstrap_diagnostics.csv',
    ]]
    for pattern in ['src/berkeley_traffic/*.py', 'notebooks/0[345]_*.ipynb',
                    'outputs/figures/*.png', 'outputs/tables/*.csv', 'outputs/tables/*.parquet']:
        paths.extend(root.glob(pattern))
    manifest = {
        'seed': SEED, 'bootstrap_replications_per_scenario': REPLICATIONS,
        'resampling_unit': 'complete tract history; paired draws across specifications',
        'interval': 'percentile 2.5% and 97.5% of successful tract-bootstrap fits',
        'sample_rule': 'eligible observed stops/collisions/total calls; calendar periods shared by all input tracts',
        'quarterly_rule': 'three eligible observed months per tract-quarter, then common quarters',
        'lag_rule': 'same tract, immediately preceding eligible calendar month; no gap filling',
        'scaling': 'stop and call predictors divided by 100',
        'coverage_basis': 'snapshot_activity_assumption; reporting completeness unknown',
        'python': platform.python_version(),
        'software': {name: importlib.metadata.version(name) for name in
                     ['numpy', 'pandas', 'matplotlib', 'geopandas', 'pyarrow', 'nbclient']},
        'sha256': {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in sorted(set(paths))},
    }
    destination = root / 'outputs/audits/analysis_manifest.json'
    destination.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    return manifest
