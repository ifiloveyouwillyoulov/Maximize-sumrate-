#!/bin/zsh
# Guard variants (Scenario_GuardVariants, PROGRESS §33) on every finished §32 cell, 7 at a time, heaviest first.
#     ./metade/scenario/run_guard_variants.sh
# Logs: results/15_guard_variants/logs/<M>_<K>.log
cd "${0:A:h}/../.."
LOGS=results/15_guard_variants/logs
mkdir -p $LOGS
print -l "100 300" "90 250" "80 200" "70 150" "60 125" "50 100" "100 100" "70 70" "50 70" "70 50" "30 60" "50 50" "40 40" "30 30" "30 24" "20 20" "10 10" \
  | xargs -P 7 -I{} zsh -c 'job="{}"; OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_GuardVariants ${=job} > '$LOGS'/${job// /_}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_GuardVariants summary > $LOGS/summary.log 2>&1
echo "all guard-variant jobs finished"
