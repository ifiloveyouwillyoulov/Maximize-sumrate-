% Demo_BaselineProbe - the probe that calibrated R_min and C_backhaul.
% NEW: not present in the recovered repo.
%
% Unconstrained Problem 1 starves most users by construction; this measures it.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 10; num_ues = 10;
antennas_per_sat = 100; antennas_per_ap = 2;
power_fmax = 10^(5/10);
n_trials = 3; generations = 300; pop_size = 20;

all_r = []; all_l = [];
for t = 1:n_trials
  rand('seed', 900+t); randn('seed', 900+t);
  [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
  cp = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
  f = @(ind) Func_ObjectiveRate(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
  [g, b, ~] = Alg_GA(generations, pop_size, num_sats, num_aps, num_ues, power_fmax, f, 0.8, 0.2, 0.02, false);

  [A, p] = individual2matrix(g, num_sats, num_aps, num_ues);
  A = convert_binary(A); p = p * power_fmax;
  rate_fn = @(ind) Func_ObjectiveRate(ind, num_sats, num_aps, num_ues, power_fmax, @(x) x, cp);
  r = rate_fn(g);
  l = A(:, num_sats+1:end).' * r(:);
  fprintf('trial %d: sum=%.3f  per-user median=%.2f mean=%.2f  per-AP median=%.2f mean=%.2f max=%.2f\n', ...
          t, b, median(r), mean(r), median(l), mean(l), max(l));
  all_r = [all_r; r(:)]; all_l = [all_l; l(:)];
end
fprintf('\npooled per-user rate: median %.2f  mean %.2f Mbps\n', median(all_r), mean(all_r));
fprintf('pooled per-AP load : median %.2f  mean %.2f  max %.2f Mbps\n', median(all_l), mean(all_l), max(all_l));
save('BaselineProbe.mat','all_r','all_l');
