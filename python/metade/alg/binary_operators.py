"""Binary crossover / bit-flip mutation / tournament selection.

Ports of the recovered Crossover.m, Mutate.m and TournamentSelection.m.
These act on the association half of the gene only - applying real operators to
the whole gene was the bug that corrupted the binary segment."""

import numpy as np


def binary_crossover(x1, x2, rng, p_single=0.3, p_double=0.4):
    """Single / double / uniform crossover. Port of Crossover.m."""
    u = rng.random()
    d = x1.size
    if u < p_single:                                   # single point
        c = rng.integers(1, d)
        return np.r_[x1[:c], x2[c:]], np.r_[x2[:c], x1[c:]]
    if u < p_single + p_double:                        # double point
        c = np.sort(rng.choice(np.arange(1, d), size=2, replace=False))
        y1 = np.r_[x1[:c[0]], x2[c[0]:c[1]], x1[c[1]:]]
        y2 = np.r_[x2[:c[0]], x1[c[0]:c[1]], x2[c[1]:]]
        return y1, y2
    mask = rng.random(d) < 0.5                         # uniform
    return np.where(mask, x1, x2), np.where(mask, x2, x1)


def bitflip_mutation(x, rng, mu=0.02):
    """Port of Mutate.m — flip ceil(mu*n) randomly chosen bits."""
    y = x.copy()
    n = y.size
    k = int(np.ceil(mu * n))
    j = rng.choice(n, size=k, replace=False)
    y[j] = 1.0 - y[j]
    return y


def tournament(fitness, size, rng):
    """Port of TournamentSelection.m, adapted to maximisation."""
    n = fitness.size
    size = min(size, n)
    idx = rng.choice(n, size=size, replace=False)
    return int(idx[np.argmax(fitness[idx])])
