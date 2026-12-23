"""run_pending_30_11 - every run still open on Monday 30/11/2026, as one job graph.

  A  20 km² (GECCO '26 sizes 5/5, 10/10, 15/15, 30/60): PaperArea area20 -> GuardVariants ->
     GuardHoldout -> Robustness, family floor45area20.
  B  Robustness (tuned GA/HGA + 10 repeats per channel) on the published families floor45,
     floor45small, users400.
  C  Full interference (METADE_INTERFERENCE=all, results/17_full_interference/): §32-§34 again,
     families floor45, floor45small, users400, floor45area20 (Grid/PaperArea -> GuardVariants
     -> GuardHoldout). No robustness runs here.

A GuardHoldout job waits for the variants of its own cell and of its 2 neighbour cells, so
it is only started once those are done (no worker sits in GuardHoldout's sleep loop).
Longest remaining chain first.

    cd python && python3 -m metade.scenario.run_pending_30_11 [workers]      (default 7)
Logs: results/logs_30_11/<job>.log, results/logs_30_11/runner.log
"""

import os
import subprocess
import sys
import time

from ..demo.common import RESULTS
from . import Scenario_GuardHoldout as GH
from . import Scenario_GuardVariants as GV
from . import Scenario_PaperArea as PA

BASE = RESULTS                     # this runner itself is started without the env variable
LOGS = os.path.join(BASE, "logs_30_11")
PY = [sys.executable, "-m"]


def t_call(K):                     # seconds per objective call, measured 0.05 ms @ 10/10, 1 ms @ 100/300
    return 4.5e-5 + 1.07e-8 * K * K


def first_stage(fam, M, K):
    """Command that builds the target-channel data (fresh / race / GA / HGA) of one cell."""
    if fam == "users400":
        return PY + ["metade.scenario.Scenario_Grid", str(M), str(K)]
    sub = GV._cell(M, K)
    mode = {PA.SWEEP_SUBDIR: ["sweep", str(M)], PA.SMALL_SUBDIR: ["small", str(M), str(K)],
            PA.AREA20_SUBDIR: ["area20", str(M), str(K)], PA.SUBDIR: ["right", str(M), str(K)]}[sub]
    return PY + ["metade.scenario.Scenario_PaperArea"] + mode + ["floor45"]


def build_jobs():
    jobs = {}       # name: dict(cmd, env, deps, cost)

    def add(name, cmd, deps, cost, full=False):
        env = dict(os.environ, OMP_NUM_THREADS="1")
        if full:
            env["METADE_INTERFERENCE"] = "all"
        else:
            env.pop("METADE_INTERFERENCE", None)
        jobs[name] = dict(cmd=cmd, env=env, deps=list(deps), cost=cost)

    def family_chain(tag, fam, full, robust, first):
        GV.use_family(fam)
        cells = [(M, K) for _, M, K in GV.CELLS]
        for M, K in cells:
            c = f"{tag}_{fam}_{M}_{K}"
            deps = []
            if first:
                add(f"{c}_grid", first_stage(fam, M, K), [], 9.9e6 * t_call(K), full)
                deps = [f"{c}_grid"]
            add(f"{c}_var", PY + ["metade.scenario.Scenario_GuardVariants", "--family", fam,
                                  str(M), str(K)], deps, 2.5e6 * t_call(K), full)
        for M, K in cells:
            c = f"{tag}_{fam}_{M}_{K}"
            nb = [f"{tag}_{fam}_{m}_{k}_var" for m, k in GH.neighbours(M, K)]
            add(f"{c}_hold", PY + ["metade.scenario.Scenario_GuardHoldout", "--family", fam,
                                   str(M), str(K)], [f"{c}_var"] + nb, 1.5e6 * t_call(K), full)
            if robust:
                add(f"{c}_rob", PY + ["metade.scenario.Scenario_Robustness", "--family", fam,
                                      str(M), str(K)], [f"{c}_hold"], 10.5e6 * t_call(K), full)

    # A: 20 km², new cells, full chain + robustness
    family_chain("A", "floor45area20", full=False, robust=True, first=True)
    # B: robustness only, on the published results (no deps)
    for fam in ("floor45", "floor45small", "users400"):
        GV.use_family(fam)
        for _, M, K in GV.CELLS:
            add(f"B_{fam}_{M}_{K}_rob", PY + ["metade.scenario.Scenario_Robustness", "--family", fam,
                                             str(M), str(K)], [], 10.5e6 * t_call(K))
    # C: full interference, everything from scratch
    for fam in ("floor45", "floor45small", "users400", "floor45area20"):
        family_chain("C", fam, full=True, robust=False, first=True)
    return jobs


def priorities(jobs):
    """Cost of the job plus the longest chain of jobs that depend on it."""
    kids = {n: [] for n in jobs}
    for n, j in jobs.items():
        for d in j["deps"]:
            kids[d].append(n)
    memo = {}

    def tail(n):
        if n not in memo:
            memo[n] = jobs[n]["cost"] + max((tail(k) for k in kids[n]), default=0.0)
        return memo[n]
    return {n: tail(n) for n in jobs}


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    os.makedirs(LOGS, exist_ok=True)
    jobs = build_jobs()
    prio = priorities(jobs)
    done, failed, running = set(), set(), {}
    log = open(os.path.join(LOGS, "runner.log"), "a", buffering=1)

    def say(msg):
        log.write(time.strftime("%d/%m %H:%M:%S ") + msg + "\n")

    say(f"start: {len(jobs)} jobs, {workers} workers, est. {sum(j['cost'] for j in jobs.values()) / 3600:.1f} CPU-h")
    cwd = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    while len(done) + len(failed) < len(jobs):
        for n, p in list(running.items()):
            rc = p.poll()
            if rc is None:
                continue
            del running[n]
            (done if rc == 0 else failed).add(n)
            say(f"{'done' if rc == 0 else 'FAILED rc=' + str(rc)} {n}  ({len(done)}/{len(jobs)} done, {len(failed)} failed)")
        blocked = {n for n in jobs if any(d in failed for d in jobs[n]["deps"])} - done - failed
        for n in blocked:
            failed.add(n)
            say(f"skipped {n} (a dependency failed)")
        ready = sorted((n for n in jobs if n not in done and n not in failed and n not in running
                        and all(d in done for d in jobs[n]["deps"])), key=lambda n: -prio[n])
        while ready and len(running) < workers:
            n = ready.pop(0)
            fh = open(os.path.join(LOGS, f"{n}.log"), "w")
            running[n] = subprocess.Popen(jobs[n]["cmd"], cwd=cwd, env=jobs[n]["env"],
                                          stdout=fh, stderr=subprocess.STDOUT)
            say(f"start {n}")
        time.sleep(20)
    say(f"finished: {len(done)} done, {len(failed)} failed: {sorted(failed)}")


if __name__ == "__main__":
    main()
