function [AssociationMatrix, PowerAllocation] = individual2matrix(Individual, num_sats, num_aps, num_ues)
  % Converts a 1D individual vector into association matrices and power allocation

  % Inputs:
  % Individual = 1D vector representing an individual
  % num_sats = Number of satellites
  % num_aps = Number of access points (APs)
  % num_ues = Number of user equipments (UEs)

  % Outputs:
  % AssociationMatrix = Matrix indicating connections between UEs and satellites/APs, size (num_ues x (num_sats + num_aps))
  % PowerAllocation = Vector indicating power allocation for each UE

  % Notes:
  % - Original gene is [num_sats * num_ues; num_aps * num_ues; num_ues]
  % - First num_sats columns: connections to satellites
  % - Next num_aps columns: connections to APs

  % Extract association part and power allocation part from the individual
  assoc_length = (num_sats + num_aps) * num_ues;
  AssociationPart = Individual(1:assoc_length);
  PowerAllocation = Individual(assoc_length + 1:end);

  % Reshape the association part into a matrix
  AssociationMatrix = reshape(AssociationPart, num_sats + num_aps, num_ues)';
end