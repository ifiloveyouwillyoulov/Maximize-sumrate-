"""Check_Selection_06_12 - does the OPS-DE choice pick a good setting on the test channels? (Sunday 06/12/2026)

For each of the 21 sizes (floor45 + floor45small), the 5 library settings are run on the 20 test
channels for 300 generations (d["race"], shape 20 x 5 x 300). Per channel the 5 final scores are
ranked (1 = best, ties share the average rank). Compared choices:
  OPS-DE      the setting chosen on the training channels (pk["v1"])
  hindsight   the single setting with the best mean rank on the test channels (an upper bound)
  random      expected rank of a random setting = 3.00
  short run   per channel, the setting best after 30 generations (what Short-run pick continues)

    cd python && python3 -m metade.scenario.Check_Selection_06_12
Writes results/16_paper/SELECTION_CHECK.md
"""

import os

import numpy as np
from scipy.stats import rankdata

from ..demo.common import RESULTS
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

SHORT = 30


def one(fam, M, K):
    GV.use_family(fam)
    pk = GH.picks(M, K)
    race = pk["d"]["race"]
    final = race[:, :, -1]
    rk = np.vstack([rankdata(-row) for row in final])           # 20 x 5
    v1 = pk["v1"]
    short = np.argmax(race[:, :, SHORT - 1], axis=1)
    best = rk == 1
    return {
        "ops": rk[:, v1].mean(), "hind": rk.mean(0).min(), "short": rk[np.arange(len(rk)), short].mean(),
        "ops_best": best[:, v1].sum(), "short_best": best[np.arange(len(rk)), short].sum(),
        "rand_best": best.sum() / rk.shape[1],
    }


def run():
    rows = []
    for fam in ("floor45small", "floor45"):
        GV.use_family(fam)
        for _, M, K in list(GV.CELLS):
            rows.append(((M, K), one(fam, M, K)))
    rows.sort(key=lambda r: (r[0][1], r[0][0]))
    L = ["# Selection check on the test channels (Sunday 06/12/2026)", "",
         "Rank of the chosen setting among the 5 library settings after 300 generations (1 = best); "
         "random = 3.00. 'best' = channels (of 20) on which the chosen setting is rank 1.", "",
         "| A/U | OPS-DE rank | hindsight | short run | OPS-DE best | short best | random best |",
         "|---|---|---|---|---|---|---|"]
    for (M, K), r in rows:
        L.append(f"| {M}/{K} | {r['ops']:.2f} | {r['hind']:.2f} | {r['short']:.2f} | {r['ops_best']} | "
                 f"{r['short_best']} | {r['rand_best']:.1f} |")
    m = {k: np.mean([r[k] for _, r in rows]) for k in rows[0][1]}
    L += ["", f"Mean over {len(rows)} sizes: OPS-DE {m['ops']:.2f}, hindsight {m['hind']:.2f}, random 3.00, "
          f"short run {m['short']:.2f}; best on {m['ops_best']:.1f} / {m['short_best']:.1f} / "
          f"{m['rand_best']:.1f} of 20 channels.",
          f"Short run worse than random at {sum(r['short'] > 3 for _, r in rows)} sizes; "
          f"OPS-DE better than random at {sum(r['ops'] < 3 for _, r in rows)} sizes."]
    open(os.path.join(RESULTS, "16_paper", "SELECTION_CHECK.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    run()
