function child = DE_Operator_pbest1bin(target, pbest, pop, F, CR, lower_bound, upper_bound)
  % Differential Evolution best/1/bin operator
  % This function generates a new individual (child) using the DE pbest/1/bin strategy.
  
  % Inputs:
  % target = The target individual (current individual)
  % pbest = An individual from the top p% of the population
  % pop = The entire population (matrix where each row is an individual)
  % F = Differential weight (scaling factor)
  % CR = Crossover probability (between 0 and 1)
  % lower_bound = Lower bound for the gene values
  % upper_bound = Upper bound for the gene values
  
  % Output:
  % child = The resulting child individual after applying DE operator
  
  D = length(target); % Dimensionality of the problem
  child = target; % Initialize child as a copy of the target
  
  % Randomly select two distinct individuals from the population
  idxs = randperm(size(pop, 1));
  r1 = pop(idxs(1), :);
  r2 = pop(idxs(2), :);
  
  % Perform mutation and crossover
  jrand = randi(D); % Ensure at least one dimension is taken from the mutant vector
  for j = 1:D
    if rand() < CR || j == jrand
      child(j) = pbest(j) + F * (r1(j) - r2(j));
    end
  end

  % Ensure the child is within bounds
  child = max(lower_bound, min(child, upper_bound));
end