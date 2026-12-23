function best = Selection_Roulette(Population)
  % Roulette wheel selection for genetic algorithm

  % Inputs:
  % Population = Array of individuals with fields 'Gene' and 'Fitness'

  % Outputs:
  % best = The selected individual based on roulette wheel selection

  pop_size = length(Population);
  fitness_values = [Population.Fitness];
  total_fitness = sum(fitness_values);
  
  % Calculate selection probabilities based on fitness (more fitness more chance)
  selection_probs = (total_fitness - fitness_values) / (total_fitness * (pop_size - 1));
  selection_probs = selection_probs / sum(selection_probs); % Normalize to sum to 1

  % Create cumulative probability distribution
  cumulative_probs = cumsum(selection_probs);
  r = rand();
  selected_index = find(cumulative_probs >= r, 1, 'first');
  best = Population(selected_index);
end