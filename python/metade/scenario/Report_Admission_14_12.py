"""Report_Admission_14_12 - tables for Scenario_Admission_14_12 (Sunday 14/12/2026).
Per size: mean share of users served at >= 4.5 Mbps, mean sum rate of those users, and the
per-size Wilcoxon of the score J (users first, then sum rate) of OPS-DE(main6 θ) vs each method.
    cd python && python3 -m metade.scenario.Report_Admission_14_12
Writes results/17_full_interference/25_admission/ADMISSION.md."""
import os
import numpy as np
from ..functions.Func_Admission import C_USER
from .Report_CrossSize_14_12 import CELLS, verdict
from ..demo.common import RESULTS
from .Scenario_Admission_14_12 import ARMS

OUT = os.path.join(RESULTS, "17_full_interference", "25_admission")
from . import Scenario_Grid as G0


def main():
    L = ["# Admission control, full interference (Chủ Nhật 14/12/2026)", "",
         "Every user reaches every receiver. Score J = 1e5 × (users at ≥ 4.5 Mbps) + their sum rate.",
         "6,020 evaluations, 20 test channels. Cells: share of users served at the floor (%) / sum rate of",
         "those users (Mbps). Last columns: OPS-DE(main6 θ) vs the method, per-size Wilcoxon on J.", "",
         "| size | " + " | ".join(ARMS) + " | vs DE | vs GA | vs HGA | vs L-SHADE |",
         "|---|" + "---|" * (len(ARMS) + 4)]
    tally = {a: {"win": 0, "tie": 0, "loss": 0} for a in ("DE", "GA", "HGA", "L-SHADE")}
    best_count = {a: 0 for a in ARMS}
    for fam, M, K in CELLS:
        z = np.load(os.path.join(OUT, fam, G0.scenario_name(M, K) + ".npz"))
        J = {a: C_USER * z[f"{a}|n_ok"] + z[f"{a}|sum_ok"] for a in ARMS}
        cells = [f"{100 * z[f'{a}|n_ok'].mean() / K:.0f} / {z[f'{a}|sum_ok'].mean():,.0f}" for a in ARMS]
        means = {a: z[f"{a}|n_ok"].mean() for a in ARMS}
        best_count[max(means, key=means.get)] += 1
        vs = []
        for a in ("DE", "GA", "HGA", "L-SHADE"):
            v, _ = verdict(J[ARMS[0]], J[a])
            tally[a][v] += 1
            vs.append(v)
        L.append(f"| {M}/{K} | " + " | ".join(cells) + " | " + " | ".join(vs) + " |")
    L += ["", "OPS-DE(main6 θ) win/tie/loss over 21 sizes: "
          + ", ".join(f"vs {a} {t['win']}/{t['tie']}/{t['loss']}" for a, t in tally.items()),
          "Highest mean number of served users (sizes): " + ", ".join(f"{a} {n}" for a, n in best_count.items())]
    open(os.path.join(OUT, "ADMISSION.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[6:]))


if __name__ == "__main__":
    main()
