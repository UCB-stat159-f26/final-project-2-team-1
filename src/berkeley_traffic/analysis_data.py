"""Explicit sample selection and count decomposition for association analyses."""

import numpy as np
import pandas as pd

COUNTS = ['stop_count', 'collision_count', 'calls_total']


def select_common_sample(panel, stop_column='stop_count'):
    """Return complete eligible rows on a common calendar across all tracts.

    Parameters
    ----------
    panel : pandas.DataFrame
        Unique tract_id/month rows with primary_eligible and numeric counts.
    stop_column : str
        Stop exposure, possibly a calendar-aware lag created separately.

    Returns
    -------
    pandas.DataFrame
        Sorted copy; missing counts are excluded, never converted to zero.
        A month is retained only if every input tract has an eligible row.
    """
    if panel[['tract_id', 'month']].isna().any().any():
        raise ValueError('Missing tract or month')
    if panel.duplicated(['tract_id', 'month']).any():
        raise ValueError('Duplicate tract-month rows')
    columns = list(dict.fromkeys([stop_column, 'collision_count', 'calls_total']))
    counts = panel[columns].astype(float)
    if (counts < 0).any().any() or np.isinf(counts.to_numpy()).any():
        raise ValueError('Counts must be finite and nonnegative when observed')
    valid = panel.primary_eligible.fillna(False) & counts.notna().all(axis=1)
    sample = panel.loc[valid].copy()
    sizes = sample.groupby('month').tract_id.nunique()
    common = sizes.index[sizes == panel.tract_id.nunique()]
    sample = sample.loc[sample.month.isin(common)].sort_values(['tract_id', 'month'])
    if sample.tract_id.nunique() < 3 or sample.month.nunique() < 2:
        raise ValueError('Need at least three tracts and two common periods')
    return sample.reset_index(drop=True)


def decompose_between_within(panel, columns=('stop_count', 'calls_total')):
    """Append tract means and deviations to a DataFrame without imputing values.

    Parameters are a pandas DataFrame with tract_id and numeric columns, and an
    iterable of column names. Returns a copy with COLUMN_between and
    COLUMN_within. Means use available observations; missing rows stay missing.
    Call sample selection first when comparing fitted specifications.
    """
    result = panel.copy()
    for column in columns:
        mean = result.groupby('tract_id')[column].transform('mean')
        result[f'{column}_between'] = mean
        result[f'{column}_within'] = result[column] - mean
    return result


def calendar_lag(panel):
    """Return panel with stop_lag1 from the same tract's preceding calendar month.

    A DataFrame with unique tract/month keys and primary_eligible is required.
    Missing months, missing stops, and ineligible preceding rows produce missing
    lags. Rows are never bridged across gaps or tracts. Current rows are retained
    so later common-sample selection can report their exclusion.
    """
    if panel.duplicated(['tract_id', 'month']).any():
        raise ValueError('Duplicate tract-month rows')
    previous = panel[['tract_id', 'month', 'stop_count', 'primary_eligible']].copy()
    previous['month'] = (pd.PeriodIndex(previous.month, freq='M') + 1).astype(str)
    previous['stop_lag1'] = previous.stop_count.where(previous.primary_eligible.fillna(False))
    return panel.merge(previous[['tract_id', 'month', 'stop_lag1']],
                       on=['tract_id', 'month'], how='left', validate='one_to_one')


def complete_quarters(panel):
    """Sum counts only for complete three-month eligible calendar quarters.

    Input is a monthly panel DataFrame. Returns tract-quarter rows with month
    holding year-quarter labels for the shared model interface. Missing counts
    or any ineligible month exclude the entire tract-quarter; sums never fill
    unknown months. Caller selects common quarters across tracts before fitting.
    """
    if panel.duplicated(['tract_id', 'month']).any():
        raise ValueError('Duplicate tract-month rows')
    data = panel.copy()
    data['quarter'] = pd.PeriodIndex(data.month, freq='M').asfreq('Q').astype(str)
    valid = data.primary_eligible.fillna(False) & data[COUNTS].notna().all(axis=1)
    groups = data.loc[valid].groupby(['tract_id', 'quarter'])
    totals = groups[COUNTS].sum(min_count=3)
    totals = totals.loc[groups.size() == 3].reset_index().rename(columns={'quarter': 'month'})
    totals['primary_eligible'] = True
    return totals
