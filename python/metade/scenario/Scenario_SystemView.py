"""Scenario_SystemView - solutions (not only scores) of OPS-DE, GA and HGA on the test channels.

Saturday 05/12/2026. The stored runs keep only scores, so the paper's system view (rates of
every user, who is served by the satellite or by APs, run time) needs the solutions again.
Every run repeats a stored run exactly (same seeds), and the scores are checked against it:
  OPS-DE  G0.executor(theta_V1, seed + 7000)              300 generations, 6,020 calls
  GA/HGA  run_ga / run_hga(rng = seed + 9000 + a)          300 generations, 6,020 calls
          (the first 300 generations of the stored 424-generation runs)
Family floor45 and floor45small, test channels 8100-8119, associated interference model.

    cd python
    python3 -m metade.scenario.Scenario_SystemView FAMILY M K
Writes results/20_system_view/<family>/S1_M<M>_K<K>.npz
"""

import os
import sys
import time

import numpy as np

from ..alg import run_ga, run_hga
from ..demo.common import PMAX, RESULTS, S
from ..demo.Demo_FullPipeline import POP
from ..functions import make_objective
from ..functions._rate_helper import _decode_and_rate
from . import Scenario_Grid as G0
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV

GENS = 300
OUT = os.path.join(RESULTS, "20_system_view")


def describe(gene, rm):
    """Per-user rates, satellite switch, number of serving APs, power fraction."""
    A, p, r = _decode_and_rate(gene, rm, PMAX)
    return {"rate": r, "sat": A[:, :S].sum(1), "naps": A[:, S:].sum(1), "pow": p / PMAX}


def run(fam, M, K):
    GV.use_family(fam)
    pk = GH.picks(M, K)
    d = pk["d"]
    theta = pk["pool"][pk["v1"]]
    arms = ("OPS-DE", "GA", "HGA")
    nt = len(G0.TARGET_SEEDS)
    res = {a: {"rate": np.zeros((nt, K)), "sat": np.zeros((nt, K)), "naps": np.zeros((nt, K)),
               "pow": np.zeros((nt, K)), "score": np.zeros(nt), "time": np.zeros(nt)} for a in arms}
    for t, seed in enumerate(G0.TARGET_SEEDS):
        ch = G0.build_channel(seed, M, K)
        f = make_objective(GV.OBJ_NAME, ch, PMAX)
        t0 = time.perf_counter()
        conv, gene = G0.executor(f, theta, seed + 7000, M, K)
        el = time.perf_counter() - t0
        assert np.isclose(conv[-1], d["race"][t, pk["v1"], -1]), ("OPS-DE", t)
        sols = {"OPS-DE": (gene, conv[-1], el)}
        for a, (name, alg) in enumerate((("GA", run_ga), ("HGA", run_hga))):
            t0 = time.perf_counter()
            g, best, c = alg(f, S, M, K, GENS, POP, rng=np.random.default_rng(seed + 9000 + a))
            el = time.perf_counter() - t0
            ref = np.maximum.accumulate(d[f"conv_{name}"][t])[GENS - 1]
            assert np.isclose(best, ref), (name, t, best, ref)
            sols[name] = (g, best, el)
        for a, (g, sc, el) in sols.items():
            dsc = describe(g, ch)
            assert np.isclose(f(g), sc)
            for k, v in dsc.items():
                res[a][k][t] = v
            res[a]["score"][t], res[a]["time"][t] = sc, el
    folder = os.path.join(OUT, fam)
    os.makedirs(folder, exist_ok=True)
    flat = {f"{a}|{k}": v for a in arms for k, v in res[a].items()}
    flat["fresh_score"] = d["fresh"]
    flat["fresh_time"] = d["time_s"][0]               # stored run time of full MetaDE, per channel
    np.savez(os.path.join(folder, G0.scenario_name(M, K) + ".npz"), **flat)
    print("done", fam, M, K, flush=True)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
