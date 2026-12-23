"""Scenario_LSHADE_10_12 - L-SHADE as a baseline (Thursday 10/12/2026).

L-SHADE (Tanabe & Fukunaga, CEC 2014; metade.alg.Alg_LSHADE) with population 20 -> 4 (linear
reduction), H = 6, p = 0.11, r_arc = 2.6, 6,020 evaluations per channel (same budget as OPS-DE, GA,
HGA, original DE). Same initial population as OPS-DE (np.random.default_rng(seed + 7000)); L-SHADE
random numbers seed + 13000. 20 test (8100-8119) + 20 unseen (8200-8219) channels of the 21 sizes.

    cd python
    OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_LSHADE_10_12 FAMILY M K
Writes results/23_lshade/<family>/S1_M<M>_K<K>.npz: <split>|score (20), <split>|conv (20 x 301,
best so far after 20, 40, ..., 6,020 evaluations), <split>|rate (20 x K), <split>|time (20).
"""

import os
import sys
import time

import numpy as np

from ..alg.Alg_LSHADE import run_lshade
from ..demo.common import PMAX, RESULTS
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from ..functions._rate_helper import _decode_and_rate
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

CALLS = 6020
OUT = os.path.join(RESULTS, "23_lshade")


def run(fam, M, K):
    GV.use_family(fam)
    GH.picks(M, K)                                   # sets the channel generator of this family and size
    dim = K * (M + 2)
    grid = np.arange(POP, CALLS + 1, POP) - 1
    res = {}
    for split, seeds in (("test", G0.TARGET_SEEDS), ("unseen", GH.HOLDOUT_SEEDS)):
        nt = len(seeds)
        sc, cv, rt, tm = np.zeros(nt), np.zeros((nt, grid.size)), np.zeros((nt, K)), np.zeros(nt)
        for t, seed in enumerate(seeds):
            ch = G0.build_channel(seed, M, K)
            f = make_objective(GV.OBJ_NAME, ch, PMAX)
            init = np.random.default_rng(seed + 7000).random((POP, dim))
            t0 = time.perf_counter()
            gene, best, trace = run_lshade(f, init, CALLS, np.random.default_rng(seed + 13000))
            tm[t] = time.perf_counter() - t0
            assert trace.size == CALLS and np.isclose(trace[-1], best)
            sc[t], cv[t], rt[t] = best, trace[grid], _decode_and_rate(gene, ch, PMAX)[2]
        res.update({f"{split}|score": sc, f"{split}|conv": cv, f"{split}|rate": rt, f"{split}|time": tm})
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"), **res)
    print("done", fam, M, K, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
