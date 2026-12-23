function [BestIndividual, BestFitness, Convergence, OptimalParams] = Alg_MetaDE_WithTransfer(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, reuse_params, profile_name, verbose)
% MetaDE with Transfer Learning.
%
%   reuse_params empty -> run the Evolver (expensive, 345,600 calls)
%   otherwise          -> SKIP the Evolver entirely and use the stored theta*
%
% The whole 15.1x saving is exactly that skip: the Evolver is 98 % of the cost
% of a fresh run (345,600 of 351,600 objective calls).
if nargin < 8, reuse_params = []; end
generations = iters;  pop_size = population_size;
if nargin < 9 || isempty(profile_name), profile_name = 'BALANCED_1TO2H_2026Q1'; end
if nargin < 10, verbose = false; end

profiles.BASELINE_2026Q1       = [50 20 100];
profiles.BALANCED_1TO2H_2026Q1 = [24 12  60];
profiles.EE_OPTIMIZED_2026Q1   = [40 18  90];
profiles.FASTER_2026Q1         = [18 12  45];
profiles.DIAGNOSTIC            = [ 4  6  10];

dim = gene_length(num_sats, num_aps, num_ues);

if isempty(reuse_params)
  pr = profiles.(profile_name);
  if verbose
    fprintf('[MetaDE] Stage 1: Evolver (profile %s, meta_iters=%d, meta_pop=%d, base_iters=%d)\n', ...
            profile_name, pr(1), pr(2), pr(3));
  end
  OptimalParams = Alg_MetaDE_Core(pr(1), pr(2), pr(3), pop_size, num_sats, num_aps, num_ues, power_fmax, obj_func);
else
  if verbose, fprintf('[MetaDE] Skipping Stage 1, reusing stored theta*\n'); end
  OptimalParams = reuse_params;
end

if verbose
  bl_names = {'rand','best','pbest'};  cs_names = {'bin','exp','arith'};
  fprintf('[MetaDE] theta* = F=%.4f CR=%.4f bl=%s br=%s dn=%d cs=%s\n', ...
     OptimalParams(1), OptimalParams(2), bl_names{round(OptimalParams(3))}, ...
     bl_names{round(OptimalParams(4))}, round(OptimalParams(5)), ...
     cs_names{round(OptimalParams(6))});
end

[BestIndividual, BestFitness, Convergence] = Alg_PDE(generations, pop_size, num_sats, num_aps, num_ues, power_fmax, obj_func, OptimalParams, [], verbose);
end
