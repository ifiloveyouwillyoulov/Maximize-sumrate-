"""Scenario_GuardHoldout - two robustness checks of the guard variants V1, V2, V4 of
Scenario_GuardVariants (PROGRESS §33, 23/11/2026). The θ choice is frozen: it comes only from
the 5 source channels (8000-8004) of results/15_guard_variants, nothing is re-tuned.

(a) holdout  20 new target channels (seeds 8200-8219, never used before) per (M, K).
             GA and HGA (8,500 calls, untuned) are run on them too; fresh MetaDE is not
             (365,040 calls per channel). Arms: V0 guard (race of the 5 library θ), V1, V2, V4.
(b) cross    the θ that V1 / V2 pick in a NEIGHBOUR cell (the 2 nearest cells in
             (log M, log K)) is used on this cell's §32 target channels (8100-8119), against
             the stored GA / HGA and against the cell's own V1 / V2 pick.

    python3 -m metade.scenario.Scenario_GuardHoldout 70 150     # one cell, (a) then (b)
    python3 -m metade.scenario.Scenario_GuardHoldout summary    # HOLDOUT_OVERVIEW.md
    (prefix --family users400 for the §27 grid, see Scenario_GuardVariants)
Writes results/15_guard_variants/floor45/holdout/S1_M<M>_K<K>/{holdout,cross}.npz (checkpointed)
and summary.json.
"""

import json
import os
import sys
import time

import numpy as np
from scipy.stats import rankdata, wilcoxon

from ..alg import run_ga, run_hga
from ..demo.common import PMAX, S
from ..demo.Demo_FullPipeline import GENS, POP
from ..functions import make_objective
from . import Scenario_Grid as G0
from . import Scenario_GuardVariants as GV
from . import Scenario_PaperArea as PA

HOLDOUT_SEEDS = range(8200, 8220)


def _out():
    return os.path.join(GV.OUT, "holdout")


def _all():
    return [(M, K) for _, M, K in GV.CELLS]
ARMS_A = ("V0 guard", "V1 lib5-src", "V2 pool-src", "V4 top2-150")


def neighbours(M, K, n=2):
    d = sorted((np.hypot(np.log(M / m), np.log(K / k)), (m, k)) for m, k in _all() if (m, k) != (M, K))
    return [c for _, c in d[:n]]


def _path(M, K, name):
    folder = os.path.join(_out(), G0.scenario_name(M, K))
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name)


def _wait_variants(M, K):
    """Wait until Scenario_GuardVariants has finished (M, K)."""
    p = GV._path(M, K, "summary.json")
    while not os.path.exists(p):
        print(f"  waiting for variants of {M}/{K}", flush=True)
        time.sleep(300)


def picks(M, K):
    """Frozen choices from the source channels: library, V1 index, V2 order (pool indices)."""
    _wait_variants(M, K)
    d = GV._src_data(M, K)
    v = dict(np.load(GV._path(M, K, "variants.npz")))
    V, pool, nlib = v["V_src"], v["pool"], len(d["library"])
    R = np.column_stack([rankdata(-V[:, s]) for s in range(V.shape[1])])
    order = np.lexsort((-V.mean(1), R.mean(1)))
    Rl = np.column_stack([rankdata(-V[:nlib, s]) for s in range(V.shape[1])])
    j1 = int(np.lexsort((-V[:nlib].mean(1), Rl.mean(1)))[0])
    return {"pool": pool, "nlib": nlib, "v1": j1, "v2": [int(c) for c in order[:2]], "d": d, "v": v}


def run_holdout(M, K, t0):
    pk = picks(M, K)
    GV._src_data(M, K)                                     # area / path loss of this cell
    name = GV.OBJ_NAME
    idx = sorted(set(range(pk["nlib"])) | set(pk["v2"]))   # library θ + V2 top 2
    ck = _path(M, K, "holdout.npz")
    nt = len(HOLDOUT_SEEDS)
    h = dict(np.load(ck)) if os.path.exists(ck) else {
        "idx": np.array(idx), "curves": np.zeros((len(idx), nt, GENS)),
        "GA": np.zeros(nt), "HGA": np.zeros(nt), "done": np.zeros(nt, bool)}
    assert h["idx"].tolist() == idx
    for t, seed in enumerate(HOLDOUT_SEEDS):
        if h["done"][t]:
            continue
        f = make_objective(name, G0.build_channel(seed, M, K), PMAX)
        for r, c in enumerate(idx):
            h["curves"][r, t] = G0.executor(f, pk["pool"][c], seed + 7000, M, K)[0]
        for a, alg in ((0, run_ga), (1, run_hga)):
            _, _, conv = alg(f, S, M, K, G0.GA_GENS, POP, rng=np.random.default_rng(seed + 9000 + a))
            h[("GA", "HGA")[a]][t] = np.max(conv)
        h["done"][t] = True
        np.savez(ck, **h)
        print(f"  (a) holdout {t + 1}/{nt} [{time.time() - t0:.0f}s]", flush=True)


def run_cross(M, K, t0):
    _wait_variants(M, K)
    name = GV.OBJ_NAME
    donors = neighbours(M, K)
    thetas, labels = [], []
    for m, k in donors:
        pk = picks(m, k)
        thetas += [pk["pool"][pk["v1"]], pk["pool"][pk["v2"][0]]]
        labels += [f"V1 from {m}/{k}", f"V2 from {m}/{k}"]
    GV._src_data(M, K)
    ck = _path(M, K, "cross.npz")
    nt = len(G0.TARGET_SEEDS)
    c = dict(np.load(ck)) if os.path.exists(ck) else {
        "labels": np.array(labels), "thetas": np.array(thetas),
        "final": np.full((len(thetas), nt), np.nan)}
    for t, seed in enumerate(G0.TARGET_SEEDS):
        if not np.isnan(c["final"][:, t]).any():
            continue
        f = make_objective(name, G0.build_channel(seed, M, K), PMAX)
        for r, th in enumerate(c["thetas"]):
            c["final"][r, t] = G0.executor(f, th, seed + 7000, M, K)[0][-1]
        np.savez(ck, **c)
    print(f"  (b) cross from {donors} [{time.time() - t0:.0f}s]", flush=True)


def _cmp(x, y):
    nt = len(x)
    p = wilcoxon(x, y).pvalue if np.any(x != y) else 1.0
    w = int((x > y).sum())
    return {"wins": w, "p": float(p), "verdict": ("win" if w > nt / 2 else "loss") if p < 0.05 else "tie",
            "mean_diff": float((x - y).mean())}


def summarize(M, K):
    pk = picks(M, K)
    out = {"M": M, "K": K}
    ph, pc = _path(M, K, "holdout.npz"), _path(M, K, "cross.npz")
    if os.path.exists(ph):
        h = dict(np.load(ph))
        if h["done"].all():
            row = {int(c): r for r, c in enumerate(h["idx"])}
            cur = h["curves"]
            nt = cur.shape[1]
            lead = cur[:pk["nlib"], :, G0.PROBE - 1].argmax(0)     # the §32 race at generation 30
            a, b = (cur[row[c]] for c in pk["v2"])
            val = {"V0 guard": cur[lead, np.arange(nt), -1],
                   "V1 lib5-src": cur[row[pk["v1"]], :, -1],
                   "V2 pool-src": cur[row[pk["v2"][0]], :, -1],
                   "V4 top2-150": np.array([GV._halving([a[t], b[t]], [0, 1], [150]) for t in range(nt)])}
            out["holdout"] = {
                "feasible": {"GA": int((h["GA"] > 0).sum()), "HGA": int((h["HGA"] > 0).sum())},
                "ref_mean": {"GA": float(h["GA"].mean()), "HGA": float(h["HGA"].mean())},
                "arms": {k: {"feasible": int((x > 0).sum()), "mean": float(x.mean()), "vs_GA": _cmp(x, h["GA"]),
                             "vs_HGA": _cmp(x, h["HGA"])} for k, x in val.items()}}
    if os.path.exists(pc):
        c = dict(np.load(pc))
        if not np.isnan(c["final"]).any():
            d, v = pk["d"], pk["v"]
            own = {"V1": d["race"][:, pk["v1"], -1],
                   "V2": v["tgt_curves"][v["tgt_idx"].tolist().index(pk["v2"][0])][:, -1]}
            A, H = d["conv_GA"][:, -1], d["conv_HGA"][:, -1]
            out["cross"] = {str(lab): {"feasible": int((x > 0).sum()), "vs_GA": _cmp(x, A),
                                       "vs_HGA": _cmp(x, H), "vs_own": _cmp(x, own[str(lab)[:2]])}
                            for lab, x in zip(c["labels"], c["final"])}
    with open(_path(M, K, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    return out


def write_overview():
    mk = {"win": "**W**", "tie": "·", "loss": "L"}
    idx = {"win": 0, "tie": 1, "loss": 2}
    La = ["| M/K | feas GA/HGA | " + " | ".join(ARMS_A) + " |", "|---|---|" + "---|" * len(ARMS_A)]
    Lb = ["| M/K | θ used | feas | vs GA | vs HGA | vs own-cell pick |", "|---|---|---|---|---|---|"]
    ta = {k: {"GA": [0, 0, 0], "HGA": [0, 0, 0]} for k in ARMS_A}
    tb = {k: {"GA": [0, 0, 0], "HGA": [0, 0, 0], "own": [0, 0, 0]} for k in ("V1", "V2")}
    for M, K in _all():
        p = _path(M, K, "summary.json")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            r = json.load(fh)
        if "holdout" in r:
            ho = r["holdout"]
            cells = []
            for k in ARMS_A:
                a = ho["arms"][k]
                for ref in ("GA", "HGA"):
                    ta[k][ref][idx[a[f"vs_{ref}"]["verdict"]]] += 1
                cells.append(f"{mk[a['vs_GA']['verdict']]} {a['vs_GA']['wins']} / "
                             f"{mk[a['vs_HGA']['verdict']]} {a['vs_HGA']['wins']} ({a['feasible']})")
            La.append(f"| {M}/{K} | {ho['feasible']['GA']}/{ho['feasible']['HGA']} | " + " | ".join(cells) + " |")
        for lab, a in r.get("cross", {}).items():
            for ref in ("GA", "HGA", "own"):
                tb[lab[:2]][ref][idx[a[f"vs_{ref}"]["verdict"]]] += 1
            Lb.append(f"| {M}/{K} | {lab} | {a['feasible']} | {mk[a['vs_GA']['verdict']]} {a['vs_GA']['wins']} "
                      f"| {mk[a['vs_HGA']['verdict']]} {a['vs_HGA']['wins']} "
                      f"| {mk[a['vs_own']['verdict']]} {a['vs_own']['wins']} |")
    L = [f"# Guard variants, robustness checks — {GV.TITLE} (PROGRESS §33)", "",
         "θ choices are frozen from the 5 source channels; nothing is re-tuned. Verdict: W = Wilcoxon "
         "p < 0.05 and more than 10 of 20 channel wins, L = significant loss, · = tie; the number is the "
         "channels won. Online calls: V0 8,500, V1/V2 6,020, V4 9,040; GA/HGA 8,500 (untuned).", "",
         "## (a) 20 new target channels (seeds 8200–8219)", "",
         "Entry: vs GA / vs HGA (channels meeting the floor).", ""] + La + [
         "", "Tally — win / tie / loss:", "", "| Variant | vs GA | vs HGA |", "|---|---|---|"]
    L += [f"| {k} | {'/'.join(map(str, ta[k]['GA']))} | {'/'.join(map(str, ta[k]['HGA']))} |" for k in ARMS_A]
    L += ["", f"## (b) θ picked in a neighbouring cell, used on this cell's {'§32' if GV.FAMILY == 'floor45' else '§27'} targets (8100–8119)", "",
          "Donors: the 2 nearest cells in (log M, log K). `vs own-cell pick` compares with the θ this "
          "cell picks itself.", ""] + Lb + [
          "", "Tally — win / tie / loss:", "", "| θ from neighbour | vs GA | vs HGA | vs own-cell pick |",
          "|---|---|---|---|"]
    L += [f"| {k} | {'/'.join(map(str, tb[k]['GA']))} | {'/'.join(map(str, tb[k]['HGA']))} | "
          f"{'/'.join(map(str, tb[k]['own']))} |" for k in tb]
    out = os.path.join(GV.OUT, "HOLDOUT_OVERVIEW.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    if sys.argv[1] == "--family":
        GV.use_family(sys.argv[2])
        del sys.argv[1:3]
    if sys.argv[1] == "summary":
        for M, K in _all():
            if os.path.isdir(os.path.join(_out(), G0.scenario_name(M, K))):
                summarize(M, K)
        write_overview()
    else:
        M, K = int(sys.argv[1]), int(sys.argv[2])
        t0 = time.time()
        print(f"=== holdout / cross M={M} K={K} ===", flush=True)
        run_holdout(M, K, t0)
        run_cross(M, K, t0)
        summarize(M, K)
        print(f"  done [{time.time() - t0:.0f}s]", flush=True)
