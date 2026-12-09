"""Prespecified sensitivity comparisons on explicitly constructed samples."""

import pandas as pd
from berkeley_traffic.analysis_data import calendar_lag, complete_quarters, select_common_sample
from berkeley_traffic.bootstrap import bootstrap_associations, REPLICATIONS, SEED
from berkeley_traffic.models import fit_association_models


def sensitivity_analyses(primary, strict, replications=REPLICATIONS, seed=SEED):
    """Return sensitivity intervals, bootstrap draws, diagnostics and sample audit.

    Inputs are primary and strict monthly DataFrames, bootstrap count and seed.
    Quarterly aggregation changes the outcome/exposure period. The exploratory
    prior-month comparison also fits concurrent stops on the identical lagged
    sample. Every scenario recomputes means; identical tract IDs use paired draws
    across scenarios. Both joint models are always fit on common observations.
    """
    lagged = select_common_sample(calendar_lag(primary), 'stop_lag1')
    scenarios = {
        'quarterly': (complete_quarters(primary), 'stop_count', 'quarter'),
        'strict_geography': (strict, 'stop_count', 'month'),
        'prior_month_exploratory': (lagged, 'stop_lag1', 'month'),
        'concurrent_on_lag_sample': (lagged, 'stop_count', 'month'),
    }
    tables, draws, diagnostics, audits = [], [], [], []
    for scenario, (panel, exposure, period) in scenarios.items():
        sample = select_common_sample(panel, exposure)
        result, replicates, fits = bootstrap_associations(sample, exposure, replications, seed)
        result['units'] = result.units.str.replace('period', period)
        result['outcome_period'] = period
        result['exposure_period'] = 'preceding month' if exposure == 'stop_lag1' else period
        tables.append(result.assign(scenario=scenario))
        draws.append(replicates.assign(scenario=scenario))
        diagnostics.append(fits.assign(scenario=scenario))
        audits.append({'scenario': scenario, 'n_observations': len(sample),
                       'n_tracts': sample.tract_id.nunique(), 'n_periods': sample.month.nunique(),
                       'first_period': sample.month.min(), 'last_period': sample.month.max(),
                       'stops': sample.stop_count.sum(), 'collisions': sample.collision_count.sum(),
                       'calls': sample.calls_total.sum(), 'outcome_period': period})
    return pd.concat(tables, ignore_index=True), pd.concat(draws, ignore_index=True), \
        pd.concat(diagnostics, ignore_index=True), pd.DataFrame(audits)


def leave_one_tract_out(panel):
    """Return all joint-model slopes and contrasts after each tract is omitted.

    panel is a monthly DataFrame. Each refit recomputes means on its common
    sample. Estimates are influence diagnostics, not confidence intervals;
    no observation is automatically removed from the primary analysis.
    """
    sample = select_common_sample(panel)
    results = []
    for tract in sorted(sample.tract_id.unique()):
        fit = fit_association_models(sample.loc[sample.tract_id != tract])
        results.append(fit.loc[fit.specification.isin(['joint', 'joint_calls'])].assign(omitted_tract=tract))
    return pd.concat(results, ignore_index=True)
