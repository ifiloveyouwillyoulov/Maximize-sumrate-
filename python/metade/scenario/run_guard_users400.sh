#!/bin/zsh
# Guard variants + robustness checks on the §27 grid (400 km², plain sum-rate, M = 10/15,
# K = 50..200): Scenario_GuardVariants then Scenario_GuardHoldout, family users400, 8 at a time.
#     ./metade/scenario/run_guard_users400.sh
cd "${0:A:h}/../.."
LOGS=results/15_guard_variants/logs/users400
mkdir -p $LOGS
print -l "15 200" "10 200" "15 150" "10 150" "15 100" "10 100" "15 50" "10 50" \
  | xargs -P 8 -L 1 zsh -c 'f='$LOGS'/$1_$2.log; export OMP_NUM_THREADS=1
      python3 -m metade.scenario.Scenario_GuardVariants --family users400 $1 $2 > $f 2>&1 &&
      python3 -m metade.scenario.Scenario_GuardHoldout --family users400 $1 $2 >> $f 2>&1' _
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_GuardVariants --family users400 summary > $LOGS/summary.log 2>&1
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_GuardHoldout --family users400 summary >> $LOGS/summary.log 2>&1
echo "all users400 jobs finished"
