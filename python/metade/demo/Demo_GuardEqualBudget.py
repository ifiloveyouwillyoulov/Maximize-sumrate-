"""Demo_GuardEqualBudget - guarded transfer (k = 5) added to the equal-budget
comparison of Demo_PaperMetaDE, sum-rate only.

Demo_PaperMetaDE already ran GA, HGA and MetaDE on channels 100..109 with every
objective call recorded (results/paper_metade_sumrate.npz). This demo adds the
guarded arm on the SAME channels and the SAME call checkpoints, so the four
curves can share one axis:

    guard k=5   the 5 library theta are raced for PROBE generations (rounds of
                one generation each, interleaved), the leader at generation
                PROBE is continued to GENS  ->  8,500 calls per channel

The library is the one Demo_FullPipeline / Demo_ConvergenceEqualChannels built
from source channels 3000..3004 (read from equal_channels_sumrate.npz), so no
target channel was seen while building it. Its one-off cost (5 x 365,040 calls)
is not on this axis - fig_cost.png is where it is paid for.

Leader selection uses the executor's own curve, exactly as the pipeline does,
so the final value per channel is the one the pipeline would report.

    python3 -m metade.demo.Demo_GuardEqualBudget          (~1 min)

Writes results/guard_equal_budget_sumrate.npz.
"""

import os
import time

import numpy as np

from ..functions import make_objective
from .common import PMAX, result_path, build_channel
from .Demo_FullPipeline import GENS, POP, PROBE, executor, paper_guard_calls
from .Demo_PaperMetaDE import SEED0, Recorder


def run(n_runs=10):
    lib = np.load(result_path("equal_channels_sumrate.npz"))["library"]
    ref = np.load(result_path("paper_metade_sumrate.npz"))
    checkpoints = ref["checkpoints"]
    k, race = len(lib), POP * (PROBE + 1)
    budget = paper_guard_calls(k)
    curve = np.full((n_runs, checkpoints.size), np.nan)
    final = np.zeros(n_runs)
    t0 = time.time()

    for r in range(n_runs):
        seed = SEED0["sumrate"] + r
        f = make_objective("sumrate", build_channel(seed), PMAX)
        vals, convs = [], []
        for th in lib:
            rec = Recorder(f)
            c, _ = executor(rec, th, seed + 7000)
            vals.append(np.asarray(rec.values))
            convs.append(c)
        lead = int(np.argmax([c[PROBE - 1] for c in convs]))

        # call order: race rounds of POP calls, one theta after another,
        # then the leader's remaining calls
        seq = [vals[i][g:g + POP] for g in range(0, race, POP) for i in range(k)]
        seq.append(vals[lead][race:])
        best = np.maximum.accumulate(np.concatenate(seq))
        assert best.size == budget
        ok = checkpoints <= budget
        curve[r, ok] = best[checkpoints[ok] - 1]
        final[r] = convs[lead][-1]
        assert np.isclose(final[r], best[-1])
        print(f"  channel {seed}  leader theta {lead + 1}  guard={final[r]:.4g}"
              f"  paper MetaDE={ref['final_MetaDE (paper)'][r]:.4g}"
              f"  [{time.time() - t0:.0f}s]", flush=True)

    out = result_path("guard_equal_budget_sumrate.npz")
    np.savez(out, checkpoints=checkpoints, curve_guard=curve, final_guard=final,
             calls=budget)
    print("wrote", out)
    return out


if __name__ == "__main__":
    run()
