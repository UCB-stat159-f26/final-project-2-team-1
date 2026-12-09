"""OLS count associations separating between-tract and within-tract variation."""

import numpy as np
import pandas as pd
from berkeley_traffic.analysis_data import decompose_between_within, select_common_sample


def association_designs(panel, stop_column='stop_count'):
    """Return common sample and named OLS designs (X, y, tract IDs, term names).

    panel is a DataFrame; stop_column selects concurrent or lagged counts.
    Time indicators represent calendar year-month (or year-quarter), not just
    season. Within FE are removed by tract demeaning y, stops and time dummies.
    Joint models omit tract FE, which would absorb the between predictor.
    """
    sample = select_common_sample(panel, stop_column)
    data = decompose_between_within(sample, (stop_column, 'calls_total'))
    y = data.collision_count.to_numpy(dtype=float)
    ids = data.tract_id.to_numpy()
    time = pd.get_dummies(data.month, drop_first=True, dtype=float)
    time_within = time - time.groupby(data.tract_id).transform('mean')
    means = data.groupby('tract_id')[[stop_column, 'collision_count']].mean()
    between = data[f'{stop_column}_between'].to_numpy(dtype=float) / 100
    within = data[f'{stop_column}_within'].to_numpy(dtype=float) / 100
    calls_b = data.calls_total_between.to_numpy(dtype=float) / 100
    calls_w = data.calls_total_within.to_numpy(dtype=float) / 100
    y_within = y - data.groupby('tract_id').collision_count.transform('mean').to_numpy(dtype=float)
    designs = {
        'between': (np.column_stack([means[stop_column] / 100, np.ones(len(means))]),
                    means.collision_count.to_numpy(dtype=float), means.index.to_numpy(), ['between']),
        'within_fe': (np.column_stack([within, time_within]), y_within, ids, ['within']),
        'joint': (np.column_stack([between, within, np.ones(len(data)), time]),
                  y, ids, ['between', 'within']),
        'joint_calls': (np.column_stack([between, within, calls_b, calls_w, np.ones(len(data)), time]),
                        y, ids, ['between', 'within', 'calls_between', 'calls_within']),
    }
    return sample, designs


def solve_design(x, y):
    """Return finite full-rank OLS coefficients or raise ValueError explicitly.

    x is a 2D numeric design and y a 1D outcome. Singular designs (including
    exposures with no residual variation) cannot identify the requested slopes.
    """
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank < x.shape[1]:
        raise ValueError('Rank-deficient association design')
    if not np.isfinite(beta).all():
        raise ValueError('Nonfinite association estimate')
    return beta


def coefficient_rows(specification, beta, terms):
    """Convert identified slopes to records and append the direct B-minus-W contrast."""
    values = dict(zip(terms, beta[:len(terms)]))
    if 'between' in values and 'within' in values:
        values['between_minus_within'] = values['between'] - values['within']
    return [{'specification': specification, 'term': term, 'estimate': float(value)}
            for term, value in values.items()]


def fit_association_models(panel, stop_column='stop_count'):
    """Fit between, tract/time FE, joint, and calls-adjusted joint OLS models.

    Parameters are a count panel DataFrame and a stop-column name. Returns a
    tidy DataFrame with slopes, direct contrasts, sample sizes and units. All
    models use the same eligible common sample, including observed total calls.
    Stop and call slopes are per 100 additional recorded events per period;
    they are associations in collision counts, not causal effects or risk rates.
    Confidence intervals are supplied separately by whole-tract resampling.
    """
    sample, designs = association_designs(panel, stop_column)
    records = []
    for specification, (x, y, _, terms) in designs.items():
        for row in coefficient_rows(specification, solve_design(x, y), terms):
            row.update(n_observations=len(y), n_panel_observations=len(sample),
                       n_tracts=sample.tract_id.nunique(),
                       units='collisions per period per 100 ' +
                             ('calls' if row['term'].startswith('calls_') else 'stops'))
            records.append(row)
    return pd.DataFrame(records)
