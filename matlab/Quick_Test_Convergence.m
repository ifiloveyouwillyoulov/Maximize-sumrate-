% Quick_Test_Convergence - reduced-scale sanity check on Problems 1 and 2.
% NEW: rebuilt. Runs in seconds, not hours. Use it to verify nothing is broken
% before launching anything expensive.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 4; num_ues = 4;
antennas_per_sat = 16; antennas_per_ap = 2;
power_fmax = 10^(5/10);
population_size = 10; max_generations = 30;
verbose = false;

[Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
cp = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);

tests = {'SumRate',  @(ind) Func_ObjectiveRate(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp); ...
         'EE',       @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, [], [], [], power_fmax, @(x) x, [], cp)};

for t = 1:size(tests, 1)
  name = tests{t,1};  f = tests{t,2};
  [~, bGA, ~]  = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, f, 0.8, 0.2, 0.02, verbose);
  [~, bHGA, ~] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, f, 0.8, 0.2, 0.02, verbose);
  [~, bMDE, ~] = Alg_MetaDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, f, 'DIAGNOSTIC', verbose);
  fprintf('%-8s  GA=%12.4f   HGA=%12.4f   MetaDE=%12.4f\n', name, bGA, bHGA, bMDE);
  if ~isfinite(bGA) || ~isfinite(bHGA) || ~isfinite(bMDE)
    error('Quick_Test_Convergence: non-finite fitness on %s', name);
  end
end
fprintf('\nAll finite, no crash. Safe to launch the full demos.\n');
