% Demo file to analyze connection patterns in optimal solutions from IDE algorithm
% Analyzes how many users connect to: AP only, Satellite only, or Both

clear; clc;
addpath(genpath(pwd));

% Algorithm parameters
population_size = 20;
max_generations = 100;
power_fmax = 10^(5/10);
antennas_per_sat = 100;
antennas_per_ap = 2;

% IDE specific parameters
crossover_percentage = 0.8;
mutation_percentage = 0.4;
mutation_rate = 0.05;
pbest_rate = 0.11;
memory_size = 6;
archive_size = 50;

Runs = 2; % Number of runs to average the results
area_size = 20; % Area size (square area) in km
verbose = false;

% Define three scenarios
scenarios = {
    struct('num_ues', 1, 'num_aps', 2, 'num_sats', 1, 'name', 'Scenario 1: 10 UEs, 20 APs, 1 Sat');
    struct('num_ues', 3, 'num_aps', 4, 'num_sats', 2, 'name', 'Scenario 2: 30 UEs, 40 APs, 2 Sats');
    struct('num_ues', 5, 'num_aps', 6, 'num_sats', 3, 'name', 'Scenario 3: 50 UEs, 60 APs, 3 Sats');
};

% Storage for results
results = cell(length(scenarios), 1);

% Process each scenario
for s = 1:length(scenarios)
    scenario = scenarios{s};
    num_ues = scenario.num_ues;
    num_aps = scenario.num_aps;
    num_sats = scenario.num_sats;
    
    fprintf('\n========================================\n');
    fprintf('%s\n', scenario.name);
    fprintf('========================================\n');
    
    % Initialize counters for this scenario
    AP_only_count = zeros(Runs, 1);
    SAT_only_count = zeros(Runs, 1);
    Both_count = zeros(Runs, 1);
    No_connection_count = zeros(Runs, 1);
    Best_EE = zeros(Runs, 1);
    
    % Run multiple times
    for run = 1:Runs
        fprintf('  Run %d/%d\n', run, Runs);
        
        % Generate random positions
        APs = unifrnd(-area_size/2, area_size/2, num_aps, 2) * 1000; % in meters
        UEs = unifrnd(-area_size/2, area_size/2, num_ues, 2) * 1000; % in meters
        
        % Define satellite positions
        h0 = 400e3; % Satellite altitude in m
        Satellites = zeros(num_sats, 3);
        for i = 1:num_sats
            angle = 2 * pi * i / num_sats;
            radius = 300e3;
            Satellites(i, :) = [radius * cos(angle), radius * sin(angle), h0];
        end
        
        % Generate channel parameters
        channel_params = generatechannel(num_sats, num_aps, num_ues, antennas_per_sat, antennas_per_ap, Satellites, APs, UEs, power_fmax);
        
        % Define objective function
        fn = @(x) x;
        obj_func = @(ind) Func_EnergyEfficiency(ind, num_sats, num_aps, num_ues, Satellites, APs, UEs, power_fmax, fn, [], channel_params);
        
        % Run IDE algorithm
        [BestIndividual, BestFitness, ~] = Alg_IDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose);
        
        Best_EE(run) = BestFitness;
        
        % Convert individual to association matrix
        [AssociationMatrix, ~] = individual2matrix(BestIndividual, num_sats, num_aps, num_ues);
        AssociationMatrix = convert_binary(AssociationMatrix);
        
        % Analyze connection patterns for each user
        for k = 1:num_ues
            % Check satellite connections (first num_sats columns)
            sat_connected = any(AssociationMatrix(k, 1:num_sats) == 1);
            
            % Check AP connections (next num_aps columns)
            ap_connected = any(AssociationMatrix(k, num_sats+1:end) == 1);
            
            if sat_connected && ap_connected
                Both_count(run) = Both_count(run) + 1;
            elseif sat_connected && ~ap_connected
                SAT_only_count(run) = SAT_only_count(run) + 1;
            elseif ~sat_connected && ap_connected
                AP_only_count(run) = AP_only_count(run) + 1;
            else
                No_connection_count(run) = No_connection_count(run) + 1;
            end
        end
    end
    
    % Calculate statistics
    results{s} = struct(...
        'scenario_name', scenario.name, ...
        'num_ues', num_ues, ...
        'num_aps', num_aps, ...
        'num_sats', num_sats, ...
        'AP_only_mean', mean(AP_only_count), ...
        'AP_only_std', std(AP_only_count), ...
        'SAT_only_mean', mean(SAT_only_count), ...
        'SAT_only_std', std(SAT_only_count), ...
        'Both_mean', mean(Both_count), ...
        'Both_std', std(Both_count), ...
        'No_connection_mean', mean(No_connection_count), ...
        'No_connection_std', std(No_connection_count), ...
        'Best_EE_mean', mean(Best_EE), ...
        'Best_EE_std', std(Best_EE), ...
        'AP_only_percent', 100 * mean(AP_only_count) / num_ues, ...
        'SAT_only_percent', 100 * mean(SAT_only_count) / num_ues, ...
        'Both_percent', 100 * mean(Both_count) / num_ues, ...
        'No_connection_percent', 100 * mean(No_connection_count) / num_ues ...
    );
    
    % Print results for this scenario
    fprintf('\n--- Results for %s ---\n', scenario.name);
    fprintf('Average Energy Efficiency: %.4f ± %.4f bits/Joule\n', results{s}.Best_EE_mean, results{s}.Best_EE_std);
    fprintf('\nConnection Distribution:\n');
    fprintf('  AP Only:        %.2f ± %.2f users (%.2f%%)\n', results{s}.AP_only_mean, results{s}.AP_only_std, results{s}.AP_only_percent);
    fprintf('  Satellite Only: %.2f ± %.2f users (%.2f%%)\n', results{s}.SAT_only_mean, results{s}.SAT_only_std, results{s}.SAT_only_percent);
    fprintf('  Both (Sat+AP):  %.2f ± %.2f users (%.2f%%)\n', results{s}.Both_mean, results{s}.Both_std, results{s}.Both_percent);
    fprintf('  No Connection:  %.2f ± %.2f users (%.2f%%)\n', results{s}.No_connection_mean, results{s}.No_connection_std, results{s}.No_connection_percent);
end

% Create comparison bar chart
figure('Position', [100, 100, 1200, 500]);

% Prepare data for plotting
categories = {'AP Only', 'Satellite Only', 'Both (Sat+AP)', 'No Connection'};
data = zeros(length(scenarios), 4);

for s = 1:length(scenarios)
    data(s, :) = [
        results{s}.AP_only_percent, ...
        results{s}.SAT_only_percent, ...
        results{s}.Both_percent, ...
        results{s}.No_connection_percent
    ];
end

% Create grouped bar chart
bar(data);
set(gca, 'XTickLabel', {scenarios{1}.name, scenarios{2}.name, scenarios{3}.name});
ylabel('Percentage of Users (%)');
xlabel('Scenarios');
title('Connection Distribution Across Scenarios (IDE Algorithm)');
legend(categories, 'Location', 'best');
grid on;
box on;

% Rotate x-axis labels for better readability
xtickangle(15);

% Create a second figure showing average number of users
figure('Position', [100, 100, 1200, 500]);

data_count = zeros(length(scenarios), 3);
for s = 1:length(scenarios)
    data_count(s, :) = [
        results{s}.AP_only_mean, ...
        results{s}.SAT_only_mean, ...
        results{s}.Both_mean
    ];
end

bar(data_count);
set(gca, 'XTickLabel', {scenarios{1}.name, scenarios{2}.name, scenarios{3}.name});
ylabel('Average Number of Users');
xlabel('Scenarios');
title('Average Number of Users per Connection Type (IDE Algorithm)');
legend({'AP Only', 'Satellite Only', 'Both (Sat+AP)'}, 'Location', 'best');
grid on;
box on;
xtickangle(15);

% Save results
save('ConnectionAnalysisResults.mat', 'results', 'scenarios');
fprintf('\n========================================\n');
fprintf('Results saved to ConnectionAnalysisResults.mat\n');
fprintf('========================================\n');