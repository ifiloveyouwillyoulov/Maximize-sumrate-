function objective_value = Func_ObjectiveRate(individual, num_sats, num_aps, num_ues, power_fmax, fn, channel_params)
% Objective function to calculate the total data rate based on the individual's gene

% Inputs:
% individual = A vector representing the individual (connections and power allocations)
% num_sats = Number of satellites
% num_aps = Number of access points (APs)
% num_ues = Number of user equipments (UEs)
% power_fmax = Maximum power allocation for each UE
% fn = Callable auxillary function on the resulting rates (average, min, max, etc.)
% channel_params = A struct containing pre-generated channel parameters

% Outputs:
% objective_value = The computed objective value (e.g., total data rate, min rate, etc.)

% Unpack channel parameters
BETAA = channel_params.BETAA;
RAll = channel_params.RAll;
LoS_Channels = channel_params.LoS_Channels;
sigma2a = channel_params.sigma2a;
sigma2s = channel_params.sigma2s;
Pua = channel_params.Pua;
Pus = channel_params.Pus;
B = channel_params.B;
tau = channel_params.tau;
tauc = channel_params.tauc;
antennas_per_ap = channel_params.antennas_per_ap;
antennas_per_sat = size(RAll, 1); % Infer from RAll dimensions

% Convert the individual to association matrix and power allocation
[AssociationMatrix, PowerAllocation] = individual2matrix(individual, num_sats, num_aps, num_ues);
AssociationMatrix = convert_binary(AssociationMatrix); % Ensure binary values
PowerAllocation = PowerAllocation * power_fmax; % Scale power allocation

%% Rate Calculation
[~, GammaMatrixA, PhiMatrixS, ~] = Func_C_Gamma_Letter(num_aps, antennas_per_sat, num_ues, num_sats, antennas_per_ap, Pua, Pus, tau, BETAA, RAll, sigma2a, sigma2s, AssociationMatrix);

RateCF = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoS_Channels, PowerAllocation, Pus, B, tau, tauc, num_ues, num_sats, sigma2s, sigma2a, 1, 1, antennas_per_ap, AssociationMatrix);
objective_value = fn(RateCF);
end