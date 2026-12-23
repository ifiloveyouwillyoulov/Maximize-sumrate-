"""Scenario_CrossSize_14_12 - settings for a size that was never selected (Sunday 14/12/2026).

Leave-one-size-out over the 21 sizes of main6: the held-out size gets a setting built from the
OPS-DE settings of the other 20 sizes only, with no evaluation at the held-out size.
    "median": F and Cr = median of the 20, base / donor / difference count / crossover = mode.
    "trend":  as "median", but F from a least-squares line in log(A*U) over the 20.
Run on the 20 test channels (8100-8119) with the same initial population and random numbers as
OPS-DE (Scenario_Grid.executor), so the comparison with the own setting is paired.
    cd python && METADE_EVAL=load OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_CrossSize_14_12 FAMILY M K
Writes results/24_cross_size/<family>/S1_M<M>_K<K>.npz: thetas (2 x 6), final (2 x 20), rules.
A 4th argument "unseen" runs the 20 new channels (8200-8219) instead: ..._unseen.npz.
"""
import os, sys
import numpy as np
from ..demo.common import PMAX, RESULTS
from ..functions import make_objective
from . import Scenario_Grid as G0, Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV
from . import Scenario_PaperArea as PA

OUT = os.path.join(RESULTS, "24_cross_size")
CELLS = ([("floor45small", m, k) for m, k in PA.SMALL]
         + [("floor45", n, n) for n in PA.SWEEP] + [("floor45", m, k) for m, k in PA.SIZES]
         + [("floor45", m, k) for m, k in ((60, 125), (80, 200), (90, 250), (100, 300))])
RULES = ("median", "trend")


def all_thetas():
    out = {}
    for fam, M, K in CELLS:
        GV.use_family(fam)
        pk = GH.picks(M, K)
        out[(fam, M, K)] = np.array(pk["pool"][pk["v1"]], float)
    return out


def _mode(col):
    vals, cnt = np.unique(np.round(col).astype(int), return_counts=True)
    return float(vals[np.argmax(cnt)])               # ties -> smallest code


def loso_thetas(held):
    th = all_thetas()
    others = np.array([v for c, v in th.items() if c != held])
    size = np.array([np.log(c[1] * c[2]) for c in th if c != held])
    base = np.array([np.median(others[:, 0]), np.median(others[:, 1])]
                    + [_mode(others[:, j]) for j in range(2, 6)])
    a, b = np.polyfit(size, others[:, 0], 1)
    trend = base.copy()
    trend[0] = float(np.clip(a * np.log(held[1] * held[2]) + b, 0.0, 1.0))
    return np.vstack([base, trend])


def run(fam, M, K, split="test"):
    thetas = loso_thetas((fam, M, K))
    GV.use_family(fam)
    GH.picks(M, K)
    seeds = G0.TARGET_SEEDS if split == "test" else GH.HOLDOUT_SEEDS
    final = np.zeros((len(RULES), len(seeds)))
    for t, seed in enumerate(seeds):
        f = make_objective(GV.OBJ_NAME, G0.build_channel(seed, M, K), PMAX)
        for r, th in enumerate(thetas):
            final[r, t] = G0.executor(f, th, seed + 7000, M, K)[0][-1]
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ("" if split == "test" else "_unseen") + ".npz"),
             thetas=thetas, final=final, rules=np.array(RULES))
    print("done", fam, M, K, np.round(thetas, 3).tolist(), flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), *(sys.argv[4:5] or ["test"]))
