"""Scenario_SystemView_DE_10_12 - solutions of the original DE and L-SHADE for Table 4 (Thursday 10/12/2026).

The runs of Scenario_ClassicDE_09_12 and Scenario_LSHADE_10_12 kept scores and user rates only.
Table 4 (tab:system) also needs who is served by the satellite and how many APs serve each user,
so the test-channel runs are repeated exactly (same seeds) at the three sizes of the table, and
the scores are checked against the stored ones.

    cd python
    OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_SystemView_DE_10_12 FAMILY M K
Writes results/20_system_view/<family>/S1_M<M>_K<K>_de.npz with keys <arm>|rate, |sat, |naps, |pow,
|score, |time for arm in (DE, L-SHADE).
"""

import os
import sys
import time

import numpy as np

from ..alg.Alg_LSHADE import run_lshade
from ..demo.common import PMAX, RESULTS
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV
from .Scenario_ClassicDE_09_12 import classic_de
from .Scenario_SystemView import describe

OUT = os.path.join(RESULTS, "20_system_view")


def run(fam, M, K):
    GV.use_family(fam)
    GH.picks(M, K)
    dim = K * (M + 2)
    nt = len(G0.TARGET_SEEDS)
    ref = {"DE": np.load(os.path.join(RESULTS, "22_classic_de", fam, f"S1_M{M}_K{K}.npz"))["test|score"],
           "L-SHADE": np.load(os.path.join(RESULTS, "23_lshade", fam, f"S1_M{M}_K{K}.npz"))["test|score"]}
    res = {a: {"rate": np.zeros((nt, K)), "sat": np.zeros((nt, K)), "naps": np.zeros((nt, K)),
               "pow": np.zeros((nt, K)), "score": np.zeros(nt), "time": np.zeros(nt)} for a in ref}
    for t, seed in enumerate(G0.TARGET_SEEDS):
        ch = G0.build_channel(seed, M, K)
        f = make_objective(GV.OBJ_NAME, ch, PMAX)
        init = np.random.default_rng(seed + 7000).random((POP, dim))
        for arm in ref:
            t0 = time.perf_counter()
            if arm == "DE":
                g, best, _ = classic_de(f, init, np.random.default_rng(seed + 12000))
            else:
                g, best, _ = run_lshade(f, init, 6020, np.random.default_rng(seed + 13000))
            el = time.perf_counter() - t0
            assert np.isclose(best, ref[arm][t]), (arm, t, best, ref[arm][t])
            for k, v in describe(g, ch).items():
                res[arm][k][t] = v
            res[arm]["score"][t], res[arm]["time"][t] = best, el
    flat = {f"{a}|{k}": v for a in res for k, v in res[a].items()}
    np.savez(os.path.join(OUT, fam, G0.scenario_name(M, K) + "_de.npz"), **flat)
    print("done", fam, M, K, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
