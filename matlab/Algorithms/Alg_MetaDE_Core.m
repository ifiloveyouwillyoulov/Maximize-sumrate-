function [OptimalParams, BestFitness_Meta] = Alg_MetaDE_Core(meta_iters, meta_pop, base_iters, base_pop, num_sats, num_aps, num_ues, power_fmax, obj_func)
% Stage 1 - the Evolver. DE/rand/1/bin over theta = [F, CR, bl, br, dn, cs].
% Every theta is scored by running a PDE executor on the real problem.
lb = [0.65, 0.7, 1, 1, 1, 1];
ub = [0.95, 1.0, 3, 3, 3, 3];
P = repmat(lb, meta_pop, 1) + rand(meta_pop, 6) .* repmat(ub-lb, meta_pop, 1);

fit = zeros(meta_pop,1);
for i = 1:meta_pop
  [~, fit(i), ~] = Alg_PDE(base_iters, base_pop, num_sats, num_aps, num_ues, power_fmax, obj_func, P(i,:));
end

for it = 1:meta_iters
  for i = 1:meta_pop
    idx = setdiff(1:meta_pop, i);
    r = idx(randperm(numel(idx), 3));
    mutant = P(r(1),:) + 0.5*(P(r(2),:) - P(r(3),:));
    mutant = min(max(mutant, lb), ub);
    m = rand(1,6) <= 0.9;  m(randi(6)) = true;
    trial = P(i,:);  trial(m) = mutant(m);
    [~, tf, ~] = Alg_PDE(base_iters, base_pop, num_sats, num_aps, num_ues, power_fmax, obj_func, trial);
    if tf >= fit(i), P(i,:) = trial; fit(i) = tf; end
  end
end
[BestFitness_Meta, b] = max(fit);
OptimalParams = P(b,:);
end
