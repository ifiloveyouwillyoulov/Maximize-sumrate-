% Demo file to test convergence of the algorithms

clear; clc;
addpath(genpath(pwd));

% Parameters
population_size = 20;
max_generations = 200;
num_aps = 10; % Number of Access Points
num_sats = 1; % Number of Satellites
num_ues = 5; % Number of User Equipments
antennas_per_sat = 100;
antennas_per_ap = 1;
power_fmax = 10^(5/10);

% Parameters for HGA
crossover_percentage = 0.8;
mutation_percentage = 0.4;
mutation_rate = 0.05;

% Parameters for IDE
pbest_rate = 0.11;
memory_size = 6;
archive_size = 50;

Runs = 20; % Number of runs to average the convergence

area_size = 20; % Area size (square area of area_size x area_size) in km

verbose = false;

% --- Algorithm Selection ---
% Set to true to run an algorithm, false to skip it
run_GA = false;
run_HGA = false;
run_IDE = true;
run_PSO = false;
% ---------------------------

% Results to plot
if run_GA, Convergence_GA = zeros(max_generations, 1); end
if run_HGA, Convergence_HGA = zeros(max_generations, 1); end
if run_IDE, Convergence_IDE = zeros(max_generations, 1); end
if run_PSO, Convergence_PSO = zeros(max_generations, 1); end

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
  fn = @(x) x; % Identity function since we don't need to take mean

  % Objective function handle
  obj_func = @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, Satellites, APs, UEs, power_fmax, fn, [], channel_params);

  % Run GA
  if run_GA
    [~, best_fitness_GA, convergence_GA] = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
    Convergence_GA = Convergence_GA + convergence_GA;
    fprintf('GA Best Fitness: %.4f\n', best_fitness_GA);
  end
  % Run HGA
  if run_HGA
    [~, best_fitness_HGA, convergence_HGA] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
    Convergence_HGA = Convergence_HGA + convergence_HGA;
    fprintf('HGA Best Fitness: %.4f\n', best_fitness_HGA);
  end
  % Run IDE
  if run_IDE
    [~, best_fitness_IDE, convergence_IDE] = Alg_IDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose);
    Convergence_IDE = Convergence_IDE + convergence_IDE;
    fprintf('IDE Best Fitness: %.4f\n', best_fitness_IDE);
  end
  % Run PSO
  if run_PSO
    [~, best_fitness_PSO, convergence_PSO] = Alg_PSO(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, 0.5, 1.5, 1.5, verbose);
    Convergence_PSO = Convergence_PSO + convergence_PSO;
    fprintf('PSO Best Fitness: %.4f\n', best_fitness_PSO);
  end
end

% Average the convergence results
if run_GA, Convergence_GA = Convergence_GA / Runs; end
if run_HGA, Convergence_HGA = Convergence_HGA / Runs; end
if run_IDE, Convergence_IDE = Convergence_IDE / Runs; end
if run_PSO, Convergence_PSO = Convergence_PSO / Runs; end

% Plot convergence
figure;
hold on;
legend_entries = {};
if run_GA
    plot(1:max_generations, Convergence_GA, 'r-', 'LineWidth', 2);
    legend_entries{end+1} = 'GA';
end
if run_HGA
    plot(1:max_generations, Convergence_HGA, 'b-', 'LineWidth', 2);
    legend_entries{end+1} = 'HGA';
end
if run_IDE
    plot(1:max_generations, Convergence_IDE, 'g-', 'LineWidth', 2);
    legend_entries{end+1} = 'IDE';
end
if run_PSO
    plot(1:max_generations, Convergence_PSO, 'm-', 'LineWidth', 2);
    legend_entries{end+1} = 'PSO';
end
xlabel('Generation');
ylabel('Best Fitness (Energy Efficiency)');
title('Convergence of Algorithms');
if ~isempty(legend_entries)
    legend(legend_entries);
end
grid on;
hold off;

% save for later plotting instead of rerunning
save_command = {'save', 'ConvergenceResults.mat', 'max_generations'};
if run_GA, save_command = [save_command, 'Convergence_GA']; end
if run_HGA, save_command = [save_command, 'Convergence_HGA']; end
if run_IDE, save_command = [save_command, 'Convergence_IDE']; end
if run_PSO, save_command = [save_command, 'Convergence_PSO']; end
if length(save_command) > 3 % Only save if at least one algorithm ran
    eval(strjoin(save_command, ' '));
end
