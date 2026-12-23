function [BestIndividual, BestFitness, Convergence] = Alg_PDE(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, theta, init_pop, verbose)
% Parameterised Differential Evolution.
%   theta = [F, CR, bl, br, dn, cs]
%   bl, br in {1,2,3} -> {rand, best, pbest}
%   dn    in {1,2,3}  -> number of difference vectors
%   cs    in {1,2,3}  -> {binomial, exponential, arithmetic}
%
%   v = x_bl + F ( x_br - x_bl + sum_{j=1..dn} (x_r1 - x_r2) )
%
% That generic form reproduces both recovered GECCO operators exactly:
%   bl=current, br=best, dn=1 -> X + F(X_best - X + X_r1 - X_r2)
%   bl=best,    br=best, dn=1 -> X_best + F(X_r1 - X_r2)
if nargin < 10, verbose = false; end
dim = gene_length(num_sats, num_aps, num_ues);
generations = iters;  pop_size = population_size;

F  = theta(1); CR = theta(2);
bl = round(theta(3)); br = round(theta(4));
dn = round(theta(5)); cs = round(theta(6));

if nargin < 9 || isempty(init_pop)
  pop = rand(pop_size, dim);
else
  pop = init_pop;
end
fit = zeros(pop_size,1);
for i = 1:pop_size, fit(i) = obj_func(pop(i,:)); end
Convergence = zeros(generations,1);

for g = 1:generations
  for i = 1:pop_size
    base_l = select_base(pop, fit, bl);
    base_r = select_base(pop, fit, br);
    diff = zeros(1, dim);
    for j = 1:dn
      r1 = randi(pop_size); r2 = randi(pop_size);
      while r2 == r1, r2 = randi(pop_size); end
      diff = diff + (pop(r1,:) - pop(r2,:));
    end
    v = base_l + F*(base_r - base_l + diff);
    if rand <= 0.05, v = v + normrnd(0, 0.05, 1, dim); end
    v = min(max(v, 0), 1);
    trial = de_crossover(pop(i,:), v, CR, cs);
    tf = obj_func(trial);
    if tf >= fit(i), pop(i,:) = trial; fit(i) = tf; end
  end
  Convergence(g) = max(fit);
  if verbose, fprintf('Iteration %d: Best Fitness = %.6f\n', g, max(fit)); end
end
[BestFitness, b] = max(fit);
BestIndividual = pop(b,:);
end

function x = select_base(pop, fit, kind)
n = size(pop,1);
if kind == 2
  [~, b] = max(fit); x = pop(b,:);
elseif kind == 3
  top = max(1, ceil(0.1*n));
  [~, order] = sort(fit, 'descend');
  x = pop(order(randi(top)), :);
else
  x = pop(randi(n), :);
end
end

function out = de_crossover(target, mutant, cr, scheme)
d = numel(target);
if scheme == 3
  k = rand;
  out = min(max(k*mutant + (1-k)*target, 0), 1);
  return;
end
out = target;  j_rand = randi(d);
if scheme == 2
  j = randi(d); L = 0;
  while true
    out(j) = mutant(j);
    j = mod(j, d) + 1;  L = L + 1;
    if rand >= cr || L >= d, break; end
  end
  out(j_rand) = mutant(j_rand);
else
  m = rand(1,d) <= cr;  m(j_rand) = true;
  out(m) = mutant(m);
end
out = min(max(out, 0), 1);
end
