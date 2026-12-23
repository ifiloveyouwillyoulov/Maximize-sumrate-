function objective_value = Func_EnergyEfficiency(individual, num_sats, num_aps, num_ues, ~, ~, ~, power_fmax, fn, ~, channel_params)
% Energy Efficiency objective function to calculate the ratio of total sum-rate to total power consumption

% Inputs:
% individual = A vector representing the individual (connections and power allocations)
% num_sats = Number of satellites
% num_aps = Number of access points (APs)
% num_ues = Number of user equipments (UEs)
% Sat_Positions = Positions of satellites (num_sats x 2 matrix), in metres
% AP_Positions = Positions of APs (num_aps x 2 matrix), in metres
% UE_Positions = Positions of UEs (num_ues x 2 matrix), in metres
% power_fmax = Maximum power allocation for each UE
% fn = Callable auxiliary function on the resulting energy efficiency
% EE_params = Structure containing energy efficiency parameters
% channel_params = Structure containing pre-computed channel parameters

% Outputs:
% objective_value = The computed energy efficiency (bits/Joule)

% Default EE parameters
gamma = 0.4;                  % Power amplifier efficiency (1/0.4)
P_tc_UE = 0.1;                % Circuit power per UE (W)
P_tc_AP = 0.2;                % Circuit power per AP antenna (W)
P_tc_SAT = 0.6;               % Circuit power per satellite antenna (W)
P_0_AP = 0.825;               % Fixed backhaul power per AP (W)
P_bt_AP = 0.25e-9;            % Traffic-dependent power per AP (W per bit/s)
P_0_SAT = 1.0;                % Fixed feeder power per satellite (W)
P_bt_SAT = 10e-9;             % Traffic-dependent power per satellite (W per bit/s)

% Convert the individual to association matrix and power allocation
[AssociationMatrix, PowerAllocation] = individual2matrix(individual, num_sats, num_aps, num_ues);
AssociationMatrix = convert_binary(AssociationMatrix); % Ensure binary values
PowerAllocation = PowerAllocation * power_fmax; % Scale power allocation

% Extract channel parameters from the struct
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
antennas_per_sat = size(RAll, 1);

%% Rate Calculation (Individual rates for each user)
[~, GammaMatrixA, PhiMatrixS, ~] = Func_C_Gamma_Letter(num_aps, antennas_per_sat, num_ues, num_sats, antennas_per_ap, Pua, Pus, tau, BETAA, RAll, sigma2a, sigma2s, AssociationMatrix);

RateCF = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoS_Channels, PowerAllocation, Pus, B, tau, tauc, num_ues, num_sats, sigma2s, sigma2a, 1, 1, antennas_per_ap, AssociationMatrix);

% Calculate total sum-rate
total_sum_rate = sum(RateCF); % Sum of all user rates in Mbps

% Convert to bits per second for power calculation
total_sum_rate_bps = total_sum_rate * 1e6; % Convert Mbps to bps

%% Power Consumption Calculation

% 1. User Equipment Power Consumption (Equation 2)
P_user = 0;
for k = 1:num_ues
  P_user = P_user + (PowerAllocation(k) / gamma + P_tc_UE);
end

% 2. AP Power Consumption (Equation 3)
P_AP = 0;
for n = 1:num_aps
  P_AP = P_AP + antennas_per_ap * P_tc_AP;
end

% 3. Satellite Power Consumption (Equation 4)
P_SAT = 0;
for l = 1:num_sats
  P_SAT = P_SAT + antennas_per_sat * P_tc_SAT;
end

% 4. Fronthaul Power Consumption for APs (Equation 5)
P_fh_AP = 0;
for n = 1:num_aps
  % Calculate total rate for this AP
  AP_rate_bps = 0;
  for k = 1:num_ues
    if AssociationMatrix(k, num_sats + n) == 1
      % User k is served by AP n
      AP_rate_bps = AP_rate_bps + RateCF(k) * 1e6; % Convert to bps
    end
  end
  P_fh_AP = P_fh_AP + (P_0_AP + P_bt_AP * AP_rate_bps);
end

% 5. Feeder Link Power Consumption for Satellites (Equation 6)
P_feeder_SAT = 0;
for l = 1:num_sats
  % Calculate total rate for this satellite
  SAT_rate_bps = 0;
  for k = 1:num_ues
    if AssociationMatrix(k, l) == 1
      % User k is served by satellite l
      SAT_rate_bps = SAT_rate_bps + RateCF(k) * 1e6; % Convert to bps
    end
  end
  P_feeder_SAT = P_feeder_SAT + (P_0_SAT + P_bt_SAT * SAT_rate_bps);
end

% Total Power Consumption (Equation 1)
P_total = P_user + P_AP + P_SAT + P_fh_AP + P_feeder_SAT;

% Energy Efficiency Calculation
energy_efficiency = total_sum_rate_bps / P_total; % bits/Joule

% Apply the auxiliary function
objective_value = fn(energy_efficiency);

end

