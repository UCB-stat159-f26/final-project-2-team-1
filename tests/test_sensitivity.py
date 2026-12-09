import pandas as pd
from berkeley_traffic.sensitivity import leave_one_tract_out, sensitivity_analyses
from test_models import synthetic_panel


def test_leave_one_out_recomputes_samples_and_contrasts():
    result = leave_one_tract_out(synthetic_panel())
    assert result.omitted_tract.nunique() == 12
    assert set(result.n_tracts) == {11}
    assert set(result.n_panel_observations) == {88}
    contrast = result.query("term == 'between_minus_within'").estimate
    assert (abs(contrast - 5) < 1e-9).all()


def test_sensitivity_periods_and_paired_samples():
    panel = synthetic_panel()
    panel['month'] = list(pd.period_range('2024-01', periods=8, freq='M').astype(str)) * 12
    results, draws, diagnostics, samples = sensitivity_analyses(panel, panel, replications=3)
    samples = samples.set_index('scenario')
    assert samples.loc['quarterly', 'n_observations'] == 24
    assert samples.loc['prior_month_exploratory', 'n_observations'] == 84
    assert samples.loc['concurrent_on_lag_sample', 'n_observations'] == 84
    assert set(results.query("scenario == 'quarterly'").outcome_period) == {'quarter'}
    assert diagnostics.success.all()
