#!/bin/zsh
# Right arm of the U along M ~ 3.3 K^0.6 at 15 km^2 (Scenario_PaperArea right), 8,500-call comparison.
#     ./metade/scenario/run_paper_area_right.sh [floor45]
# Logs: results/14_paper_area/logs/<objective>/right_<M>_<K>.log
cd "${0:A:h}/../.."
OBJ=${1:-floor45}
LOGS=results/14_paper_area/logs/$OBJ
mkdir -p $LOGS
print -l "120 400" "100 300" "90 250" "80 200" "60 125" \
  | xargs -P 5 -I{} zsh -c 'job="{}"; OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperArea right ${=job} '$OBJ' > '$LOGS'/right_${job// /_}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperArea right plot $OBJ > $LOGS/right_plot.log 2>&1
echo "all right-arm $OBJ jobs finished"
