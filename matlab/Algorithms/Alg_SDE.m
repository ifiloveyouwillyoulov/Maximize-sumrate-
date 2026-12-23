function [BestIndividual, BestFitness, Convergence] = Alg_SDE(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, F, CR, verbose)
% Standard Differential Evolution (DE) for joint optimization of connections and power allocation.
% This is a simplified version using the 'DE/rand/1/bin' strategy with fixed parameters.

% Inputs:
% iters = Number of iterations
% population_size = Size of the population
% num_sats = Number of satellites
% num_aps = Number of access points
% num_ues = Number of user equipments
% power_fmax = Maximum transmit power
% obj_func = Objective function handle to evaluate fitness
% F = Differential weight (scaling factor, e.g., 0.5)
% CR = Crossover probability (between 0 and 1, e.g., 0.9)
% verbose = Boolean to control display of progress

% Outputs:
% BestIndividual = Best solution found (gene representation)
% BestFitness = Fitness value of the best solution
% Convergence = Array of best fitness values over iterations

%% Initialization
gene_length = num_sats * num_ues + num_aps * num_ues + num_ues;
empty_individual = struct('Gene', [], 'Fitness', 0.0);
Population = repmat(empty_individual, population_size, 1);

% Initialize first individual as special chromosome (all connections, full power)
Population(1).Gene = ones(gene_length, 1);
Population(1).Fitness = obj_func(Population(1).Gene);

% Initialize the rest of the population randomly
for i = 2:population_size
  Population(i).Gene = rand(gene_length, 1);
  Population(i).Fitness = obj_func(Population(i).Gene);
end

Population = sort_population(Population); % Sort population by fitness
BestIndividual = Population(1).Gene;
BestFitness = Population(1).Fitness;
Convergence = zeros(iters, 1);

%% Main DE loop
for iter = 1:iters
  for i = 1:population_size
    % --- Mutation (DE/rand/1) ---
    
    % 1. Select three distinct random individuals, different from the current one
    indices = 1:population_size;
    indices(i) = []; % Exclude current individual
    
    r = indices(randperm(population_size - 1, 3));
    r1 = r(1);
    r2 = r(2);
    r3 = r(3);
    
    x1 = Population(r1).Gene;
    x2 = Population(r2).Gene;
    x3 = Population(r3).Gene;
    
    % 2. Create the mutant vector
    mutant_vector = x1 + F * (x2 - x3);
    
    % 3. Handle boundary constraints (ensure values are between 0 and 1)
    mutant_vector = max(mutant_vector, 0);
    mutant_vector = min(mutant_vector, 1);
    
    % --- Crossover (Binomial) ---
    target_vector = Population(i).Gene;
    trial_vector = zeros(gene_length, 1);
    
    j_rand = randi([1, gene_length]); % Ensure at least one gene is from the mutant
    
    for j = 1:gene_length
      if rand() <= CR || j == j_rand
        trial_vector(j) = mutant_vector(j);
      else
        trial_vector(j) = target_vector(j);
      end
    end
    
    % --- Selection ---
    trial_fitness = obj_func(trial_vector);
    
    % If the new trial vector is better or equal, replace the old one
    if trial_fitness >= Population(i).Fitness
      Population(i).Gene = trial_vector;
      Population(i).Fitness = trial_fitness;
      
      % Update the global best if the new individual is better
      if trial_fitness > BestFitness
        BestFitness = trial_fitness;
        BestIndividual = trial_vector;
      end
    end
  end
  
  Convergence(iter) = BestFitness;
  
  if verbose
    fprintf('Iteration %d: Best Fitness = %.6f\n', iter, BestFitness);
  end
end

end