function [child1, child2] = Crossover_Constrained(parent1, parent2, lower_bound, upper_bound, eta, epsilon)
  % Constrained crossover between two parents to produce two children

  % Inputs:
  % parent1 = First parent individual (real-valued vector)
  % parent2 = Second parent individual (real-valued vector)
  % lower_bound = Lower bound for variables
  % upper_bound = Upper bound for variables
  % eta = Distribution index for SBX (typically > 0)
  % epsilon = Small positive value for constraint handling

  % Outputs:
  % child1 = First resulting child after crossover
  % child2 = Second resulting child after crossover
  
  % Notes:
  % Follows the paper of Kalyanmoy Deb: An Efficient Constraint Handling Method for Genetic Algorithms

  child1 = zeros(size(parent1));
  child2 = zeros(size(parent2));
  len = length(parent1);

  for i = 1:len
    u = rand();
    if u <= 0.5 && abs(parent1(i) - parent2(i)) >= epsilon
      y1 = min(parent1(i), parent2(i));
      y2 = max(parent1(i), parent2(i));
      u = rand();

      % first child
      beta = 1 + (2 * (y1 - lower_bound) / (y2 - y1));
      alpha = 2 - beta^-(eta + 1);
      if u <= 1 / alpha
        betaq = (u * alpha)^(1 / (eta + 1));
      else
        betaq = (1 / (2 - u * alpha))^(1 / (eta + 1));
      end
      child1(i) = 0.5 * ((y1 + y2) - betaq * (y2 - y1));
      child1(i) = max(lower_bound, min(child1(i), upper_bound));

      % second child
      beta = 1 + (2 * (upper_bound - y2) / (y2 - y1));
      alpha = 2 - beta^-(eta + 1);
      if u <= 1 / alpha
        betaq = (u * alpha)^(1 / (eta + 1));
      else
        betaq = (1 / (2 - u * alpha))^(1 / (eta + 1));
      end
      child2(i) = 0.5 * ((y1 + y2) + betaq * (y2 - y1));
      child2(i) = max(lower_bound, min(child2(i), upper_bound));
    else
      child1(i) = parent1(i);
      child2(i) = parent2(i);
    end
  end
