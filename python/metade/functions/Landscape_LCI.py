"""Landscape Correlation Index - the cheap proxy that was tried and ABANDONED.

####################################################################
#  DO NOT USE THIS AS A CRITERION, AND DO NOT CITE THE 0.9 / 0.7   #
#  THRESHOLDS THAT WERE ONCE PROPOSED FOR IT.                      #
####################################################################

Validated twice, independently: LCI ranks GeoMean as the MOST stable objective
while its ground-truth cross-transfer loss is the WORST of the three tested.
The cause is structural, not an implementation bug: GeoMean is a bottleneck
(min-sensitive) objective, so "which user is starved" is driven by the
association topology - fixed by the gene, identical across channels - far more
than by the channel data. That inflates the cross-realization correlation
regardless of whether transfer is actually safe.

The criterion Landscape Learning actually uses is the direct measurement in
Demo_LandscapeStability: learn theta* on one realization, apply it to another,
measure the % fitness lost against self-tuning.

Kept so the negative result stays reproducible. Reporting a failed proxy is
part of the contribution.

Mirror of matlab/Helpers/Landscape_{ComputeLCI,SampleFitness,
GenerateValidSamplePoints}.m
"""

import numpy as np
from scipy.stats import rankdata, spearmanr


def Landscape_GenerateValidSamplePoints(m_samples, num_sats, num_aps, num_ues,
                                        min_connections=1, rng=None):
    """Sample genes that are not degenerate (every user has >= min_connections)."""
    rng = np.random.default_rng() if rng is None else rng
    n_link = num_sats + num_aps
    n_bin = num_ues * n_link
    L = n_bin + num_ues
    pts = rng.random((m_samples, L))
    for s in range(m_samples):
        A = pts[s, :n_bin].reshape(num_ues, n_link)
        for k in range(num_ues):
            if np.sum(A[k] >= 0.5) < min_connections:
                idx = rng.choice(n_link, size=min_connections, replace=False)
                A[k, idx] = 0.5 + 0.5 * rng.random(min_connections)
        pts[s, :n_bin] = A.reshape(-1)
    return pts


def Landscape_SampleFitness(points, obj_func):
    """Evaluate a fixed sample set under one objective / one realization."""
    return np.array([obj_func(p) for p in points])


def Landscape_ComputeLCI(fitness_matrix):
    """Mean Spearman rank correlation across realizations. ABANDONED - see above."""
    F = np.asarray(fitness_matrix)
    n = F.shape[0]
    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            rho, _ = spearmanr(F[i], F[j])
            pairs.append(rho)
    pairs = np.array(pairs)
    return float(np.mean(pairs)), float(np.std(pairs)), pairs
