% demo_ComparedRunningTimeandFitness.m
% Demo file to compare running time and final fitness of various algorithms.

clear; clc;
addpath(genpath(pwd));

%% --- Algorithm Selection ---
% Set to true to run an algorithm, false to skip it.
run_IDE = true;
run_SDE = true;
run_PSO = false;
run_HGA = false;
run_GA = false;
run_RS = false; % Random Search

%% General Network Parameters
population_size = 40;
max_generations = 500;
num_aps = 20;         % Number of Access Points
num_sats = 1;         % Number of Satellites
num_ues = 10;         % Number of User Equipments
antennas_per_sat = 100;
antennas_per_ap = 2;
power_fmax = 10^(5/10);



Runs = 10; % Number of runs to perform for statistical significance

%% Parameters for Algorithms
% For Random Search (RS) - to make it fair, evaluations are same as others
num_evaluations_rs = 20000;

% For IDE (Improved DE)
pbest_rate = 0.11;
memory_size = 6;
archive_size = 50;

% For SDE (Standard DE)
F_de = 0.5;
CR_de = 0.9;

% For PSO
w_pso = 0.5; c1_pso = 1.5; c2_pso = 1.5;

% For HGA/GA
crossover_percentage = 0.8;
mutation_percentage = 0.2;
mutation_rate = 0.2;

verbose = false;

%% Initialize result storage
alg_list = {};
if run_IDE, alg_list{end+1} = 'IDE'; end
if run_SDE, alg_list{end+1} = 'SDE'; end
if run_PSO, alg_list{end+1} = 'PSO'; end
if run_HGA, alg_list{end+1} = 'HGA'; end
if run_GA, alg_list{end+1} = 'GA'; end
if run_RS,  alg_list{end+1} = 'RS'; end

num_algs = length(alg_list);
all_results = NaN(Runs, num_algs);
all_times = NaN(Runs, num_algs);

area_size = 20;       % Area size in km
%% Main Loop for Multiple Runs
for run = 1:Runs
    fprintf('\n\n================== STARTING RUN %d / %d ==================\n', run, Runs);
    
    % Setup Environment (randomize for each run)
    fprintf('Setting up environment for run %d...\n', run);
    APs = unifrnd(-area_size/2, area_size/2, num_aps, 2) * 1000;
    UEs = unifrnd(-area_size/2, area_size/2, num_ues, 2) * 1000;
    h0 = 400e3; % Satellite altitude in m
    Satellites = [300e3, 300e3, h0]; % Using one satellite for this scenario

    % Generate channel parameters
    channel_params = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);

    % Define objective function handle
    fn = @(x) x;
    obj_func = @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, Satellites, APs, UEs, power_fmax, fn, [], channel_params);

    alg_idx = 1; % Index for storing results

    % --- Run IDE ---
    if run_IDE
        fprintf('\n--- Running IDE ---\n');
        tic;
        [~, BestFitness, ~] = Alg_IDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose);
        elapsed_time = toc;
        fprintf('IDE Finished in %.2f seconds with Fitness: %.6f\n', elapsed_time, real(BestFitness));
        all_results(run, alg_idx) = real(BestFitness);
        all_times(run, alg_idx) = elapsed_time;
        alg_idx = alg_idx + 1;
    end

    % --- Run SDE ---
    if run_SDE
        fprintf('\n--- Running SDE ---\n');
        tic;
        [~, BestFitness, ~] = Alg_SDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, F_de, CR_de, verbose);
        elapsed_time = toc;
        fprintf('SDE Finished in %.2f seconds with Fitness: %.6f\n', elapsed_time, real(BestFitness));
        all_results(run, alg_idx) = real(BestFitness);
        all_times(run, alg_idx) = elapsed_time;
        alg_idx = alg_idx + 1;
    end

    % --- Run PSO ---
    if run_PSO
        fprintf('\n--- Running PSO ---\n');
        tic;
        [~, BestFitness, ~] = Alg_PSO(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, w_pso, c1_pso, c2_pso, verbose);
        elapsed_time = toc;
        fprintf('PSO Finished in %.2f seconds with Fitness: %.6f\n', elapsed_time, real(BestFitness));
        all_results(run, alg_idx) = real(BestFitness);
        all_times(run, alg_idx) = elapsed_time;
        alg_idx = alg_idx + 1;
    end

    % --- Run HGA ---
    if run_HGA
        fprintf('\n--- Running HGA ---\n');
        tic;
        [~, BestFitness, ~] = Alg_HGA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
        elapsed_time = toc;
        fprintf('HGA Finished in %.2f seconds with Fitness: %.6f\n', elapsed_time, real(BestFitness));
        all_results(run, alg_idx) = real(BestFitness);
        all_times(run, alg_idx) = elapsed_time;
        alg_idx = alg_idx + 1;
    end

    % --- Run GA ---
    if run_GA
        fprintf('\n--- Running GA ---\n');
        tic;
        [~, BestFitness, ~] = Alg_GA(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, crossover_percentage, mutation_percentage, mutation_rate, verbose);
        elapsed_time = toc;
        fprintf('GA Finished in %.2f seconds with Fitness: %.6f\n', elapsed_time, real(BestFitness));
        all_results(run, alg_idx) = real(BestFitness);
        all_times(run, alg_idx) = elapsed_time;
        alg_idx = alg_idx + 1;
    end

    % --- Run Random Search ---
    if run_RS
        fprintf('\n--- Running Random Search ---\n');
        tic;
        [~, BestFitness] = Alg_RandomSearch(num_sats, num_aps, num_ues, power_fmax, obj_func, num_evaluations_rs);
        elapsed_time = toc;
        fprintf('Random Search Finished in %.2f seconds with Fitness: %.6f\n', elapsed_time, real(BestFitness));
        all_results(run, alg_idx) = real(BestFitness);
        all_times(run, alg_idx) = elapsed_time;
        alg_idx = alg_idx + 1;
    end
end

%% Display Final Average Results
fprintf('\n\n========== FINAL AGGREGATE RESULTS (%d Runs) ==========\n', Runs);
fprintf('Network Size: %d UEs, %d APs, %d SATs\n', num_ues, num_aps, num_sats);
fprintf('------------------------------------------------------------------\n');
fprintf('%-15s | %-25s | %-20s\n', 'Algorithm', 'Avg. Fitness', 'Avg. Run Time (s)');
fprintf('------------------------------------------------------------------\n');

avg_fitness = mean(all_results, 1);
avg_times = mean(all_times, 1);

for i = 1:num_algs
    fprintf('%-15s | %-25.6f | %-20.4f\n', alg_list{i}, avg_fitness(i), avg_times(i));
end
fprintf('------------------------------------------------------------------\n\n');

%% Plotting Results
if num_algs == 0
    disp('No algorithms were selected to run. Skipping plot.');
    return;
end

figure;
% Combine data and create grouping variable for plotting
plot_data = all_results(:);
% Ensure plot_groups is a column vector to match plot_data
plot_groups = repelem(alg_list', Runs, 1);

alg_positions = 1:num_algs;
plot_title = '';

% Define colors for each algorithm
colors = lines(num_algs);

try
    % Attempt to use violinplot
    h = violinplot(plot_data, plot_groups);
    
    for i = 1:num_algs
        h(i).ViolinColor = colors(i, :);
        h(i).BoxColor = [0.3 0.3 0.3];
    end
    
    plot_title = sprintf('Distribution of Best Fitness Values over %d Runs', Runs);
    disp('Violin plot created successfully.');
catch ME
    % Fallback to boxplot
    warning('violinplot function not found. Falling back to boxplot.');
    disp(ME.message);
    
    % Draw the boxplot first. We will color it manually.
    boxplot(plot_data, plot_groups, 'Symbol', 'o');
    
    % Find the handles for the boxes. They are tagged as 'Box'.
    h_boxes = findobj(gca, 'Tag', 'Box');
    
    % The boxes are found in reverse order of plotting, so we reverse the
    % color order to match.
    for j = 1:length(h_boxes)
        % Get the vertices of the current box
        box_x = get(h_boxes(j), 'XData');
        box_y = get(h_boxes(j), 'YData');
        
        % Create a patch to fill the box, and hide it from the legend
        patch(box_x, box_y, colors(length(h_boxes) - j + 1, :), 'FaceAlpha', 0.5, 'HandleVisibility', 'off');
    end
    
    % Ensure the lines of the boxplot (whiskers, median) are visible
    set(findobj(gca,'Type','line'), 'Color', 'k');

    plot_title = sprintf('Distribution of Best Fitness Values over %d Runs (Box Plot)', Runs);
end

hold on;
yyaxis right;
plot(alg_positions, avg_times, '-o', 'Color', [0 0 0], 'LineWidth', 1.5, ...
     'MarkerFaceColor', [0 0 0], 'DisplayName', 'Average Run Time');
ylabel('Average Run Time (s)', 'Interpreter', 'latex');
set(gca, 'XTick', alg_positions, 'XTickLabel', alg_list);
ax = gca;
ax.YColor = 'black'; % Set right y-axis color to black

yyaxis left;
ylabel('Best Fitness (Energy Efficiency)', 'Interpreter', 'latex');
title(plot_title, 'Interpreter', 'latex');
legend('Location', 'northwest');
grid on;
set(gca, 'FontName', 'Times New Roman');
ax = gca;
ax.YColor = 'black'; % Set left y-axis color to black
hold off;