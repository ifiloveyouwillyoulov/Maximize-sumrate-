"""Scenario_Baselines_06_12 - simple reference points on the test channels (Sunday 06/12/2026).

Earlier works on this system show how much the optimisation adds over simple decisions:
GECCO '24 compares with "full association", GECCO '26 (QPSO-DE) with fixed decisions and random
search. Two such references, on the 20 test channels (8100-8119) of the 21 sizes of the paper
(floor45 + floor45small, associated interference model):
  FULL    every user served by the satellite and by every AP, full power (gene of all ones;
          also the first individual of the GA/HGA population)
  RANDOM  best of 6,020 uniform random genes (the same number of evaluations as OPS-DE),
          rng = seed + 11000
No new optimiser is run.

    cd python
    python3 -m metade.scenario.Scenario_Baselines_06_12 FAMILY M K
Writes results/21_baselines/<family>/S1_M<M>_K<K>.npz (FULL|score, FULL|rate, RANDOM|score,
RANDOM|rate, RANDOM|conv (20 x 301 best-so-far after each block of 20), time).
"""

import os
import sys
import time

import numpy as np

from ..demo.common import PMAX, RESULTS, S
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from ..functions._rate_helper import _decode_and_rate
from ..functions.gene_length import gene_length
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

CALLS = 6020
OUT = os.path.join(RESULTS, "21_baselines")


def run(fam, M, K):
    GV.use_family(fam)
    GH.picks(M, K)                       # sets the channel generator of this family and size
    L = gene_length(S, M, K)
    nt = len(G0.TARGET_SEEDS)
    res = {"FULL|score": np.zeros(nt), "FULL|rate": np.zeros((nt, K)),
           "RANDOM|score": np.zeros(nt), "RANDOM|rate": np.zeros((nt, K)),
           "RANDOM|conv": np.zeros((nt, CALLS // POP)), "RANDOM|time": np.zeros(nt)}
    for t, seed in enumerate(G0.TARGET_SEEDS):
        ch = G0.build_channel(seed, M, K)
        f = make_objective(GV.OBJ_NAME, ch, PMAX)
        full = np.ones(L)
        res["FULL|score"][t] = f(full)
        res["FULL|rate"][t] = _decode_and_rate(full, ch, PMAX)[2]
        rng = np.random.default_rng(seed + 11000)
        t0 = time.perf_counter()
        best, bg, conv = -np.inf, None, []
        for _ in range(CALLS // POP):
            for g in rng.random((POP, L)):
                v = f(g)
                if v > best:
                    best, bg = v, g
            conv.append(best)
        res["RANDOM|time"][t] = time.perf_counter() - t0
        res["RANDOM|score"][t] = best
        res["RANDOM|rate"][t] = _decode_and_rate(bg, ch, PMAX)[2]
        res["RANDOM|conv"][t] = conv
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"), **res)
    print("done", fam, M, K, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
