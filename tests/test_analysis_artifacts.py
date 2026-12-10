"""Cross-check saved inference, samples, and provenance rather than snapshots."""
import hashlib
import json
import numpy as np
import pandas as pd
from berkeley_traffic.sources import REPO_ROOT


def test_analysis_manifest_hashes_match_saved_files():
    manifest = json.loads((REPO_ROOT / 'outputs/audits/analysis_manifest.json').read_text())
    assert manifest['seed'] == 1592026
    assert manifest['bootstrap_replications_per_scenario'] == 2000
    for name, expected in manifest['sha256'].items():
        assert hashlib.sha256((REPO_ROOT / name).read_bytes()).hexdigest() == expected, name


def test_analysis_manifest_lists_every_current_module_notebook_and_output():
    manifest = json.loads((REPO_ROOT / 'outputs/audits/analysis_manifest.json').read_text())
    current = set()
    for pattern in ['src/berkeley_traffic/*.py', 'notebooks/0[345]_*.ipynb',
                    'outputs/figures/*.png', 'outputs/tables/*.csv', 'outputs/tables/*.parquet']:
        current.update(str(path.relative_to(REPO_ROOT)) for path in REPO_ROOT.glob(pattern))
    assert not current - set(manifest['sha256']), sorted(current - set(manifest['sha256']))


def test_saved_intervals_and_contrasts_match_paired_replicates():
    for prefix in ['', 'sensitivity_']:
        table_name = 'model_results.csv' if not prefix else 'sensitivity_results.csv'
        result = pd.read_csv(REPO_ROOT / 'outputs/tables' / table_name)
        draws = pd.read_parquet(REPO_ROOT / 'outputs/tables' / f'{prefix}bootstrap_replicates.parquet')
        keys = (['scenario'] if prefix else []) + ['specification', 'term']
        quantiles = draws.groupby(keys).estimate.quantile([.025, .975]).unstack()
        actual = result.set_index(keys).loc[quantiles.index]
        np.testing.assert_allclose(actual.ci_lower, quantiles[.025])
        np.testing.assert_allclose(actual.ci_upper, quantiles[.975])
        paired = draws.loc[draws.specification.isin(['joint', 'joint_calls'])].pivot(
            index=(['scenario'] if prefix else []) + ['specification', 'replication'],
            columns='term', values='estimate')
        np.testing.assert_allclose(paired.between_minus_within, paired.between - paired.within)
        assert (actual.successful_replications + actual.failed_replications == 2000).all()


def test_sensitivity_counts_reconcile_with_primary_and_strict_inputs():
    samples = pd.read_csv(REPO_ROOT / 'outputs/tables/sensitivity_samples.csv').set_index('scenario')
    for scenario, name in [('quarterly', 'tract_month_panel.parquet'),
                           ('strict_geography', 'tract_month_panel_strict.parquet')]:
        panel = pd.read_parquet(REPO_ROOT / 'data/processed' / name)
        for output, column in [('stops', 'stop_count'), ('collisions', 'collision_count'), ('calls', 'calls_total')]:
            assert samples.loc[scenario, output] == panel[column].sum()
