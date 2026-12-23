"""Scenario_ClassicDE_09_12 - the original DE as a baseline (Wednesday 09/12/2026).

Original DE of Storn & Price (1997), DE/rand/1/bin:
    v = x_r0 + F (x_r1 - x_r2),  r0, r1, r2 distinct and different from i,
    binomial crossover with rate CR (one coordinate always from v), clip to [0,1]^D,
    the trial replaces x_i if its score is at least as high.
Standard setting F = 0.5, CR = 0.9; population n = 20 and 300 generations = 6,020 evaluations,
the same budget as OPS-DE, GA and HGA in main6.

Paired with OPS-DE: on every channel the initial population is the one OPS-DE starts from
(np.random.default_rng(seed + 7000), as in Scenario_Grid.executor); DE random numbers use
seed + 12000. Channels: 20 test (8100-8119) and 20 unseen (8200-8219) of the 21 sizes
(floor45small + floor45, associated interference model).

    cd python
    OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_ClassicDE_09_12 FAMILY M K
Writes results/22_classic_de/<family>/S1_M<M>_K<K>.npz with, for split in (test, unseen):
  <split>|score (20), <split>|conv (20 x 300), <split>|rate (20 x K), <split>|time (20).
"""

import os
import sys
import time

import numpy as np

from ..demo.common import PMAX, RESULTS
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from ..functions._rate_helper import _decode_and_rate
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

F, CR, GENS = 0.5, 0.9, 300
OUT = os.path.join(RESULTS, "22_classic_de")


def classic_de(f, init, rng):
    pop = init.copy()
    n, d = pop.shape
    fit = np.array([f(x) for x in pop])
    conv = np.zeros(GENS)
    for g in range(GENS):
        for i in range(n):
            r0, r1, r2 = rng.choice([j for j in range(n) if j != i], 3, replace=False)
            v = np.clip(pop[r0] + F * (pop[r1] - pop[r2]), 0.0, 1.0)
            mask = rng.random(d) <= CR
            mask[rng.integers(d)] = True
            trial = np.where(mask, v, pop[i])
            tf = f(trial)
            if tf >= fit[i]:
                pop[i], fit[i] = trial, tf
        conv[g] = fit.max()
    b = int(np.argmax(fit))
    return pop[b].copy(), float(fit[b]), conv


def run(fam, M, K):
    GV.use_family(fam)
    GH.picks(M, K)                                   # sets the channel generator of this family and size
    dim = K * (M + 2)
    res = {}
    for split, seeds in (("test", G0.TARGET_SEEDS), ("unseen", GH.HOLDOUT_SEEDS)):
        nt = len(seeds)
        sc, cv, rt, tm = np.zeros(nt), np.zeros((nt, GENS)), np.zeros((nt, K)), np.zeros(nt)
        for t, seed in enumerate(seeds):
            ch = G0.build_channel(seed, M, K)
            f = make_objective(GV.OBJ_NAME, ch, PMAX)
            init = np.random.default_rng(seed + 7000).random((POP, dim))
            t0 = time.perf_counter()
            gene, best, conv = classic_de(f, init, np.random.default_rng(seed + 12000))
            tm[t] = time.perf_counter() - t0
            sc[t], cv[t], rt[t] = best, conv, _decode_and_rate(gene, ch, PMAX)[2]
        res.update({f"{split}|score": sc, f"{split}|conv": cv, f"{split}|rate": rt, f"{split}|time": tm})
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"), **res)
    print("done", fam, M, K, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
