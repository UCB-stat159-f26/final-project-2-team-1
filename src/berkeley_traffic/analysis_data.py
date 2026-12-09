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
