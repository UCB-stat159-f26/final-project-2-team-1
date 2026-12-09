import numpy as np
import pandas as pd
import pytest
from berkeley_traffic.analysis_data import decompose_between_within, select_common_sample


def sample_panel():
    return pd.DataFrame({
        'tract_id': np.repeat(['a', 'b', 'c'], 3),
        'month': ['2024-01', '2024-02', '2024-03'] * 3,
        'stop_count': [1., 3., 5., 2., 6., 10., 3., 9., 15.],
        'collision_count': [1.] * 9, 'calls_total': [10.] * 9,
        'primary_eligible': True,
    })


def test_hand_calculated_decomposition_and_missing():
    panel = sample_panel()
    panel.loc[0, 'calls_total'] = np.nan
    result = decompose_between_within(panel)
    np.testing.assert_allclose(result.stop_count_between, [3]*3 + [6]*3 + [9]*3)
    np.testing.assert_allclose(result.stop_count_within[:3], [-2, 0, 2])
    np.testing.assert_allclose(result.groupby('tract_id').stop_count_within.mean(), 0)
    assert pd.isna(result.loc[0, 'calls_total_within'])
    assert 'stop_count_between' not in panel


def test_common_sample_excludes_missing_month_for_every_tract():
    panel = sample_panel()
    panel.loc[0, 'calls_total'] = np.nan
    result = select_common_sample(panel)
    assert len(result) == 6
    assert set(result.month) == {'2024-02', '2024-03'}
    assert panel.calls_total.isna().sum() == 1


def test_duplicate_and_infinite_counts_rejected():
    panel = sample_panel()
    with pytest.raises(ValueError, match='Duplicate'):
        select_common_sample(pd.concat([panel, panel.iloc[:1]]))
    panel.loc[0, 'stop_count'] = np.inf
    with pytest.raises(ValueError, match='finite'):
        select_common_sample(panel)
