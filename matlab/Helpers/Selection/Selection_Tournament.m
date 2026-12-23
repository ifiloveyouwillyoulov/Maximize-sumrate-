function best = Selection_Tournament(Population, tournament_size)
  % Tournament selection for genetic algorithm

  % Inputs:
  % Population = Array of individuals with fields 'Gene' and 'Fitness'
  % tournament_size = Number of individuals to compete in the tournament

  % Outputs:
  % best = The individual with the best fitness from the tournament

  pop_size = length(Population);
  competitors = randi([1, pop_size], tournament_size, 1); % Randomly select competitors
  best = Population(competitors(1)); 

  % BUG FIX: every objective here is MAXIMISED (sort_population sorts
  % 'descend'), so the tournament winner is the HIGHEST fitness. The recovered
  % version used '<' and picked the worst competitor.
  for i = 2:tournament_size
    if Population(competitors(i)).Fitness > best.Fitness
      best = Population(competitors(i)); 
    end
  end
end