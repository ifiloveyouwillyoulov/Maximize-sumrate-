function child = Mutation_Simple(parent, mutation_rate)
  % Simple Mutation Operator for gene
  % This function mutates the gene of an individual by randomly changing
  % the power allocation values with a certain mutation rate.
  
  % Inputs:
  % parent = The parent individual (gene representation)
  % mutation_rate = Proportion of genes to mutate (between 0 and 1)
  
  % Output:
  % child = The mutated individual
  
  child = parent; % Start with the original individual
  num_genes = length(parent);
  num_mutations = max(1, round(mutation_rate * num_genes)); 
  mutation_indices = randperm(num_genes, num_mutations);
  child(mutation_indices) = 1 - child(mutation_indices); % Flip the selected genes for both binary and real parts
end