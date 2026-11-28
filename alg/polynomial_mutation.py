"""Polynomial mutation. Port of the recovered polynomial_mutation.m.

Mirror of matlab/alg/polynomial_mutation.m"""

import numpy as np


def polynomial_mutation(p, rng, eta_m=20.0):
    """Port of polynomial_mutation.m (mutation probability 1/dim)."""
    p = p.copy()
    d = p.size
    prob = 1.0 / d
    mp = 1.0 / (eta_m + 1.0)
    for i in range(d):
        if rng.random() <= prob:
            d1, d2 = p[i], 1.0 - p[i]
            r = rng.random()
            if r <= 0.5:
                val = 2.0 * r + (1.0 - 2.0 * r) * ((1.0 - d1) ** (eta_m + 1.0))
                dq = val ** mp - 1.0
            else:
                val = 2.0 * (1.0 - r) + 2.0 * (r - 0.5) * ((1.0 - d2) ** (eta_m + 1.0))
                dq = 1.0 - val ** mp
            p[i] = np.clip(p[i] + dq, 0.0, 1.0)
    return p
