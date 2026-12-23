"""Simulated binary crossover on [0,1]. Port of the recovered sb_crossover.m.

Mirror of matlab/alg/sb_crossover.m"""

import numpy as np


def sbx(p1, p2, rng, eta_c=15.0, eps=1e-6):
    """Simulated binary crossover on [0,1]. Port of sb_crossover.m."""
    d = p1.size
    o1, o2 = p1.copy(), p2.copy()
    for i in range(d):
        if rng.random() <= 0.5 and abs(p1[i] - p2[i]) >= eps:
            y1, y2 = (p1[i], p2[i]) if p1[i] <= p2[i] else (p2[i], p1[i])
            r = rng.random()
            beta = 1.0 + (2.0 * (y1 - 0.0) / (y2 - y1))
            alpha = 2.0 - beta ** (-(eta_c + 1.0))
            betaq = ((r * alpha) ** (1.0 / (eta_c + 1.0)) if r <= 1.0 / alpha
                     else (1.0 / (2.0 - r * alpha)) ** (1.0 / (eta_c + 1.0)))
            o1[i] = np.clip(0.5 * ((y1 + y2) - betaq * (y2 - y1)), 0.0, 1.0)

            beta = 1.0 + (2.0 * (1.0 - y2) / (y2 - y1))
            alpha = 2.0 - beta ** (-(eta_c + 1.0))
            betaq = ((r * alpha) ** (1.0 / (eta_c + 1.0)) if r <= 1.0 / alpha
                     else (1.0 / (2.0 - r * alpha)) ** (1.0 / (eta_c + 1.0)))
            o2[i] = np.clip(0.5 * ((y1 + y2) + betaq * (y2 - y1)), 0.0, 1.0)
    return o1, o2
