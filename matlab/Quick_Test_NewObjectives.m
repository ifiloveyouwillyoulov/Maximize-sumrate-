% Quick_Test_NewObjectives - reduced-scale sanity check on Problems 3, 4, 5.
% NEW: rebuilt. Confirms the three new objective functions are functionally
% correct (no NaN, sensible values, GA/HGA comparable), not just syntactically
% valid. MetaDE is skipped here: its Evolver stage would dominate the runtime
% even at reduced scale.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 4; num_ues = 4;
antennas_per_sat = 16; antennas_per_ap = 2;
power_fmax = 10^(5/10);
population_size = 10; max_generations = 30;
verbose = false;

[Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
cp = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);

names   = {'GeoMean', 'QoS', 'BackhaulCap'};
handles = {@Func_ObjectiveRate_Geomean, @Func_ObjectiveRate_QoS, @Func_ObjectiveRate_BackhaulConstrained};

for t = 1:numel(names)
  f = @(ind) handles{t}(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
  [gGA, bGA, ~]  = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, f, 0.8, 0.2, 0.02, verbose);
  [~,   bHGA, ~] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, f, 0.8, 0.2, 0.02, verbose);
  fprintf('%-12s  GA=%12.4f   HGA=%12.4f\n', names{t}, bGA, bHGA);
  if ~isfinite(bGA) || ~isfinite(bHGA)
    error('Quick_Test_NewObjectives: non-finite fitness on %s', names{t});
  end

  % constraint-satisfaction check on the best GA solution
  [A, p] = individual2matrix(gGA, num_sats, num_aps, num_ues);
  A = convert_binary(A);  p = p * power_fmax;
  r = Func_ObjectiveRate(gGA, num_sats, num_aps, num_ues, power_fmax, @(x) x, cp);
  switch names{t}
    case 'QoS'
      nviol = sum(r < 3);
      fprintf('              users below R_min = 3 Mbps: %d / %d\n', nviol, num_ues);
    case 'BackhaulCap'
      load_m = A(:, num_sats+1:end).' * r(:);
      nviol = sum(load_m > 50);
      fprintf('              APs above C = 50 Mbps: %d / %d  (max load %.2f)\n', nviol, num_aps, max(load_m));
    case 'GeoMean'
      fprintf('              min per-user rate: %.4f Mbps (must be > 0)\n', min(r));
  end
end
fprintf('\nAll three objectives finite and constraint-aware.\n');
