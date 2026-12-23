function [BestIndividual, BestFitness] = Alg_RandomSearch(num_sats, num_aps, num_ues, power_fmax, obj_func, num_evaluations)
% Alg_RandomSearch: Performs a simple random search for optimization.
% It generates a specified number of random solutions and returns the best one.
%
% Inputs:
%   num_sats        - Number of satellites
%   num_aps         - Number of access points
%   num_ues         - Number of user equipments
%   power_fmax      - Maximum transmit power for UEs
%   obj_func        - Handle to the objective function
%   num_evaluations - Total number of random solutions to generate and test
%
% Outputs:
%   BestIndividual  - The best solution found
%   BestFitness     - The fitness value of the best solution

    BestFitness = -inf; % Initialize with a very low value for maximization problem
    BestIndividual = [];

    % Total number of potential association targets (Satellites + APs)
    num_targets = num_sats + num_aps;
        
        % Calculate the expected individual length based on the project structure
        % Association part: num_ues * num_targets variables (binary)
        % Power part: num_ues variables for power allocation
    expected_length = (num_ues * num_targets) + num_ues;

    for i = 1:num_evaluations
        association_vars = rand(1, num_ues * num_targets) > 0.5;
        % BUG FIX: the gene stores power in [0,1]; the objective already
        % multiplies by power_fmax. Scaling here too allowed up to power_fmax^2.
        power_vars = rand(1, num_ues);
        
        % Combine parts to form the full individual
        % Based on the error, it seems the structure should be [association, power]
        individual = [association_vars, power_vars];
        
        % Evaluate the fitness of this random individual
        try
            current_fitness = obj_func(individual);
            
            % If this individual is better than the best one found so far, update
            if current_fitness > BestFitness
                BestFitness = current_fitness;
                BestIndividual = individual;
            end
        catch ME
            % If there's an error evaluating this individual, skip it and continue
            fprintf('Warning: Error evaluating individual %d: %s\n', i, ME.message);
            continue;
        end
    end

end