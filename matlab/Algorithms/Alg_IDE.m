function [BestIndividual, BestFitness, Convergence] = Alg_IDE(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose)
% Improved Differential Evolution (IDE) for joint optimization of connections and power allocation
% This version has archive mechanism and uses dynamic strategy selection

% Inputs:
% iters = Number of iterations
% population_size = Size of the population
% num_sats = Number of satellites
% num_aps = Number of access points
% num_ues = Number of user equipments
% power_fmax = Maximum transmit power
% obj_func = Objective function handle to evaluate fitness
% F = Differential weight (scaling factor)
% CR = Crossover probability (between 0 and 1)
% pbest_rate = Proportion of top individuals considered for pbest selection (between 0 and 1)
% archive_size = Maximum size of the archive for storing inferior solutions
% memory_size = Size of memory for storing successful F and CR values

% Outputs:
% BestIndividual = Best solution found (gene representation)
% BestFitness = Fitness value of the best solution
% Convergence = Array of best fitness values over iterations

% Individual: [num_sats * num_ues + num_aps * num_ues + num_ues] vector
% First num_sats * num_ues elements: connections between satellites and UEs
% Next num_aps * num_ues elements: connections between APs and UEs
% Last num_ues elements: power allocation for each UE
% Also this algorithm selects an operator dynamically from a set of strategies

%% Initialization
gene_length = num_sats * num_ues + num_aps * num_ues + num_ues; % Total length of gene (binary + real)
empty_individual = struct('Gene', [], 'Fitness', 0.0);
Population = repmat(empty_individual, population_size, 1);
Archive = zeros(archive_size, gene_length); % Archive to store inferior solutions
archive_count = 0; % Current number of individuals in the archive

% Initialize first individual as special chromosome (all connections, full power)
binary_part_special = ones(num_sats * num_ues + num_aps * num_ues, 1); % All connections active
real_part_special = ones(num_ues, 1); % Full power allocation (will be scaled later)
Population(1).Gene = [binary_part_special; real_part_special];
Population(1).Fitness = obj_func(Population(1).Gene);

% Initialize the rest of the population randomly
for i = 2:population_size
  binary_part = rand(num_sats * num_ues + num_aps * num_ues, 1); % Random binary genes for connections
  real_part = rand(num_ues, 1); % Power allocation between 0 and 1 (will be scaled later)
  Population(i).Gene = [binary_part; real_part];
  Population(i).Fitness = obj_func(Population(i).Gene);
end

Population = sort_population(Population); % Sort population by fitness
BestIndividual = Population(1).Gene;
BestFitness = Population(1).Fitness;
Convergence = zeros(iters, 1);

%% Configuration
pbest_count = max(1, round(pbest_rate * population_size));

% Gene bounds. BUG FIX: the power segment is stored in [0,1] and the objective
% multiplies it by power_fmax, so its upper bound is 1, not power_fmax (which
% let IDE transmit up to power_fmax^2 ~ 10 W and beat the other algorithms on
% a relaxed problem).
lower_bound = zeros(gene_length, 1);
upper_bound = ones(gene_length, 1);

% Operator selection
operator_count = 2; % pbest/1/bin and current-to-pbest/1/bin
operator_best = 1; % Start with the first operator
operator_greedy_rate = 0.8; % P(use operator_best); otherwise pick uniformly (keeps both operators sampled)
operator_success_total = zeros(operator_count, 1); % Strict improvements since the last operator review

operator_success = zeros(operator_count, population_size); % Count of successful applications for each operator
operator_success_F = zeros(operator_count, population_size); % Store successful F values for each operator = success_sf
operator_success_CR = zeros(operator_count, population_size); % Store successful CR values for each operator = success_cr

operator_diff_fitness = zeros(operator_count, population_size); % Store fitness improvements for each operator = dif_fitness
operator_diff_fitness_total = zeros(operator_count, 1); % Total fitness improvement for each operator = sum_improv
operator_applications = ones(operator_count, 1); % Count of applications for each operator (initialized to 1 to avoid division by zero) = consumed_fes

operator_memory_F = 0.2 * ones(operator_count, memory_size); % Memory of previous F values = mem_sf
operator_memory_CR = 1.0 * ones(operator_count, memory_size); % Memory of previous CR values = mem_cr


%% Main IDE loop
for iter = 1:iters
  NewPopulation = repmat(empty_individual, population_size, 1);
  
  success_count_iter = zeros(operator_count, 1); % Successful applications in this iteration

  % BUG FIX: re-sort every iteration so that "pbest" really is drawn from the
  % current top p%. Previously the population was sorted only at initialisation.
  Population = sort_population(Population);
  PopulationMatrix = [Population.Gene]';
  ArchiveActive = Archive(1:archive_count, :); % BUG FIX: never sample unfilled (all-zero) archive rows

  % For each individual in the population
  for i = 1:population_size
    % Select pbest individual
    pbest_index = randi([1, pbest_count]);
    pbest = Population(pbest_index).Gene;

    % Select operator
    % BUG FIX: the recovered loop covered all of [0,1) with uniform slices, so it
    % always overwrote operator_best and the "every 10 iterations" review had
    % no effect. Now the reviewed best operator is used with probability
    % operator_greedy_rate and a uniformly random one otherwise.
    if rand() < operator_greedy_rate
      opcode = operator_best;
    else
      opcode = randi(operator_count);
    end
    
    % Generate F and CR from memory
    mem_index = randi([1, memory_size]);
    % Cauchy distribution for F
    F = operator_memory_F(opcode, mem_index) + 0.1 * tan(pi * (rand() - 0.5));
    while F <= 0
      F = operator_memory_F(opcode, mem_index) + 0.1 * tan(pi * (rand() - 0.5));
    end
    F = min(F, 1.0);
    % Normal distribution for CR
    CR = normrnd(operator_memory_CR(opcode, mem_index), 0.1);
    CR = max(0, min(CR, 1));
    
    % Mutation and Crossover
    target = Population(i).Gene;
    if opcode == 1 % pbest/1/bin
      NewPopulation(i).Gene = DE_Operator_pbest1bin_archive(target, pbest, PopulationMatrix, F, CR, lower_bound, upper_bound, ArchiveActive);
    elseif opcode == 2
      NewPopulation(i).Gene = DE_Operator_currenttopbest1bin_archive(target, pbest, PopulationMatrix, F, CR, lower_bound, upper_bound, ArchiveActive);
    end
    NewPopulation(i).Fitness = obj_func(NewPopulation(i).Gene);
    operator_applications(opcode) = operator_applications(opcode) + 1; % BUG FIX: count every application, not only accepted ones

    % Selection
    if Population(i).Fitness <= NewPopulation(i).Fitness % if offspring is better
      % Add the replaced individual to the archive
      if archive_count < archive_size
        archive_count = archive_count + 1;
        Archive(archive_count, :) = Population(i).Gene';
      else
        % Replace a random individual in the archive
        replace_index = randi([1, archive_size]);
        Archive(replace_index, :) = Population(i).Gene';
      end
      
      fitness_improvement = NewPopulation(i).Fitness - Population(i).Fitness;
      Population(i) = NewPopulation(i); % Replace parent with offspring

      % update best
      if NewPopulation(i).Fitness > BestFitness
        BestIndividual = NewPopulation(i).Gene;
        BestFitness = NewPopulation(i).Fitness;
      end

      % BUG FIX: the recovered code compared Population(i) with NewPopulation(i)
      % AFTER the replacement above, so they were always equal, no success was
      % ever recorded and the F/CR memory never moved from 0.2 / 1.0.
      if fitness_improvement > 0 % if strictly better (improved) then update success
        success_count_iter(opcode) = success_count_iter(opcode) + 1;
        operator_success_total(opcode) = operator_success_total(opcode) + 1;
        operator_success(opcode, success_count_iter(opcode)) = 1;
        operator_diff_fitness(opcode, success_count_iter(opcode)) = fitness_improvement;
        operator_diff_fitness_total(opcode) = operator_diff_fitness_total(opcode) + (fitness_improvement);
        operator_success_F(opcode, success_count_iter(opcode)) = F;
        operator_success_CR(opcode, success_count_iter(opcode)) = CR;
      end
    end
  end
  
  Convergence(iter) = BestFitness;
  
  % Update memory and other statistics
  for op = 1:operator_count
    if success_count_iter(op) > 0
      sum_improv = operator_diff_fitness_total(op);
      weights = operator_diff_fitness(op, 1:success_count_iter(op)) / sum_improv;
      % Update memory
      operator_memory_F(op, mod(iter - 1, memory_size) + 1) = sum(weights .* (operator_success_F(op, 1:success_count_iter(op)).^2)) / sum(weights .* operator_success_F(op, 1:success_count_iter(op)));
      operator_memory_CR(op, mod(iter - 1, memory_size) + 1) = sum(weights .* (operator_success_CR(op, 1:success_count_iter(op)).^2)) / sum(weights .* operator_success_CR(op, 1:success_count_iter(op)));
      tmp = sum(weights.*operator_success_CR(op, 1:success_count_iter(op)));
      if tmp == 0
        operator_memory_CR(op, mod(iter - 1, memory_size) + 1) = 0;
      end
    end
  end
  
  % Update best operator every 10 iterations
  if mod(iter, 10) == 0
    % BUG FIX: operator_success is a per-iteration slot table that gets
    % overwritten each iteration, so sum(operator_success, 2) undercounted.
    % Use the running total since the last review instead.
    success_rates = operator_success_total ./ operator_applications;
    [~, operator_best] = max(success_rates);
    % Reset statistics
    operator_success_total = zeros(operator_count, 1);
    operator_success = zeros(operator_count, population_size);
    operator_success_F = zeros(operator_count, population_size);
    operator_success_CR = zeros(operator_count, population_size);
    operator_diff_fitness = zeros(operator_count, population_size);
    operator_diff_fitness_total = zeros(operator_count, 1);
    operator_applications = ones(operator_count, 1);
  end
  
  if verbose
    fprintf('Iteration %d: Best Fitness = %.6f\n', iter, BestFitness);
  end
end

end