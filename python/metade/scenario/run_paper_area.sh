#!/bin/zsh
# Runs every Scenario_PaperArea job (6 sizes, 15 km^2), 6 at a time, heaviest first.
#     ./metade/scenario/run_paper_area.sh [floor45]
# Logs: results/14_paper_area/logs/<objective>/<M>_<K>.log
cd "${0:A:h}/../.."
OBJ=${1:-floor45}
LOGS=results/14_paper_area/logs/$OBJ
mkdir -p $LOGS
print -l "70 150" "50 100" "50 70" "70 50" "30 60" "30 24" \
  | xargs -P 6 -I{} zsh -c 'job="{}"; OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperArea ${=job} '$OBJ' > '$LOGS'/${job// /_}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperArea plot $OBJ > $LOGS/plot.log 2>&1
echo "all paper-area $OBJ jobs finished"
