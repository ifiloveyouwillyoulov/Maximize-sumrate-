"""Demo_ComputeCost - does guarded transfer save real compute, or only calls?

The call count is the "flour". This demo measures the "electricity": CPU time
spent inside the objective vs. CPU time the algorithm spends on its own
bookkeeping (mutation, selection, the race, the Evolver's meta-loop).

Per target channel (seeds 100..100+n-1, sum-rate):

    fresh MetaDE   Alg_MetaDE_Paper from scratch            365,040 calls
    guard k=5      5 library theta for PROBE gen, leader      8,500 calls
                   continued to GENS (timed exactly: race of
                   5 x PROBE gen + leader GENS - leader PROBE)
    GA, HGA        300 generations, pop 20                    6,020 calls

The library (5 fresh runs on source channels) is a one-off cost, estimated as
5 x the measured fresh time.

    python3 -m metade.demo.Demo_ComputeCost [n_channels]     (~2 min for 5)

Writes results/compute_cost_sumrate.json and results/fig_compute_cost.png.
"""

import json
import os
import sys
import time

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ..alg import run_ga, run_hga
from ..alg.Alg_MetaDE_Paper import run_metade_paper
from ..alg.Alg_PDE import run_pde
from ..functions import make_objective
from .common import K, M, PMAX, result_path, S, build_channel, save_panels
from .Demo_FullPipeline import GENS, PAPER_CFG, POP, PROBE
from .Demo_SlideFigures import GREY, LGREY, NAVY, RED, _frame

ARMS = ("Fresh MetaDE", "Guard k=5", "GA", "HGA")


class Timed:
    """Objective wrapper: counts calls and CPU time spent inside them."""

    def __init__(self, f):
        self.f, self.calls, self.t = f, 0, 0.0

    def __call__(self, x):
        t0 = time.process_time()
        v = self.f(x)
        self.t += time.process_time() - t0
        self.calls += 1
        return v


def _measure(fn, f):
    g = Timed(f)
    t0 = time.process_time()
    fn(g)
    return time.process_time() - t0, g.t, g.calls


def _pde(f, theta, seed, gens):
    dim = K * (S + M + 1)
    init = np.random.default_rng(seed).random((POP, dim))
    return run_pde(f, dim, gens, POP, theta, rng=np.random.default_rng(seed + 1),
                   init_pop=init, jitter=0.0)


def run(n=5):
    lib = np.load(result_path("equal_channels_sumrate.npz"))["library"]
    rows = {a: [] for a in ARMS}            # (total, in-objective, calls)
    for r in range(n):
        seed = 100 + r
        f = make_objective("sumrate", build_channel(seed), PMAX)

        rows["Fresh MetaDE"].append(_measure(
            lambda g: run_metade_paper(g, S, M, K, rng=np.random.default_rng(seed + 50),
                                       **PAPER_CFG), f))

        race = [_measure(lambda g, th=th: _pde(g, th, seed + 7000, PROBE), f)
                for th in lib]
        best = [_pde(f, th, seed + 7000, PROBE)[1] for th in lib]
        lead = int(np.argmax(best))
        full = _measure(lambda g: _pde(g, lib[lead], seed + 7000, GENS), f)
        rows["Guard k=5"].append(tuple(sum(x[i] for x in race) + full[i]
                                       - race[lead][i] for i in range(3)))

        rows["GA"].append(_measure(
            lambda g: run_ga(g, S, M, K, GENS, POP, rng=np.random.default_rng(seed)), f))
        rows["HGA"].append(_measure(
            lambda g: run_hga(g, S, M, K, GENS, POP, rng=np.random.default_rng(seed)), f))
        print(f"  channel {seed}: " + "  ".join(
            f"{a}={rows[a][-1][0]:.2f}s/{rows[a][-1][2]:,}" for a in ARMS), flush=True)

    out = {}
    for a in ARMS:
        tot, obj, calls = np.mean(rows[a], axis=0)
        out[a] = {"cpu_s": tot, "objective_s": obj, "overhead_s": tot - obj,
                  "calls": int(round(calls)),
                  "overhead_us_per_call": 1e6 * (tot - obj) / calls}
    out["library_one_off_s"] = 5 * out["Fresh MetaDE"]["cpu_s"]
    out["n_channels"] = n
    with open(result_path("compute_cost_sumrate.json"), "w") as h:
        json.dump(out, h, indent=2)
    for a in ARMS:
        d = out[a]
        print(f"  {a:13s} cpu {d['cpu_s']:7.3f}s  objective {d['objective_s']:7.3f}s  "
              f"overhead {d['overhead_s']:6.3f}s  ({d['overhead_us_per_call']:.0f} us/call)"
              f"  calls {d['calls']:,}")
    plot(out)
    return out


def plot(out):
    A, G = out["Fresh MetaDE"], out["Guard k=5"]
    f, (a1, a2) = plt.subplots(1, 2, figsize=(13.2, 5.0),
                               gridspec_kw={"width_ratios": [1.05, 1]})

    # left: per-channel CPU time, split into flour (objective) and electricity
    names = list(ARMS)[::-1]
    y = np.arange(len(names))
    obj = np.array([out[a]["objective_s"] for a in names])
    ovh = np.array([out[a]["overhead_s"] for a in names])
    a1.barh(y, obj, 0.6, color=NAVY, label="inside objective calls  (flour)")
    a1.barh(y, ovh, 0.6, left=obj, color=RED,
            label="algorithm's own work  (electricity)")
    for yi, a in zip(y, names):
        d = out[a]
        a1.text(d["cpu_s"] * 1.15, yi, f"{d['cpu_s']:.2f} s   "
                f"({d['calls']:,} calls, "
                f"{100 * d['overhead_s'] / d['cpu_s']:.0f}% overhead)",
                va="center", fontsize=13, color="#1A2B33")
    a1.set_xscale("log")
    a1.set_xlim(min(out[a]["cpu_s"] for a in ARMS) * 0.25,
                A["cpu_s"] * 400)
    a1.set_yticks(y)
    a1.set_yticklabels(names)
    a1.set_xlabel("CPU time per channel  (s, log scale)")
    a1.set_title("One channel: where the time goes", color=NAVY, pad=10)
    a1.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2,
              frameon=False, fontsize=12)
    a1.spines[["top", "right"]].set_visible(False)

    # right: cumulative CPU time over R channels, library paid once
    R = np.arange(1, 21)
    c0 = A["cpu_s"] * R
    c2 = out["library_one_off_s"] + G["cpu_s"] * R
    a2.plot(R, c0, "-", color=NAVY, lw=2.2, label="Fresh MetaDE every channel")
    a2.plot(R, c2, "-", color=RED, lw=2.6, label="Library once + guard k=5")
    rs = out["library_one_off_s"] / (A["cpu_s"] - G["cpu_s"])
    a2.axvline(rs, color="#1A2B33", lw=0.9, ls="--")
    a2.text(rs + 0.3, c0[-1] * 0.93, f"break-even  R = {rs:.2f}",
            fontsize=13, color="#1A2B33", va="top")
    for c, col in ((c0, NAVY), (c2, RED)):
        a2.text(R[-1] + 0.35, c[-1], f"{c[-1]:.0f} s", color=col, fontsize=13,
                va="center")
    a2.set_xlim(0.5, R[-1] + 2.8)
    a2.set_xticks([1, 5, 10, 15, 20])
    a2.set_xlabel("Channels solved  R")
    a2.set_ylabel("Cumulative CPU time  (s)")
    a2.set_title("Many channels: total bill", color=NAVY, pad=10)
    a2.legend(loc="upper left", frameon=True, framealpha=1.0,
              edgecolor="#C5CCD4", fontsize=12)
    _frame(a2)

    f.tight_layout(pad=1.5)
    path = result_path("fig_compute_cost.png")
    f.savefig(path, dpi=260, facecolor="white", transparent=False)
    save_panels(f, path)
    plt.close(f)
    print("wrote", path)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
