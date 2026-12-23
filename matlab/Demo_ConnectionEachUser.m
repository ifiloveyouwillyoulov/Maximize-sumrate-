% Demo file to analyze detailed connection patterns for each user from IDE optimal solution
% Shows how many APs and Satellites each user connects to

clear; clc;
addpath(genpath(pwd));

% Algorithm parameters
population_size = 50;
max_generations = 500;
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

area_size = 20; % Area size (square area) in km
verbose = false;

% Define the scenario to test
scenario = struct('num_ues', 5, 'num_aps', 20, 'num_sats', 2, 'name', 'Scenario: 10 UEs, 20 APs, 1 Sat');

% Process the scenario
num_ues = scenario.num_ues;
num_aps = scenario.num_aps;
num_sats = scenario.num_sats;

fprintf('\n========================================\n');
fprintf('Running analysis for: %s\n', scenario.name);
fprintf('========================================\n');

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
fprintf('Running IDE algorithm to find an optimal solution...\n');
[BestIndividual, BestFitness, ~] = Alg_IDE(max_generations, population_size, num_sats, num_aps, num_ues, power_fmax, obj_func, pbest_rate, archive_size, memory_size, verbose);

fprintf('Analysis complete. Best Energy Efficiency found: %.6f bits/Joule\n\n', BestFitness);

% Convert individual to association matrix and power allocation
[AssociationMatrix, PowerAllocation] = individual2matrix(BestIndividual, num_sats, num_aps, num_ues);
AssociationMatrix = convert_binary(AssociationMatrix);
PowerAllocation = PowerAllocation * power_fmax;

% --- Analyze and display connection patterns for each user ---
fprintf('--- Detailed Connection Analysis of the Optimal Solution ---\n');
fprintf('%-8s | %-15s | %-15s | %-12s | %-20s\n', 'User ID', '# Satellites', '# APs', 'Power (W)', 'Connection Type');
fprintf('%s\n', repmat('-', 1, 85));

user_stats = struct();

for k = 1:num_ues
    % Count satellite connections (first num_sats columns)
    sat_connections = sum(AssociationMatrix(k, 1:num_sats));
    
    % Count AP connections (next num_aps columns)
    ap_connections = sum(AssociationMatrix(k, num_sats+1:end));
    
    % Get power allocation for this user
    user_power = PowerAllocation(k);
    
    % Determine connection type
    if sat_connections > 0 && ap_connections > 0
        conn_type = 'Both (Sat+AP)';
    elseif sat_connections > 0
        conn_type = 'Satellite Only';
    elseif ap_connections > 0
        conn_type = 'AP Only';
    else
        conn_type = 'No Connection';
    end
    
    % Store statistics for this user
    user_stats(k).user_id = k;
    user_stats(k).num_satellites = sat_connections;
    user_stats(k).num_aps = ap_connections;
    user_stats(k).power = user_power;
    user_stats(k).connection_type = conn_type;
    
    % Print details for this user
    fprintf('%-8d | %-15d | %-15d | %-12.4f | %-20s\n', ...
        k, sat_connections, ap_connections, user_power, conn_type);
end

% --- Summary Statistics ---
fprintf('\n--- Summary Statistics ---\n');
total_sat_connections = sum([user_stats.num_satellites]);
total_ap_connections = sum([user_stats.num_aps]);
avg_sat_per_user = mean([user_stats.num_satellites]);
avg_ap_per_user = mean([user_stats.num_aps]);
avg_power = mean([user_stats.power]);

fprintf('Total Satellite Connections made: %d\n', total_sat_connections);
fprintf('Total AP Connections made: %d\n', total_ap_connections);
fprintf('Average Satellites per User: %.2f\n', avg_sat_per_user);
fprintf('Average APs per User: %.2f\n', avg_ap_per_user);
fprintf('Average Power per User: %.4f W\n', avg_power);

% --- Visualizations ---

% Figure 1: Bar chart of connections per user
figure('Name', 'Connections and Power per User', 'Position', [100, 100, 1000, 400]);
subplot(1, 2, 1);
bar(1:num_ues, [[user_stats.num_satellites]', [user_stats.num_aps]']);
xlabel('User ID');
ylabel('Number of Connections');
title(sprintf('Connections per User\n(%s)', scenario.name));
legend({'Satellites', 'APs'}, 'Location', 'northwest');
grid on;
box on;



% Save detailed results
filename = 'UserConnectionDetails_Results.mat';
save(filename, 'user_stats', 'AssociationMatrix', 'PowerAllocation', 'BestFitness', 'scenario');
fprintf('\nDetailed results for this run have been saved to %s\n', filename);
fprintf('========================================\n');