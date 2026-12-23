#!/bin/zsh
# N = K sweep at 15 km^2 (Scenario_PaperArea sweep), 8,500-call comparison only, 7 at a time.
#     ./metade/scenario/run_paper_area_sweep.sh [floor45]
# Logs: results/14_paper_area/logs/<objective>/sweep_<n>.log
cd "${0:A:h}/../.."
OBJ=${1:-floor45}
LOGS=results/14_paper_area/logs/$OBJ
mkdir -p $LOGS
print -l 100 70 50 40 30 20 10 \
  | xargs -P 7 -I{} zsh -c 'OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperArea sweep {} '$OBJ' > '$LOGS'/sweep_{}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_PaperArea sweep plot $OBJ > $LOGS/sweep_plot.log 2>&1
echo "all N=K sweep $OBJ jobs finished"
