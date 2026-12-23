function objective_value = Func_ObjectiveRate_BackhaulConstrained(individual, num_sats, num_aps, num_ues, power_fmax, fn, channel_params, C_backhaul, lambda)
% Problem 5 - sum-rate with a soft per-AP backhaul capacity cap (Mbps).
% NEW: not present in the recovered repo.
%
% C_backhaul = 50 Mbps per AP and lambda = 1 are CALIBRATED, not placeholders.
% Problem 2 prices backhaul POWER but never caps backhaul THROUGHPUT; this
% closes that gap.
if nargin < 8 || isempty(C_backhaul), C_backhaul = 50; end
if nargin < 9 || isempty(lambda),     lambda = 1;      end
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

load_m = AssociationMatrix(:, num_sats+1:end).' * RateCF;
objective_value = sum(RateCF) - lambda * sum(max(0, load_m - C_backhaul));
end
