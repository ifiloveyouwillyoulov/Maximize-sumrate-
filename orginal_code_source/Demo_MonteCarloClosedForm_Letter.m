% Demo Multi-Satellite Closed-form Monte-Carlo
clc; clear;
addpath(genpath(pwd));

% ===== THIẾT LẬP FONT CHO FIGURE =====
set(groot, 'DefaultAxesFontName',   'Times New Roman');
set(groot, 'DefaultTextFontName',   'Times New Roman');
set(groot, 'DefaultAxesTickLabelInterpreter', 'latex');
set(groot, 'DefaultTextInterpreter', 'latex');
set(groot, 'DefaultLegendInterpreter', 'latex');
% =====================================

% System Parameters
M = 40;         % Number of APs
K = 20;         % Number of users
N = 36;         % Number of antennas per satellite
S = 1;          % Number of satellites
P = 2;          % Number of antennas per AP (NEW PARAMETER)
% Communication parameters (same as original)
f = 20000;  % Frequency in MHz
fc = f/1e3; % in GHz
lambdaWave = 3e8/(fc*1e9); % Wavelength in m
dH = lambdaWave; % Antenna spacing
MH = sqrt(N); % Assuming square array for satellites
B = 100; % Bandwidth in MHz
tau = K; % Number of pilots
tauc = 10000; % Length of coherence block
% AP and user heights (same as original)
hbs = 35; % AP height in m
hut = 1.5; % user height in m
h = 5; % Average building
W = 20; % Average street width
L1 = 161.04 - 7.1*log10(W) + 7.5*log10(h) - (24.37 - 3.7*(h/hbs)^2)*log10(hbs) ...
    - (3.2*((log10(hut))^2) - 4.97) - (43.42 - 3.1*log10(hbs))*3;
% Power and noise parameters (same as original)
power_fmax = 10^(5/10); % Maximum transmit power
GA = 5; % gain at AP in dBi
GSRX = 26.9; % gain at satellite in dBi
NFA = 7; % noise figure at AP
NFS = 1.2; % noise figure at satellite
Pda = power_fmax; % downlink power at AP
Pds = power_fmax; % downlink power at sat
Pua = Pda; % uplink power at AP
Pus = Pds; % uplink power at sat
StepVal = 1;
sigma2a = StepVal*(10^((-203.975+10*log10(B*10^6)+NFA)/10))/(10^(2*GA/10)); % Noise variance at APs
sigma2s = StepVal*(10^((-203.975+10*log10(B*10^6)+NFS)/10))/(10^((GA+GSRX)/10)); % Noise variance at satellites
% ADDED: Energy Efficiency Parameters (from Func_EnergyEfficiency.m)
gamma = 0.4;                  % Power amplifier efficiency
P_tc_UE = 0.1;                % Circuit power per UE (W)
P_tc_AP = 0.2;                % Circuit power per AP antenna (W)
P_tc_SAT = 0.6;               % Circuit power per satellite antenna (W)
P_0_AP = 0.825;               % Fixed backhaul power per AP (W)
P_bt_AP = 0.25e-9;            % Traffic-dependent power per AP (W per bit/s)
P_0_SAT = 1.0;                % Fixed feeder power per satellite (W)
P_bt_SAT = 10e-9;             % Traffic-dependent power per satellite (W per bit/s)
% Simulation parameters
NbrLargeFade = 10; % Number of large-scale fading realizations
NbrSmallFade = 500; % Number of small-scale fading realizations
D = 20; % km2
% Satellite parameters
RE = 6371e3; % Earth radius
h0 = 400e3; % Satellite altitude
% NEW: Define multiple satellite positions
SatellitePositions = [
    300e3, 300e3, h0;      % Satellite 1
    200e3, 400e3, h0;      % Satellite 2
    400e3, 200e3, h0       % Satellite 3
];
% Shadow fading parameters
sigma_shda = 8; % in dB
sigma_shds = 2.7; % in dB
xi = ((15*pi)/180)^2; % 15 degree
sigmav1 = xi;
% Initialize result storage matrices
% MODIFIED: GMatrixA is now PxMxKxNbrSmallFade
GMatrixS = zeros(N,K,S,NbrSmallFade);
GMatrixA = zeros(P,M,K,NbrSmallFade); % MODIFIED for P antennas per AP
RateMCBothSASave = zeros(NbrLargeFade,K);
RateCFBothSASave = zeros(NbrLargeFade,K);
RateMCSSave = zeros(NbrLargeFade,K);
RateCFSSave = zeros(NbrLargeFade,K);
RateMCASave = zeros(NbrLargeFade,K);
RateCFASave = zeros(NbrLargeFade,K);
% ADDED: Initialize result storage for Energy Efficiency
EE_CF_BothSASave = zeros(NbrLargeFade,1);
EE_CF_SSave = zeros(NbrLargeFade,1);
EE_CF_ASave = zeros(NbrLargeFade,1);
EE_MC_BothSASave = zeros(NbrLargeFade,1);
EE_MC_SSave = zeros(NbrLargeFade,1);
EE_MC_ASave = zeros(NbrLargeFade,1);
for IterLarge = 1:NbrLargeFade
    fprintf('Large scale iteration: %d/%d\n', IterLarge, NbrLargeFade);
    
    % Generate random AP and user positions (same as original)
    AP = unifrnd(-D/2, D/2, M, 2) ;
    Ter = unifrnd(-D/2, D/2, K, 2);
    
    % Compute AP-user large-scale fading (same as original)
    BETAA = zeros(M,K);
    dist = zeros(M,K);
    for m = 1:M
        for k = 1:K
            dist(m,k) = norm(AP(m,:) - Ter(k,:));
            betadB = -L1 - 20*log10(fc) - (43.42 - 3.1*log10(hbs))*(log10(dist(m,k)*1e3));
            BETAA(m,k) = StepVal*10^(betadB/10);
        end
    end
    
    % Initialize satellite-related matrices (same as original)
    BETASTotal = zeros(K,S); % Total large-scale fading (LoS + NLoS)
    BETASNonLoS = zeros(K,S); % NLoS large-scale fading
    RAll = zeros(N,N,K,S); % Spatial correlation matrices
    RAllSqrt = zeros(N,N,K,S); % Square roots of correlation matrices
    KRician = 6.8*ones(K,S); % Rician factors
    LoSChannels = zeros(K,N,S); % LoS channel components
    
    % Compute satellite channels for each satellite (same as original)
    for s = 1:S
        for k = 1:K
            [Azimuk, Elek, ~] = cart2sph(1e3*Ter(k,1) - SatellitePositions(s,1), ...
                                        1e3*Ter(k,2) - SatellitePositions(s,2), ...
                                        SatellitePositions(s,3));
            d = sqrt(((RE^2)*(sin(Elek))^2) + h0^2 + 2*h0*RE) - RE*sin(Elek);
            betasdB = -32.45 - 20*log10(fc) - 20*log10(d) + sigma_shds*randn(1,1); % path loss in dB
            phik = (pi/32)*rand(1);
            temp = 10*pi*sin(phik);
            Val = 4*abs(besselj(1,temp)/temp)^2;
            BETASTotal(k,s) = StepVal*Val*(10^(betasdB/10));
            BETASNonLoS(k,s) = BETASTotal(k,s)/(KRician(k,s) + 1);
            kSvec = ([cos(Azimuk)*cos(Elek), sin(Azimuk)*cos(Elek), sin(Elek)]')*2*pi/lambdaWave;
            hbarrdk = zeros(N,1);
            for n = 1:N
                um = [0; mod(n-1, MH)*dH; floor((n-1)/MH)*dH];
                hbarrdk(n) = exp(1i*kSvec'*um);
            end
            LoSChannels(k,:,s) = sqrt((KRician(k,s)*BETASTotal(k,s))/(KRician(k,s)+1))*hbarrdk;
            Raz = zeros(MH,MH);
            Rel = zeros(MH,MH);
            for nv = 1:MH
                for nh = 1:MH
                    Temp1 = 1i*(2*pi*dH/lambdaWave)*(nh - nv)*cos(Elek);
                    Temp2 = -0.5*((xi*2*pi*dH/lambdaWave)^2)*((nh - nv)^2)*(sin(Elek)^2);
                    Rel(nv,nh) = exp(Temp1)*exp(Temp2);
                    D2 = (2*pi*dH/lambdaWave)*(nh - nv)*sin(Elek);
                    D3 = (xi*2*pi*dH/lambdaWave)*(nh - nv)*cos(Elek);
                    sigmatilde = (sin(Elek))*sigmav1;
                    D5 = (D3^2*sigmav1^2) + 1;
                    Tempv1 = -((D3^2)*(cos(Azimuk))^2)/(2*D5);
                    Tempv2 = 1i*D2*cos(Azimuk)/D5;
                    Tempv3 = -0.5*((D2*sigmatilde)^2)/D5;
                    Raz(nv,nh) = exp(Tempv1)*exp(Tempv2)*exp(Tempv3)/sqrt(D5);
                end
            end
            Rk = BETASNonLoS(k,s)*kron(Raz, Rel);
            RAll(:,:,k,s) = Rk;
            Rksqrt = sqrtm(Rk);
            RAllSqrt(:,:,k,s) = Rksqrt;
            for iterloop = 1:NbrSmallFade
                gk = (LoSChannels(k,:,s).') + Rksqrt*((randn(N,1) + 1i*randn(N,1))/sqrt(2));
                GMatrixS(:,k,s,iterloop) = gk;
            end
        end
    end
    
    % MODIFIED: Generate AP channels for P antennas per AP
    % This implements g_nk ~ CN(0, beta_nk * I_P)
    for m = 1:M
        for k = 1:K
            beta_mk = BETAA(m,k);
            % Generate P x NbrSmallFade channel realizations for this AP-user pair
            GMatrixA(:,m,k,:) = sqrt(beta_mk) * (randn(P,1,1,NbrSmallFade) + 1i*randn(P,1,1,NbrSmallFade))/sqrt(2);
        end
    end
    
    % ADDED: Create an association matrix assuming all users are served by all APs and Satellites
    AssociationMatrix = ones(K, S + M);
    % MODIFIED: Call updated function to get PhiMatrixA as well
    [CMatrixA, GammaMatrixA, PhiMatrixS, PhiMatrixA] = Func_C_Gamma_Letter(M,N,K,S,P,Pua,Pus, tau, BETAA, RAll,sigma2a, sigma2s, AssociationMatrix);
    
    % MODIFIED: Training noise generation for P antennas per AP
    TrainNoiseA = sqrt(sigma2a)*(randn(P,M,K,NbrSmallFade) + 1i*randn(P,M,K,NbrSmallFade))/sqrt(2);
    TrainNoiseS = sqrt(sigma2s)*(randn(N,K,S,NbrSmallFade) + 1i*randn(N,K,S,NbrSmallFade))/sqrt(2);
    
    % MODIFIED: Compute received training signals at APs
    YpMatrixA = zeros(P,M,K,NbrSmallFade);
    GEstMatrixA = zeros(P,M,K,NbrSmallFade);
    for m = 1:M
        for k = 1:K
            % ypmk is now a PxNbrSmallFade matrix
            ypmk = sqrt(Pua*tau)*squeeze(GMatrixA(:,m,k,:)) + squeeze(TrainNoiseA(:,m,k,:));
            YpMatrixA(:,m,k,:) = ypmk;
            % CMatrixA is a scalar MMSE coefficient, applied to each antenna's signal
            GEstMatrixA(:,m,k,:) = CMatrixA(m,k)*ypmk;
        end
    end
    
    % Compute received training signals at satellites (same as original)
    YpMatrixS = zeros(N,K,S,NbrSmallFade);
    GEstMatrixS = zeros(N,K,S,NbrSmallFade);
    for s = 1:S
        for k = 1:K
            ypmk = (sqrt(Pus*tau)*squeeze(GMatrixS(:,k,s,:)) + squeeze(TrainNoiseS(:,k,s,:)));
            ypmkbar = sqrt(Pus*tau)*LoSChannels(k,:,s).';
            GEstMatrixS(:,k,s,:) = repmat(LoSChannels(k,:,s).',[1, NbrSmallFade]) + ...
                sqrt(Pus*tau)*squeeze(RAll(:,:,k,s))*squeeze(PhiMatrixS(:,:,k,s))*(ypmk - repmat(ypmkbar, [1, NbrSmallFade]));
        end
    end
    
    % MODIFIED: Uplink noise generation for P antennas per AP
    ULNoiseA = sqrt(sigma2a)*(randn(P,M,NbrSmallFade) + 1i*randn(P,M,NbrSmallFade))/sqrt(2);
    ULNoiseS = sqrt(sigma2s)*(randn(N,S,NbrSmallFade) + 1i*randn(N,S,NbrSmallFade))/sqrt(2);
    
    % Rate calculations for different scenarios
    power_f = power_fmax*ones(1,K);
    
    % Both Satellite and AP
    modeS = 1; modeA = 1;
    RateMCBothSASave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    RateCFBothSASave(IterLarge,:) = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoSChannels, power_f, Pus, B, tau, tauc, K, S, sigma2s, sigma2a, modeS, modeA, P, AssociationMatrix);
    
    % Satellite Only
    modeS = 1; modeA = 0;
    RateMCSSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    RateCFSSave(IterLarge,:) = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoSChannels, power_f, Pus, B, tau, tauc, K, S, sigma2s, sigma2a, modeS, modeA, P, AssociationMatrix);
    
    % APs Only
    modeS = 0; modeA = 1;
    RateMCASave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    RateCFASave(IterLarge,:) = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoSChannels, power_f, Pus, B, tau, tauc, K, S, sigma2s, sigma2a, modeS, modeA, P, AssociationMatrix);
    % ADDED: Energy Efficiency Calculation (based on Closed-Form Rates)
    % --- Power Consumption Calculation ---
    P_user = sum(power_f / gamma + P_tc_UE);
    P_AP_circuit = M * P * P_tc_AP;
    P_SAT_circuit = S * N * P_tc_SAT;
    
    % --- EE for Both Satellite and AP ---
    SumRate_Both_bps = sum(RateCFBothSASave(IterLarge,:)) * 1e6;
    P_fh_AP_Both = M * (P_0_AP + P_bt_AP * (SumRate_Both_bps / M)); % Assume rate is split evenly
    P_feeder_SAT_Both = S * (P_0_SAT + P_bt_SAT * (SumRate_Both_bps / S)); % Assume rate is split evenly
    P_total_Both = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_Both + P_feeder_SAT_Both;
    if P_total_Both > 0
        EE_CF_BothSASave(IterLarge) = SumRate_Both_bps / P_total_Both;
    end
    % --- EE for Satellite Only ---
    SumRate_S_bps = sum(RateCFSSave(IterLarge,:)) * 1e6;
    P_feeder_SAT_S = S * (P_0_SAT + P_bt_SAT * (SumRate_S_bps / S));
    P_total_S = P_user + P_SAT_circuit + P_feeder_SAT_S;
    if P_total_S > 0
        EE_CF_SSave(IterLarge) = SumRate_S_bps / P_total_S;
    end
    % --- EE for APs Only ---
    SumRate_A_bps = sum(RateCFASave(IterLarge,:)) * 1e6;
    P_fh_AP_A = M * (P_0_AP + P_bt_AP * (SumRate_A_bps / M));
    P_total_A = P_user + P_AP_circuit + P_fh_AP_A;
    if P_total_A > 0
        EE_CF_ASave(IterLarge) = SumRate_A_bps / P_total_A;
    end
    % ADDED: Energy Efficiency Calculation (based on Monte Carlo Rates)
    % --- EE for Both Satellite and AP (MC) ---
    SumRate_MC_Both_bps = sum(RateMCBothSASave(IterLarge,:)) * 1e6;
    P_fh_AP_Both_MC = M * (P_0_AP + P_bt_AP * (SumRate_MC_Both_bps / M));
    P_feeder_SAT_Both_MC = S * (P_0_SAT + P_bt_SAT * (SumRate_MC_Both_bps / S));
    P_total_Both_MC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_Both_MC + P_feeder_SAT_Both_MC;
    if P_total_Both_MC > 0
        EE_MC_BothSASave(IterLarge) = SumRate_MC_Both_bps / P_total_Both_MC;
    end
    % --- EE for Satellite Only (MC) ---
    SumRate_MC_S_bps = sum(RateMCSSave(IterLarge,:)) * 1e6;
    P_feeder_SAT_S_MC = S * (P_0_SAT + P_bt_SAT * (SumRate_MC_S_bps / S));
    P_total_S_MC = P_user + P_SAT_circuit + P_feeder_SAT_S_MC;
    if P_total_S_MC > 0
        EE_MC_SSave(IterLarge) = SumRate_MC_S_bps / P_total_S_MC;
    end
    % --- EE for APs Only (MC) ---
    SumRate_MC_A_bps = sum(RateMCASave(IterLarge,:)) * 1e6;
    P_fh_AP_A_MC = M * (P_0_AP + P_bt_AP * (SumRate_MC_A_bps / M));
    P_total_A_MC = P_user + P_AP_circuit + P_fh_AP_A_MC;
    if P_total_A_MC > 0
        EE_MC_ASave(IterLarge) = SumRate_MC_A_bps / P_total_A_MC;
    end
end
% Plotting results (same as original with updated legends)
StepSize = 100;
yaxis = linspace(0,1,NbrLargeFade);
figure;
plot(sort(sum(RateMCBothSASave,2),'ascend'),yaxis,'r-', 'LineWidth',1);
hold on
plot(sort(sum(RateCFBothSASave,2),'ascend'),yaxis,'ro','MarkerIndices', 1:StepSize:NbrLargeFade);
hold on
plot(sort(sum(RateMCSSave,2),'ascend'),yaxis,'k-.', 'LineWidth',1);
hold on
plot(sort(sum(RateCFSSave,2),'ascend'),yaxis,'k+','MarkerIndices', 1:StepSize:NbrLargeFade);
plot(sort(sum(RateMCASave,2),'ascend'),yaxis,'b--', 'LineWidth',1);
hold on
plot(sort(sum(RateCFASave,2),'ascend'),yaxis,'b*','MarkerIndices', 1:StepSize:NbrLargeFade);
legend('Monte Carlo, Multi-Sat.-Terrest.','Closed-Form, Multi-Sat.-Terrest.','Monte Carlo, Multi-Sat.','Closed-Form, Multi-Sat.','Monte Carlo, Terrest.','Closed-Form, Terrest.');
xlabel('Sum Data Throughput [Mbps]');
ylabel('CDF');
title(sprintf('Multi-Satellite System Performance (S=%d satellites, P=%d antennas/AP)', S, P));
grid on; box on;
figure;
plot(sort(min(RateMCBothSASave,[],2),'ascend'),yaxis,'r-', 'LineWidth',1);
hold on
plot(sort(min(RateCFBothSASave,[],2),'ascend'),yaxis,'ro','MarkerIndices', 1:StepSize:NbrLargeFade);
plot(sort(min(RateMCSSave,[],2),'ascend'),yaxis,'k-.', 'LineWidth',1);
hold on
plot(sort(min(RateCFSSave,[],2),'ascend'),yaxis,'k+','MarkerIndices', 1:StepSize:NbrLargeFade);
plot(sort(min(RateMCASave,[],2),'ascend'),yaxis,'b--', 'LineWidth',1);
hold on
plot(sort(min(RateCFASave,[],2),'ascend'),yaxis,'b*','MarkerIndices', 1:StepSize:NbrLargeFade);
legend('Monte Carlo, Multi-Sat.-Terrest.','Closed-Form, Multi-Sat.-Terrest.','Monte Carlo, Multi-Sat.','Closed-Form, Multi-Sat.','Monte Carlo, Terrest.','Closed-Form, Terrest.');
xlabel('Minimum Ergodic Data Throughput [Mbps]');
ylabel('CDF');
title(sprintf('Multi-Satellite System Performance - Minimum Rate (S=%d satellites, P=%d antennas/AP)', S, P));
grid on; box on;
% MODIFIED: Plot for Energy Efficiency to include Monte Carlo results
figure;
plot(sort(EE_MC_BothSASave,'ascend')/1e6, yaxis,'r-', 'LineWidth',1); % Convert to Mbits/Joule
hold on
plot(sort(EE_CF_BothSASave,'ascend')/1e6, yaxis,'ro','MarkerIndices', 1:StepSize:NbrLargeFade);
hold on
plot(sort(EE_MC_SSave,'ascend')/1e6, yaxis,'k-.', 'LineWidth',1);
hold on
plot(sort(EE_CF_SSave,'ascend')/1e6, yaxis,'k+','MarkerIndices', 1:StepSize:NbrLargeFade);
hold on
plot(sort(EE_MC_ASave,'ascend')/1e6, yaxis,'b--', 'LineWidth',1);
hold on
plot(sort(EE_CF_ASave,'ascend')/1e6, yaxis,'b*','MarkerIndices', 1:StepSize:NbrLargeFade);
legend('Monte Carlo, Multi-Sat.-Terrest.','Closed-Form, Multi-Sat.-Terrest.','Monte Carlo, Multi-Sat.','Closed-Form, Multi-Sat.','Monte Carlo, Terrest.','Closed-Form, Terrest.');
xlabel('Energy Efficiency [Mbits/Joule]');
ylabel('CDF');
title(sprintf('Energy Efficiency Comparison (S=%d satellites, P=%d antennas/AP)', S, P));
grid on; box on;
% Display average performance improvement
fprintf('\n=== Performance Summary ===\n');
fprintf('Number of satellites: %d\n', S);
fprintf('Number of antennas per AP: %d\n', P);
fprintf('Average sum rate improvement (Sat+AP vs AP only): %.2f%%\n', ...
    100*(mean(sum(RateCFBothSASave,2))/mean(sum(RateCFASave,2)) - 1));
fprintf('Average min rate improvement (Sat+AP vs AP only): %.2f%%\n', ...
    100*(mean(min(RateCFBothSASave,[],2))/mean(min(RateCFASave,[],2)) - 1));
fprintf('Average energy efficiency improvement (Sat+AP vs AP only): %.2f%%\n', ...
    100*(mean(EE_CF_BothSASave)/mean(EE_CF_ASave) - 1));
fprintf('Average energy efficiency improvement (Sat+AP vs AP only) - MC: %.2f%%\n', ...
    100*(mean(EE_MC_BothSASave)/mean(EE_MC_ASave) - 1));