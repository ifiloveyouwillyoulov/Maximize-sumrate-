"""Scenario_GuardVariants - stronger θ library and θ selection for the MetaDE guard
(PROGRESS §33, 23/11/2026). Every variant keeps MetaDE as in Chen et al. 2025: same
Evolver, same PDE executor, same θ space; only how the library is built and how one θ is
picked for a target channel change.

Re-uses the §32 runs (results/14_paper_area/floor45): same source channels 8000-8004,
target channels 8100-8119, same executor seed (target seed + 7000), and the stored
fresh / GA / HGA results. New work per (M, K):
  1. re-run the paper Evolver on the 5 source channels (same rng, so θ* equals the stored
     library) and keep its whole final population: 5 x 12 candidate θ (A1);
  2. run every distinct candidate 300 generations (6,020 calls) on every source channel
     (A2 deployment horizon, A3 cross-channel) -> rank by mean rank over sources;
  3. run the top candidates on the 20 target channels (300 generations, curves kept).

Variants (online calls per target channel in brackets; GA / HGA use 8,500):
  V0 guard       current guard: race 5 library θ for 30 generations, keep the leader [8,500]
  V1 lib5-src    A2+A3 on the 5 library θ, use the top one, no race                   [6,020]
  V2 pool-src    A1+A2+A3 on the whole Evolver populations, top one, no race           [6,020]
  V3 pool-frace  as V2 but the offline ranking is an F-Race (Friedman) over the sources [6,020]
  V4 top2-150    top 2 of V2's ranking, keep the better at generation 150 (B2), B4    [9,040]
  V5 top3-60-150 top 3, drop one at generation 60 and one at 150 (B2), B4            [10,260]
  V6 top3-guarded as V5, but an online result overrides the offline order only when it
                 is better by more than 2 % (B3), B4                                 [10,260]
B4 = return the best solution seen by any branch.

    python3 -m metade.scenario.Scenario_GuardVariants 70 150      # one cell
    python3 -m metade.scenario.Scenario_GuardVariants summary     # VARIANTS_OVERVIEW.md
Writes results/15_guard_variants/floor45/S1_M<M>_K<K>/variants.npz (checkpointed) and
summary.json.

Families (24/11/2026): `--family users400` as first argument runs the same procedure on the
§27 grid (results/10_scenario_users: 400 km², plain sum-rate, M = 10/15, K = 50..200) and writes
results/15_guard_variants/users400_sumrate/. Default family: floor45 (above).
"""

import json
import os
import sys
import time

import numpy as np
from scipy.stats import friedmanchisquare, rankdata, spearmanr, studentized_range, wilcoxon

from ..alg.Alg_MetaDE_Paper import run_metade_paper
from ..demo.common import AREA_KM, PMAX, RESULTS, S
from ..demo.Demo_FullPipeline import GENS, PAPER_CFG, POP
from ..functions import make_objective
from . import Scenario_Grid as G0
from . import Scenario_PaperArea as PA
from .Scenario_PaperScale import OBJECTIVE

OBJ = "floor45"
FLOOR_CELLS = ([(PA.SWEEP_SUBDIR, n, n) for n in PA.SWEEP]
               + [(PA.SUBDIR, M, K) for M, K in PA.SIZES]
               + [(PA.SUBDIR, M, K) for M, K in ((60, 125), (80, 200), (90, 250), (100, 300))])
USERS_CELLS = [("", M, K) for M in (10, 15) for K in (50, 100, 150, 200)]
SMALL_CELLS = [(PA.SMALL_SUBDIR, M, K) for M, K in PA.SMALL]   # 29/11/2026, GECCO '24 / '26 small sizes
AREA20_CELLS = [(PA.AREA20_SUBDIR, M, K) for M, K in PA.AREA20]
FAMILIES = {   # name: (output folder, objective, cells, overview title)
    "floor45": ("floor45", OBJECTIVE[OBJ], FLOOR_CELLS, "floor 4.5 Mbps, 15 km²"),
    "users400": ("users400_sumrate", "sumrate", USERS_CELLS, "§27 grid, sum-rate, 400 km²"),
    "floor45small": ("floor45_small", OBJECTIVE[OBJ], SMALL_CELLS,
                     "small sizes of GECCO '24 / '26, floor 4.5 Mbps, 15 km²"),
    "floor45area20": ("floor45_20km2", OBJECTIVE[OBJ], AREA20_CELLS,     # 30/11/2026
                      "sizes of GECCO '26 at its 20 km², floor 4.5 Mbps"),
}
FAMILY = "floor45"
OUT, OBJ_NAME, CELLS, TITLE = None, None, None, None


def use_family(fam):
    global FAMILY, OUT, OBJ_NAME, CELLS, TITLE
    FAMILY = fam
    sub, OBJ_NAME, CELLS, TITLE = FAMILIES[fam]
    OUT = os.path.join(RESULTS, "15_guard_variants", sub)


use_family("floor45")
SINGLE = POP * (GENS + 1)                                   # 6,020: one θ, 300 generations
CALLS = {"V0 guard": G0.GUARD_CALLS, "V1 lib5-src": SINGLE, "V2 pool-src": SINGLE,
         "V3 pool-frace": SINGLE, "V4 top2-150": 2 * POP * 151 + POP * 150,
         "V5 top3-60-150": 3 * POP * 61 + 2 * POP * 90 + POP * 150,
         "V6 top3-guarded": 3 * POP * 61 + 2 * POP * 90 + POP * 150}
TOP = 3


def _cell(M, K):
    for sub, m, k in CELLS:
        if (m, k) == (M, K):
            return sub
    raise KeyError((M, K))


def _src_data(M, K):
    if FAMILY.startswith("floor45"):
        PA._select(OBJ)
        if _cell(M, K) == PA.AREA20_SUBDIR:
            G0.AREA_KM = PA.AREA20_KM
        G0.ROOT = os.path.join(PA.ROOT, OBJ, _cell(M, K))
    else:                                                   # §27 grid as run on 03/11/2026
        G0.AP_PATHLOSS, G0.AREA_KM = "uma_r14", AREA_KM
        G0.ROOT = os.path.join(RESULTS, "10_scenario_users")
    return dict(np.load(os.path.join(G0.ROOT, G0.scenario_name(M, K), "data.npz")))


def _path(M, K, name):
    folder = os.path.join(OUT, G0.scenario_name(M, K))
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name)


def _dedupe(P):
    keys, keep = set(), []
    for i, th in enumerate(P):
        k = (round(float(th[0]), 6), round(float(th[1]), 6), *map(int, th[2:]))
        if k not in keys:
            keys.add(k)
            keep.append(i)
    return P[keep]


def frace(V, alpha=0.05, start=3):
    """F-Race (Birattari et al. 2002) over the source channels taken in order. V: (n, s),
    higher is better. Returns survivors and the offline calls spent (one 6,020-call run per
    alive candidate per source)."""
    alive = np.arange(V.shape[0])
    calls = 0
    for k in range(1, V.shape[1] + 1):
        calls += alive.size * SINGLE
        if k < start or alive.size < 3:
            continue
        R = np.column_stack([rankdata(-V[alive, j]) for j in range(k)])   # 1 = best
        if friedmanchisquare(*R).pvalue >= alpha:
            continue
        mr = R.mean(1)
        n = alive.size
        cd = studentized_range.ppf(1 - alpha, n, np.inf) / np.sqrt(2) * np.sqrt(n * (n + 1) / (6 * k))
        alive = alive[mr - mr.min() <= cd]
    return alive, calls


def run(M, K):
    t0 = time.time()
    d = _src_data(M, K)
    name = OBJ_NAME
    ck = _path(M, K, "variants.npz")
    v = dict(np.load(ck)) if os.path.exists(ck) else {}
    print(f"=== guard variants M={M} K={K} ===", flush=True)

    # 1. Evolver populations on the source channels (A1)
    if "pool" not in v:
        pops = []
        for s, seed in enumerate(G0.SOURCE_SEEDS):
            rm = G0.build_channel(seed, M, K)
            _, _, theta, P, _ = run_metade_paper(make_objective(name, rm, PMAX), S, M, K,
                                                 rng=np.random.default_rng(seed + 50),
                                                 return_population=True, **PAPER_CFG)
            assert np.allclose(theta, d["library"][s]), "Evolver did not reproduce θ*"
            pops.append(P)
            print(f"  evolver {s + 1}/5 reproduced θ* [{time.time() - t0:.0f}s]", flush=True)
        pool = _dedupe(np.vstack([d["library"]] + pops))     # library θ first (rows 0-4)
        assert np.allclose(pool[:len(d["library"])], d["library"]), "library θ not distinct"
        v["pool"] = pool
        v["V_src"] = np.full((len(pool), len(G0.SOURCE_SEEDS)), np.nan)
        np.savez(ck, **v)

    # 2. every candidate, 300 generations, on every source channel (A2 + A3)
    pool, V = v["pool"], v["V_src"]
    for s, seed in enumerate(G0.SOURCE_SEEDS):
        if not np.isnan(V[:, s]).any():
            continue
        rm = G0.build_channel(seed, M, K)
        f = make_objective(name, rm, PMAX)
        for c in range(len(pool)):
            if np.isnan(V[c, s]):
                V[c, s] = G0.executor(f, pool[c], seed + 7000, M, K)[0][-1]
        v["V_src"] = V
        np.savez(ck, **v)
        print(f"  source {s + 1}/5: {len(pool)} candidates scored [{time.time() - t0:.0f}s]",
              flush=True)

    # 3. top candidates on the target channels (curves); library θ reuse the §32 race
    R = np.column_stack([rankdata(-V[:, s]) for s in range(V.shape[1])])
    order = np.lexsort((-V.mean(1), R.mean(1)))             # mean rank, then mean value
    alive, _ = frace(V)
    fr_pick = alive[np.argmin(R[alive].mean(1))]
    need = sorted(set(order[:TOP].tolist()) | {int(fr_pick)})
    if "tgt_idx" not in v or not set(need) <= set(v["tgt_idx"].tolist()):
        curves = {}
        for c in need:
            if c < len(d["library"]):
                curves[c] = d["race"][:, c, :]
                continue
            cur = np.zeros((len(G0.TARGET_SEEDS), GENS))
            for t, seed in enumerate(G0.TARGET_SEEDS):
                f = make_objective(name, G0.build_channel(seed, M, K), PMAX)
                cur[t] = G0.executor(f, pool[c], seed + 7000, M, K)[0]
            curves[c] = cur
            print(f"  target curves for candidate {c} [{time.time() - t0:.0f}s]", flush=True)
        v["tgt_idx"] = np.array(need)
        v["tgt_curves"] = np.stack([curves[c] for c in need])
        np.savez(ck, **v)
    print(f"  done [{time.time() - t0:.0f}s]", flush=True)
    return summarize(M, K)


def _halving(curves, prio, drops, guarded=False, delta=0.02):
    """Successive halving over target curves. curves: list of (GENS,) arrays in offline order
    (prio 0 = best offline). drops: generations (1-based) at which one arm is dropped.
    guarded: an arm that is worse offline only displaces a better-offline arm if it leads by
    more than delta (relative). Returns the best value seen by any branch (B4)."""
    alive = list(range(len(curves)))
    seen = -np.inf
    for g in drops:
        val = {a: curves[a][g - 1] for a in alive}
        worst = min(alive, key=lambda a: val[a])
        if guarded:
            # offline-worse arms whose online lead over `worst` is within delta are dropped first
            tol = delta * max(abs(val[worst]), 1.0)
            cand = [a for a in alive if prio[a] > prio[worst] and val[a] < val[worst] + tol]
            if cand:
                worst = max(cand, key=lambda a: prio[a])
        seen = max(seen, val[worst])
        alive.remove(worst)
    lead = max(alive, key=lambda a: curves[a][-1])
    return max(seen, curves[lead][-1])


def summarize(M, K):
    d = _src_data(M, K)
    v = dict(np.load(_path(M, K, "variants.npz")))
    nt = len(d["fresh"])
    i = np.arange(nt)
    V, pool = v["V_src"], v["pool"]
    nlib = len(d["library"])
    cur = {int(c): v["tgt_curves"][k] for k, c in enumerate(v["tgt_idx"])}
    R = np.column_stack([rankdata(-V[:, s]) for s in range(V.shape[1])])
    order = np.lexsort((-V.mean(1), R.mean(1)))
    Rl = np.column_stack([rankdata(-V[:nlib, s]) for s in range(V.shape[1])])
    j1 = int(np.lexsort((-V[:nlib].mean(1), Rl.mean(1)))[0])
    alive, fr_calls = frace(V)
    fr_pick = int(alive[np.argmin(R[alive].mean(1))])

    top = [int(c) for c in order[:TOP]]
    val = {
        "V0 guard": d["race"][i, d["lead"], -1],
        "V1 lib5-src": d["race"][:, j1, -1],
        "V2 pool-src": cur[top[0]][:, -1],
        "V3 pool-frace": cur[fr_pick][:, -1],
        "V4 top2-150": np.array([_halving([cur[c][t] for c in top[:2]], [0, 1], [150])
                                 for t in range(nt)]),
        "V5 top3-60-150": np.array([_halving([cur[c][t] for c in top], [0, 1, 2], [60, 150])
                                    for t in range(nt)]),
        "V6 top3-guarded": np.array([_halving([cur[c][t] for c in top], [0, 1, 2], [60, 150],
                                              guarded=True) for t in range(nt)]),
    }
    A, H, F = d["conv_GA"][:, -1], d["conv_HGA"][:, -1], d["fresh"]

    def cmp(x, y):
        p = wilcoxon(x, y).pvalue if np.any(x != y) else 1.0
        w = int((x > y).sum())
        verdict = ("win" if w > nt / 2 else "loss") if p < 0.05 else "tie"
        return {"wins": w, "p": float(p), "verdict": verdict, "mean_diff": float((x - y).mean())}

    arms = {k: {"calls": CALLS[k], "feasible": int((x > 0).sum()), "mean": float(x.mean()),
                "vs_GA": cmp(x, A), "vs_HGA": cmp(x, H), "vs_fresh": cmp(x, F)}
            for k, x in val.items()}
    # why: does the source ranking of the 5 library θ predict their target ranking?
    tgt_mean_rank = np.column_stack([rankdata(-d["race"][t, :, -1]) for t in range(nt)]).mean(1)
    rho = spearmanr(Rl.mean(1), tgt_mean_rank).correlation
    out = {"M": M, "K": K, "pool_size": int(len(pool)), "top3": top, "top3_theta": pool[top].round(3).tolist(),
           "top3_in_library": [c < nlib for c in top], "frace_pick": fr_pick,
           "frace_offline_calls": int(fr_calls), "full_offline_calls": int(V.size * SINGLE),
           "lib5_pick": j1, "spearman_src_vs_tgt_lib5": float(rho),
           "feasible": {"fresh": int((F > 0).sum()), "GA": int((A > 0).sum()), "HGA": int((H > 0).sum())},
           "ref_mean": {"fresh": float(F.mean()), "GA": float(A.mean()), "HGA": float(H.mean())},
           "arms": arms}
    with open(_path(M, K, "summary.json"), "w", encoding="utf-8") as h:
        json.dump(out, h, indent=1)
    return out


def write_overview():
    rows, tally = [], {k: {"GA": [0, 0, 0], "HGA": [0, 0, 0], "fresh": [0, 0, 0]} for k in CALLS}
    idx = {"win": 0, "tie": 1, "loss": 2}
    for sub, M, K in CELLS:
        p = _path(M, K, "summary.json")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as h:
            r = json.load(h)
        cells = []
        for k, a in r["arms"].items():
            for ref in ("GA", "HGA", "fresh"):
                tally[k][ref][idx[a[f"vs_{ref}"]["verdict"]]] += 1
            g = a["vs_GA"]
            mark = {"win": "**W**", "tie": "·", "loss": "L"}[g["verdict"]]
            cells.append(f"{mark} {g['wins']}")
        rows.append(f"| {M}/{K} | {r['feasible']['fresh']}/{r['feasible']['GA']}/{r['feasible']['HGA']} | "
                    + " | ".join(cells) + f" | {r['spearman_src_vs_tgt_lib5']:+.2f} |")
    n = len(rows)
    L = [f"# Guard variants — {TITLE} (PROGRESS §33)", "",
         "Each variant keeps MetaDE (same Evolver, PDE executor, θ space); only the θ library and "
         "the θ choice change. Same target channels, executor seeds and GA/HGA/fresh results as "
         + ("§32. " if FAMILY == "floor45" else "§27 (results/10_scenario_users; no rate floor, so every arm is feasible). ")
         + "Cell entries: verdict vs GA (W = Wilcoxon p < 0.05 and guard wins on > 10 of 20 channels, "
         "L = significant loss, · = tie) and the number of channels where the variant beats GA.", "",
         "| M/K | feas fresh/GA/HGA | " + " | ".join(f"{k} [{CALLS[k]:,}]" for k in CALLS)
         + " | Spearman src→tgt (lib5) |",
         "|---|---|" + "---|" * len(CALLS) + "---|"] + rows + [
         "", f"Tally over {n} cells — win / tie / loss:", "",
         "| Variant | calls | vs GA | vs HGA | vs fresh |", "|---|---|---|---|---|"]
    for k in CALLS:
        t = tally[k]
        L.append(f"| {k} | {CALLS[k]:,} | {'/'.join(map(str, t['GA']))} | "
                 f"{'/'.join(map(str, t['HGA']))} | {'/'.join(map(str, t['fresh']))} |")
    out = os.path.join(OUT, "VARIANTS_OVERVIEW.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    if sys.argv[1] == "--family":
        use_family(sys.argv[2])
        del sys.argv[1:3]
    if sys.argv[1] == "summary":
        for sub, M, K in CELLS:
            if os.path.exists(_path(M, K, "variants.npz")):
                try:
                    summarize(M, K)
                except KeyError:
                    pass
        write_overview()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
        write_overview()
