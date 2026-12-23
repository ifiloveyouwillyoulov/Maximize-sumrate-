% Demo_Convergence_NewObjectives_GAHGA
% NEW: rebuilt. GA and HGA only, on Problems 3-5, at production network scale.
%
% CAUTION: this script generates its own channels. Its numbers are NOT
% comparable with Demo_Convergence_NewObjectives_MetaDE.m, which generates its
% own too. Use Demo_Convergence_NewObjectives_Paired.m for any comparison.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 10; num_ues = 10;
antennas_per_sat = 100; antennas_per_ap = 2;
power_fmax = 10^(5/10);
population_size = 20; max_generations = 300;
crossover_percentage = 0.8; mutation_percentage = 0.2; mutation_rate = 0.02;
Runs = 10; verbose = false;

objectives = {'GeoMean', 'QoS', 'BackhaulCap'};
handles = {@Func_ObjectiveRate_Geomean, @Func_ObjectiveRate_QoS, @Func_ObjectiveRate_BackhaulConstrained};
Results = struct();

for oi = 1:numel(objectives)
  name = objectives{oi};  fn = handles{oi};
  best = zeros(Runs, 2);
  fprintf('\n--- %s ---\n', name);
  for run = 1:Runs
    [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
    cp = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
    obj_func = @(ind) fn(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
    [~, bGA, ~]  = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
    [~, bHGA, ~] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
    best(run, :) = [bGA, bHGA];
    fprintf('  run %2d/%d  GA=%10.4f  HGA=%10.4f\n', run, Runs, bGA, bHGA);
  end
  fprintf('  mean      GA=%10.4f  HGA=%10.4f\n', mean(best(:,1)), mean(best(:,2)));
  Results.(name) = best;
end
save('NewObjectives_GAHGA_Results.mat', 'Results', 'objectives', 'Runs');
