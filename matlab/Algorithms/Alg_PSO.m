function [BestIndividual, BestFitness, Convergence] = Alg_PSO(iters, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, w, c1, c2, verbose)
% Particle Swarm Optimization (PSO) algorithm for optimizing satellite and AP connections and power allocations
% Inputs:
% iters = Number of iterations
% population_size = Number of particles in the swarm
% num_sats = Number of satellites
% num_aps = Number of access points (APs)
% num_ues = Number of user equipments (UEs)
% power_fmax = Maximum transmit power
% obj_func = Function handle for the objective function to minimize
% w = Inertia weight
% c1 = Cognitive coefficient
% c2 = Social coefficient
% verbose = Verbosity flag (true/false)

% Outputs:
% BestIndividual = Best individual found
% BestFitness = Fitness of the best individual
% Convergence = Fitness values over iterations

%% Initialize swarm
empty_particle = struct('Gene', [], 'Velocity', [], 'Fitness', 0.0, 'BestGene', [], 'BestFitness', 0.0);
Swarm = repmat(empty_particle, population_size, 1);

for i = 1:population_size
  % Randomly initialize connections and power allocations
  conn_sat = randi([0, 1], num_sats * num_ues, 1);
  conn_ap = randi([0, 1], num_aps * num_ues, 1);
  power_alloc = rand(num_ues, 1); % Random power allocation between 0 and 1 (will be scaled later)
  Swarm(i).Gene = [conn_sat; conn_ap; power_alloc];
  Swarm(i).Velocity = zeros(size(Swarm(i).Gene));
  Swarm(i).Fitness = obj_func(Swarm(i).Gene);
  Swarm(i).BestGene = Swarm(i).Gene;
  Swarm(i).BestFitness = Swarm(i).Fitness;
end

Swarm = sort_population(Swarm); % Sort initial swarm based on fitness
BestIndividual = Swarm(1).Gene;
BestFitness = Swarm(1).Fitness;
Convergence = zeros(iters, 1);

%% Main PSO loop
for iter = 1:iters
  for i = 1:population_size
    % update velocity
    r1 = rand(size(Swarm(i).Gene));
    r2 = rand(size(Swarm(i).Gene));
    Swarm(i).Velocity = w * Swarm(i).Velocity ...
      + c1 * r1 .* (Swarm(i).BestGene - Swarm(i).Gene) ...
      + c2 * r2 .* (BestIndividual - Swarm(i).Gene);
    
    % update position
    Swarm(i).Gene = Swarm(i).Gene + Swarm(i).Velocity;
    Swarm(i).Gene = min(max(Swarm(i).Gene, 0), 1);
    Swarm(i).Fitness = obj_func(Swarm(i).Gene);
    
    % update personal best
    if Swarm(i).Fitness > Swarm(i).BestFitness
      Swarm(i).BestGene = Swarm(i).Gene;
      Swarm(i).BestFitness = Swarm(i).Fitness;
    end
    
    % update global best
    if Swarm(i).Fitness > BestFitness
      BestIndividual = Swarm(i).Gene;
      BestFitness = Swarm(i).Fitness;
    end
  end
  
  Convergence(iter) = BestFitness;
  if verbose
    fprintf('Iteration %d: Best Fitness = %.6f\n', iter, BestFitness);
  end
end
end