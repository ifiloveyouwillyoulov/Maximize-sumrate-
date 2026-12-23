"""Time_Table4_10_12 - run time of the five methods of Table 4 under the same load (Thursday 10/12/2026).

Earlier times were measured in different batches (OPS-DE/GA/HGA with 8 runs in parallel, the
original DE and L-SHADE with 3), so they cannot be compared. Here every method runs on the same
20 test channels of one size, one after the other in one process; the three sizes run in
parallel (3 processes). Same seeds as the stored runs.
    cd python && OMP_NUM_THREADS=1 python3 -m metade.scenario.Time_Table4_10_12 FAMILY M K
Writes results/20_system_view/<family>/S1_M<M>_K<K>_time5.npz (key = method, 20 times in s).
With METADE_EVAL=load (Algorithm 1, added 14/12/2026) the file is ..._time5_load.npz.
"""
import os, sys, time
import numpy as np
from ..alg import run_ga, run_hga
from ..alg.Alg_LSHADE import run_lshade
from ..demo.common import PMAX, RESULTS, S
from ..functions import make_objective
from ..functions.build_rate_model import RateModel
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV
from .Scenario_ClassicDE_09_12 import classic_de

fam, M, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
GV.use_family(fam); pk = GH.picks(M, K); th = pk["pool"][pk["v1"]]
arms = ("OPS-DE", "GA", "HGA", "L-SHADE", "DE")
T = {a: [] for a in arms}
for seed in G0.TARGET_SEEDS:
    ch = G0.build_channel(seed, M, K); f = make_objective(GV.OBJ_NAME, ch, PMAX)
    init = np.random.default_rng(seed + 7000).random((20, K * (M + 2)))
    jobs = {"OPS-DE": lambda: G0.executor(f, th, seed + 7000, M, K),
            "GA": lambda: run_ga(f, S, M, K, 300, 20, rng=np.random.default_rng(seed + 9000)),
            "HGA": lambda: run_hga(f, S, M, K, 300, 20, rng=np.random.default_rng(seed + 9001)),
            "L-SHADE": lambda: run_lshade(f, init, 6020, np.random.default_rng(seed + 13000)),
            "DE": lambda: classic_de(f, init, np.random.default_rng(seed + 12000))}
    for a in arms:
        t0 = time.perf_counter(); jobs[a](); T[a].append(time.perf_counter() - t0)
np.savez(os.path.join(RESULTS, "20_system_view", fam, f"S1_M{M}_K{K}_time5" + ("_load" if RateModel.METHOD == "load" else "") + ".npz"), **{a: np.array(v) for a, v in T.items()})
print("done", M, K, {a: round(float(np.median(v)), 2) for a, v in T.items()}, flush=True)
