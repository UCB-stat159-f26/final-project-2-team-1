import numpy as np
import pandas as pd
from berkeley_traffic.bootstrap import bootstrap_associations, resample_tracts
from berkeley_traffic.models import fit_association_models
from test_models import synthetic_panel


def test_duplicate_draws_have_distinct_complete_histories():
    data = synthetic_panel()
    result = resample_tracts(data, ['0', '0', '1'])
    assert result.tract_id.nunique() == 3
    assert result.groupby('tract_id').size().tolist() == [8, 8, 8]
    assert result.source_tract_id.tolist()[:16] == ['0'] * 16


def test_weighted_bootstrap_matches_explicit_copies_and_is_reproducible():
    data = synthetic_panel()
    first = bootstrap_associations(data, replications=4, seed=8)
    second = bootstrap_associations(data, replications=4, seed=8)
    for a, b in zip(first, second):
        pd.testing.assert_frame_equal(a, b)
    ids = np.sort(data.tract_id.unique())
    draw = np.random.default_rng(8).integers(0, len(ids), size=len(ids))
    explicit = fit_association_models(resample_tracts(data, ids[draw]))
    weighted = first[1].query('replication == 0')
    np.testing.assert_allclose(explicit.estimate, weighted.estimate, atol=1e-10)
    paired = first[1].query("specification == 'joint'").pivot(index='replication', columns='term', values='estimate')
    np.testing.assert_allclose(paired.between_minus_within, paired.between - paired.within)
    assert first[2].success.all()


def test_rank_failures_are_reported_not_replaced_with_zero():
    data = synthetic_panel().query("tract_id in ['0', '1', '2']")
    result, replicates, diagnostics = bootstrap_associations(data, replications=30, seed=9)
    assert (~diagnostics.success).any()
    assert diagnostics.loc[~diagnostics.success, 'reason'].str.contains('Rank-deficient').all()
    assert (result.successful_replications + result.failed_replications == 30).all()
    assert len(replicates) < 30 * len(result)
