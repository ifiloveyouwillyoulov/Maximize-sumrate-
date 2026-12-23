"""Scenario_PaperScale - the Scenario_Grid / Scenario_GridScaled comparison at the
network sizes of the reference papers, under both AP path-loss models.

Sizes (1 satellite, 100 antennas; APs keep P = 2 antennas as in the thesis):
    M = 10, K = 10    thesis baseline
    M = 30, K = 24    GECCO '24, convergence experiment (text; its Fig. 2 says N=19, K=25)
    M = 30, K = 60    GECCO '26 QPSO-DE, largest case (60 users / 30 APs)
    M = 50, K = 70    GECCO '24, connection-share experiment (Table 2)

AP path loss (generate_channel `ap_pathloss`, docs/RUI_RO_CAN_SUA.md R1):
    uma   3GPP UMa NLOS evaluated at 20 GHz - the inherited default
    umi   PL = 128.1 + 37.6 log10(d_km)     - GECCO '26 terrestrial model

For one (M, K, path loss) this runs, on the same 20 target channels:
    1. Scenario_Grid.run      - theta library, fresh paper MetaDE (365,040 calls),
                                guard / GA / HGA at 8,500 calls
    2. Scenario_GridScaled.run - generations scaled to the gene length,
                                guard / GA / HGA at equal calls
Nothing in the two scripts is changed except the output folder and the channel model.

Objective: "sumrate" (unconstrained), "floor45" (sum-rate with R_k >= 4.5 Mbps for every
user, ITU-R M.2410, objective sumrate_minrate45; infeasible solutions score minus the
shortfall) or "floor45p95" (the same floor read as a 5th-percentile requirement: up to
floor(0.05 K) users may miss it, objective sumrate_minrate45_p95).

    python3 -m metade.scenario.Scenario_PaperScale 30 24 umi [floor45]
    python3 -m metade.scenario.Scenario_PaperScale plot [floor45]   # redraw + overview
Writes results/13_paper_scale/<objective>/{uma_inherited,umi_gecco26}/S1_M<M>_K<K>[_umi]/
(same layout as 10_scenario_users).
"""

import json
import os
import sys

from ..demo.common import RESULTS
from . import Scenario_Grid as G0
from . import Scenario_GridScaled as GS

ROOT = os.path.join(RESULTS, "13_paper_scale")
SIZES = ((10, 10), (30, 24), (30, 60), (50, 70))
PATHLOSS = {"uma": "uma_r14", "umi": "umi_2ghz"}
SUBDIR = {"uma": "uma_inherited", "umi": "umi_gecco26"}       # one folder per AP path-loss model
OBJECTIVE = {"sumrate": "sumrate", "floor45": "sumrate_minrate45",
             "floor45p95": "sumrate_minrate45_p95"}           # floor, but 5 % of users may miss it


def _select(pl, obj):
    G0.AP_PATHLOSS = PATHLOSS[pl]
    G0.ROOT = GS.ROOT = os.path.join(ROOT, obj, SUBDIR[pl])


def run(M, K, pl, obj="sumrate"):
    _select(pl, obj)
    G0.run(M, K, OBJECTIVE[obj])
    GS.run(M, K, OBJECTIVE[obj])


def _summary(M, K, pl, obj, scaled):
    _select(pl, obj)
    sub = ("scaled_generations",) if scaled else ()
    p = os.path.join(G0.ROOT, G0.scenario_name(M, K), *sub, "summary.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as h:
        return json.load(h)


def write_overview(obj="sumrate"):
    floor = obj.startswith("floor45")
    L = [f"# Paper-scale scenarios — both AP path-loss models — {obj}", "",
         ("Sum-rate with every R_k >= 4.5 Mbps (ITU-R M.2410). `feas` = channels where the "
          "arm meets the floor; Mbps columns average only those channels. " if floor else "") +
         "1 satellite, 20 target channels per row. Generations scaled to gene length "
         "(G = 300 K(S+M)/110); guard, GA and HGA get equal calls, fresh MetaDE 365,040. "
         "`uma` = 3GPP UMa at 20 GHz (inherited), `umi` = 128.1 + 37.6 log10(d_km) (GECCO '26).", "",
         "| M | K | PL | G | Calls/arm | GA | HGA | Guard k=5 | Fresh | Guard vs GA p | "
         "Guard vs HGA p | Guard: sat only / AP only / both / not served |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def cell(st, bold=False):
        b = "**" if bold else ""
        if not floor:
            return f"{b}{st['mean_value']:.2f}{b}"
        mv = st.get("mean_value_feasible")
        return f"{b}{mv:.2f}{b} ({st['feasible']}/20)" if mv is not None else "— (0/20)"

    for M, K in SIZES:
        for pl in PATHLOSS:
            r = _summary(M, K, pl, obj, scaled=True)
            if r is None:
                continue
            a = r["arms"]
            mx = a["Guard k=5"].get("link_mix")
            mix = " / ".join(f"{100 * v:.0f}" for v in mx.values()) + " %" if mx else "—"
            name = G0.scenario_name(M, K)
            L.append(f"| {M} | {K} | [{pl}]({SUBDIR[pl]}/{name}/scaled_generations/table.md) "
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


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] == "plot":
        obj = sys.argv[2] if len(sys.argv) > 2 else "sumrate"
        for M, K in SIZES:
            for pl in PATHLOSS:
                _select(pl, obj)
                G0.write_scenario(M, K)
                GS.write_scenario(M, K)
        write_overview(obj)
    else:
        obj = sys.argv[4] if len(sys.argv) > 4 else "sumrate"
        run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], obj)
        write_overview(obj)
