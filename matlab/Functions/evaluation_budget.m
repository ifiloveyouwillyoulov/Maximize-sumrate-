function b = evaluation_budget(profile_name, generations, pop_size, n_runs)
% Reproduce the MetaDE cost table: 345,600 / 6,000 / 7,032,000 / 465,600 / 15.1x
% NEW: not present in the recovered repo.
if nargin < 1 || isempty(profile_name), profile_name = 'BALANCED_1TO2H_2026Q1'; end
if nargin < 2, generations = 300; end
if nargin < 3, pop_size = 20; end
if nargin < 4, n_runs = 20; end
profiles.BASELINE_2026Q1       = [50 20 100];
profiles.BALANCED_1TO2H_2026Q1 = [24 12  60];
profiles.EE_OPTIMIZED_2026Q1   = [40 18  90];
profiles.FASTER_2026Q1         = [18 12  45];
profiles.DIAGNOSTIC            = [ 4  6  10];
pr = profiles.(profile_name);
b.stage1 = pr(2)*pr(1)*pop_size*pr(3);
b.stage2 = pop_size*generations;
b.no_transfer   = n_runs*(b.stage1 + b.stage2);
b.with_transfer = b.stage1 + n_runs*b.stage2;
b.ratio = b.no_transfer / b.with_transfer;
end
