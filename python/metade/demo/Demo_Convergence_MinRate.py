"""Demo_Convergence_MinRate - sum-rate with the hard floor R_k >= 3 Mbps:
guard k=5 against GA / HGA, default and tuned. Two separate figures.

Channels 3100..3119 (Demo_FullPipeline targets). The guard curve is read from
full_pipeline_sumrate_minrate.npz (leader of the generation-PROBE race); GA and
HGA are re-run for 300 generations with the pipeline's seeds (seed + 9000 + a),
and their default results are asserted equal to the pipeline's GA/HGA @6,020.

Tuning, as in Demo_Convergence_Rate_Tuned but on the floored objective: the
same 21 configurations (default + 20-point LHD), source channels 3000..3004,
lowest mean rank.

    python3 -m metade.demo.Demo_Convergence_MinRate                     (3 Mbps, ~3 min)
    python3 -m metade.demo.Demo_Convergence_MinRate sumrate_minrate45   (4.5 Mbps, ITU)

GA / HGA (default and tuned) run to the guard's 8,500 calls; the first 300
generations (6,020 calls) are the convergence curve, the last generation is the
equal-budget comparison. Paired Wilcoxon tests go to the summary json.

Writes ga_tuning_<tag>.json, convergence_<tag>.npz, convergence_<tag>_summary.json,
convergence_<tag>_default.png, convergence_<tag>_tuned.png, with
<tag> = minrate (3 Mbps) or minrate45 (4.5 Mbps).
"""

import json
import os
import sys
import time

import numpy as np

from ..alg import run_ga, run_hga
from .common import (K, M, result_path, S, STYLE, build_channel, plot_convergence,
                     report_convergence)
from .Demo_Convergence_Rate_Tuned import SOURCES, lhd_configs
from scipy.stats import wilcoxon

from .Demo_FullPipeline import (GENS, N_TARGETS, POP, SEED_BASE, objective,
                                paper_guard_calls)

OBJ = sys.argv[1] if len(sys.argv) > 1 else "sumrate_minrate"
TAG = OBJ.replace("sumrate_", "")                          # minrate / minrate45
FLOOR = {"sumrate_minrate": "3", "sumrate_minrate45": "4.5"}[OBJ]
TITLE = f"Convergence of Algorithms - Sum Rate (R_k ≥ {FLOOR} Mbps)"
EQ_GENS = paper_guard_calls(5) // POP - 1                  # 424 generations = 8,500 calls
for _n, _s in (("GA (tuned)", "GA"), ("HGA (tuned)", "HGA"), ("Guard k=5", "MetaDE")):
    STYLE.setdefault(_n, STYLE[_s])


def tune(alg, cfgs):
    score = np.zeros((len(SOURCES), len(cfgs)))
    for s, seed in enumerate(SOURCES):
        f = objective(OBJ, build_channel(seed))
        for c, cfg in enumerate(cfgs):
            score[s, c] = alg(f, S, M, K, GENS, POP,
                              rng=np.random.default_rng(seed + 400 + c), **cfg)[1]
    rank = (-score).argsort(axis=1).argsort(axis=1).mean(axis=0)
    return int(np.argmin(rank)), rank


def run():
    t0 = time.time()
    pipe = np.load(result_path(f"full_pipeline_{OBJ}.npz"))
    conv5 = pipe["conv"]                                  # (5, targets, GENS)
    lead = np.argmax(conv5[:, :, 29], axis=0)
    guard = conv5[lead, np.arange(N_TARGETS)]

    cfgs = lhd_configs(20, np.random.default_rng(7))
    chosen = {}
    for name, alg in (("GA", run_ga), ("HGA", run_hga)):
        i, rank = tune(alg, cfgs)
        chosen[name] = cfgs[i]
        print(f"  {name}: chose config {i} {cfgs[i]}  mean rank {rank[i]:.1f} "
              f"(default {rank[0]:.1f})  [{time.time() - t0:.0f}s]", flush=True)
    with open(result_path(f"ga_tuning_{TAG}.json"), "w") as h:
        json.dump({"configs": cfgs, "chosen": chosen, "sources": list(SOURCES)},
                  h, indent=2, default=float)

    conv = {k: np.zeros((N_TARGETS, EQ_GENS)) for k in
            ("GA", "HGA", "GA (tuned)", "HGA (tuned)")}
    for t in range(N_TARGETS):
        seed = SEED_BASE + 100 + t
        f = objective(OBJ, build_channel(seed))
        for a, (name, alg) in enumerate((("GA", run_ga), ("HGA", run_hga))):
            for key, cfg in ((name, {}), (f"{name} (tuned)", chosen[name])):
                c = alg(f, S, M, K, EQ_GENS, POP,
                        rng=np.random.default_rng(seed + 9000 + a), **cfg)[2]
                conv[key][t] = np.maximum.accumulate(c)
            assert np.isclose(conv[name][t, GENS - 1], pipe["ga"][a, t, 0])
            assert np.isclose(conv[name][t, -1], pipe["ga"][a, t, 1])
        print(f"  target {t + 1}/{N_TARGETS}  " + "  ".join(
            f"{k}={v[t, -1]:.2f}" for k, v in conv.items())
            + f"  guard={guard[t, -1]:.2f}  [{time.time() - t0:.0f}s]", flush=True)

    np.savez(result_path(f"convergence_{TAG}.npz"), conv_guard=guard,
             **{f"conv_{k}": v for k, v in conv.items()}, chosen=json.dumps(chosen))
    g = guard[:, -1]
    summary = {"objective": OBJ, "floor_mbps": float(FLOOR), "guard_calls": paper_guard_calls(5),
               "guard": {"mean": float(g.mean()), "feasible": int((g > 0).sum())}, "arms": {}}
    for key, v in conv.items():
        for calls, col in ((POP * (GENS + 1), GENS - 1), (paper_guard_calls(5), -1)):
            x = v[:, col]
            both = (x > 0) & (g > 0)
            d = g[both] - x[both]
            nz = np.abs(d) > 1e-3
            summary["arms"][f"{key} @{calls:,}"] = {
                "mean": float(x.mean()), "feasible": int((x > 0).sum()),
                "guard_gain_pct": float(100 * np.mean(d / x[both])) if both.any() else None,
                "guard_wins": int((d > 1e-3).sum()), "guard_losses": int((d < -1e-3).sum()),
                "wilcoxon_p": float(wilcoxon(g[both][nz], x[both][nz]).pvalue) if nz.sum() else 1.0}
    with open(result_path(f"convergence_{TAG}_summary.json"), "w") as h:
        json.dump(summary, h, indent=2)
    for arm, st in summary["arms"].items():
        print(f"  {arm:24s} mean {st['mean']:8.2f}  feasible {st['feasible']}/20  "
              f"guard +{st['guard_gain_pct']:.2f} %  {st['guard_wins']}/{st['guard_losses']}  "
              f"p={st['wilcoxon_p']:.3g}")
    for keys, fn in ((("GA", "HGA"), f"convergence_{TAG}_default.png"),
                     (("GA (tuned)", "HGA (tuned)"), f"convergence_{TAG}_tuned.png")):
        mean = {k: conv[k][:, :GENS].mean(axis=0) for k in keys}
        mean["Guard k=5"] = guard.mean(axis=0)
        plot_convergence(mean, "Best Sum Rate (Mbps)", TITLE, fn)
        report_convergence(mean)


if __name__ == "__main__":
    run()
