#!/bin/zsh
# Runs every Scenario_Diagnose job, 8 at a time, heaviest (K = 200) first.
# Logs: results/11_diagnose_metade/logs/<job>.log
cd "${0:A:h}/../.."
LOGS=results/11_diagnose_metade/logs
mkdir -p $LOGS
{
  for K in 200 100 50; do
    for s in 0 1 2 3 4; do echo "exp3lib 10 $K long $s"; done
    echo "exp3a 10 $K"
    echo "exp1 10 $K D1"; echo "exp1 10 $K D2"
    echo "exp2 10 $K guard"; echo "exp2 10 $K ga"
    echo "exp3lib 10 $K short4 all"
  done
  for K in 50 100 200; do echo "exp3guard 10 $K"; done
} | xargs -P 8 -I{} zsh -c 'job="{}"; OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_Diagnose ${=job} > '$LOGS'/${job// /_}.log 2>&1'
OMP_NUM_THREADS=1 python3 -m metade.scenario.Scenario_Diagnose report > $LOGS/report.log 2>&1
echo "all diagnose jobs finished"
