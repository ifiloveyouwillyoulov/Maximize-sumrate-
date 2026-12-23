function child = Mutation_Binary(parent, mutation_rate)
    % Applies binary mutation to a parent individual

    % Inputs:
    % parent = A binary vector representing the parent individual
    % mutation_rate = Proportion of genes to mutate (between 0 and 1)

    % Outputs:
    % child = A binary vector representing the mutated child individual
    
    % Notes:
    % Each gene has a probability of mutation_rate to be flipped (0 to 1 or 1 to 0)

    % Flip the bits at the mutation indices
    child = parent;
    num_genes = length(parent);
    num_mutations = max(1, round(mutation_rate * num_genes)); %
    mutation_indices = randperm(num_genes, num_mutations);
    child(mutation_indices) = 1 - child(mutation_indices);
end