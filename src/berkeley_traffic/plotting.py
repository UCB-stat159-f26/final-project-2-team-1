"""Shared plot conventions for primary and sensitivity uncertainty intervals."""

import numpy as np
import matplotlib.pyplot as plt


def plot_coefficient_intervals(results, labels, title, xlabel, figsize=(10, 5)):
    """Return a figure/axis with estimates, interval segments and a zero line.

    Parameters
    ----------
    results : pandas.DataFrame
        Rows containing finite estimate, ci_lower and ci_upper columns.
    labels : sequence of str
        Human-readable labels in the same order as results.
    title, xlabel : str
        State the sample, period and coefficient units explicitly.
    figsize : tuple of float
        Width and height in inches.

    Returns
    -------
    tuple
        Matplotlib Figure and Axes. Callers save and display the figure.
        Intervals need not contain the point estimate (e.g. percentile bootstrap).
    """
    values = results[['estimate', 'ci_lower', 'ci_upper']].to_numpy(dtype=float)
    if len(labels) != len(values) or not np.isfinite(values).all():
        raise ValueError('Each finite interval requires one label')
    if (values[:, 1] > values[:, 2]).any():
        raise ValueError('Interval lower bound exceeds upper bound')
    fig, ax = plt.subplots(figsize=figsize, constrained_layout=True)
    positions = np.arange(len(values))
    ax.hlines(positions, values[:, 1], values[:, 2], color='#176878', linewidth=2)
    ax.scatter(values[:, 0], positions, color='#176878')
    ax.axvline(0, color='gray', linestyle='--')
    ax.set_yticks(positions, labels)
    ax.set(title=title, xlabel=xlabel)
    return fig, ax
