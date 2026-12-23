"""Scenario_Robustness - tuned GA/HGA and repeated runs per channel (Monday 30/11/2026).

Two questions a reviewer asks of PROGRESS §32-§34 / main6.tex:
  (T) are GA and HGA only beaten because they run with the default settings of the recovered
      GECCO '24 / TAES '25 code?
  (R) one run per channel: does the ranking hold over several independent runs?

Per (M, K) of a family of Scenario_GuardVariants (floor45, floor45small, floor45area20,
users400). The OPS-DE choice (V1 = θ̂) is frozen, read from results/15_guard_variants.

  T1  tune GA and HGA on the 5 source channels 8000-8004 (the channels OPS-DE learns from):
      21 settings = default + 20-point Latin hypercube over (pc, mu, eta_c, eta_m), the same
      design as §25 (Demo_Convergence_Rate_Tuned.lhd_configs, rng 7). Each setting runs once
      per source at the deployment budget (424 generations = 8,500 calls); the setting with
      the lowest mean rank over the sources is kept (ties: default first).
  T2  tuned GA / HGA on the 20 test channels (8100-8119) and the 20 unseen channels
      (8200-8219), seeds as the default runs (seed + 9000 + a).
  R   R = 10 extra independent runs on each of the 20 test channels for OPS-DE, GA, HGA,
      tuned GA, tuned HGA (seeds offset by 100 r). Full MetaDE is not repeated (365,040 calls).

    python3 -m metade.scenario.Scenario_Robustness --family floor45 70 150
    python3 -m metade.scenario.Scenario_Robustness --family floor45 summary
Writes results/15_guard_variants/<family>/robustness/S1_M<M>_K<K>/{robust.npz, summary.json}
and results/15_guard_variants/<family>/robustness/ROBUSTNESS_OVERVIEW.md.
"""

import json
import os
import sys
import time

import numpy as np
from scipy.stats import rankdata, wilcoxon

from ..alg import run_ga, run_hga
from ..demo.common import PMAX, S
from ..demo.Demo_Convergence_Rate_Tuned import lhd_configs
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

R = 10
CFGS = lhd_configs(20, np.random.default_rng(7))
ALGS = (("GA", run_ga), ("HGA", run_hga))
ARMS = ("OPS-DE", "GA", "HGA", "GA tuned", "HGA tuned")


def _path(M, K, name):
    folder = os.path.join(GV.OUT, "robustness", G0.scenario_name(M, K))
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name)


def _f(seed, M, K):
    return make_objective(GV.OBJ_NAME, G0.build_channel(seed, M, K), PMAX)


def run(M, K):
    t0 = time.time()
    pk = GH.picks(M, K)
    GV._src_data(M, K)                                   # area / path loss of this cell
    theta = pk["pool"][pk["v1"]]
    ck = _path(M, K, "robust.npz")
    nt, nh, nc = len(G0.TARGET_SEEDS), len(GH.HOLDOUT_SEEDS), len(CFGS)
    r = dict(np.load(ck)) if os.path.exists(ck) else {
        "tune_score": np.full((2, len(G0.SOURCE_SEEDS), nc), np.nan),
        "tuned_test": np.full((2, nt), np.nan), "tuned_unseen": np.full((2, nh), np.nan),
        "rep": np.full((len(ARMS), nt, R), np.nan)}
    print(f"=== robustness M={M} K={K} ({GV.FAMILY}) ===", flush=True)

    # T1: tuning on the source channels
    for s, seed in enumerate(G0.SOURCE_SEEDS):
        if not np.isnan(r["tune_score"][:, s]).any():
            continue
        f = _f(seed, M, K)
        for a, (_, alg) in enumerate(ALGS):
            for c, cfg in enumerate(CFGS):
                r["tune_score"][a, s, c] = alg(f, S, M, K, G0.GA_GENS, POP,
                                               rng=np.random.default_rng(seed + 400 + c), **cfg)[1]
        np.savez(ck, **r)
        print(f"  T1 source {s + 1}/5 [{time.time() - t0:.0f}s]", flush=True)
    pick = chosen(r)

    # T2: tuned GA / HGA on test and unseen channels
    for key, seeds in (("tuned_test", G0.TARGET_SEEDS), ("tuned_unseen", GH.HOLDOUT_SEEDS)):
        for t, seed in enumerate(seeds):
            if not np.isnan(r[key][:, t]).any():
                continue
            f = _f(seed, M, K)
            for a, (_, alg) in enumerate(ALGS):
                r[key][a, t] = alg(f, S, M, K, G0.GA_GENS, POP,
                                   rng=np.random.default_rng(seed + 9000 + a), **CFGS[pick[a]])[1]
            np.savez(ck, **r)
        print(f"  T2 {key} done [{time.time() - t0:.0f}s]", flush=True)

    # R: repeated runs on the test channels
    for t, seed in enumerate(G0.TARGET_SEEDS):
        if not np.isnan(r["rep"][:, t]).any():
            continue
        f = _f(seed, M, K)
        for j in range(R):
            off = 100 * (j + 1)
            r["rep"][0, t, j] = G0.executor(f, theta, seed + 7000 + off, M, K)[0][-1]
            for a, (_, alg) in enumerate(ALGS):
                r["rep"][1 + a, t, j] = alg(f, S, M, K, G0.GA_GENS, POP,
                                            rng=np.random.default_rng(seed + 9000 + a + off))[1]
                if pick[a] == 0:                         # tuned = default setting
                    r["rep"][3 + a, t, j] = r["rep"][1 + a, t, j]
                else:
                    r["rep"][3 + a, t, j] = alg(f, S, M, K, G0.GA_GENS, POP,
                                                rng=np.random.default_rng(seed + 9000 + a + off),
                                                **CFGS[pick[a]])[1]
        np.savez(ck, **r)
        print(f"  R test channel {t + 1}/{nt} [{time.time() - t0:.0f}s]", flush=True)
    return summarize(M, K)


def chosen(r):
    """Index of the kept setting per algorithm: lowest mean rank over the sources."""
    out = []
    for a in range(2):
        sc = r["tune_score"][a]
        rank = np.column_stack([rankdata(-sc[s]) for s in range(sc.shape[0])]).mean(1)
        out.append(int(np.flatnonzero(rank == rank.min())[0]))
    return out


def _cmp(x, y):
    p = float(wilcoxon(x, y).pvalue) if np.any(x != y) else 1.0
    w, l = int((x > y).sum()), int((x < y).sum())
    return {"wins": w, "losses": l, "p": p, "mean_diff": float((x - y).mean()),
            "verdict": ("win" if w > l else "loss") if p < 0.05 else "tie"}


def a12(x, y):
    x, y = np.asarray(x).ravel(), np.asarray(y).ravel()
    return float((x[:, None] > y[None, :]).mean() + 0.5 * (x[:, None] == y[None, :]).mean())


def summarize(M, K):
    pk = GH.picks(M, K)
    d = pk["d"]
    r = dict(np.load(_path(M, K, "robust.npz")))
    pick = chosen(r)
    v1_test = d["race"][:, pk["v1"], -1]
    h = dict(np.load(GH._path(M, K, "holdout.npz")))
    v1_unseen = h["curves"][h["idx"].tolist().index(pk["v1"]), :, -1]
    out = {"M": M, "K": K, "family": GV.FAMILY,
           "tuned_setting": {n: CFGS[pick[a]] for a, (n, _) in enumerate(ALGS)},
           "tuned_is_default": {n: pick[a] == 0 for a, (n, _) in enumerate(ALGS)},
           "tuned_vs_default_on_test": {}, "opsde_vs_tuned": {}, "repeats": {}}
    for a, n in enumerate(("GA", "HGA")):
        out["tuned_vs_default_on_test"][n] = _cmp(r["tuned_test"][a], d[f"conv_{n}"][:, -1])
        out["opsde_vs_tuned"][f"{n} tuned, test"] = _cmp(v1_test, r["tuned_test"][a])
        out["opsde_vs_tuned"][f"{n} tuned, unseen"] = _cmp(v1_unseen, r["tuned_unseen"][a])
    rep = r["rep"]
    if not np.isnan(rep).any():
        med = np.median(rep, axis=2)                      # per channel median over the R runs
        for i, n in enumerate(ARMS[1:], start=1):
            out["repeats"][n] = dict(_cmp(med[0], med[i]), a12_all_runs=a12(rep[0], rep[i]),
                                     runs_won=int((rep[0] > rep[i]).sum()))
        out["repeats"]["feasible_runs"] = {n: int((rep[i] > 0).sum()) for i, n in enumerate(ARMS)}
        out["repeats"]["runs"] = int(rep[0].size)
        # does the single stored run tell the same story as the median of R runs?
        out["repeats"]["spread_opsde_rel"] = float(np.median(
            (rep[0].max(1) - rep[0].min(1)) / np.maximum(np.abs(np.median(rep[0], 1)), 1e-9)))
    with open(_path(M, K, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    return out


def write_overview():
    L = [f"# Tuned GA/HGA and repeated runs — {GV.TITLE} (Monday 30/11/2026)", "",
         "OPS-DE = V1 (θ̂ frozen from the source channels). Tuned = best of 21 settings (default + "
         "20-point LHD of §25) by mean rank on the 5 source channels at 8,500 calls. "
         f"Repeats: {R} extra runs per test channel, compared on per-channel medians "
         "(paired Wilcoxon, 20 channels); A12 over all runs. W/T/L at p < 0.05, no Holm here.", "",
         "| M/K | tuned GA = default? | tuned HGA = default? | tuned GA vs GA (test) | "
         "tuned HGA vs HGA (test) | OPS-DE vs tuned GA test / unseen | OPS-DE vs tuned HGA test / unseen | "
         "repeats: OPS-DE vs GA / HGA / GA tuned / HGA tuned (A12) |",
         "|---|---|---|---|---|---|---|---|"]
    sym = {"win": "W", "tie": "T", "loss": "L"}
    tally = {}
    for _, M, K in GV.CELLS:
        p = _path(M, K, "summary.json")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as fh:
            o = json.load(fh)
        tv, ov = o["tuned_vs_default_on_test"], o["opsde_vs_tuned"]
        rep = o["repeats"]
        reps = " / ".join(f"{sym[rep[n]['verdict']]} ({rep[n]['a12_all_runs']:.2f})"
                          for n in ARMS[1:]) if rep else "—"
        for k, c in list(ov.items()) + [(f"rep {n}", rep[n]) for n in ARMS[1:] if rep]:
            tally.setdefault(k, [0, 0, 0])[("win", "tie", "loss").index(c["verdict"])] += 1
        L.append(f"| {M}/{K} | {'yes' if o['tuned_is_default']['GA'] else 'no'} "
                 f"| {'yes' if o['tuned_is_default']['HGA'] else 'no'} "
                 f"| {sym[tv['GA']['verdict']]} {tv['GA']['mean_diff']:+.1f} "
                 f"| {sym[tv['HGA']['verdict']]} {tv['HGA']['mean_diff']:+.1f} "
                 f"| {sym[ov['GA tuned, test']['verdict']]} / {sym[ov['GA tuned, unseen']['verdict']]} "
                 f"| {sym[ov['HGA tuned, test']['verdict']]} / {sym[ov['HGA tuned, unseen']['verdict']]} "
                 f"| {reps} |")
    L += ["", "Tally (OPS-DE win / tie / loss):", "", "| comparison | W/T/L |", "|---|---|"]
    L += [f"| {k} | {'/'.join(map(str, v))} |" for k, v in tally.items()]
    out = os.path.join(GV.OUT, "robustness", "ROBUSTNESS_OVERVIEW.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    if sys.argv[1] == "--family":
        GV.use_family(sys.argv[2])
        del sys.argv[1:3]
    if sys.argv[1] == "summary":
        for _, M, K in GV.CELLS:
            if os.path.exists(_path(M, K, "robust.npz")):
                summarize(M, K)
        write_overview()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
        write_overview()
