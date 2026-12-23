#!/bin/zsh
# 20 km^2 cells of GECCO '26 (Monday 30/11/2026), started by hand so they do not wait behind
# the large jobs of run_pending_30_11 (which also lists them; its copies then find the
# checkpoints complete and only rewrite the summaries).
cd "${0:A:h}/../.."
LOGS=results/logs_30_11/area20_manual
mkdir -p $LOGS
export OMP_NUM_THREADS=1
unset METADE_INTERFERENCE
cell() {
  local M=$1 K=$2
  python3 -m metade.scenario.Scenario_PaperArea area20 $M $K floor45 > $LOGS/area_${M}_${K}.log 2>&1 &&
  python3 -m metade.scenario.Scenario_GuardVariants --family floor45area20 $M $K > $LOGS/variants_${M}_${K}.log 2>&1 &&
  python3 -m metade.scenario.Scenario_GuardHoldout --family floor45area20 $M $K > $LOGS/holdout_${M}_${K}.log 2>&1 &&
  python3 -m metade.scenario.Scenario_Robustness --family floor45area20 $M $K > $LOGS/robust_${M}_${K}.log 2>&1
  echo "cell $M/$K exit $?"
}
cell 5 5 & cell 10 10 & cell 15 15 & cell 30 60 &
wait
python3 -m metade.scenario.Scenario_GuardVariants --family floor45area20 summary > $LOGS/variants_summary.log 2>&1
python3 -m metade.scenario.Scenario_GuardHoldout --family floor45area20 summary > $LOGS/holdout_summary.log 2>&1
python3 -m metade.scenario.Scenario_Robustness --family floor45area20 summary > $LOGS/robust_summary.log 2>&1
echo "area20 finished"
