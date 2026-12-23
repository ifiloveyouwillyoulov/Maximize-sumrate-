% Demo_Convergence_NewObjectives_MetaDE
% NEW: rebuilt. MetaDE only, on Problems 3-5, at production network scale.
% Transfer OFF - no objective here has a production-budget measurement saying
% reuse is free.
%
% CAUTION: generates its own channels; not comparable with the _GAHGA script.
% Use Demo_Convergence_NewObjectives_Paired.m for any comparison.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 10; num_ues = 10;
antennas_per_sat = 100; antennas_per_ap = 2;
power_fmax = 10^(5/10);
population_size = 20; max_generations = 300;
Runs = 3; verbose = false;
profile_name = 'BALANCED_1TO2H_2026Q1';

objectives = {'GeoMean', 'QoS', 'BackhaulCap'};
handles = {@Func_ObjectiveRate_Geomean, @Func_ObjectiveRate_QoS, @Func_ObjectiveRate_BackhaulConstrained};
Results = struct();

for oi = 1:numel(objectives)
  name = objectives{oi};  fn = handles{oi};
  best = zeros(Runs, 1);
  fprintf('\n--- %s ---\n', name);
  for run = 1:Runs
    [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
    cp = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
    obj_func = @(ind) fn(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
    [~, b, ~] = Alg_MetaDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, profile_name, verbose);
    best(run) = b;
    fprintf('  run %d/%d  MetaDE=%10.4f\n', run, Runs, b);
  end
  fprintf('  mean MetaDE=%10.4f\n', mean(best));
  Results.(name) = best;
end
save('NewObjectives_MetaDE_Results.mat', 'Results', 'objectives', 'Runs');
