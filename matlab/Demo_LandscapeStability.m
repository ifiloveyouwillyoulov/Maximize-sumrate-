% Demo_LandscapeStability - ground-truth cross-transfer fitness loss.
% NEW: not present in the recovered repo. This is the measurement behind
% Landscape Learning.
%
% For each objective:
%   1. per realization r, run the real Evolver -> theta*_r, SelfFitness(r)
%   2. for every ordered pair i ~= j, apply theta*_i on realization j
%   3. loss = 100*(Self(j) - transferred)/|Self(j)|, report the MEDIAN
%
% Self-fitness and transferred fitness are measured at the SAME production
% budget. The old diagnostic run stopped the Executor at 10 generations, which
% measures a convergence SPEED penalty rather than a loss of final quality and
% is not comparable with the 0 % quoted for sum-rate.
clear; clc; addpath(genpath(fileparts(mfilename('fullpath'))));

num_sats = 1; num_aps = 10; num_ues = 10;
antennas_per_sat = 100; antennas_per_ap = 2;
power_fmax = 10^(5/10);
n_real = 6; generations = 300; pop_size = 20;
objectives = {'sumrate','qos','ee','geomean','backhaul'};

for oi = 1:numel(objectives)
  obj = objectives{oi};
  fprintf('\n--- %s ---\n', obj);
  funcs = cell(n_real,1);
  for r = 1:n_real
    rand('seed', 500+r); randn('seed', 500+r);
    [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, 20);
    cp = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
    switch obj
      case 'sumrate'
        funcs{r} = @(ind) Func_ObjectiveRate(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
      case 'ee'
        funcs{r} = @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, [], [], [], power_fmax, @(x) x, [], cp);
      case 'geomean'
        funcs{r} = @(ind) Func_ObjectiveRate_Geomean(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
      case 'qos'
        funcs{r} = @(ind) Func_ObjectiveRate_QoS(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
      case 'backhaul'
        funcs{r} = @(ind) Func_ObjectiveRate_BackhaulConstrained(ind, num_sats, num_aps, num_ues, power_fmax, @sum, cp);
    end
  end

  thetas = cell(n_real,1); SelfFitness = zeros(n_real,1);
  for r = 1:n_real
    [~, f, ~, th] = Alg_MetaDE_WithTransfer(generations, pop_size, num_sats, num_aps, num_ues, power_fmax, funcs{r}, []);
    thetas{r} = th; SelfFitness(r) = f;
    fprintf('  realization %d/%d: self-fitness = %.4f\n', r, n_real, f);
  end

  loss = nan(n_real, n_real);
  for i = 1:n_real
    for j = 1:n_real
      if i == j, continue; end
      [~, f, ~, ~] = Alg_MetaDE_WithTransfer(generations, pop_size, num_sats, num_aps, num_ues, power_fmax, funcs{j}, thetas{i});
      loss(i,j) = 100*(SelfFitness(j) - f)/abs(SelfFitness(j));
    end
  end
  off = loss(~isnan(loss));
    median_loss = median(off);
    p90_loss = prctile(off, 90);
    [transfer_allowed, transfer_decision] = LandscapeTransferPolicy(...
      median_loss, p90_loss, n_real, true);
    fprintf('  median cross-transfer loss = %.2f %%  (mean %.2f %%, p90 %.2f %%)\n', ...
      median_loss, mean(off), p90_loss);
    fprintf('  transfer policy: %s\n', transfer_decision.reason);
    save(sprintf('LandscapeStability_%s.mat', obj), 'loss', 'SelfFitness', ...
      'thetas', 'median_loss', 'p90_loss', 'transfer_allowed', ...
      'transfer_decision');
end
