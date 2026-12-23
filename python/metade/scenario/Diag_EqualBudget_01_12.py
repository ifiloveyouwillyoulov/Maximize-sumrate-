"""Tuned GA/HGA at 6,020 calls (gen 300) vs 8,500 (gen 424) vs OPS-DE (6,020), test channels."""
import sys, json, os
import numpy as np
os.environ["OMP_NUM_THREADS"] = "1"
from metade.scenario import Scenario_Robustness as SR, Scenario_GuardVariants as GV, Scenario_GuardHoldout as GH, Scenario_Grid as G0
from metade.demo.common import S
from metade.demo.Demo_FullPipeline import POP
fam, M, K = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
GV.use_family(fam)
r = dict(np.load(SR._path(M, K, "robust.npz")))
pick = SR.chosen(r)
pk = GH.picks(M, K); GV._src_data(M, K)
theta = pk["pool"][pk["v1"]]
out = {"ops": [], "ga300": [], "ga424": [], "hga300": [], "hga424": []}
for t, seed in enumerate(G0.TARGET_SEEDS):
    f = SR._f(seed, M, K)
    out["ops"].append(float(G0.executor(f, theta, seed + 7000, M, K)[0][-1]))
    for a, (nm, alg) in enumerate(SR.ALGS):
        _, best, conv = alg(f, S, M, K, G0.GA_GENS, POP, rng=np.random.default_rng(seed + 9000 + a), **SR.CFGS[pick[a]])
        c = np.maximum.accumulate(conv)
        assert abs(best - r["tuned_test"][a, t]) < 1e-6 * max(1, abs(best)), (best, r["tuned_test"][a, t])
        out[nm.lower() + "300"].append(float(c[299])); out[nm.lower() + "424"].append(float(best))
json.dump(out, open(f"results/15_guard_variants/diag_equal_budget_01_12/diag_{fam}_{M}_{K}.json", "w"))
print("done", fam, M, K)
