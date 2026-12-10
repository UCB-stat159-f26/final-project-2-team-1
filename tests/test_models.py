import numpy as np
import pandas as pd
import pytest
from berkeley_traffic.models import fit_association_models


def synthetic_panel():
    rng = np.random.default_rng(66)
    ids = np.repeat(np.arange(12).astype(str), 8)
    stops = np.repeat(np.arange(12) * 40 + 100, 8) + rng.normal(0, 15, 96)
    data = pd.DataFrame({'tract_id': ids, 'month': list(map(str, range(8))) * 12,
                         'stop_count': stops, 'calls_total': rng.uniform(50, 400, 96),
                         'primary_eligible': True})
    mean = data.groupby('tract_id').stop_count.transform('mean')
    data['collision_count'] = 20 + 3 * mean / 100 - 2 * (stops - mean) / 100
    return data


def estimates(data):
    return fit_association_models(data).set_index(['specification', 'term']).estimate


def test_known_opposite_slopes_scaling_and_direct_contrast():
    data = synthetic_panel()
    result = estimates(data)
    for model in ['joint', 'joint_calls']:
        assert result[model, 'between'] == pytest.approx(3)
        assert result[model, 'within'] == pytest.approx(-2)
        assert result[model, 'between_minus_within'] == pytest.approx(5)
    assert result['within_fe', 'within'] == pytest.approx(-2)
    assert result['between', 'between'] == pytest.approx(3)
    data.stop_count *= 2
    assert estimates(data)['joint', 'between'] == pytest.approx(1.5)


def test_within_matches_explicit_tract_and_calendar_fixed_effects():
    data = synthetic_panel()
    data.collision_count += np.tile(np.arange(8), 12)
    x = np.column_stack([data.stop_count / 100, np.ones(len(data)),
                         pd.get_dummies(data.tract_id, drop_first=True),
                         pd.get_dummies(data.month, drop_first=True)]).astype(float)
    expected = np.linalg.lstsq(x, data.collision_count, rcond=None)[0][0]
    assert estimates(data)['within_fe', 'within'] == pytest.approx(expected)


def test_models_share_missing_calls_sample_and_reject_no_variation():
    data = synthetic_panel()
    data.loc[0, 'calls_total'] = np.nan
    result = fit_association_models(data)
    assert set(result.n_panel_observations) == {84}
    data.stop_count = 100
    with pytest.raises(ValueError, match='Rank-deficient'):
        fit_association_models(data)


@pytest.mark.parametrize('remove', ['between', 'within'])
def test_stops_without_between_or_within_variation_are_rejected(remove):
    data = synthetic_panel()
    mean = data.groupby('tract_id').stop_count.transform('mean')
    data['stop_count'] = data.stop_count - mean + 200 if remove == 'between' else mean
    with pytest.raises(ValueError, match='Rank-deficient'):
        fit_association_models(data)
