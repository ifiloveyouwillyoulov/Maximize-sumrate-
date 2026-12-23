% Demo file to test convergence of the algorithms for Sum Rate

clear; clc;
addpath(genpath(pwd));

% Parameters
population_size = 20;
max_generations = 300;
num_aps = 5; % Number of Access Points
num_sats = 1; % Number of Satellites
num_ues = 5; % Number of User Equipments
antennas_per_sat = 100;
antennas_per_ap = 2;
power_fmax = 10^(5/10);

% Parameters for HGA
crossover_percentage = 0.8;
mutation_percentage = 0.2;
mutation_rate = 0.02;

% Parameters for IDE
pbest_rate = 0.11;
memory_size = 6;
archive_size = 50;

Runs = 20; % Number of runs to average the convergence

area_size = 20; % Area size (square area of area_size x area_size) in km

verbose = false;

% Results to plot
Convergence_GA = zeros(max_generations, 1);
Convergence_HGA = zeros(max_generations, 1);
Convergence_IDE = zeros(max_generations, 1);
Convergence_PSO = zeros(max_generations, 1);

% Run each algorithm multiple times and average the convergence
for run = 1:Runs
  fprintf('Run %d/%d\n', run, Runs);
  
  APs = unifrnd(-area_size/2, area_size/2, num_aps, 2) * 1000; % Random AP locations in m
  UEs = unifrnd(-area_size/2, area_size/2, num_ues, 2) * 1000; % Random UE locations in m
  
  % Define multiple satellite positions
  h0 = 400e3; % Satellite altitude in m
  Satellites = [
      300e3, 300e3, h0;      % Satellite 1
      200e3, 400e3, h0;      % Satellite 2
      400e3, 200e3, h0       % Satellite 3
  ];
  
  % Generate channel parameters
  channel_params = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
  
  % Define objective function handle for calculating total data rate
  % fn = @(x) x; % Identity function since we don't need to take mean
  fn = @(x) sum(x)/num_ues; % Sum of rates for total data rate
  
  % Objective function handle
  % obj_func = @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, Satellites, APs, UEs, power_fmax, fn, [], channel_params);
  obj_func = @(ind) Func_ObjectiveRate(ind, num_sats, num_aps, num_ues, power_fmax, fn, channel_params);
  
  % Run GA
  [best_individual_GA, best_fitness_GA, convergence_GA] = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
  Convergence_GA = Convergence_GA + convergence_GA;
  fprintf('GA Best Fitness: %.4f\n', best_fitness_GA);
  % Run HGA
  [best_individual_HGA, best_fitness_HGA, convergence_HGA] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
  Convergence_HGA = Convergence_HGA + convergence_HGA;
  fprintf('HGA Best Fitness: %.4f\n', best_fitness_HGA);
  % Run IDE
  [best_individual_IDE, best_fitness_IDE, convergence_IDE] = Alg_IDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose);
  Convergence_IDE = Convergence_IDE + convergence_IDE;
  fprintf('IDE Best Fitness: %.4f\n', best_fitness_IDE);
  % Run PSO
  [best_individual_PSO, best_fitness_PSO, convergence_PSO] = Alg_PSO(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, 0.5, 1.5, 1.5, verbose);
  Convergence_PSO = Convergence_PSO + convergence_PSO;
  fprintf('PSO Best Fitness: %.4f\n', best_fitness_PSO);
end

% Average the convergence results
Convergence_GA = Convergence_GA / Runs;
Convergence_HGA = Convergence_HGA / Runs;
Convergence_IDE = Convergence_IDE / Runs;
Convergence_PSO = Convergence_PSO / Runs;
if ~isreal(Convergence_GA)
  Convergence_GA = abs(Convergence_GA);
end
if ~isreal(Convergence_HGA)
  Convergence_HGA = abs(Convergence_HGA);
end
if ~isreal(Convergence_IDE)
  Convergence_IDE = abs(Convergence_IDE);
end
if ~isreal(Convergence_PSO)
  Convergence_PSO = abs(Convergence_PSO);
end

% Plot convergence
figure;
plot(1:max_generations, Convergence_GA, 'r-', 'LineWidth', 2); hold on;
plot(1:max_generations, Convergence_HGA, 'b-', 'LineWidth', 2);
plot(1:max_generations, Convergence_IDE, 'g-', 'LineWidth', 2);
plot(1:max_generations, Convergence_PSO, 'm-', 'LineWidth', 2);
xlabel('Generation');
ylabel('Best Fitness (Sum Rate)');
title('Convergence of Algorithms');
legend('GA', 'HGA', 'IDE', 'PSO');
grid on;

% save for later plotting instead of rerunning
save('ConvergenceResults_Rate.mat', 'Convergence_GA', 'Convergence_HGA', 'Convergence_IDE', 'Convergence_PSO', 'max_generations');
