#!/usr/bin/env python3
"""
Entry point. Run from this folder:

    python3 run_all.py budget      # reproduce the 15.1x cost table (instant)
    python3 run_all.py montecarlo  # validate the closed form      (~10 s)
    python3 run_all.py probe       # baseline probe                (~10 s)
    python3 run_all.py rate        # sum-rate convergence          (~1 min)
    python3 run_all.py rate_current  # sum-rate, `current` base vector added
    python3 run_all.py rate_guard    # sum-rate, MetaDE replaced by guard k=5
    python3 run_all.py ee          # EE convergence                (~20 min)
    python3 run_all.py landscape   # cross-transfer loss           (~20 min)
    python3 run_all.py blind       # matched blind-transfer loss   (long)
    python3 run_all.py blind_ee    # same, energy efficiency       (~12 min)
    python3 run_all.py fe          # re-plot rate/ee vs objective calls (instant)
    python3 run_all.py guard       # transfer-guard ablation (needs blind + blind_ee)
    python3 run_all.py quick       # reduced-scale sanity check    (~5 s)
    python3 run_all.py geomean     # Problem 3 convergence
    python3 run_all.py qos         # Problem 4 convergence
    python3 run_all.py backhaul    # Problem 5 convergence
    python3 run_all.py paired      # PAIRED GA/HGA/MetaDE on P3-P5 - blocks a claim
        python3 run_all.py percentage  # connection-type distribution by scenario
        python3 run_all.py users       # per-user connections and power
    python3 run_all.py figs        # redraw the three slide figures  (instant)
    python3 run_all.py all

Current results: ../PROGRESS.md §32-§33 (the slide checklist RUN_FOR_SLIDES.md was deleted 26/11/2026).

Everything writes to ../results/<group>/ (see results/README.md).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from metade.alg import evaluation_budget
from metade.demo import (Demo_BaselineProbe, Demo_BlindTransferLoss, Plot_Convergence_FE,
                         Demo_TransferGuard,
                         Demo_Convergence_Rate_Current,
                         Demo_Convergence_BackhaulCap,
                         Demo_Convergence_EE, Demo_Convergence_GeoMean,
                         Demo_Convergence_NewObjectives_Paired,
                         Demo_Convergence_QoS, Demo_Convergence_Rate,
                         Demo_LandscapeStability,
                         Demo_ConnectionEachUser, Demo_PercentageConnection,
                         Demo_MonteCarloClosedForm_Letter,
                         Demo_SlideFigures,
                         Quick_Test_Convergence, Quick_Test_NewObjectives)


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "budget"
    if what in ("budget", "all"):
        b = evaluation_budget()
        print("Evaluation budget, 20 runs, BALANCED_1TO2H_2026Q1:")
        print(f"  Stage 1 (Evolver)   {b['stage1']:>12,}  calls   once")
        print(f"  Stage 2 (Executor)  {b['stage2']:>12,}  calls   every run")
        print(f"  no transfer         {b['no_transfer']:>12,}")
        print(f"  with transfer       {b['with_transfer']:>12,}")
        print(f"  ratio               {b['ratio']:>12.1f} x")
    if what in ("montecarlo", "mc", "all"):
        Demo_MonteCarloClosedForm_Letter.run()
    if what in ("probe", "all"):
        Demo_BaselineProbe.run()
    if what in ("rate", "all"):
        Demo_Convergence_Rate.run()
    if what == "rate_current":
        Demo_Convergence_Rate_Current.run()
    if what == "rate_guard":
        from metade.demo import Demo_Convergence_Rate_Guard
        Demo_Convergence_Rate_Guard.run()
    if what in ("ee", "all"):
        Demo_Convergence_EE.run()
    if what in ("landscape", "all"):
        Demo_LandscapeStability.run()
    if what == "blind":
        Demo_BlindTransferLoss.run()
    if what == "guard":
        Demo_TransferGuard.run()
    if what == "fe":
        Plot_Convergence_FE.run()
    if what == "blind_ee":
        # seed0=200: the same channel realizations as Demo_Convergence_EE
        Demo_BlindTransferLoss.run(objective="ee", seed0=200)
    if what in ("geomean", "all"):
        Demo_Convergence_GeoMean.run()
    if what in ("qos", "all"):
        Demo_Convergence_QoS.run()
    if what in ("backhaul", "all"):
        Demo_Convergence_BackhaulCap.run()
    if what in ("percentage", "all"):
        Demo_PercentageConnection.run()
    if what in ("users", "all"):
        Demo_ConnectionEachUser.run()
    if what == "figs":
        Demo_SlideFigures.build("sumrate", 1.0, "Sum-rate  (Mbps)",
                                "Equal budget,  8,500 calls")
        Demo_SlideFigures.build_constrained()
        Demo_SlideFigures.build_cost()
        Demo_SlideFigures.build_blind_loss()
        Demo_SlideFigures.build_race_regret()
        Demo_SlideFigures.build_guard_budget()
        Demo_SlideFigures.build_percall()
    if what == "paired":
        Demo_Convergence_NewObjectives_Paired.run()
    if what in ("quick", "all"):
        Quick_Test_Convergence.run()
        print()
        Quick_Test_NewObjectives.run()


if __name__ == "__main__":
    main()
