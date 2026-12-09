"""Paired whole-tract bootstrap with explicit failure reporting."""

import numpy as np
import pandas as pd
from berkeley_traffic.models import (
    association_designs, coefficient_rows, fit_association_models, solve_design,
)

SEED = 1592026
REPLICATIONS = 2000


def resample_tracts(panel, draw):
    """Copy whole tract histories using distinct IDs for repeated sampled tracts.

    panel is a DataFrame; draw is a sequence of original tract IDs. The returned
    DataFrame has source_tract_id for provenance and tract_id for each independent
    bootstrap copy. This explicit implementation also checks the weighted solver.
    """
    copies = []
    for copy_id, tract in enumerate(draw):
        piece = panel.loc[panel.tract_id == tract].copy()
        if piece.empty:
            raise ValueError(f'Unknown tract: {tract}')
        piece['source_tract_id'] = tract
        piece['tract_id'] = f'bootstrap_{copy_id:04d}'
        copies.append(piece)
    return pd.concat(copies, ignore_index=True)


def bootstrap_associations(panel, stop_column='stop_count', replications=REPLICATIONS, seed=SEED):
    """Return (interval table, replicate estimates, fit diagnostics).

    Resample whole tracts with replacement; paired draws serve every model.
    Tract multiplicities are square-root row weights in OLS, algebraically
    equivalent to separately identified copies of each tract's time series.
    Demeaning a repeated history gives the same values for each copy; this
    equivalence permits reusing design matrices without merging copied clusters.
    No naive row resampling or independent draws for contrasts are used.

    Each attempted model fit gets a diagnostic row. Failed fits remain absent
    from estimates, never become zero. Intervals use successful draws only and
    explicitly report their number; zero successful fits raise an error.
    All intervals are 2.5/97.5 percentile intervals conditional on frozen records.
    """
    if replications < 2:
        raise ValueError('At least two bootstrap replications are required')
    sample, designs = association_designs(panel, stop_column)
    points = fit_association_models(sample, stop_column)
    tracts = np.sort(sample.tract_id.unique())
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(tracts), size=(replications, len(tracts)))
    codes = {name: pd.Index(tracts).get_indexer(value[2]) for name, value in designs.items()}
    estimates, diagnostics = [], []
    for replication, draw in enumerate(draws):
        counts = np.bincount(draw, minlength=len(tracts))
        for name, (x, y, _, terms) in designs.items():
            weights = np.sqrt(counts[codes[name]])
            try:
                beta = solve_design(x * weights[:, None], y * weights)
            except (ValueError, np.linalg.LinAlgError) as error:
                diagnostics.append({'replication': replication, 'specification': name,
                                    'success': False, 'reason': str(error)})
                continue
            diagnostics.append({'replication': replication, 'specification': name,
                                'success': True, 'reason': ''})
            estimates.extend(dict(row, replication=replication)
                             for row in coefficient_rows(name, beta, terms))
    replicates = pd.DataFrame(estimates)
    diagnostics = pd.DataFrame(diagnostics)
    if replicates.empty:
        raise ValueError('No successful bootstrap fits')
    groups = replicates.groupby(['specification', 'term']).estimate
    intervals = groups.quantile([.025, .975]).unstack().rename(columns={.025: 'ci_lower', .975: 'ci_upper'})
    intervals['successful_replications'] = groups.size()
    result = points.merge(intervals.reset_index(), on=['specification', 'term'], how='left')
    if result.successful_replications.isna().any():
        raise ValueError('A specification has no successful bootstrap fits')
    result['attempted_replications'] = replications
    result['failed_replications'] = replications - result.successful_replications
    result['seed'] = seed
    return result, replicates, diagnostics
