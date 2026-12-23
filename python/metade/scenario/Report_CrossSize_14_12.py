"""Report_CrossSize_14_12 - can a new network size skip the selection step? (Sunday 14/12/2026)

Step 1 (no new runs): the setting chosen for one of the two nearest sizes (cross.npz of
Scenario_GuardHoldout, "V1 from m/k") against the size's own OPS-DE setting, GA, HGA (6,020
evaluations) and full MetaDE, on the 20 test channels. Per-size Wilcoxon (two-sided, 0.05).
    cd python && python3 -m metade.scenario.Report_CrossSize_14_12
Writes results/24_cross_size/step1_nearest.md and .json.
"""
import json, os
import numpy as np
from scipy.stats import wilcoxon
from ..demo.common import RESULTS
from . import Scenario_GuardHoldout as GH, Scenario_GuardVariants as GV, Scenario_PaperArea as PA
from .Report_Paper import cell_values

OUT = os.path.join(RESULTS, "24_cross_size")
CELLS = ([("floor45small", m, k) for m, k in PA.SMALL]
         + [("floor45", n, n) for n in PA.SWEEP] + [("floor45", m, k) for m, k in PA.SIZES]
         + [("floor45", m, k) for m, k in ((60, 125), (80, 200), (90, 250), (100, 300))])


def verdict(x, y):
    if not np.any(x != y):
        return "tie", 1.0
    p = float(wilcoxon(x, y).pvalue)
    a12 = (np.sum(x[:, None] > y[None, :]) + 0.5 * np.sum(x[:, None] == y[None, :])) / (len(x) * len(y))
    return ("win" if a12 > 0.5 else "loss") if p < 0.05 else "tie", p


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, tally = [], {}
    for fam, M, K in CELLS:
        target, _, _, _ = cell_values(fam, M, K)
        GV.use_family(fam)
        c = dict(np.load(GH._path(M, K, "cross.npz")))
        for r, lab in enumerate(c["labels"]):
            if not str(lab).startswith("V1"):
                continue
            x = c["final"][r]
            row = {"fam": fam, "size": f"{M}/{K}", "donor": str(lab)[8:],
                   "diff_vs_own": float(np.mean(x - target["HMT"]))}
            for ref in ("HMT", "GA", "HGA", "fresh"):
                v, p = verdict(x, target[ref])
                row[ref] = v
                tally.setdefault((fam == "floor45small", ref), {"win": 0, "tie": 0, "loss": 0})[v] += 1
            rows.append(row)
    json.dump(rows, open(os.path.join(OUT, "step1_nearest.json"), "w"), indent=1)
    L = ["# Step 1: borrow the setting of a nearest size (Chủ Nhật 14/12/2026)", "",
         "Borrowed setting vs reference on the 20 test channels, per-size Wilcoxon (0.05).",
         "Score J: sum rate (Mbps) when every user meets 4.5 Mbps, else minus the total shortfall.",
         "`own` = the size's own OPS-DE setting; GA/HGA at 6,020 evaluations; fresh = full MetaDE.", "",
         "| size | donor | vs own | vs GA | vs HGA | vs full MetaDE | mean score diff vs own |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['size']} | {r['donor']} | {r['HMT']} | {r['GA']} | {r['HGA']} | {r['fresh']} | {r['diff_vs_own']:+.1f} |")
    L += ["", "Totals (win/tie/loss of the borrowed setting):", ""]
    for (small, ref), t in sorted(tally.items()):
        L.append(f"- {'S1-small' if small else 'S1'} vs {ref.replace('HMT', 'own').replace('fresh', 'full MetaDE')}: "
                 f"{t['win']}/{t['tie']}/{t['loss']}")
    open(os.path.join(OUT, "step1_nearest.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[-9:]))


if __name__ == "__main__":
    main()


def step2():
    """Step 2: leave-one-size-out settings (Scenario_CrossSize_14_12), no selection at the size."""
    from .Scenario_CrossSize_14_12 import RULES
    rows, tally = [], {}
    for fam, M, K in CELLS:
        target, _, _, _ = cell_values(fam, M, K)
        GV.use_family(fam)
        z = np.load(os.path.join(OUT, fam, f"S1_M{M}_K{K}.npz"))
        for r, rule in enumerate(RULES):
            x = z["final"][r]
            row = {"fam": fam, "size": f"{M}/{K}", "rule": rule, "theta": np.round(z["thetas"][r], 3).tolist(),
                   "diff_vs_own": float(np.mean(x - target["HMT"])), "met": int(np.sum(x > 0)),
                   "met_own": int(np.sum(target["HMT"] > 0))}
            for ref in ("HMT", "GA", "HGA", "fresh"):
                v, _ = verdict(x, target[ref])
                row[ref] = v
                tally.setdefault((rule, fam == "floor45small", ref), {"win": 0, "tie": 0, "loss": 0})[v] += 1
            rows.append(row)
    json.dump(rows, open(os.path.join(OUT, "step2_loso.json"), "w"), indent=1)
    L = ["# Step 2: one setting from the other 20 sizes (Chủ Nhật 14/12/2026)", "",
         "Leave-one-size-out: `median` = median F, Cr and most common operators of the other 20",
         "OPS-DE settings; `trend` = same, but F from a line in log(A*U). No evaluation at the size.",
         "20 test channels, per-size Wilcoxon (0.05). `met` = channels where every user reaches 4.5 Mbps.", "",
         "| size | rule | F | Cr | vs own | vs GA | vs HGA | vs full MetaDE | met (own) | mean diff vs own |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['size']} | {r['rule']} | {r['theta'][0]} | {r['theta'][1]} | {r['HMT']} | {r['GA']} | "
                 f"{r['HGA']} | {r['fresh']} | {r['met']} ({r['met_own']}) | {r['diff_vs_own']:+.1f} |")
    L += ["", "Totals (win/tie/loss of the rule's setting):", ""]
    for (rule, small, ref), t in sorted(tally.items()):
        L.append(f"- {rule}, {'S1-small' if small else 'S1'} vs "
                 f"{ref.replace('HMT', 'own').replace('fresh', 'full MetaDE')}: {t['win']}/{t['tie']}/{t['loss']}")
    tot = {rule: (sum(r["met"] for r in rows if r["rule"] == rule)) for rule in RULES}
    L += ["", f"Channels meeting the floor, all 21 sizes: own {sum(r['met_own'] for r in rows if r['rule'] == RULES[0])}, "
          + ", ".join(f"{k} {v}" for k, v in tot.items())]
    open(os.path.join(OUT, "step2_loso.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[-20:]))


def step3():
    """Step 3: the step-2 rules on the 20 new channels (8200-8219) against OPS-DE, GA, HGA there."""
    from .Scenario_CrossSize_14_12 import RULES
    tally, met, met_own, rows = {}, {r: 0 for r in RULES}, 0, []
    for fam, M, K in CELLS:
        _, new, _, _ = cell_values(fam, M, K)
        GV.use_family(fam)
        z = np.load(os.path.join(OUT, fam, f"S1_M{M}_K{K}_unseen.npz"))
        met_own += int(np.sum(new["HMT"] > 0))
        for r, rule in enumerate(RULES):
            x = z["final"][r]
            met[rule] += int(np.sum(x > 0))
            row = {"size": f"{M}/{K}", "rule": rule}
            for ref in ("HMT", "GA", "HGA"):
                v, _ = verdict(x, new[ref])
                row[ref] = v
                tally.setdefault((rule, fam == "floor45small", ref), {"win": 0, "tie": 0, "loss": 0})[v] += 1
            rows.append(row)
    L = ["# Step 3: the step-2 rules on the 20 new channels (Chủ Nhật 14/12/2026)", "",
         "Channels 8200-8219 (never used to select any setting). GA/HGA at 6,020 evaluations.", "",
         "| size | rule | vs own | vs GA | vs HGA |", "|---|---|---|---|---|"]
    L += [f"| {r['size']} | {r['rule']} | {r['HMT']} | {r['GA']} | {r['HGA']} |" for r in rows]
    L += ["", "Totals (win/tie/loss):", ""]
    for (rule, small, ref), t in sorted(tally.items()):
        L.append(f"- {rule}, {'S1-small' if small else 'S1'} vs {ref.replace('HMT', 'own')}: "
                 f"{t['win']}/{t['tie']}/{t['loss']}")
    L += ["", f"Channels meeting the floor (420): own {met_own}, " + ", ".join(f"{k} {v}" for k, v in met.items())]
    open(os.path.join(OUT, "step3_unseen.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[-16:]))
