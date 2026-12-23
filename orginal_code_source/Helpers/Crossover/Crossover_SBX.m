function [child1, child2] = Crossover_SBX(parent1, parent2, eta, lower_bound, upper_bound)
% Simulated Binary Crossover (SBX) between two parents to produce two children

% Inputs:
% parent1 = First parent individual (real-valued vector)
% parent2 = Second parent individual (real-valued vector)
% eta = Distribution index for SBX (typically > 0, e.g., 15)

% Outputs:
% child1 = First resulting child after crossover
% child2 = Second resulting child after crossover

len = length(parent1);
child1 = zeros(1, len);
child2 = zeros(1, len);

for i = 1:len
    u = rand();
    if u <= 0.5
        beta = (2*u)^(1/(eta+1));
    else
        beta = (1/(2*(1-u)))^(1/(eta+1));
    end
    
    child1(i) = 0.5 * ((1 + beta) * parent1(i) + (1 - beta) * parent2(i));
    child2(i) = 0.5 * ((1 - beta) * parent1(i) + (1 + beta) * parent2(i));
end

child1 = max(lower_bound, min(child1, upper_bound));
child2 = max(lower_bound, min(child2, upper_bound));
end