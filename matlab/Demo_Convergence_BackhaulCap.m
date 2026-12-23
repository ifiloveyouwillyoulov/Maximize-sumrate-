% Demo_Convergence_BackhaulCap - Problem 5 - backhaul-capacity-constrained sum-rate, C = 50 Mbps/AP
% NEW: rebuilt. Transfer Learning is OFF in this demo.
% BackhaulCap had the highest measured cross-realization variance of all five objectives. OFF is not a cautious guess here, it is the measurement.
%
% Before ever switching Transfer ON for this objective, measure ground-truth
% cross-transfer loss with Demo_LandscapeStability.m first. Do not assume by
% analogy with Sum-Rate - that discipline is the whole point.
clear; clc; addpath(genpath(fileparts(mfilename("fullpath"))));

num_sats = 1; num_aps = 10; num_ues = 10;
antennas_per_sat = 100; antennas_per_ap = 2;
power_fmax = 10^(5/10);
population_size = 20; max_generations = 300;
crossover_percentage = 0.8; mutation_percentage = 0.2; mutation_rate = 0.02;
pbest_rate = 0.11; memory_size = 6; archive_size = 50;
Runs = 10; verbose = false;

Convergence_GA  = zeros(max_generations, 1);
Convergence_HGA = zeros(max_generations, 1);
Convergence_MDE = zeros(max_generations, 1);

for run = 1:Runs
  fprintf('Run %d/%d\n', run, Runs);
  [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
  channel_params = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
  obj_func = @(ind) Func_ObjectiveRate_BackhaulConstrained(ind, num_sats, num_aps, num_ues, power_fmax, @sum, channel_params);

  [~, ~, cGA]  = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
  [~, ~, cHGA] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
  [~, ~, cMDE] = Alg_MetaDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, '', verbose);  % transfer OFF

  Convergence_GA  = Convergence_GA  + cGA(:)  / Runs;
  Convergence_HGA = Convergence_HGA + cHGA(:) / Runs;
  Convergence_MDE = Convergence_MDE + cMDE(:) / Runs;
end

save('ConvergenceResults_BackhaulCap.mat', 'Convergence_GA', 'Convergence_HGA', 'Convergence_MDE', 'max_generations');
figure; hold on; grid on;
plot(Convergence_MDE, 'r-',  'LineWidth', 2);
plot(Convergence_GA,  'Color', [0.45 0.45 0.45], 'LineStyle', '--', 'LineWidth', 1.8);
plot(Convergence_HGA, 'b-',  'LineWidth', 1.8);
xlabel('Generation'); ylabel('Best Fitness');
title('Convergence of Algorithms - BackhaulCap');
legend('MetaDE', 'GA', 'HGA', 'Location', 'SouthEast');
