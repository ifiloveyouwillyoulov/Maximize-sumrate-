#!/bin/zsh
# Small sizes of the compared papers (Sunday 29/11/2026), floor 4.5 Mbps, 15 km^2:
#   GECCO '24 Sec. 6.1: K = 5 users, N = 3, 4, 5 APs;  GECCO '26: N = K = 5, 15.
# Per cell: Scenario_PaperArea small (fresh / race / GA / HGA on the 20 target channels)
#        -> Scenario_GuardVariants --family floor45small (scores, V1 pick)
#        -> Scenario_GuardHoldout --family floor45small (20 unseen channels + neighbour theta)
#     ./metade/scenario/run_small_sizes.sh
# (First version used xargs -I, which fails with "command line too long"; plain loop now.)
cd "${0:A:h}/../.."
LOGS=results/15_guard_variants/logs/small
mkdir -p $LOGS
export OMP_NUM_THREADS=1
cell() {
  local M=$1 K=$2
  python3 -m metade.scenario.Scenario_PaperArea small $M $K floor45 > $LOGS/area_${M}_${K}.log 2>&1 &&
  python3 -m metade.scenario.Scenario_GuardVariants --family floor45small $M $K > $LOGS/variants_${M}_${K}.log 2>&1 &&
  python3 -m metade.scenario.Scenario_GuardHoldout --family floor45small $M $K > $LOGS/holdout_${M}_${K}.log 2>&1
  echo "cell $M/$K exit $?"
}
cell 3 5 &
cell 4 5 &
cell 5 5 &
cell 15 15 &
wait
python3 -m metade.scenario.Scenario_GuardVariants --family floor45small summary > $LOGS/variants_summary.log 2>&1
python3 -m metade.scenario.Scenario_GuardHoldout --family floor45small summary > $LOGS/holdout_summary.log 2>&1
echo "small sizes finished"
