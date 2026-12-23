"""Diagnose_UserRates - how much does the hungriest user get under guard V1? (PROGRESS §33,
25/11/2026). Re-runs V1 (library θ chosen on the source channels, 300 generations, executor seed =
channel seed + 7000; deterministic) on the 20 target channels of every cell, checks that the final
value equals the stored one, and keeps the per-user rates of the returned solution.

Per cell: channels meeting the floor; the worst user's rate; on channels that MISS the floor: how
many users are below 4.5 Mbps, how many below 1 Mbps and below 0.01 Mbps ("served" threshold of
§27), and the worst user. GA / HGA / fresh worst-user rates come from the stored §32 / §27 runs
(data.npz 'minrate').

    python3 -m metade.scenario.Diagnose_UserRates [floor45|users400|all]
Writes results/15_guard_variants/<family folder>/USER_RATES_V1.md and user_rates_v1.npz
"""

import os
import sys
from multiprocessing import Pool

import numpy as np

from ..demo.common import PMAX
from ..functions import make_objective, per_user_rates
from ..functions.Func_MinRateConstrained import R_MIN_ITU
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV


def _cell(args):
    fam, M, K = args
    GV.use_family(fam)
    pk = GH.picks(M, K)
    d = pk["d"]
    theta = d["library"][pk["v1"]]
    rates, ok = [], True
    for t, seed in enumerate(G0.TARGET_SEEDS):
        rm = G0.build_channel(seed, M, K)
        f = make_objective(GV.OBJ_NAME, rm, PMAX)
        conv, gene = G0.executor(f, theta, seed + 7000, M, K)
        ok &= bool(np.isclose(conv[-1], d["race"][t, pk["v1"], -1]))
        rates.append(per_user_rates(gene, rm, PMAX))
    return M, K, np.array(rates), ok, d["minrate"], d["served"]


def run(fam):
    GV.use_family(fam)
    jobs = [(fam, M, K) for _, M, K in GV.CELLS if os.path.exists(GV._path(M, K, "summary.json"))]
    with Pool(7) as pool:
        res = pool.map(_cell, jobs)
    floor = fam == "floor45"
    L = [f"# Hungriest user under guard V1 — {GV.TITLE} (PROGRESS §33, 25/11/2026)", "",
         "V1 re-run on the 20 target channels (deterministic; the final value matches the stored run in "
         "every channel, column `check`). Rates in Mbps. Floor = 4.5 Mbps (ITU-R M.2410"
         + (", the objective's hard floor)." if floor else "; NOT in this objective, shown for scale)."),
         "Worst user: median over the 20 channels [min – max]. GA / HGA / fresh worst user from the stored "
         "runs.", ""]
    L += ["| M / K | check | feas (V1) | worst user V1 | worst user fresh | worst user GA | worst user HGA | "
          "users < 4.5 (median over channels) | users < 1 | users < 0.01 (unserved) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    if floor:
        L2 = ["", "## Channels where V1 misses the floor", "",
              "| M / K | channels | users below 4.5 Mbps (median / max) | of K users | worst user (median) | "
              "worst user (min) | users < 1 Mbps (max) | users < 0.01 Mbps (max) |",
              "|---|---|---|---|---|---|---|---|"]
    save = {}

    def q(x):
        return f"{np.median(x):.2f} [{np.min(x):.2f} – {np.max(x):.2f}]"

    for M, K, R, ok, mr, served in res:
        save[f"M{M}_K{K}"] = R
        worst = R.min(1)
        below = (R < R_MIN_ITU).sum(1)
        L.append(f"| {M} / {K} | {'ok' if ok else 'MISMATCH'} | {(below == 0).sum()} | {q(worst)} | {q(mr[0])} | "
                 f"{q(mr[2])} | {q(mr[3])} | {np.median(below):.0f} | {np.median((R < 1).sum(1)):.0f} | "
                 f"{np.median((R < 0.01).sum(1)):.0f} |")
        if floor:
            miss = below > 0
            if miss.any():
                Rm = R[miss]
                L2.append(f"| {M} / {K} | {miss.sum()} | {np.median(below[miss]):.0f} / {below[miss].max()} | {K} | "
                          f"{np.median(Rm.min(1)):.2f} | {Rm.min():.2f} | {(Rm < 1).sum(1).max()} | "
                          f"{(Rm < 0.01).sum(1).max()} |")
        print(M, K, ok, (below == 0).sum(), np.median(worst), flush=True)
    if floor:
        L += L2
    np.savez(os.path.join(GV.OUT, "user_rates_v1.npz"), **save)
    out = os.path.join(GV.OUT, "USER_RATES_V1.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    fam = sys.argv[1] if len(sys.argv) > 1 else "all"
    for f in (("floor45", "users400") if fam == "all" else (fam,)):
        run(f)
