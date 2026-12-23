% Demo_Convergence_NewObjectives_Paired
% NEW: rebuilt. THIS IS THE ONE THAT BLOCKS A CLAIM.
%
% GA / HGA / MetaDE compared on Problems 3-5 over the SAME set of channel
% realizations, with matched run counts.
%
% Why it matters: the earlier _GAHGA and _MetaDE scripts each drew their own
% independent channels and used different run counts (10 vs 3). BackhaulCap has
% the highest cross-realization variance of all five objectives, so an
% unpaired, small-n comparison cannot separate a real algorithmic advantage
% from a lucky draw. Until this script has run, DO NOT cite any GA / HGA /
% MetaDE ranking on Problems 3-5 in either direction.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 10; num_ues = 10;
antennas_per_sat = 100; antennas_per_ap = 2;
power_fmax = 10^(5/10);
population_size = 20; max_generations = 300;
crossover_percentage = 0.8; mutation_percentage = 0.2; mutation_rate = 0.02;
N = 5;                       % paired realizations
verbose = false;

objectives = {'GeoMean', 'QoS', 'BackhaulCap'};
handles = {@Func_ObjectiveRate_Geomean, @Func_ObjectiveRate_QoS, @Func_ObjectiveRate_BackhaulConstrained};

% ---- one shared set of channels, generated up front -----------------------
channels = cell(N, 1);
for r = 1:N
  rand('seed', 4200 + r); randn('seed', 4200 + r);
  [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
  channels{r} = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
end

Results = struct();
for oi = 1:numel(objectives)
  name = objectives{oi};  fn = handles{oi};
  best = zeros(N, 3);
  fprintf('\n--- %s ---\n', name);
  for r = 1:N
    obj_func = @(ind) fn(ind, num_sats, num_aps, num_ues, power_fmax, @sum, channels{r});
    [~, bGA, ~]  = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
    [~, bHGA, ~] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
    [~, bMDE, ~] = Alg_MetaDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, '', verbose);
    best(r, :) = [bGA, bHGA, bMDE];
    fprintf('  realization %d/%d  GA=%10.4f  HGA=%10.4f  MetaDE=%10.4f\n', r, N, bGA, bHGA, bMDE);
  end
  fprintf('  mean      GA=%10.4f  HGA=%10.4f  MetaDE=%10.4f\n', mean(best(:,1)), mean(best(:,2)), mean(best(:,3)));
  fprintf('  paired diff MetaDE-GA : mean %+.4f  (std %.4f)\n', mean(best(:,3)-best(:,1)), std(best(:,3)-best(:,1)));
  fprintf('  paired diff MetaDE-HGA: mean %+.4f  (std %.4f)\n', mean(best(:,3)-best(:,2)), std(best(:,3)-best(:,2)));
  Results.(name) = best;
end
save('NewObjectives_Paired_Results.mat', 'Results', 'objectives', 'N');
