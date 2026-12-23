#!/bin/zsh
# Robustness checks of guard variants V1/V2/V4 (Scenario_GuardHoldout): (a) 20 new target
# channels, (b) θ from the 2 nearest cells. Heaviest first; cells that need 100/300 wait for it.
#     ./metade/scenario/run_guard_holdout.sh
cd "${0:A:h}/../.."
LOGS=results/15_guard_variants/logs/holdout
mkdir -p $LOGS
print -l "90 250" "80 200" "70 150" "60 125" "100 100" "50 100" "70 70" "50 70" "30 60" \
         "70 50" "50 50" "40 40" "30 30" "30 24" "20 20" "100 300" \
  | xargs -P 6 -I{} zsh -c 'job="{}"; OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_GuardHoldout ${=job} > '$LOGS'/${job// /_}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_GuardHoldout summary > $LOGS/summary.log 2>&1
echo "all holdout jobs finished"
