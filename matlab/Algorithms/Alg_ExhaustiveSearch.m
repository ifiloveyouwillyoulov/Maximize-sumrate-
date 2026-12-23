function [BestIndividual, BestFitness] = Alg_ExhaustiveSearch(num_sats, num_aps, num_ues, power_fmax, obj_func, grid_levels)
% Exhaustive Search for joint optimization of connections and power allocation.
% It uses Brute Force for association and Grid Search for power.
% WARNING: This is only feasible for very small-scale networks.

% Inputs:
% num_sats, num_aps, num_ues = System parameters
% power_fmax = Maximum transmit power
% obj_func = Objective function handle to evaluate fitness
% grid_levels = Number of discrete levels for power grid search (e.g., 5)

% Outputs:
% BestIndividual = The globally optimal solution found
% BestFitness = The globally optimal fitness value

%% Initialization
BestFitness = -inf;
BestIndividual = [];
num_stations = num_sats + num_aps;
num_conn_genes = num_stations * num_ues;
num_power_genes = num_ues;
gene_length = num_conn_genes + num_power_genes;

% --- Association Part: Brute Force ---
% Total number of ways to associate K UEs to N stations is N^K
num_association_combos = num_stations ^ num_ues;

% --- Power Part: Grid Search ---
% Create the grid of power levels (from 0 to 1)
power_grid = linspace(0, 1, grid_levels);
num_power_combos = grid_levels ^ num_ues;

fprintf('Starting Exhaustive Search...\n');
fprintf('Total association combinations: %d\n', num_association_combos);
fprintf('Total power combinations per association: %d\n', num_power_combos);
fprintf('Total individuals to check: %d\n', num_association_combos * num_power_combos);

%% Main Loop
% Loop 1: Iterate through all association possibilities
for i = 0:(num_association_combos - 1)
    
    % Generate the i-th association combination
    % This is equivalent to converting 'i' to a base-N number, where N=num_stations
    temp_val = i;
    association_indices = zeros(1, num_ues);
    for k = 1:num_ues
        association_indices(k) = mod(temp_val, num_stations);
        temp_val = floor(temp_val / num_stations);
    end
    
    % Create the binary association part of the gene
    association_gene = zeros(num_conn_genes, 1);
    for k = 1:num_ues
        % The index in the flat vector is (station_idx * num_ues) + ue_idx
        % But it's easier to think in blocks.
        % For UE k, connected to station j (0-indexed), the position is j*num_ues + k
        % Let's use a simpler block-based indexing:
        % UE1 (stations 1..N), UE2 (stations 1..N), etc.
        % For UE k, connected to station j (1-indexed), the position is (k-1)*N + j
        station_idx = association_indices(k) + 1; % 1-indexed station
        gene_idx = (k - 1) * num_stations + station_idx;
        association_gene(gene_idx) = 1;
    end
    
    % Loop 2: For this association, iterate through all power grid possibilities
    for j = 0:(num_power_combos - 1)
        
        % Generate the j-th power combination
        temp_val_p = j;
        power_gene = zeros(num_power_genes, 1);
        for k = 1:num_ues
            power_idx = mod(temp_val_p, grid_levels) + 1;
            power_gene(k) = power_grid(power_idx);
            temp_val_p = floor(temp_val_p / grid_levels);
        end
        
        % Combine parts to form the full individual
        current_individual = [association_gene; power_gene];
        
        % Evaluate fitness
        current_fitness = obj_func(current_individual);
        
        % Update best found so far
        if current_fitness > BestFitness
            BestFitness = current_fitness;
            BestIndividual = current_individual;
        end
    end
    
    % Display progress for association part
    if mod(i+1, 100) == 0 || (i+1) == num_association_combos
        fprintf('Checked %d / %d association combinations...\n', i+1, num_association_combos);
    end
end

fprintf('Exhaustive Search Finished. Best Fitness Found: %.6f\n', BestFitness);

end