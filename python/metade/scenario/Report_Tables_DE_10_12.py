"""Report_Tables_DE_10_12 - Tables 3 and 4 of main6 with the original DE and L-SHADE (Thursday 10/12/2026).

    cd python && python3 -m metade.scenario.Report_Tables_DE_10_12
Table 3 (tab:wtl): win/tie/loss of each method (row) against each opponent (column), per-size
two-sided Wilcoxon p < 0.05, direction from A12; GA/HGA at 6,020 calls (Report_Paper.cell_values).
Table 4 (tab:system): solutions at 10/10, 50/50, 70/150 on the test channels.
Writes results/23_lshade/TABLES_DE.md (markdown + LaTeX rows).
"""

import os

import numpy as np

from ..demo.common import RESULTS
from . import Scenario_GuardVariants as GV
from .Report_Paper import a12, cell_values, wilc

OUT = os.path.join(RESULTS, "23_lshade")
R_MIN = 4.5
OPP = (("GA", "GA"), ("HGA", "HGA"), ("LSHADE", "L-SHADE"), ("DE", "DE"), ("fresh", "MetaDE"))
ROWS = (("HMT", "OPS-DE"), ("Race", "Short-run pick"), ("Pool", "All-candidates"))


def data(fam):
    GV.use_family(fam)
    out = []
    for _, M, K in list(GV.CELLS):
        GV.use_family(fam)
        tgt, new, _, _ = cell_values(fam, M, K)
        de = np.load(os.path.join(RESULTS, "22_classic_de", fam, f"S1_M{M}_K{K}.npz"))
        ls = np.load(os.path.join(RESULTS, "23_lshade", fam, f"S1_M{M}_K{K}.npz"))
        tgt["DE"], new["DE"] = de["test|score"], de["unseen|score"]
        tgt["LSHADE"], new["LSHADE"] = ls["test|score"], ls["unseen|score"]
        out.append((tgt, new))
    return out


def wtl(cells, split, arm, opp):
    w = [0, 0, 0]
    for tgt, new in cells:
        d = tgt if split == "test" else new
        if opp not in d:
            return None
        x, y = d[arm], d[opp]
        p, a = wilc(x, y), a12(x, y)
        w[0 if (p < 0.05 and a > 0.5) else 2 if (p < 0.05 and a < 0.5) else 1] += 1
    return "/".join(map(str, w))


def table3():
    L, tex = ["## Table 3", "", "| scen. | method | chan. | " + " | ".join(o for _, o in OPP) + " |",
              "|---|---|---|" + "---|" * len(OPP)], []
    for scen, fam in (("S1 (17 sizes)", "floor45"), ("S1-small (4 sizes)", "floor45small")):
        cells = data(fam)
        tex.append(f"\\multicolumn{{7}}{{@{{}}l}}{{\\emph{{{scen}}}}} \\\\")
        for arm, name in ROWS:
            for split in ("test", "unseen"):
                v = [wtl(cells, split, arm, o) or "--" for o, _ in OPP]
                L.append(f"| {scen} | {name} | {split} | " + " | ".join(v) + " |")
                lab = name if split == "test" else ""
                tex.append(f"{lab} & {split} & " + " & ".join(v) + " \\\\")
            if arm != "Pool":
                tex.append("\\addlinespace[1pt]")
        tex.append("\\midrule" if fam == "floor45" else "")
    return L, tex


def table4():
    sv = os.path.join(RESULTS, "20_system_view", "floor45")
    L = ["## Table 4", "", "| A/U | method | met | sum | min | sat % | APs | time |", "|---|---|---|---|---|---|---|---|"]
    tex = []
    for M, K in ((10, 10), (50, 50), (70, 150)):
        a = np.load(os.path.join(sv, f"S1_M{M}_K{K}.npz"))
        b = np.load(os.path.join(sv, f"S1_M{M}_K{K}_de.npz"))
        tm = np.load(os.path.join(sv, f"S1_M{M}_K{K}_time5.npz"))      # same load for all five (Time_Table4_10_12)
        rows = []
        for arm, src in (("OPS-DE", a), ("GA", a), ("HGA", a), ("L-SHADE", b), ("DE", b)):
            sc, r = src[f"{arm}|score"], src[f"{arm}|rate"]
            feas = sc > 0
            rows.append([arm, int(feas.sum()), float(sc[feas].mean()) if feas.any() else np.nan,
                         float(r.min(1).mean()), float(100 * (src[f"{arm}|sat"] > 0).mean()),
                         float(src[f"{arm}|naps"].mean()), float(np.median(tm[arm]))])
        best = [max(rr[c] for rr in rows) for c in (1, 2, 3)]
        for i, rr in enumerate(rows):
            L.append(f"| {M}/{K} | {rr[0]} | {rr[1]} | {rr[2]:,.0f} | {rr[3]:.2f} | {rr[4]:.0f} | {rr[5]:.1f} | "
                     f"{rr[6]:.1f} |")
            cell = [f"{rr[1]}", f"{rr[2]:,.0f}", f"{rr[3]:.2f}"]
            cell = [f"\\textbf{{{c}}}" if np.isclose(rr[j + 1], best[j]) else c for j, c in enumerate(cell)]
            name = "Original DE" if rr[0] == "DE" else rr[0]
            first = f"{M}/{K}" if i == 0 else ""
            tex.append(f"{first:<7}& {name:<11} & " + " & ".join(cell) +
                       f" & {rr[4]:.0f} & {rr[5]:.1f} & {rr[6]:.1f} \\\\")
        tex.append("\\midrule")
    return L, tex[:-1]


def run():
    L3, t3 = table3()
    L4, t4 = table4()
    L = ["# Tables 3 and 4 with the original DE and L-SHADE (Thursday 10/12/2026)", ""] + L3 + ["", "```latex"] + \
        t3 + ["```", ""] + L4 + ["", "```latex"] + t4 + ["```"]
    open(os.path.join(OUT, "TABLES_DE.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    run()
