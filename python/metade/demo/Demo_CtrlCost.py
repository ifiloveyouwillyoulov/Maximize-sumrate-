"""Demo_CtrlCost - the two numbers Demo_ComputeCost cannot produce.

Demo_ComputeCost measures (tau_op * FE + tau_ctrl) as one lump, so it cannot
separate the control cost from the operator cost. This demo measures them apart,
with an EMPTY objective so nothing but algorithm work is timed:

    tau_op(theta)   operator cost per trial vector, swept over the whole
                    discrete theta grid: bl, br, dn in {1..4}, cs in {1..3},
                    CR in {0, 1}  ->  384 points.   (regenerates op_cost_grid.json)

    tau_ctrl        the ONLY control logic the guard adds: one argmax over the
                    k = 5 probe results.  Timed on its own.

Both are reported in absolute us AND as a multiple of tau_f, which is read from
compute_cost_sumrate.json so this demo needs no channel and no objective.

    python3 -m metade.demo.Demo_CtrlCost          (~30 s)

Writes results/op_cost_grid.json and results/ctrl_cost.json.
"""

import json
import os
import time

import numpy as np

from ..alg.Alg_PDE import run_pde
from .common import result_path

DIM = 120
POP = 20
GENS = 20          # only the per-trial cost matters, not convergence
K_GUARD = 5
REPEAT = 200000    # argmax is nanoseconds - repeat to get a stable number


def _empty(x):
    """Objective that does nothing, so run_pde's own work is all that is timed."""
    return 0.0


def op_cost_grid():
    """tau_op(theta) over every discrete theta, in us per trial vector."""
    rows = []
    trials = POP * GENS                      # trial vectors per run (init pop excluded)
    for bl in (1, 2, 3, 4):
        for br in (1, 2, 3, 4):
            for dn in (1, 2, 3, 4):
                for cs in (1, 2, 3):
                    for cr in (0.0, 1.0):
                        th = np.array([0.5, cr, bl, br, dn, cs], float)
                        rng = np.random.default_rng(0)
                        init = np.random.default_rng(1).random((POP, DIM))
                        t0 = time.process_time()
                        run_pde(_empty, DIM, GENS, POP, th, rng=rng,
                                init_pop=init, jitter=0.0)
                        dt = time.process_time() - t0
                        rows.append((1e6 * dt / trials, [bl, br, dn, cs, cr]))
    vals = np.array([r[0] for r in rows])
    return {
        "D": DIM, "pop": POP, "gens": GENS, "n_theta": len(rows),
        "c_op_us_min": float(vals.min()),
        "c_op_us_median": float(np.median(vals)),
        "c_op_us_max": float(vals.max()),
        "argmin": rows[int(vals.argmin())][1],
        "argmax": rows[int(vals.argmax())][1],
    }


def ctrl_cost():
    """tau_ctrl: the guard's entire added control logic is one argmax over k."""
    y = np.random.default_rng(0).random(K_GUARD)
    int(np.argmax(y))                                  # warm up
    t0 = time.process_time()
    for _ in range(REPEAT):
        int(np.argmax(y))
    return 1e9 * (time.process_time() - t0) / REPEAT    # ns per argmax


def run():
    grid = op_cost_grid()
    ns = ctrl_cost()

    cc = result_path("compute_cost_sumrate.json")
    tau_f = None
    if os.path.exists(cc):
        d = json.load(open(cc, encoding="utf-8"))
        tau_f = 1e6 * d["Fresh MetaDE"]["objective_s"] / d["Fresh MetaDE"]["calls"]

    out = {
        "op_grid": grid,
        "tau_ctrl_ns": ns,
        "tau_f_us": tau_f,
        "k": K_GUARD,
    }
    if tau_f:
        out["alpha_min"] = grid["c_op_us_min"] / tau_f
        out["alpha_max"] = grid["c_op_us_max"] / tau_f
        out["bound"] = (1 + out["alpha_max"]) / (1 + out["alpha_min"])
        out["tau_ctrl_over_tau_f"] = 1e-3 * ns / tau_f

    json.dump(grid, open(result_path("op_cost_grid.json"), "w"), indent=1)
    json.dump(out, open(result_path("ctrl_cost.json"), "w"), indent=1)

    print(f"  tau_f           {tau_f:.2f} us" if tau_f else "  tau_f  (run Demo_ComputeCost first)")
    print(f"  tau_op  min/med/max  {grid['c_op_us_min']:.1f} / "
          f"{grid['c_op_us_median']:.1f} / {grid['c_op_us_max']:.1f} us "
          f"over {grid['n_theta']} theta")
    print(f"  tau_ctrl        {ns:.0f} ns  = {out.get('tau_ctrl_over_tau_f', float('nan')):.4f} tau_f")
    if tau_f:
        print(f"  bound (1+a_max)/(1+a_min) = {out['bound']:.2f}")
    return out


if __name__ == "__main__":
    run()
