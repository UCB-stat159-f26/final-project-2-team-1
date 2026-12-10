import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from berkeley_traffic.plotting import plot_coefficient_intervals


def intervals():
    return pd.DataFrame({'estimate': [13.8, -0.2], 'ci_lower': [9.4, -2.6], 'ci_upper': [20.0, 2.2]})


def test_each_label_marks_its_own_interval():
    fig, ax = plot_coefficient_intervals(intervals(), ['Contrast', 'Within'], 'Title', 'Units')
    assert [label.get_text() for label in ax.get_yticklabels()] == ['Contrast', 'Within']
    segments = ax.collections[0].get_segments()
    np.testing.assert_allclose([s[:, 0] for s in segments], [[9.4, 20.0], [-2.6, 2.2]])
    assert (ax.get_title(), ax.get_xlabel()) == ('Title', 'Units')
    plt.close(fig)


@pytest.mark.parametrize('labels, column, value, message', [
    (['Only one'], None, None, 'one label'),
    (['Contrast', 'Within'], 'ci_upper', np.nan, 'one label'),
    (['Contrast', 'Within'], 'ci_lower', 25.0, 'lower bound'),
])
def test_invalid_intervals_are_rejected(labels, column, value, message):
    results = intervals()
    if column:
        results.loc[0, column] = value
    with pytest.raises(ValueError, match=message):
        plot_coefficient_intervals(results, labels, 'Title', 'Units')
