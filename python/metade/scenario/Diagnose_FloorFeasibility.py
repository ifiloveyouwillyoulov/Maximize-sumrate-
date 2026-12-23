"""Diagnose_FloorFeasibility - is the 4.5 Mbps floor too strict, or do the algorithms fail to
reach it? (PROGRESS §33, 25/11/2026). Floor-45 family, the §32 target channels 8100-8119.

Per channel:
  reached     some stored arm met the floor: fresh, GA, HGA, any of the 5 library θ (300
              generations) or any pool θ with a target curve. Proves the channel feasible.
  best_short  if no arm met it: the smallest total shortfall seen (Mbps, summed over users).
  bound       a rigorous per-user upper bound. With every link on, full power and NO
              interference: SINR_k <= p·DS_k² / (σs·sat_k + σa·ap_k) <= p·DS_k / min(σs, σa)
              (DS_k = sat_k + ap_k, interference terms are >= 0). If some user's bound is below
              4.5 Mbps the channel is infeasible for every algorithm.
  alone       the same user alone in the system at full power with its own self-interference,
              best link set among {satellite on/off} x {n strongest APs} - a realistic, not
              rigorous, ceiling (a first version used all links, which is not the best set:
              the satellite link carries noise sigma2s ~ 3.4e3; fixed 25/11/2026).

    python3 -m metade.scenario.Diagnose_FloorFeasibility
Writes results/15_guard_variants/floor45/FLOOR_FEASIBILITY.md
"""

import os

import numpy as np

from ..demo.common import PMAX
from ..functions.Func_MinRateConstrained import R_MIN_ITU
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV


def user_bounds(rm):
    """(rigorous bound, best alone rate) per user, Mbps.
    alone: user k alone in the system at full power, best link set among {satellite on/off} x
    {the n strongest APs, n = 0..M} (single-user SINR of build_rate_model.rates, checked equal).
    All links on is NOT always best: the satellite link adds noise sigma2s ~ 3.4e3."""
    K, S, M = rm.K, rm.S, rm.M
    ch = rm.ch
    s_k = rm.normh[:, 0] + rm.pt * rm.trTheta[:, 0]                  # satellite gain (K,)
    g = rm.P * rm.gamma1.T                                           # AP gain (K, M)
    t = rm.P * rm.gammaT * rm.betaT                                  # AP self-interference (K, M)
    order = np.argsort(-g, axis=1)
    G = np.concatenate([np.zeros((K, 1)), np.cumsum(np.take_along_axis(g, order, 1), 1)], 1)
    T = np.concatenate([np.zeros((K, 1)), np.cumsum(np.take_along_axis(t, order, 1), 1)], 1)
    inc = rm.inc[np.arange(K), np.arange(K), 0]
    best = np.zeros(K)
    for xs in (0.0, 1.0):
        sat = xs * s_k[:, None]
        ds = sat + G
        noise = ch.sigma2s * sat + ch.sigma2a * G
        interf = (xs * inc[:, None] + T) * PMAX
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(ds > 0, rm.scale * np.log2(1.0 + PMAX * ds ** 2 / (interf + noise)), 0.0)
        best = np.maximum(best, np.nan_to_num(r).max(1))
    ds_all = s_k + G[:, -1]
    smin = min(float(np.min(ch.sigma2s)), float(np.min(ch.sigma2a)))
    bound = rm.scale * np.log2(1.0 + PMAX * ds_all / smin)
    return bound, best


def cell(M, K):
    pk = GH.picks(M, K)
    d, v = pk["d"], pk["v"]
    finals = [d["fresh"], d["conv_GA"].max(1), d["conv_HGA"].max(1), *d["race"][:, :, -1].T,
              *v["tgt_curves"][:, :, -1]]
    F = np.vstack(finals)                       # (arms, 20)
    best = F.max(0)
    rows = []
    for t, seed in enumerate(G0.TARGET_SEEDS):
        rm = G0.build_channel(seed, M, K)
        b, a = user_bounds(rm)
        rows.append({"reached": bool(best[t] > 0), "best_short": float(-best[t]) if best[t] <= 0 else 0.0,
                     "bound_min": float(b.min()), "alone_min": float(a.min()),
                     "n_alone_below": int((a < R_MIN_ITU).sum())})
    return rows, F.shape[0]


def run():
    GV.use_family("floor45")
    L = ["# Floor 4.5 Mbps: too strict, or hard to reach? (PROGRESS §33, 25/11/2026)", "",
         "§32 target channels (8100–8119), 15 km². `reached` = channels where at least one stored run met "
         "the floor (fresh, GA, HGA, 5 library θ, pool θ with target curves): feasible for sure. "
         "`proved infeasible` = some user's rigorous upper bound (all links, full power, no interference) "
         "is below 4.5 Mbps. `alone < 4.5` = not reached and some user, ALONE in the system at full power "
         "with its best link set (satellite on/off × n strongest APs), still gets < 4.5 Mbps: almost surely "
         "infeasible (not a proof). Unresolved = not reached and no such certificate.", "",
         "| M / K | runs per channel | reached | proved infeasible | alone < 4.5 | unresolved | "
         "smallest shortfall on unresolved (Mbps, median) | weakest user's best alone rate (Mbps, median) |",
         "|---|---|---|---|---|---|---|---|"]
    tot = np.zeros(4, int)
    for _, M, K in GV.CELLS:
        rows, narms = cell(M, K)
        reached = sum(r["reached"] for r in rows)
        proved = sum((not r["reached"]) and r["bound_min"] < R_MIN_ITU for r in rows)
        alone = sum((not r["reached"]) and r["alone_min"] < R_MIN_ITU for r in rows)
        unres = [r for r in rows if not r["reached"] and r["bound_min"] >= R_MIN_ITU
                 and r["alone_min"] >= R_MIN_ITU]
        sh = f"{np.median([r['best_short'] for r in unres]):.1f}" if unres else "—"
        L.append(f"| {M} / {K} | {narms} | {reached} | {proved} | {alone} | {len(unres)} | {sh} | "
                 f"{np.median([r['alone_min'] for r in rows]):.1f} |")
        tot += [reached, proved, alone, len(unres)]
        print(M, K, reached, proved, alone, len(unres), sh, flush=True)
    L += ["", f"Total over {20 * len(GV.CELLS)} channels: reached {tot[0]}, proved infeasible {tot[1]}, "
          f"alone < 4.5 {tot[2]}, unresolved {tot[3]}."]
    out = os.path.join(GV.OUT, "FLOOR_FEASIBILITY.md")
    with open(out, "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    run()
