function objective_value = Func_ObjectiveRate_Geomean(individual, num_sats, num_aps, num_ues, power_fmax, fn, channel_params)
% Problem 3 - geometric mean of per-user rates (fairness).
% NEW: not present in the recovered repo. Same call convention as
% Func_ObjectiveRate.m so it is a drop-in replacement.
%
% A single starved user zeroes the whole objective - a harder requirement than
% any soft penalty. This is the fairness objective of GECCO'24, but there the
% power was fixed; here it is jointly optimised.
[AssociationMatrix, PowerAllocation] = individual2matrix(individual, num_sats, num_aps, num_ues);
AssociationMatrix = convert_binary(AssociationMatrix);
PowerAllocation = PowerAllocation * power_fmax;

BETAA = channel_params.BETAA;  RAll = channel_params.RAll;
LoS_Channels = channel_params.LoS_Channels;
sigma2a = channel_params.sigma2a;  sigma2s = channel_params.sigma2s;
Pua = channel_params.Pua;  Pus = channel_params.Pus;
B = channel_params.B;  tau = channel_params.tau;  tauc = channel_params.tauc;
antennas_per_ap = channel_params.antennas_per_ap;
antennas_per_sat = size(RAll, 1);

[~, GammaMatrixA, PhiMatrixS, ~] = Func_C_Gamma_Letter(num_aps, antennas_per_sat, num_ues, num_sats, antennas_per_ap, Pua, Pus, tau, BETAA, RAll, sigma2a, sigma2s, AssociationMatrix);
RateCF = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoS_Channels, PowerAllocation, Pus, B, tau, tauc, num_ues, num_sats, sigma2s, sigma2a, 1, 1, antennas_per_ap, AssociationMatrix);

if any(RateCF <= 1e-12)
  objective_value = 0;
else
  objective_value = exp(mean(log(RateCF)));
end
end
