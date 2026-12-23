function [SortedPopulation] = sort_population(Population)
  % Sort population based on fitness in descending order

  % Inputs:
  % Population = Array of population structures with fitness values

  % Outputs:
  % SortedPopulation = Population sorted by fitness in descending order

  [~, sorted_indices] = sort([Population.Fitness], 'descend');
  SortedPopulation = Population(sorted_indices);
end