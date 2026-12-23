"""Scenario_PaperArea - the Scenario_PaperScale comparison at the coverage area of the
reference papers instead of the inherited 20 x 20 km.

Area (20/11/2026). The recovered MATLAB demo drops APs and users in a 20 km x 20 km square
(400 km^2). The papers of the same group use far smaller areas:
    TAES '25 (source of GA/HGA)   up to 50 APs / 70 users,  15 km^2
    TCOM '26                      up to 70 APs / 50 users,  15 km^2
    GECCO '26 (QPSO-DE)           up to 30 APs / 60 users,  20 km^2
Here the square has side sqrt(15) km. The AP path loss stays `uma_r14`, whose constants
equal the TAES '25 model (-8.5 - 20 log10 fc - 38.63 log10 d).

Objective: sum-rate with R_k >= 4.5 Mbps for every user (sumrate_minrate45). A GA probe
(30k calls, 5 channels) finds the floor feasible on 4-5 of 5 channels at every size below.

Sizes (APs M, users K):
    30 / 24   GECCO '24        30 / 60   GECCO '26        50 / 70   TAES '25
    70 / 50   TCOM '26         50 / 100, 70 / 150   larger than any paper

    python3 -m metade.scenario.Scenario_PaperArea 30 24 [floor45]
    python3 -m metade.scenario.Scenario_PaperArea plot [floor45]
Writes results/14_paper_area/<objective>/uma_taes25_15km2/S1_M<M>_K<K>/
(same layout as 13_paper_scale; scaled_generations/ is the table to read).
"""

import json
import math
import os
import sys

from ..demo.common import RESULTS
from . import Scenario_Grid as G0
from . import Scenario_GridScaled as GS
from .Scenario_PaperScale import OBJECTIVE

ROOT = os.path.join(RESULTS, "14_paper_area")
AREA_KM = math.sqrt(15.0)                     # square side, km -> 15 km^2
SUBDIR = "uma_taes25_15km2"
SIZES = ((30, 24), (30, 60), (50, 70), (70, 50), (50, 100), (70, 150))


def _select(obj):
    G0.AP_PATHLOSS = "uma_r14"
    G0.AREA_KM = AREA_KM                      # build_channel reads this module global
    G0.ROOT = GS.ROOT = os.path.join(ROOT, obj, SUBDIR)


def run(M, K, obj="floor45"):
    _select(obj)
    G0.run(M, K, OBJECTIVE[obj])
    GS.run(M, K, OBJECTIVE[obj])


def _summary(M, K, obj):
    _select(obj)
    p = os.path.join(G0.ROOT, G0.scenario_name(M, K), "scaled_generations", "summary.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as h:
        return json.load(h)


def write_overview(obj="floor45"):
    floor = obj.startswith("floor45")
    L = [f"# Paper area (15 km²) — {obj}", "",
         ("Sum-rate with every R_k >= 4.5 Mbps (ITU-R M.2410). `feas` = channels where the "
          "arm meets the floor; Mbps columns average only those channels. " if floor else "") +
         "1 satellite, AP path loss `uma` (= TAES '25), 20 target channels per row. "
         "Generations scaled to gene length (G = 300 K(S+M)/110); guard, GA and HGA get "
         "equal calls, fresh MetaDE 365,040. GA/HGA in the configuration of the recovered "
         "GECCO '24 / TAES '25 code (not tuned).", "",
         "| M | K | G | Calls/arm | GA | HGA | Guard k=5 | Fresh | Guard vs GA p | "
         "Guard vs HGA p | Guard: sat only / AP only / both / not served |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]

    def cell(st, bold=False):
        b = "**" if bold else ""
        if not floor:
            return f"{b}{st['mean_value']:.2f}{b}"
        mv = st.get("mean_value_feasible")
        return f"{b}{mv:.2f}{b} ({st['feasible']}/20)" if mv is not None else "— (0/20)"

    for M, K in SIZES:
        r = _summary(M, K, obj)
        if r is None:
            continue
        a = r["arms"]
        mx = a["Guard k=5"].get("link_mix")
        mix = " / ".join(f"{100 * v:.0f}" for v in mx.values()) + " %" if mx else "—"
        name = G0.scenario_name(M, K)
        L.append(f"| {M} | [{K}]({SUBDIR}/{name}/scaled_generations/table.md) "
                 f"| {r['generations']} | {r['calls_per_arm']:,} "
                 f"| {cell(a['GA'])} | {cell(a['HGA'])} "
                 f"| {cell(a['Guard k=5'], True)} | {cell(a['Fresh MetaDE'])} "
                 f"| {a['GA']['wilcoxon_p']:.2g} | {a['HGA']['wilcoxon_p']:.2g} | {mix} |")
    folder = os.path.join(ROOT, obj)
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, "OVERVIEW.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


# ---- N = K sweep (21/11/2026): GECCO '24 Fig. 3 sweeps N = K from 10 to 50 -------------
# Only the fixed 8,500-call comparison (Scenario_Grid.run); no scaled-generation batch.
SWEEP = (10, 20, 30, 40, 50, 70, 100)
SWEEP_SUBDIR = "nk_sweep_15km2"


def _select_sweep(obj):
    _select(obj)
    G0.ROOT = GS.ROOT = os.path.join(ROOT, obj, SWEEP_SUBDIR)


def run_sweep(n, obj="floor45"):
    _select_sweep(obj)
    G0.run(n, n, OBJECTIVE[obj])


def _cell_row(f, link):
    """One overview row from a Scenario_Grid data.npz (8,500-call comparison)."""
    import numpy as np
    from scipy.stats import wilcoxon

    def p(x, y):
        return wilcoxon(x, y).pvalue if np.any(x != y) else 1.0

    b = np.load(f)
    if not b["done"].all():
        return None
    i = np.arange(len(b["fresh"]))
    F, G = b["fresh"], b["race"][i, b["lead"], -1]
    A, H = b["conv_GA"][:, -1], b["conv_HGA"][:, -1]
    both = (F > 0) & (G > 0)
    sr = f"{G[both].mean():.0f} / {F[both].mean():.0f} ({both.sum()})" if both.any() else "—"
    return (f"| {link} | {(F > 0).sum()} / {(G > 0).sum()} / {(A > 0).sum()} / {(H > 0).sum()} "
            f"| {(G > A).sum()} ({p(G, A):.2g}) | {(G > H).sum()} ({p(G, H):.2g}) "
            f"| {(G > F).sum()} ({p(G, F):.2g}) | {sr} |")


def _write_cells_overview(title, cells, subdir, out_name, obj, first_col="N = K"):
    L = [title, "",
         "Guard k=5, GA and HGA get 8,500 calls per channel; fresh MetaDE 365,040. GA/HGA in the "
         "configuration of the recovered GECCO '24 / TAES '25 code (not tuned). `feas` = channels "
         "(of 20) meeting R_k >= 4.5 Mbps for every user. Wins = channels where the guard's final "
         "value is higher (feasible beats infeasible; among infeasible, smaller shortfall wins).", "",
         f"| {first_col} | feas fresh / guard / GA / HGA | guard > GA (p) | guard > HGA (p) | "
         "guard > fresh (p) | sum-rate guard / fresh, both feasible (Mbps) |",
         "|---|---|---|---|---|---|"]
    for M, K, label in cells:
        name = G0.scenario_name(M, K)
        f = os.path.join(ROOT, obj, subdir, name, "data.npz")
        if os.path.exists(f):
            row = _cell_row(f, f"[{label}]({subdir}/{name}/table.md)")
            if row:
                L.append(row)
    out = os.path.join(ROOT, obj, out_name)
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


def write_sweep_overview(obj="floor45"):
    _write_cells_overview(f"# N = K sweep at 15 km² — {obj}, 8,500 calls",
                          [(n, n, str(n)) for n in SWEEP], SWEEP_SUBDIR, "SWEEP_OVERVIEW.md", obj)


# ---- right arm of the "U" (22/11/2026) ------------------------------------------------
# Feasibility frontier at 15 km^2: GA meets the floor on ~40-70 % of channels along
# M ~ 3.3 K^0.6 (fit to 10/10, 20/20, 30/60, 50/100, 70/150). Guard beat GA/HGA at 10/10 and
# 70/150 but lost at 20/20, 30/60, 50/100. These cells continue the curve to larger K.
# Only the 8,500-call comparison; written next to the six paper-area cells (SUBDIR).
RIGHT_NEW = ((60, 125), (80, 200), (90, 250), (100, 300), (120, 400))
RIGHT_ALL = ((50, 100), (60, 125), (70, 150), (80, 200), (90, 250), (100, 300), (120, 400))


# Small sizes of the compared papers (Sunday 29/11/2026): GECCO '24 Sec. 6.1 uses K = 5 users
# with N = 3, 4, 5 APs; GECCO '26 uses N = K = 5, 10, 15. 10/10 is already in the sweep.
SMALL = ((3, 5), (4, 5), (5, 5), (15, 15))
SMALL_SUBDIR = "small_15km2"


def run_small(M, K, obj="floor45"):
    _select(obj)
    G0.ROOT = GS.ROOT = os.path.join(ROOT, obj, SMALL_SUBDIR)
    G0.run(M, K, OBJECTIVE[obj])


# 20 km^2 of GECCO '26 (Monday 30/11/2026): its sizes N = K = 5, 10, 15 and 30 APs / 60 users,
# on a square of side sqrt(20) km. Same objective, seeds and budgets as the 15 km^2 cells.
AREA20_KM = math.sqrt(20.0)
AREA20 = ((5, 5), (10, 10), (15, 15), (30, 60))
AREA20_SUBDIR = "gecco26_20km2"


def select_area20(obj="floor45"):
    _select(obj)
    G0.AREA_KM = AREA20_KM
    G0.ROOT = GS.ROOT = os.path.join(ROOT, obj, AREA20_SUBDIR)


def run_area20(M, K, obj="floor45"):
    select_area20(obj)
    G0.run(M, K, OBJECTIVE[obj])


def run_right(M, K, obj="floor45"):
    _select(obj)
    G0.run(M, K, OBJECTIVE[obj])


def write_right_overview(obj="floor45"):
    _write_cells_overview(f"# Right arm of the U at 15 km² (M ≈ 3.3 K^0.6) — {obj}, 8,500 calls",
                          [(M, K, f"{M} / {K}") for M, K in RIGHT_ALL], SUBDIR,
                          "RIGHT_ARM_OVERVIEW.md", obj, first_col="M / K")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "right":
        # right <M> <K> [obj]  |  right plot [obj]
        if sys.argv[2] == "plot":
            obj = sys.argv[3] if len(sys.argv) > 3 else "floor45"
            _select(obj)
            for M, K in RIGHT_ALL:
                G0.write_scenario(M, K)
        else:
            obj = sys.argv[4] if len(sys.argv) > 4 else "floor45"
            run_right(int(sys.argv[2]), int(sys.argv[3]), obj)
        write_right_overview(obj)
    elif len(sys.argv) > 1 and sys.argv[1] == "area20":
        run_area20(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "floor45")
    elif len(sys.argv) > 1 and sys.argv[1] == "small":
        run_small(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "floor45")
    elif len(sys.argv) > 1 and sys.argv[1] == "sweep":
        # sweep <n> [obj]  |  sweep plot [obj]
        obj = sys.argv[3] if len(sys.argv) > 3 else "floor45"
        if sys.argv[2] == "plot":
            _select_sweep(obj)
            for n in SWEEP:
                G0.write_scenario(n, n)
        else:
            run_sweep(int(sys.argv[2]), obj)
        write_sweep_overview(obj)
    elif len(sys.argv) < 2 or sys.argv[1] == "plot":
        obj = sys.argv[2] if len(sys.argv) > 2 else "floor45"
        _select(obj)
        for M, K in SIZES:
            G0.write_scenario(M, K)
            GS.write_scenario(M, K)
        write_overview(obj)
    else:
        obj = sys.argv[3] if len(sys.argv) > 3 else "floor45"
        run(int(sys.argv[1]), int(sys.argv[2]), obj)
        write_overview(obj)
