function [child1, child2] = Crossover_Uniform(parent1, parent2)
  % Uniform crossover for two parents to produce two children

  % Inputs:
  % parent1 = First parent individual (1D array)
  % parent2 = Second parent individual (1D array)

  % Outputs:
  % child1 = First resulting child after crossover
  % child2 = Second resulting child after crossover

  len = length(parent1);
  mask = randi([0, 1], 1, len); % Random binary mask
  
  child1 = parent1;
  child2 = parent2;
  
  child1(mask == 1) = parent2(mask == 1);
  child2(mask == 1) = parent1(mask == 1);
end