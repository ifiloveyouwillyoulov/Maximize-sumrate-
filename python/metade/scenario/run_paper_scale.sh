#!/bin/zsh
# Runs every Scenario_PaperScale job (4 sizes x 2 AP path-loss models), 8 at a time,
# heaviest first.  Objective: sumrate (default) or floor45.
#     ./metade/scenario/run_paper_scale.sh floor45
# Logs: results/13_paper_scale/logs/<objective>/<M>_<K>_<pl>.log
cd "${0:A:h}/../.."
OBJ=${1:-sumrate}
LOGS=results/13_paper_scale/logs/$OBJ
mkdir -p $LOGS
{
  for size in "50 70" "30 60" "30 24" "10 10"; do
    for pl in uma umi; do echo "$size $pl"; done
  done
} | xargs -P 8 -I{} zsh -c 'job="{}"; OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperScale ${=job} '$OBJ' > '$LOGS'/${job// /_}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperScale plot $OBJ > $LOGS/plot.log 2>&1
echo "all paper-scale $OBJ jobs finished"
