function [child1, child2] = Crossover_Random(parent1, parent2, rate_single_point, rate_double_point)
  % Random crossover between two parents to produce two children

  % Inputs:
  % parent1 = First parent individual (binary vector)
  % parent2 = Second parent individual (binary vector)
  % rate_single_point = Probability of single-point crossover
  % rate_double_point = Probability of double-point crossover

  % Outputs:
  % child1 = First resulting child after crossover
  % child2 = Second resulting child after crossover

  r = rand();

  if r < rate_single_point
    % Single-point crossover
    [child1, child2] = Crossover_OnePoint(parent1, parent2);
  elseif r < rate_single_point + rate_double_point
    % Double-point crossover
    [child1, child2] = Crossover_TwoPoint(parent1, parent2);
  else
    % Uniform crossover
    [child1, child2] = Crossover_Uniform(parent1, parent2);
  end
end