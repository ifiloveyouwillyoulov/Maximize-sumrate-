"""Report_GuardVariants - numerical result tables of the guard variants (PROGRESS §33), both
scenario families, from the summary.json files of Scenario_GuardVariants / Scenario_GuardHoldout.

    python3 -m metade.scenario.Report_GuardVariants
Writes results/15_guard_variants/NUMERICAL_RESULTS.md (the algorithms are in ALGORITHMS.md).
"""

import json
import os

from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

VARS = ("V0 guard", "V1 lib5-src", "V2 pool-src", "V3 pool-frace", "V4 top2-150",
        "V5 top3-60-150", "V6 top3-guarded")
SHORT = {k: k.split()[0] for k in VARS}
HOLD = ("V0 guard", "V1 lib5-src", "V2 pool-src", "V4 top2-150")
MARK = {"win": " ↑", "tie": "", "loss": " ↓"}
SCEN = {
    "floor45": ("Scenario 1 — 15 km², rate floor 4.5 Mbps (ITU-R M.2410), PROGRESS §32",
                "1 satellite (100 antennas), M APs × 2 antennas, K users, 15 km², AP path loss UMa "
                "(TAES '25), objective = sum-rate with R_k ≥ 4.5 Mbps for every user (an infeasible "
                "channel scores its negative shortfall, about 0). Cells: the N = K sweep, the six "
                "paper cells and the feasibility frontier M ≈ 3.3·K^0.6."),
    "users400": ("Scenario 2 — 400 km², plain sum-rate, PROGRESS §27",
                 "1 satellite (100 antennas), M = 10 or 15 APs × 2 antennas, K = 50–200 users, "
                 "20 km × 20 km, AP path loss UMa, objective = sum-rate, no rate floor. GA/HGA seed "
                 "one all-ones individual (GECCO '24 / TAES '25 default)."),
}


def _load(p):
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as h:
        return json.load(h)


def _num(x, floor):
    return f"{x:,.0f}" if abs(x) >= 1000 else f"{x:,.1f}"


def _cell(mean, feas, floor, verdict=None, bold=False):
    b = "**" if bold else ""
    s = f"{b}{_num(mean, floor)}{b}"
    if floor:
        s += f" ({feas})"
    return s + (MARK[verdict] if verdict else "")


def _tally(rows, key):
    t = [0, 0, 0]
    for v in rows:
        t[{"win": 0, "tie": 1, "loss": 2}[v[key]["verdict"]]] += 1
    return "/".join(map(str, t))


def scenario(fam):
    GV.use_family(fam)
    floor = fam == "floor45"
    title, setup = SCEN[fam]
    L = [f"## {title}", "", setup, ""]
    feas_note = " (channels meeting the floor, of 20)" if floor else ""

    # Table 1: the stored target channels (8100-8119), every arm
    L += [f"### Table {fam}-1. Mean sum-rate (Mbps) over 20 target channels (seeds 8100–8119){feas_note}", "",
          "↑ / ↓ = significantly better / worse than GA (paired Wilcoxon p < 0.05, and the majority "
          "of channels goes the same way); no mark = no significant difference. Bold = best mean "
          "among the 8,500-call-class arms (GA, HGA, V0–V6). Fresh MetaDE uses 365,040 calls.", "",
          "| M / K | Fresh | GA | HGA | " + " | ".join(SHORT[k] for k in VARS) + " |",
          "|---|" + "---|" * (3 + len(VARS))]
    allrows = []
    for _, M, K in GV.CELLS:
        r = _load(GV._path(M, K, "summary.json"))
        if r is None:
            continue
        a, ref, fe = r["arms"], r["ref_mean"], r["feasible"]
        best = max([ref["GA"], ref["HGA"]] + [a[k]["mean"] for k in VARS])
        row = [f"{M} / {K}", _cell(ref["fresh"], fe["fresh"], floor),
               _cell(ref["GA"], fe["GA"], floor, bold=ref["GA"] == best),
               _cell(ref["HGA"], fe["HGA"], floor, bold=ref["HGA"] == best)]
        row += [_cell(a[k]["mean"], a[k]["feasible"], floor, a[k]["vs_GA"]["verdict"], a[k]["mean"] == best)
                for k in VARS]
        L.append("| " + " | ".join(row) + " |")
        allrows.append(r)

    L += ["", f"Win / tie / loss over {len(allrows)} cells:", "",
          "| Variant | online calls | vs GA | vs HGA | vs fresh |", "|---|---|---|---|---|"]
    for k in VARS:
        rows = [r["arms"][k] for r in allrows]
        L.append(f"| {SHORT[k]} | {GV.CALLS[k]:,} | {_tally(rows, 'vs_GA')} | {_tally(rows, 'vs_HGA')} | "
                 f"{_tally(rows, 'vs_fresh')} |")

    # Table 2: new channels
    L += ["", f"### Table {fam}-2. Mean sum-rate (Mbps) over 20 NEW channels (seeds 8200–8219){feas_note}", "",
          "θ choices frozen from the source channels. GA and HGA re-run on these channels; fresh not run. "
          "Marks as in Table 1.", "",
          "| M / K | GA | HGA | " + " | ".join(SHORT[k] for k in HOLD) + " |", "|---|" + "---|" * (2 + len(HOLD))]
    hrows, crows = [], []
    for M, K in GH._all():
        r = _load(GH._path(M, K, "summary.json"))
        if r is None:
            continue
        if "cross" in r:
            crows += list(r["cross"].values())
        if "holdout" not in r:
            continue
        h = r["holdout"]
        a, ref, fe = h["arms"], h["ref_mean"], h["feasible"]
        best = max([ref["GA"], ref["HGA"]] + [a[k]["mean"] for k in HOLD])
        row = [f"{M} / {K}", _cell(ref["GA"], fe["GA"], floor, bold=ref["GA"] == best),
               _cell(ref["HGA"], fe["HGA"], floor, bold=ref["HGA"] == best)]
        row += [_cell(a[k]["mean"], a[k]["feasible"], floor, a[k]["vs_GA"]["verdict"], a[k]["mean"] == best)
                for k in HOLD]
        L.append("| " + " | ".join(row) + " |")
        hrows.append(h)
    L += ["", f"Win / tie / loss over {len(hrows)} cells:", "", "| Variant | vs GA | vs HGA |", "|---|---|---|"]
    for k in HOLD:
        rows = [h["arms"][k] for h in hrows]
        L.append(f"| {SHORT[k]} | {_tally(rows, 'vs_GA')} | {_tally(rows, 'vs_HGA')} |")

    # Table 4 (floor only, 25/11/2026): channels that miss the floor, summed over the cells
    if floor:
        miss_old = {"Fresh": sum(20 - r["feasible"]["fresh"] for r in allrows),
                    "GA": sum(20 - r["feasible"]["GA"] for r in allrows),
                    "HGA": sum(20 - r["feasible"]["HGA"] for r in allrows)}
        miss_old.update({SHORT[k]: sum(20 - r["arms"][k]["feasible"] for r in allrows) for k in HOLD[1:]})
        miss_new = {"Fresh": None, "GA": sum(20 - h["feasible"]["GA"] for h in hrows),
                    "HGA": sum(20 - h["feasible"]["HGA"] for h in hrows)}
        miss_new.update({SHORT[k]: sum(20 - h["arms"][k]["feasible"] for h in hrows) for k in HOLD[1:]})
        cols = list(miss_old)
        L += ["", f"### Table {fam}-4. Channels that do NOT meet the 4.5 Mbps floor (sum over cells, of "
              f"{20 * len(allrows)})", "",
              "Per-cell counts = 20 − the bracketed numbers of Tables 1 and 2. Whether a missed channel is "
              "infeasible for every algorithm is unknown (no arm proves infeasibility).", "",
              "| Channels | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols),
              "| target (8100–8119) | " + " | ".join(str(miss_old[c]) for c in cols) + " |",
              "| new (8200–8219) | " + " | ".join("—" if miss_new[c] is None else str(miss_new[c]) for c in cols) + " |"]

    # Table 3: neighbour θ
    L += ["", f"### Table {fam}-3. θ picked in one of the 2 nearest cells, used on the target channels", "",
          f"Win / tie / loss over {len(crows) // 2} (cell, donor) pairs; per-pair rows in "
          f"`{os.path.basename(GV.OUT)}/HOLDOUT_OVERVIEW.md`.", "",
          "| θ borrowed | vs GA | vs HGA | vs the cell's own pick |", "|---|---|---|---|"]
    for v in ("V1", "V2"):
        rows = []
        for M, K in GH._all():
            r = _load(GH._path(M, K, "summary.json"))
            if r and "cross" in r:
                rows += [c for lab, c in r["cross"].items() if lab.startswith(v)]
        L.append(f"| {v} | {_tally(rows, 'vs_GA')} | {_tally(rows, 'vs_HGA')} | {_tally(rows, 'vs_own')} |")
    return L + [""]


def run():
    L = ["# Guard variants — numerical results (PROGRESS §33)", "",
         "Generated by `python3 -m metade.scenario.Report_GuardVariants` from the `summary.json` files "
         "(24/11/2026; Table 4 added 25/11/2026; regenerated Thursday 26/11/2026). Algorithms: `ALGORITHMS.md`. Every number is a mean over 20 channels; one run "
         "per channel and arm (executor seed = channel seed + 7000, GA/HGA seeds + 9000 / + 9001). "
         "GA/HGA keep the configuration of the recovered GECCO '24 / TAES '25 code (not tuned). "
         "Conclusions: pending the user's approval.", "",
         "**Calls.** Online, per channel: fresh 365,040; GA, HGA, V0 8,500; V1, V2, V3 6,020; V4 9,040; "
         "V5, V6 10,260. Offline, once per (M, K): θ library (5 Evolver runs) 1,825,200; ranking the 5 "
         "library θ on the 5 sources (V1) +150,500; ranking the whole Evolver pool (V2–V6, about 60 θ) "
         "about +1.8 million.", ""]
    for fam in ("floor45", "users400"):
        L += scenario(fam)
    out = os.path.join(os.path.dirname(GV.OUT), "NUMERICAL_RESULTS.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    run()
