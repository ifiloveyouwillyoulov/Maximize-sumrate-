function child = Mutation_Real(parent, eta, lower_bound, upper_bound)
% Applies real-valued polynomial mutation to a parent individual

% Inputs:
% parent = A real-valued vector representing the parent individual
% eta = Distribution index for mutation (typically > 0, e.g., 20)
% lower_bound = Lower bound for the gene values
% upper_bound = Upper bound for the gene values

% Outputs:
% child = A real-valued vector representing the mutated child individual

probability = 1.0 / length(parent);
child = parent;

for i = 1:length(parent)
  if rand() < probability
    delta1 = (child(i) - lower_bound) / (upper_bound - lower_bound);
    delta2 = (upper_bound - child(i)) / (upper_bound - lower_bound);
    rand_var = rand();
    mut_pow = 1.0 / (eta + 1.0);
    
    if rand_var <= 0.5
      xy = 1.0 - delta1;
      val = 2.0 * rand_var + (1.0 - 2.0 * rand_var) * (xy^(eta + 1.0));
      deltaq = val^mut_pow - 1.0;
    else
      xy = 1.0 - delta2;
      val = 2.0 * (1.0 - rand_var) - (1.0 - 2.0 * rand_var) * (xy^(eta + 1.0));
      deltaq = 1.0 - val^mut_pow;
    end
    
    child(i) = child(i) + deltaq * (upper_bound - lower_bound);
  end
end
child = max(lower_bound, min(child, upper_bound));
end