"""Report_MetaDEPH_14_12 - MetaDE with a growing inner horizon vs the stored full MetaDE (Thứ Hai 14/12/2026).

Future-work item 4. MetaDE-PH (alg/Alg_MetaDE_PH.py, 364,800 calls) against full MetaDE of
main6 ("fresh", 365,040 calls, same seed+50), the OPS-DE setting of main6 (HMT), GA and HGA at
6,020 calls, on the 20 test channels. Per-size Wilcoxon (two-sided, 0.05), direction from A12.
    cd python && python3 -m metade.scenario.Report_MetaDEPH_14_12
Writes results/26_metade_ph/REPORT.md and REPORT.json.
"""
import json, os
import numpy as np
from ..demo.common import RESULTS
from . import Scenario_Grid as G0
from .Report_CrossSize_14_12 import verdict
from .Report_Paper import cell_values

OUT = os.path.join(RESULTS, "26_metade_ph")
CELLS = (("floor45small", 3, 5), ("floor45", 10, 10), ("floor45", 30, 30), ("floor45", 50, 50),
         ("floor45", 50, 100), ("floor45", 70, 150), ("floor45", 100, 300))


def main():
    rows, js = [], {}
    tally = {k: {"win": 0, "tie": 0, "loss": 0} for k in ("fresh", "HMT", "GA", "HGA")}
    for fam, M, K in CELLS:
        tgt = cell_values(fam, M, K)[0]
        d = np.load(os.path.join(OUT, fam, G0.scenario_name(M, K) + ".npz"))
        ph = d["ph"]
        cell = {"PH": float(ph.mean()), "PH_time_s": float(np.median(d["time"])),
                "theta_F_median": float(np.median(d["theta"][:, 0]))}
        line = [f"{M}/{K}", f"{ph.mean():.1f}"]
        for k in ("fresh", "HMT", "GA", "HGA"):
            v, p = verdict(ph, np.asarray(tgt[k]))
            tally[k][v] += 1
            cell[k] = {"mean": float(np.mean(tgt[k])), "verdict": v, "p": p}
            line.append(f"{np.mean(tgt[k]):.1f} ({v})")
        line.append(f"{cell['PH_time_s']:.0f}")
        rows.append("| " + " | ".join(line) + " |")
        js[f"{fam}/{M}/{K}"] = cell
    head = ["# MetaDE-PH vs stored runs (Thứ Hai 14/12/2026)", "",
            "Mean score on the 20 test channels. In brackets: MetaDE-PH vs that method "
            "(win = MetaDE-PH better, Wilcoxon 0.05).", "",
            "| Size | MetaDE-PH | full MetaDE | OPS-DE | GA | HGA | PH time (s) |",
            "|---|---|---|---|---|---|---|"]
    tl = ["", "Tally (win/tie/loss of MetaDE-PH): " +
          "; ".join(f"{k} {t['win']}/{t['tie']}/{t['loss']}" for k, t in tally.items())]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "REPORT.md"), "w").write("\n".join(head + rows + tl) + "\n")
    json.dump({"cells": js, "tally": tally}, open(os.path.join(OUT, "REPORT.json"), "w"), indent=1)
    print("\n".join(head + rows + tl))


if __name__ == "__main__":
    main()
