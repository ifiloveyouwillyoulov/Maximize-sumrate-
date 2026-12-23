function [binary_gene, real_gene] = split_gene(individual, num_sats, num_aps, num_ues)
  % Splits the individual gene into binary and real-valued parts

  % Inputs:
  % individual = A vector representing the individual
  % num_sats = Number of satellites
  % num_aps = Number of access points (APs)
  % num_ues = Number of user equipments (UEs)

  % Outputs:
  % binary_gene = Binary part of the gene (connections)
  % real_gene = Real-valued part of the gene (power allocations)

  total_binary_length = (num_sats + num_aps) * num_ues;
  binary_gene = individual(1:total_binary_length);
  real_gene = individual(total_binary_length + 1:end);
end