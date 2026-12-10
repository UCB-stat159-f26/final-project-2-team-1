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


def test_common_sample_rejects_missing_keys_negative_counts_and_too_little_data():
    panel = sample_panel()
    with pytest.raises(ValueError, match='Missing tract or month'):
        select_common_sample(panel.assign(month=panel.month.where(panel.index != 0)))
    with pytest.raises(ValueError, match='nonnegative'):
        select_common_sample(panel.assign(collision_count=-panel.collision_count))
    with pytest.raises(ValueError, match='three tracts'):
        select_common_sample(panel.query("tract_id != 'c'"))
    one_eligible_month = panel.assign(primary_eligible=panel.month == '2024-01')
    with pytest.raises(ValueError, match='two common periods'):
        select_common_sample(one_eligible_month)


def test_calendar_lag_does_not_bridge_gaps_or_cross_tracts():
    from berkeley_traffic.analysis_data import calendar_lag
    panel = sample_panel().drop(index=1)
    lagged = calendar_lag(panel).set_index(['tract_id', 'month'])
    assert pd.isna(lagged.loc[('a', '2024-03'), 'stop_lag1'])
    assert pd.isna(lagged.loc[('b', '2024-01'), 'stop_lag1'])
    assert lagged.loc[('b', '2024-02'), 'stop_lag1'] == 2
    panel.loc[3, 'primary_eligible'] = False
    lagged = calendar_lag(panel).set_index(['tract_id', 'month'])
    assert pd.isna(lagged.loc[('b', '2024-02'), 'stop_lag1'])


def test_lags_and_quarters_follow_the_calendar_across_years():
    from berkeley_traffic.analysis_data import calendar_lag, complete_quarters
    months = ['2024-11', '2024-12', '2025-01', '2025-02', '2025-03', '2025-04']
    panel = pd.DataFrame({'tract_id': np.repeat(['a', 'b', 'c'], 6), 'month': months * 3,
                          'stop_count': np.arange(18.), 'collision_count': 1., 'calls_total': 10.,
                          'primary_eligible': True})
    lagged = calendar_lag(panel).set_index(['tract_id', 'month'])
    assert lagged.loc[('a', '2025-01'), 'stop_lag1'] == 1
    assert pd.isna(lagged.loc[('b', '2024-11'), 'stop_lag1'])
    quarters = complete_quarters(panel).set_index('tract_id')
    assert set(quarters.month) == {'2025Q1'}
    assert quarters.stop_count.tolist() == [2 + 3 + 4, 8 + 9 + 10, 14 + 15 + 16]


def test_quarters_require_three_eligible_observed_months():
    from berkeley_traffic.analysis_data import complete_quarters
    panel = sample_panel()
    full = complete_quarters(panel)
    assert full.stop_count.tolist() == [9, 18, 27]
    assert set(full.month) == {'2024Q1'}
    panel.loc[0, 'calls_total'] = np.nan
    panel.loc[3, 'primary_eligible'] = False
    assert complete_quarters(panel).tract_id.tolist() == ['c']
    assert complete_quarters(sample_panel().drop(index=8)).tract_id.tolist() == ['a', 'b']
