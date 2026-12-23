function [child1, child2] = Crossover_OnePoint(parent1, parent2)
  % One-point crossover for two parents to produce two children

  % Inputs:
  % parent1 = First parent individual (1D array)
  % parent2 = Second parent individual (1D array)

  % Outputs:
  % child1 = First resulting child after crossover
  % child2 = Second resulting child after crossover

  len = length(parent1);
  crossover_point = randi([1, len-1]);
  child1 = [parent1(1:crossover_point); parent2(crossover_point+1:end)];
  child2 = [parent2(1:crossover_point); parent1(crossover_point+1:end)];
end