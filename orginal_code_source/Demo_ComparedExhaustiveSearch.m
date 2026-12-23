% Demo file to compare IDE with Exhaustive Search on a small-scale network

clear; clc;
addpath(genpath(pwd));

%% Small-Scale Network Parameters
% WARNING: Keep these numbers very low for Exhaustive Search to be feasible!
population_size = 40;
max_generations = 1000;
num_aps = 25;         % Number of Access Points
num_sats = 1;         % Number of Satellites
num_ues = 10;          % Number of User Equipments
antennas_per_sat = 36;
antennas_per_ap = 2;
power_fmax = 10^(5/10);

num_evaluations_rs = 1000;

area_size = 100;        % Small area in km

Runs = 10; % <<<<<<< Number of runs to perform

% Parameters for IDE (Improved DE)
pbest_rate = 0.11;
memory_size = 6;
archive_size = 50;

% Parameters for Exhaustive Search
grid_levels = 5; % Number of power levels to check for each UE

verbose = false;

%% Initialize result storage
ide_results = zeros(Runs, 1);
es_results = zeros(Runs, 1);
rs_results = zeros(Runs, 1); % <<<<<<< Add result storage for Random Search
ide_times = zeros(Runs, 1);
es_times = zeros(Runs, 1);
rs_times = zeros(Runs, 1);

%% Main Loop for Multiple Runs
for run = 1:Runs
    fprintf('\n\n================== STARTING RUN %d / %d ==================\n', run, Runs);
    
    % Setup Environment (randomize for each run)
    fprintf('Setting up small-scale environment for run %d...\n', run);
    APs = unifrnd(-area_size/2, area_size/2, num_aps, 2) * 1000;
    UEs = unifrnd(-area_size/2, area_size/2, num_ues, 2) * 1000;
    % Define multiple satellite positions
    h0 = 400e3; % Satellite altitude in m
    Satellites = [
        300e3, 300e3, h0;      % Satellite 1
        200e3, 400e3, h0;      % Satellite 2
        400e3, 200e3, h0       % Satellite 3
    ];

    % Generate channel parameters
    channel_params = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);

    % Define objective function handle
    fn = @(x) x;
    obj_func = @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, Satellites, APs, UEs, power_fmax, fn, [], channel_params);

    % --- Run IDE ---
    fprintf('\n--- Running IDE Algorithm ---\n');
    tic;
    [~, BestFitness_IDE, ~] = Alg_IDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose);
    time_IDE = toc;
    fprintf('IDE Finished in %.2f seconds.\n', time_IDE);
    ide_times(run) = time_IDE;

    % --- Run Exhaustive Search ---
    % fprintf('\n--- Running Exhaustive Search Algorithm ---\n');
    % tic;
    % [~, BestFitness_ES] = Alg_ExhaustiveSearch(num_sats, num_aps, num_ues, power_fmax, obj_func, grid_levels);
    % time_ES = toc;
    % fprintf('Exhaustive Search Finished in %.2f seconds.\n', time_ES);
    % es_times(run) = time_ES;
    % 
    % --- Run Random Search ---
    fprintf('\n--- Running Random Search Algorithm ---\n');
    tic;
    % Number of evaluations should be comparable to IDE for fairness

    [~, BestFitness_RS] = Alg_RandomSearch(num_sats, num_aps, num_ues, power_fmax, obj_func, num_evaluations_rs);
    time_RS = toc;
    fprintf('Random Search Finished in %.2f seconds.\n', time_RS);
    rs_times(run) = time_RS;

    % Store results for this run
    % Take only the real part to avoid issues with plotting complex numbers
    ide_results(run) = real(BestFitness_IDE);
    es_results(run) = real(BestFitness_ES);
    rs_results(run) = real(BestFitness_RS);
end


%% Display Final Average Results
fprintf('\n\n========== FINAL AGGREGATE RESULTS (%d Runs) ==========\n', Runs);
fprintf('Network Size: %d UEs, %d APs, %d SATs\n', num_ues, num_aps, num_sats);
fprintf('Power Grid Levels for ES: %d\n', grid_levels);
fprintf('-----------------------------------------------------\n');
fprintf('Avg. Exhaustive Search Fitness: %.6f\n', mean(es_results));
fprintf('Avg. IDE Fitness:               %.6f\n', mean(ide_results));
fprintf('Avg. Random Search Fitness:     %.6f\n', mean(rs_results));
fprintf('-----------------------------------------------------\n');

% Calculate how close IDE got on average
avg_optimality_gap = ((mean(es_results) - mean(ide_results)) / mean(es_results)) * 100;
fprintf('On average, IDE achieved %.2f%% of the global optimum.\n', 100 - avg_optimality_gap);
fprintf('=====================================================\n\n');


%% Display Final Average Results
fprintf('\n\n========== FINAL AGGREGATE RESULTS (%d Runs) ==========\n', Runs);
fprintf('Network Size: %d UEs, %d APs, %d SATs\n', num_ues, num_aps, num_sats);
fprintf('Power Grid Levels for ES: %d\n', grid_levels);
fprintf('-----------------------------------------------------\n');
fprintf('Avg. Exhaustive Search Fitness: %.6f\n', mean(es_results));
fprintf('Avg. IDE Fitness: %.6f\n', mean(ide_results));
fprintf('Avg. Random Search Fitness: %.6f\n', mean(rs_results));
fprintf('-----------------------------------------------------\n');

% Calculate how close IDE got on average
avg_optimality_gap = ((mean(es_results) - mean(ide_results)) / mean(es_results)) * 100;
fprintf('On average, IDE achieved %.2f%% of the global optimum.\n', 100 - avg_optimality_gap);
fprintf('=====================================================\n\n');

%% Plotting Results as a Violin Plot
figure;
% Combine data and create grouping variable for plotting
plot_data = [ide_results; es_results; rs_results];
plot_groups = [repmat({'IDE'}, Runs, 1); repmat({'Exhaustive Search'}, Runs, 1); repmat({'Random Search'}, Runs, 1)];
alg_labels = {'IDE', 'Exhaustive Search', 'Random Search'};
time_means = [mean(ide_times), mean(es_times), mean(rs_times)];
alg_positions = 1:numel(alg_labels);
plot_title = '';

try
    % Attempt to use violinplot (requires File Exchange function)
    h = violinplot(plot_data, plot_groups);
    
    % Tô màu cho các violin plots
    h(1).ViolinColor = [0 0 1];      % Xanh biển cho IDE
    h(2).ViolinColor = [0 1 0];      % Xanh lá cho Exhaustive Search
    h(3).ViolinColor = [1 0 0];      % Đỏ cho Random Search
    
    plot_title = sprintf('Distribution of Best Fitness Values over %d Runs', Runs);
    disp('Violin plot created successfully.');
catch ME
    % If violinplot fails, use boxplot as a fallback
    warning('violinplot function not found. Falling back to boxplot. For violin plots, please download from MATLAB File Exchange.');
    disp(ME.message);
    
    % Tạo boxplot với màu sắc
    h = boxplot(plot_data, plot_groups);
    
    % Tô màu cho các boxes
    colors = [0 0 1; 0 1 0; 1 0 0];  % Xanh biển, Xanh lá, Đỏ
    box_handles = findobj(gca, 'Tag', 'Box');
    
    for i = 1:length(box_handles)
        patch(get(box_handles(i), 'XData'), get(box_handles(i), 'YData'), ...
              colors(length(box_handles) - i + 1, :), 'FaceAlpha', 0.5);
    end
    
    plot_title = sprintf('Distribution of Best Fitness Values over %d Runs (Box Plot)', Runs);
end

hold on;
yyaxis right;
plot(alg_positions, time_means, '-o', 'Color', [0 0 0], 'LineWidth', 1.5, ...
     'MarkerFaceColor', [0 0 0], 'DisplayName', 'Average Run Time');
ylabel('Average Run Time (s)', 'Interpreter', 'latex');
set(gca, 'XTick', alg_positions, 'XTickLabel', alg_labels);

yyaxis left;
ylabel('Best Fitness (Energy Efficiency)', 'Interpreter', 'latex');
title(plot_title, 'Interpreter', 'latex');
legend('Location', 'northwest');
grid on;
set(gca, 'FontName', 'Times New Roman');
