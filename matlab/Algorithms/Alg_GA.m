function [BestIndividual, BestFitness, Convergence] = Alg_GA(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percent, mutation_percent, mutation_rate, verbose)
% Genetic Algorithm (GA) for joint optimization of connections and power allocation with one crossover and one mutation strategy

% Inputs:
% iters = Number of iterations
% population_size = Size of the population
% num_sats = Number of satellites
% num_aps = Number of access points
% num_ues = Number of user equipments
% power_fmax = Maximum transmit power
% obj_func = Objective function handle to evaluate fitness
% crossover_percent = Percentage of population to undergo crossover
% mutation_percent = Percentage of population to undergo mutation
% mutation_rate = Mutation rate for binary genes

% Outputs:
% BestIndividual = Best solution found (gene representation)
% BestFitness = Fitness value of the best solution
% Convergence = Array of best fitness values over iterations

%% Initialization
empty_individual = struct('Gene', [], 'Fitness', 0.0);
Population = repmat(empty_individual, population_size, 1);

for i = 1:population_size
  binary_part = rand(num_sats * num_ues + num_aps * num_ues, 1); % Random binary genes for connections
  real_part = rand(num_ues, 1); % Power allocation between 0 and 1 (will be scaled later)
  Population(i).Gene = [binary_part; real_part];
  Population(i).Fitness = obj_func(Population(i).Gene);
end

% Initialize first individual as special chromosome (all connections, full power)
binary_part_special = ones(num_sats * num_ues + num_aps * num_ues, 1); % All connections active
real_part_special = ones(num_ues, 1); % Full power allocation (will be scaled by power_fmax)
Population(1).Gene = [binary_part_special; real_part_special];
Population(1).Fitness = obj_func(Population(1).Gene);

Population = sort_population(Population); % Sort population by fitness
BestIndividual = Population(1).Gene;
BestFitness = Population(1).Fitness;
Convergence = zeros(iters, 1);

%% Configuration
num_crossover = 2 * round(crossover_percent * population_size / 2);
num_mutation = round(mutation_percent * population_size);
tournament_size = 3; % Number of individuals in tournament selection
eta_crossover = 15; % Crossover distribution index
eta_mutation = 20; % Mutation distribution index
rate_single_point = 0.3; % Probability of single-point crossover
rate_double_point = 0.4; % Probability of double-point crossover

% BUG FIX (restored - was lost with the repo):
% This function used to call Crossover_SBX and Mutation_Real on the WHOLE gene,
% which corrupts the binary association segment: SBX and polynomial mutation
% produce continuous values, so the association bits stopped being meaningful
% and only survived by the 0.5 threshold. It now splits the gene and applies
% binary operators to the binary part and real operators to the real part,
% mirroring Alg_HGA. Do not reintroduce whole-gene real operators.
% The pre-fix version is kept as Alg_GA_ORIGINAL_WITH_BUG.m for reference.

%% Main GA loop
for iter = 1:iters
  % Crossover population
  PopulationCrossover = repmat(empty_individual, num_crossover, 1);
  for i = 1:2:num_crossover
    parent1 = Selection_Tournament(Population, tournament_size);
    parent2 = Selection_Tournament(Population, tournament_size);
    [binary1, real1] = split_gene(parent1.Gene, num_sats, num_aps, num_ues);
    [binary2, real2] = split_gene(parent2.Gene, num_sats, num_aps, num_ues);
    [child_binary1, child_binary2] = Crossover_Random(binary1, binary2, rate_single_point, rate_double_point);
    [child_real1, child_real2] = Crossover_Constrained(real1, real2, 0, 1, eta_crossover, 1e-6);
    child1 = [child_binary1(:); child_real1(:)];
    child2 = [child_binary2(:); child_real2(:)];
    PopulationCrossover(i).Gene = child1;
    PopulationCrossover(i).Fitness = obj_func(child1);
    PopulationCrossover(i+1).Gene = child2;
    PopulationCrossover(i+1).Fitness = obj_func(child2);
  end
  
  % Mutation population
  PopulationMutation = repmat(empty_individual, num_mutation, 1);
  for i = 1:num_mutation
    parent = Selection_Tournament(Population, tournament_size);
    [binary_gene, real_gene] = split_gene(parent.Gene, num_sats, num_aps, num_ues);
    binary_mutated = Mutation_Binary(binary_gene, mutation_rate);
    real_mutated = Mutation_Real(real_gene, eta_mutation, 0, 1);
    mutated_gene = [binary_mutated(:); real_mutated(:)];
    PopulationMutation(i).Gene = mutated_gene;
    PopulationMutation(i).Fitness = obj_func(mutated_gene);
  end
  
  % Create new population
  Population = [Population; PopulationCrossover; PopulationMutation];
  Population = sort_population(Population);
  Population = Population(1:population_size); % Keep the best individuals
  Convergence(iter) = Population(1).Fitness;
  if Population(1).Fitness > BestFitness
    BestFitness = Population(1).Fitness;
    BestIndividual = Population(1).Gene;
  end
  
  if verbose
    fprintf('Iteration %d: Best Fitness = %.6f\n', iter, BestFitness);
  end
end
end
