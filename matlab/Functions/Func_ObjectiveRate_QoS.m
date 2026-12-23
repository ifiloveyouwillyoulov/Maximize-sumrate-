function objective_value = Func_ObjectiveRate_QoS(individual, num_sats, num_aps, num_ues, power_fmax, fn, channel_params, R_min, lambda)
% Problem 4 - sum-rate with a soft per-user rate floor (Mbps).
% NEW: not present in the recovered repo.
%
% R_min = 3 Mbps and lambda = 10 are CALIBRATED from a baseline probe on
% Problem 1 that measured a median per-user rate of 0.00 Mbps - not placeholders.
% Soft penalty, not a hard cutoff: GA/DE need a gradient back toward
% feasibility, not a cliff.
if nargin < 8 || isempty(R_min),  R_min = 3;   end
if nargin < 9 || isempty(lambda), lambda = 10; end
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

objective_value = sum(RateCF) - lambda * sum(max(0, R_min - RateCF));
end
