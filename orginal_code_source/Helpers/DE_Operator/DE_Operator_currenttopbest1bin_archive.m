function child = DE_Operator_currenttopbest1bin_archive(target, pbest, pop, F, CR, lower_bound, upper_bound, archive)
% Differential Evolution current-to-pbest/1/bin operator with archive An archive is a set of previously accepted solutions to enhance diversity.

% Inputs:
% target = The target individual (current individual)
% pbest = An individual from the top p% of the population
% pop = The entire population (matrix where each row is an individual)
% F = Differential weight (scaling factor)
% CR = Crossover probability (between 0 and 1)
% archive = A matrix where each row is an archived individual
% lower_bound = Lower bound for the gene values
% upper_bound = Upper bound for the gene values

% Output:
% child = The resulting child individual after applying DE operator

D = size(target, 1); % Dimensionality of the problem
archive_size = size(archive, 1);
pop_size = size(pop, 1);
child = target; % Initialize child as a copy of the target

r1 = pop(randi(pop_size), :);
if rand() < archive_size / (archive_size + pop_size)
  r2 = archive(randi(archive_size), :);
else
  r2 = pop(randi(pop_size), :);
  % Ensure r2 is different from r1
  while isequal(r2, r1)
    r2 = pop(randi(pop_size), :);
  end
end

% Perform mutation and crossover
jrand = randi(D); % Ensure at least one dimension is taken from the mutant
for j = 1:D
  if rand() < CR || j == jrand
    child(j) = target(j) + F * (pbest(j) - target(j)) + F * (r1(j) - r2(j));
  end
end

% Ensure the child is within bounds
child = max(lower_bound, min(child, upper_bound));
end