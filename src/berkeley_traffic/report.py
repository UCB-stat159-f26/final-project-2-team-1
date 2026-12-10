"""Load saved analysis results for the narrative report without recomputation.

The main report quotes numbers that notebooks 04 and 05 saved under
``outputs/tables``. These helpers read those tables, format estimates with
their intervals, render small Markdown tables without extra dependencies,
and check that every value typed into the narrative still matches its
saved source, so the report cannot drift silently from the analysis.
"""

from __future__ import annotations
import pandas as pd
from berkeley_traffic.sources import REPO_ROOT

TABLES = REPO_ROOT / 'outputs/tables'
FIGURES = REPO_ROOT / 'outputs/figures'


def load_table(name):
    """Return a saved CSV table from ``outputs/tables`` as a DataFrame.

    Parameters
    ----------
    name : str
        File stem, for example ``'model_results'``.

    Returns
    -------
    pandas.DataFrame
        The saved table. Tract identifiers are read as strings so that
        leading zeros in Census GEOIDs are preserved.
    """
    path = TABLES / f'{name}.csv'
    if not path.exists():
        raise FileNotFoundError(f'{path} is missing; run make all first')
    return pd.read_csv(path, dtype={'tract_id': str, 'omitted_tract': str})


def lookup_estimate(results, specification, term, scenario=None):
    """Return the row of ``results`` for one specification and term.

    Parameters
    ----------
    results : pandas.DataFrame
        A saved results table with ``specification`` and ``term`` columns,
        optionally with a ``scenario`` column (sensitivity tables).
    specification, term : str
        Model and coefficient names used by the modeling code.
    scenario : str, optional
        Sensitivity scenario name; required when the table has scenarios.

    Returns
    -------
    pandas.Series
        Exactly one matching row. Raises ``KeyError`` if none or several
        rows match, so a renamed term cannot be reported silently.
    """
    mask = (results.specification == specification) & (results.term == term)
    if scenario is not None:
        if 'scenario' not in results:
            raise KeyError('This results table has no scenario column')
        mask &= results.scenario == scenario
    rows = results.loc[mask]
    if len(rows) != 1:
        raise KeyError(f'Expected one row for {specification}/{term}/{scenario}, '
                       f'found {len(rows)}')
    return rows.iloc[0]


def format_estimate(row, decimals=2):
    """Format an estimate with its 95% interval, for example ``13.80 (9.37–20.04)``.

    Parameters
    ----------
    row : pandas.Series
        Row with ``estimate``, ``ci_lower`` and ``ci_upper`` entries.
    decimals : int
        Decimal places for all three numbers.

    Returns
    -------
    str
        Point estimate followed by the interval in parentheses, using a
        proper minus sign for negative values.
    """
    values = [float(row['estimate']), float(row['ci_lower']), float(row['ci_upper'])]
    if values[1] > values[2]:
        raise ValueError('Interval lower bound exceeds upper bound')
    text = [f'{v:.{decimals}f}'.replace('-', '−') for v in values]
    return f'{text[0]} ({text[1]}–{text[2]})'


def markdown_table(frame, decimals=2):
    """Render a DataFrame as a GitHub-style Markdown table.

    Parameters
    ----------
    frame : pandas.DataFrame
        Table to render; the index is ignored.
    decimals : int
        Decimal places for floating-point columns. Integers are shown with
        thousands separators and strings unchanged.

    Returns
    -------
    str
        Markdown text with a header row, an alignment row (numbers right
        aligned), and one line per row. Pipes inside cells are escaped.
    """
    if frame.empty:
        raise ValueError('Cannot render an empty table')
    columns = [str(c) for c in frame.columns]
    numeric = [pd.api.types.is_numeric_dtype(frame[c]) for c in frame.columns]

    def cell(value, is_number):
        if pd.isna(value):
            return ''
        if is_number and float(value).is_integer() and not isinstance(value, bool):
            return f'{int(value):,}'
        if is_number:
            return f'{float(value):.{decimals}f}'.replace('-', '−')
        return str(value).replace('|', '\\|')

    lines = ['| ' + ' | '.join(columns) + ' |',
             '| ' + ' | '.join('---:' if n else '---' for n in numeric) + ' |']
    for _, row in frame.iterrows():
        lines.append('| ' + ' | '.join(cell(row[c], n) for c, n in zip(frame.columns, numeric)) + ' |')
    return '\n'.join(lines)


def check_reported_values(expected, results, decimals=2):
    """Verify that values quoted in the narrative match the saved tables.

    Parameters
    ----------
    expected : dict
        Maps ``(specification, term)`` or ``(specification, term, scenario)``
        to the text the narrative states, in ``format_estimate`` form.
    results : pandas.DataFrame
        Saved results table used to look up each key.
    decimals : int
        Decimal places used when the narrative was written.

    Returns
    -------
    pandas.DataFrame
        One row per key with the stated and saved text and a ``match`` flag.
        Raises ``AssertionError`` listing every mismatch, so executing the
        report fails loudly if the analysis tables change.
    """
    rows = []
    for key, stated in expected.items():
        saved = format_estimate(lookup_estimate(results, *key), decimals)
        rows.append({'key': '/'.join(key), 'stated': stated, 'saved': saved,
                     'match': stated == saved})
    table = pd.DataFrame(rows)
    mismatches = table.loc[~table.match]
    if not mismatches.empty:
        raise AssertionError('Narrative values differ from saved results:\n'
                             + mismatches.to_string(index=False))
    return table
