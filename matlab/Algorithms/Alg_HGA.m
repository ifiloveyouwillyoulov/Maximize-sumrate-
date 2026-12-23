function [BestIndividual, BestFitness, Convergence] = Alg_HGA(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percent, mutation_percent, mutation_rate, verbose)
% Hybrid Genetic Algorithm (HGA) for joint optimization of connections and power allocation with different crossover and mutation strategies

% Inputs:
% iters = Number of iterations
% population_size = Number of individuals in the population
% num_sats = Number of satellites
% num_aps = Number of access points (APs)
% num_ues = Number of user equipments (UEs)
% power_fmax = Maximum transmit power
% obj_func = Function handle for the objective function to minimize
% crossover_percent = Percentage of population to undergo crossover
% mutation_percent = Percentage of population to undergo mutation
% mutation_rate = Probability of mutation for each gene

% Outputs:
% BestIndividual = Best individual found
% BestFitness = Fitness of the best individual
% Convergence = Fitness values over iterations

% Individual: [num_sats * num_ues + num_aps * num_ues + num_ues] vector
% First num_sats * num_ues elements: connections between satellites and UEs
% Next num_aps * num_ues elements: connections between APs and UEs
% Last num_ues elements: power allocation for each UE

%% Initialize population
empty_individual = struct('Gene', [], 'Fitness', 0.0);
Population = repmat(empty_individual, population_size, 1);


for i = 1:population_size
  % Randomly initialize connections and power allocations
  conn_sat = randi([0, 1], num_sats * num_ues, 1);
  conn_ap = randi([0, 1], num_aps * num_ues, 1);
  power_alloc = rand(num_ues, 1); % Random power allocation between 0 and 1 (will be scaled later)
  % Combine to form the individual
  Population(i).Gene = [conn_sat; conn_ap; power_alloc];
  Population(i).Fitness = obj_func(Population(i).Gene);
end

% Initialize first individual as special chromosome (all connections, full power)
conn_sat_special = ones(num_sats * num_ues, 1); % All satellite connections active
conn_ap_special = ones(num_aps * num_ues, 1);   % All AP connections active
power_alloc_special = ones(num_ues, 1);          % Full power allocation
Population(1).Gene = [conn_sat_special; conn_ap_special; power_alloc_special];
Population(1).Fitness = obj_func(Population(1).Gene);

Population = sort_population(Population); % Sort initial population based on fitness
BestIndividual = Population(1).Gene;
BestFitness = Population(1).Fitness;
Convergence = zeros(iters, 1);

%% Config
num_crossover = 2 * round(crossover_percent * population_size / 2);
num_mutation = round(mutation_percent * population_size);
tournament_size = 3; % Number of individuals in tournament selection
eta_crossover = 15; % Crossover distribution index
eta_mutation = 20; % Mutation distribution index
rate_single_point = 0.3; % Probability of single-point crossover
rate_double_point = 0.4; % Probability of double-point crossover

%% Main HGA loop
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
    child1 = [child_binary1; child_real1];
    child2 = [child_binary2; child_real2];
    PopulationCrossover(i).Gene = child1;
    PopulationCrossover(i).Fitness = obj_func(child1);
    PopulationCrossover(i+1).Gene = child2;
    PopulationCrossover(i+1).Fitness = obj_func(child2);
  end
  
  % Mutation population
  PopulationMutation = repmat(empty_individual, num_mutation, 1);
  for i = 1:num_mutation
    % Elitist mutation: a tournament over the whole population returns (almost
    % always) the current best, so HGA mutates around the best solution - this
    % is HGA's defining difference from GA (tournament size 3), as documented in
    % docs/PAPER_DRAFT_EN.md IV-B. The recovered comment said "uniformly
    % select", which was wrong. NOTE: before Selection_Tournament was fixed to
    % maximise, this line actually picked the WORST individual.
    individual = Selection_Tournament(Population, population_size);
    [binary_gene, real_gene] = split_gene(individual.Gene, num_sats, num_aps, num_ues);
    binary_mutated = Mutation_Binary(binary_gene, mutation_rate);
    real_mutated = Mutation_Real(real_gene, eta_mutation, 0, 1);
    mutated_gene = [binary_mutated; real_mutated];
    PopulationMutation(i).Gene = mutated_gene;
    PopulationMutation(i).Fitness = obj_func(mutated_gene);
  end
  
  % Merge populations and select the next generation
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