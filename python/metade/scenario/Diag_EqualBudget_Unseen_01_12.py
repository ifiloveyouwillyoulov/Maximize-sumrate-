"""GA/HGA on the unseen channels (8200-8219) at 6,020 calls (gen 300) - Tuesday 01/12/2026.

The holdout runs stored only the final GA/HGA value (8,500 calls). Rerun with the same seeds,
check the final value matches holdout.npz, keep the value at generation 300.
    METADE_INTERFERENCE=<associated|all> python3 -m metade.scenario.Diag_EqualBudget_Unseen_01_12 FAM M K
"""
import json, os, sys
import numpy as np
from ..alg import run_ga, run_hga
from ..demo.common import PMAX, S, RESULTS
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV

fam, M, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
GV.use_family(fam); GV._src_data(M, K)
h = dict(np.load(GH._path(M, K, "holdout.npz")))
out = {"GA300": [], "HGA300": [], "GA424": [], "HGA424": []}
for t, seed in enumerate(GH.HOLDOUT_SEEDS):
    f = make_objective(GV.OBJ_NAME, G0.build_channel(seed, M, K), PMAX)
    for a, (nm, alg) in enumerate((("GA", run_ga), ("HGA", run_hga))):
        _, _, conv = alg(f, S, M, K, G0.GA_GENS, POP, rng=np.random.default_rng(seed + 9000 + a))
        c = np.maximum.accumulate(conv)
        assert abs(c[-1] - h[nm][t]) <= 1e-6 * max(1.0, abs(c[-1])), (nm, t, c[-1], h[nm][t])
        out[nm + "300"].append(float(c[299])); out[nm + "424"].append(float(c[-1]))
folder = os.path.join(RESULTS, "15_guard_variants", "diag_equal_budget_01_12")
os.makedirs(folder, exist_ok=True)
json.dump(out, open(os.path.join(folder, f"unseen_{fam}_{M}_{K}.json"), "w"))
print("done", fam, M, K, flush=True)
