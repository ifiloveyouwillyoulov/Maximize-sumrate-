"""Report_LSHADE_10_12 - L-SHADE (population 20 -> 4) against the arms of main6 (Thursday 10/12/2026).

    cd python && python3 -m metade.scenario.Report_LSHADE_10_12
Reads results/23_lshade (Scenario_LSHADE_10_12) and the stored arms through
Report_Paper.cell_values (same numbers as Table 3 of main6: GA/HGA at 6,020 calls).
Writes results/23_lshade/LSHADE.md. Per-size two-sided Wilcoxon, p < 0.05, direction from A12.
"""

import os

import numpy as np

from ..demo.common import RESULTS
from . import Scenario_GuardVariants as GV
from .Report_Paper import a12, wilc

OUT = os.path.join(RESULTS, "23_lshade")
FAMS = (("S1", "floor45"), ("S1-small", "floor45small"))


def verdict(x, y):
    p, a = wilc(x, y), a12(x, y)
    return ("win" if a > 0.5 else "loss") if p < 0.05 else "tie", p, a


def run():
    from .Report_Paper import cell_values
    L = ["# L-SHADE (Tanabe & Fukunaga 2014, population 20 -> 4) - Thursday 10/12/2026", "",
         "Population 20 -> 4 (linear reduction), H = 6, p = 0.11, r_arc = 2.6; 6,020 evaluations per channel (same as OPS-DE, GA, HGA). Same initial "
         "population as OPS-DE on every channel. Verdicts are for **OPS-DE against L-SHADE** "
         "(and L-SHADE against GA/HGA/full MetaDE), per-size two-sided Wilcoxon, p < 0.05.", ""]
    tot = {}
    for scen, fam in FAMS:
        GV.use_family(fam)
        cells = [(M, K) for _, M, K in GV.CELLS]
        L += [f"## {scen} ({len(cells)} sizes)", "",
              "| A/U | met test L-SHADE / OPS-DE / GA / HGA / full | mean test L-SHADE / OPS-DE | OPS-DE vs L-SHADE test (A12, p) "
              "| OPS-DE vs L-SHADE unseen | L-SHADE vs GA test | L-SHADE vs HGA test | L-SHADE vs full test | time L-SHADE (s) |",
              "|---|---|---|---|---|---|---|---|---|"]
        w = {k: [0, 0, 0] for k in ("ops_t", "ops_u", "ga_t", "hga_t", "ga_u", "hga_u", "fresh_t")}
        met = {k: 0 for k in ("DE_t", "OPS_t", "GA_t", "HGA_t", "fresh_t", "DE_u", "OPS_u", "GA_u", "HGA_u")}
        for M, K in cells:
            GV.use_family(fam)
            tgt, new, _, _ = cell_values(fam, M, K)
            b = np.load(os.path.join(OUT, fam, f"S1_M{M}_K{K}.npz"))
            de_t, de_u = b["test|score"], b["unseen|score"]
            r = {"ops_t": verdict(tgt["HMT"], de_t), "ops_u": verdict(new["HMT"], de_u),
                 "ga_t": verdict(de_t, tgt["GA"]), "hga_t": verdict(de_t, tgt["HGA"]),
                 "ga_u": verdict(de_u, new["GA"]), "hga_u": verdict(de_u, new["HGA"]),
                 "fresh_t": verdict(de_t, tgt["fresh"])}
            for k, (v, _, _) in r.items():
                w[k][("win", "tie", "loss").index(v)] += 1
            for k, x in (("DE_t", de_t), ("OPS_t", tgt["HMT"]), ("GA_t", tgt["GA"]), ("HGA_t", tgt["HGA"]),
                         ("fresh_t", tgt["fresh"]), ("DE_u", de_u), ("OPS_u", new["HMT"]), ("GA_u", new["GA"]),
                         ("HGA_u", new["HGA"])):
                met[k] += int((x > 0).sum())
            f = lambda k: f"{r[k][0]} ({r[k][2]:.2f}, {r[k][1]:.1g})"
            L.append(f"| {M}/{K} | {(de_t > 0).sum()} / {(tgt['HMT'] > 0).sum()} / {(tgt['GA'] > 0).sum()} / "
                     f"{(tgt['HGA'] > 0).sum()} / {(tgt['fresh'] > 0).sum()} | {de_t.mean():.0f} / "
                     f"{tgt['HMT'].mean():.0f} | {f('ops_t')} | {f('ops_u')} | {f('ga_t')} | {f('hga_t')} | "
                     f"{f('fresh_t')} | {np.median(b['test|time']):.1f} |")
        n = len(cells)
        L += ["", f"Win/tie/loss over {n} sizes:",
              f"- OPS-DE vs L-SHADE: test {'/'.join(map(str, w['ops_t']))}, unseen {'/'.join(map(str, w['ops_u']))}",
              f"- L-SHADE vs GA: test {'/'.join(map(str, w['ga_t']))}, unseen {'/'.join(map(str, w['ga_u']))}",
              f"- L-SHADE vs HGA: test {'/'.join(map(str, w['hga_t']))}, unseen {'/'.join(map(str, w['hga_u']))}",
              f"- L-SHADE vs full MetaDE (test): {'/'.join(map(str, w['fresh_t']))}",
              f"- channels meeting the minimum rate, test (of {20 * n}): L-SHADE {met['DE_t']}, OPS-DE {met['OPS_t']}, "
              f"GA {met['GA_t']}, HGA {met['HGA_t']}, full MetaDE {met['fresh_t']}",
              f"- unseen (of {20 * n}): L-SHADE {met['DE_u']}, OPS-DE {met['OPS_u']}, GA {met['GA_u']}, HGA {met['HGA_u']}", ""]
        tot[scen] = (w, met)
    open(os.path.join(OUT, "LSHADE.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    run()
