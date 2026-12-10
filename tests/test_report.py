import pandas as pd
import pytest

from berkeley_traffic.report import (check_reported_values, format_estimate,
                                     load_table, lookup_estimate, markdown_table)


@pytest.fixture
def results():
    return pd.DataFrame({
        'specification': ['joint', 'joint', 'joint_calls'],
        'term': ['between', 'within', 'between'],
        'scenario': ['quarterly', 'quarterly', 'strict'],
        'estimate': [13.795958, -0.196283, 10.7042],
        'ci_lower': [9.3722, -2.62554, 0.76857],
        'ci_upper': [20.04409, 2.19506, 20.588],
    })


def test_format_estimate_uses_minus_and_en_dash(results):
    assert format_estimate(results.iloc[0]) == '13.80 (9.37–20.04)'
    assert format_estimate(results.iloc[1]) == '−0.20 (−2.63–2.20)'
    assert format_estimate(results.iloc[2], decimals=1) == '10.7 (0.8–20.6)'


def test_format_estimate_rejects_inverted_interval():
    row = pd.Series({'estimate': 1.0, 'ci_lower': 2.0, 'ci_upper': 1.0})
    with pytest.raises(ValueError):
        format_estimate(row)


def test_lookup_estimate_requires_exactly_one_row(results):
    row = lookup_estimate(results, 'joint', 'within', 'quarterly')
    assert row['estimate'] == pytest.approx(-0.196283)
    with pytest.raises(KeyError):
        lookup_estimate(results, 'joint', 'missing', 'quarterly')
    with pytest.raises(KeyError):
        lookup_estimate(results.drop(columns='scenario'), 'joint', 'between', 'quarterly')


def test_lookup_without_scenario_detects_duplicates(results):
    duplicated = pd.concat([results, results])
    with pytest.raises(KeyError):
        lookup_estimate(duplicated, 'joint', 'between')


def test_markdown_table_formats_numbers_and_escapes_pipes():
    frame = pd.DataFrame({'label': ['a|b', 'c'], 'count': [1200, 3], 'value': [1.2345, -0.5]})
    text = markdown_table(frame)
    lines = text.split('\n')
    assert lines[0] == '| label | count | value |'
    assert lines[1] == '| --- | ---: | ---: |'
    assert lines[2] == '| a\\|b | 1,200 | 1.23 |'
    assert lines[3] == '| c | 3 | −0.50 |'
    with pytest.raises(ValueError):
        markdown_table(frame.iloc[:0])


def test_check_reported_values_flags_drift(results):
    expected = {('joint', 'between', 'quarterly'): '13.80 (9.37–20.04)'}
    table = check_reported_values(expected, results)
    assert table.match.all()
    expected[('joint', 'within', 'quarterly')] = '0.00 (0.00–0.00)'
    with pytest.raises(AssertionError, match='joint/within/quarterly'):
        check_reported_values(expected, results)


def test_saved_primary_results_match_report_values():
    """The committed tables agree with the values the main report states."""
    primary = load_table('model_results')
    expected = {
        ('joint', 'between'): '13.60 (8.67–20.34)',
        ('joint', 'within'): '−0.20 (−2.63–2.20)',
        ('joint', 'between_minus_within'): '13.80 (9.37–20.04)',
        ('joint_calls', 'between_minus_within'): '10.70 (0.77–20.59)',
    }
    assert check_reported_values(expected, primary).match.all()
