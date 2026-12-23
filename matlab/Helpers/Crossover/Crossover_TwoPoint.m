function [child1, child2] = Crossover_TwoPoint(parent1, parent2)
  % Two-point crossover for two parents to produce two children

  % Inputs:
  % parent1 = First parent individual (1D array)
  % parent2 = Second parent individual (1D array)

  % Outputs:
  % child1 = First resulting child after crossover
  % child2 = Second resulting child after crossover

  len = length(parent1);
  points = randperm(len-1, 2);
  point1 = min(points);
  point2 = max(points);
  
  child1 = [parent1(1:point1); parent2(point1+1:point2); parent1(point2+1:end)];
  child2 = [parent2(1:point1); parent1(point1+1:point2); parent2(point2+1:end)];
end