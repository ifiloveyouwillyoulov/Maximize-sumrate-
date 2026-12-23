function [BestIndividual, BestFitness, Convergence, OptimalParams] = Alg_MetaDE(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, profile_name, verbose)
% MetaDE WITHOUT transfer - the Evolver runs from scratch on every call.
% This is the honest baseline for Transfer Learning: same algorithm, same
% budget for Stage 2, but Stage 1 is paid every single run.
%
% Cost per run (profile BALANCED_1TO2H_2026Q1, pop 20, 300 generations):
%   Stage 1  345,600 objective calls   <- what Transfer Learning removes
%   Stage 2    6,000 objective calls
%
% Equivalent to Alg_MetaDE_WithTransfer(..., reuse_params = []).
if nargin < 8, profile_name = ''; end
if nargin < 9, verbose = false; end
[BestIndividual, BestFitness, Convergence, OptimalParams] = ...
    Alg_MetaDE_WithTransfer(iters, population_size, num_sats, num_aps, num_ues, ...
                            power_fmax, obj_func, [], profile_name, verbose);
end
