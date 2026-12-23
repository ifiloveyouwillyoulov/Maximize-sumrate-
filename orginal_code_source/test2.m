% Demo Multi-Satellite Closed-form Monte-Carlo
clc; clear; close all;
rng('default');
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
N = 100;        % Number of antennas per satellite
S = 2;          % Number of satellites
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
NbrLargeFade = 100; % Number of large-scale fading realizations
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

% Initialize result storage matrices (THAY ĐỔI ĐỂ SO SÁNH COMBINERS)
GMatrixS = zeros(N,K,S,NbrSmallFade);
GMatrixA = zeros(P,M,K,NbrSmallFade);

% Kịch bản gốc (Same combining for both satellite and AP)
RateMMSEBothSave = zeros(NbrLargeFade,K);
RateRZFBothSave = zeros(NbrLargeFade,K);
RateMRCBothSave = zeros(NbrLargeFade,K);

% ADDED: Các kịch bản kết hợp mới (Mixed combining strategies)
RateMRCMMSESave = zeros(NbrLargeFade,K);  % MRC-MMSE: MRC cho satellite, MMSE cho AP
RateMRCRZFSave = zeros(NbrLargeFade,K);   % MRC-RZF: MRC cho satellite, RZF cho AP
RateRZFMRCSave = zeros(NbrLargeFade,K);   % RZF-MRC: RZF cho satellite, MRC cho AP
RateMMSEMRCSave = zeros(NbrLargeFade,K);  % MMSE-MRC: MMSE cho satellite, MRC cho AP

%% ADDED: Initialize result storage for Energy Efficiency
% Kịch bản gốc
EE_MRC_Save = zeros(NbrLargeFade,1);
EE_RZF_Save = zeros(NbrLargeFade,1);
EE_MMSE_Save = zeros(NbrLargeFade,1);

% ADDED: Energy Efficiency cho các kịch bản kết hợp
EE_MRC_MMSE_Save = zeros(NbrLargeFade,1);
EE_MRC_RZF_Save = zeros(NbrLargeFade,1);
EE_RZF_MRC_Save = zeros(NbrLargeFade,1);
EE_MMSE_MRC_Save = zeros(NbrLargeFade,1);

for IterLarge = 1:NbrLargeFade
    if mod(IterLarge, 10) == 0
        fprintf('Large-scale iteration: %d/%d\n', IterLarge, NbrLargeFade);
    end
    
    % Generate random AP and user positions (same as original)
    AP = unifrnd(-D/2, D/2, M, 2);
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
    
    AssociationMatrix = ones(K, S + M);
    [CMatrixA, GammaMatrixA, GammaMatrixS, PhiMatrixS, PhiMatrixA] = Func_C_Gamma_Letter_CV(M,N,K,S,P,Pua,Pus, tau, BETAA, RAll,sigma2a, sigma2s, AssociationMatrix);
    
    %% Compute channel estimates and combining vectors

    %% MODIFIED: Training noise generation for P antennas per AP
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

    % Pre-compute Combining Vectors
    GEstMatrixS_MMSE = zeros(N,K,S,NbrSmallFade);
    GEstMatrixS_RZF = zeros(N,K,S,NbrSmallFade);
    GEstMatrixA_MMSE = zeros(P,M,K,NbrSmallFade);
    GEstMatrixA_RZF = zeros(P,M,K,NbrSmallFade);

    %% Compute Combining Vectors for each small-scale fading realization
    for IterLoop = 1:NbrSmallFade
        % Satellite Combining Vectors (satellites với N antennas)
        for s = 1:S
            TempS = GEstMatrixS(:,:,s,IterLoop);  % N x K
            % GammaMatrixS_NN: NxN diagonal matrix for MMSE
            GammaMatrixS_NN = zeros(N,N);
            for k = 1:K
                GammaMatrixS_NN = GammaMatrixS_NN + GammaMatrixS(:,:,k,s);
            end
            % Use pinv for stability
            GEstMatrixS_RZF(:,:,s,IterLoop)  = TempS * pinv(TempS'*TempS + (sigma2s/power_fmax)*eye(K));
            GEstMatrixS_MMSE(:,:,s,IterLoop) = pinv(TempS*TempS' + GammaMatrixS_NN + (sigma2s/power_fmax)*eye(N))*TempS;
        end
        
        % AP Combining Vectors (M APs, mỗi AP có P antennas)
        for m = 1:M
            TempA = squeeze(GEstMatrixA(:, m, :, IterLoop));  % Kích thước là [P, K]
            % GammaMatrixA_PP: PxP diagonal matrix for MMSE
            GammaMatrixA_PP = zeros(P,P);
            for k = 1:K
                GammaMatrixA_PP = GammaMatrixA_PP + PhiMatrixA(:,:,m,k);
            end
            
            Result_RZF = TempA * pinv(TempA'*TempA + (sigma2a/power_fmax)*eye(K)); % Use pinv for stability (K > P)
            Result_MMSE = pinv(TempA*TempA' + GammaMatrixA_PP + (sigma2a/power_fmax)*eye(P))*TempA;

            GEstMatrixA_RZF(:,m,:,IterLoop)  = Result_RZF;
            GEstMatrixA_MMSE(:,m,:,IterLoop) = Result_MMSE;    
        end
    end

    %% Rate calculations for all scenarios
    modeS = 1; modeA = 1;
    
    % Kịch bản gốc (Same combining for both satellite and AP)
    RateMRCBothSave(IterLarge,:)   = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    RateRZFBothSave(IterLarge,:)   = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_RZF, GEstMatrixA_RZF, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    RateMMSEBothSave(IterLarge,:)  = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_MMSE, GEstMatrixA_MMSE, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);

    % ADDED: Các kịch bản kết hợp mới
    % MRC-MMSE: MRC cho satellite, MMSE cho AP
    RateMRCMMSESave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA_MMSE, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    
    % MRC-RZF: MRC cho satellite, RZF cho AP
    RateMRCRZFSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA_RZF, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    
    % RZF-MRC: RZF cho satellite, MRC cho AP
    RateRZFMRCSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_RZF, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
    
    % MMSE-MRC: MMSE cho satellite, MRC cho AP
    RateMMSEMRCSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_MMSE, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);

    %% ADDED: Energy Efficiency Calculation
    % --- Power Consumption Calculation (Common for all scenarios) ---
    P_user = sum(power_f / gamma + P_tc_UE);
    P_AP_circuit = M * P * P_tc_AP;
    P_SAT_circuit = S * N * P_tc_SAT;
    
    % --- EE for MRC-MRC (Both) ---
    SumRate_MRC_bps = sum(RateMRCBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_MRC = M * (P_0_AP + P_bt_AP * (SumRate_MRC_bps / M));
    P_feeder_SAT_MRC = S * (P_0_SAT + P_bt_SAT * (SumRate_MRC_bps / S));
    P_total_MRC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MRC + P_feeder_SAT_MRC;
    if P_total_MRC > 0
        EE_MRC_Save(IterLarge) = SumRate_MRC_bps / P_total_MRC;
    end
    
    % --- EE for RZF-RZF (Both) ---
    SumRate_RZF_bps = sum(RateRZFBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_RZF = M * (P_0_AP + P_bt_AP * (SumRate_RZF_bps / M));
    P_feeder_SAT_RZF = S * (P_0_SAT + P_bt_SAT * (SumRate_RZF_bps / S));
    P_total_RZF = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_RZF + P_feeder_SAT_RZF;
    if P_total_RZF > 0
        EE_RZF_Save(IterLarge) = SumRate_RZF_bps / P_total_RZF;
    end
    
    % --- EE for MMSE-MMSE (Both) ---
    SumRate_MMSE_bps = sum(RateMMSEBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_MMSE = M * (P_0_AP + P_bt_AP * (SumRate_MMSE_bps / M));
    P_feeder_SAT_MMSE = S * (P_0_SAT + P_bt_SAT * (SumRate_MMSE_bps / S));
    P_total_MMSE = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MMSE + P_feeder_SAT_MMSE;
    if P_total_MMSE > 0
        EE_MMSE_Save(IterLarge) = SumRate_MMSE_bps / P_total_MMSE;
    end
    
    %% ADDED: Energy Efficiency cho các kịch bản kết hợp
    % --- EE for MRC-MMSE ---
    SumRate_MRC_MMSE_bps = sum(RateMRCMMSESave(IterLarge,:)) * 1e6;
    P_fh_AP_MRC_MMSE = M * (P_0_AP + P_bt_AP * (SumRate_MRC_MMSE_bps / M));
    P_feeder_SAT_MRC_MMSE = S * (P_0_SAT + P_bt_SAT * (SumRate_MRC_MMSE_bps / S));
    P_total_MRC_MMSE = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MRC_MMSE + P_feeder_SAT_MRC_MMSE;
    if P_total_MRC_MMSE > 0
        EE_MRC_MMSE_Save(IterLarge) = SumRate_MRC_MMSE_bps / P_total_MRC_MMSE;
    end
    
    % --- EE for MRC-RZF ---
    SumRate_MRC_RZF_bps = sum(RateMRCRZFSave(IterLarge,:)) * 1e6;
    P_fh_AP_MRC_RZF = M * (P_0_AP + P_bt_AP * (SumRate_MRC_RZF_bps / M));
    P_feeder_SAT_MRC_RZF = S * (P_0_SAT + P_bt_SAT * (SumRate_MRC_RZF_bps / S));
    P_total_MRC_RZF = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MRC_RZF + P_feeder_SAT_MRC_RZF;
    if P_total_MRC_RZF > 0
        EE_MRC_RZF_Save(IterLarge) = SumRate_MRC_RZF_bps / P_total_MRC_RZF;
    end
    
    % --- EE for RZF-MRC ---
    SumRate_RZF_MRC_bps = sum(RateRZFMRCSave(IterLarge,:)) * 1e6;
    P_fh_AP_RZF_MRC = M * (P_0_AP + P_bt_AP * (SumRate_RZF_MRC_bps / M));
    P_feeder_SAT_RZF_MRC = S * (P_0_SAT + P_bt_SAT * (SumRate_RZF_MRC_bps / S));
    P_total_RZF_MRC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_RZF_MRC + P_feeder_SAT_RZF_MRC;
    if P_total_RZF_MRC > 0
        EE_RZF_MRC_Save(IterLarge) = SumRate_RZF_MRC_bps / P_total_RZF_MRC;
    end
    
    % --- EE for MMSE-MRC ---
    SumRate_MMSE_MRC_bps = sum(RateMMSEMRCSave(IterLarge,:)) * 1e6;
    P_fh_AP_MMSE_MRC = M * (P_0_AP + P_bt_AP * (SumRate_MMSE_MRC_bps / M));
    P_feeder_SAT_MMSE_MRC = S * (P_0_SAT + P_bt_SAT * (SumRate_MMSE_MRC_bps / S));
    P_total_MMSE_MRC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MMSE_MRC + P_feeder_SAT_MMSE_MRC;
    if P_total_MMSE_MRC > 0
        EE_MMSE_MRC_Save(IterLarge) = SumRate_MMSE_MRC_bps / P_total_MMSE_MRC;
    end
end

%% PLOTTING RESULTS

% --- PLOT 1: Sum Throughput Comparison ---
yaxis = linspace(0,1,NbrLargeFade);
figure('Position', [100, 100, 800, 600]);
hold on; grid on; box on;

% Kịch bản gốc
plot(sort(sum(RateMRCBothSave,2),'ascend'),yaxis,'r-', 'LineWidth',2);
plot(sort(sum(RateRZFBothSave,2),'ascend'),yaxis,'m-', 'LineWidth',2);
plot(sort(sum(RateMMSEBothSave,2),'ascend'),yaxis,'b-', 'LineWidth',2);

% Kịch bản kết hợp
plot(sort(sum(RateMRCMMSESave,2),'ascend'),yaxis,'g--', 'LineWidth',1.5);
plot(sort(sum(RateMRCRZFSave,2),'ascend'),yaxis,'c--', 'LineWidth',1.5);
plot(sort(sum(RateRZFMRCSave,2),'ascend'),yaxis,'k--', 'LineWidth',1.5);
plot(sort(sum(RateMMSEMRCSave,2),'ascend'),yaxis,'y--', 'LineWidth',1.5);

xlabel('Sum Data Throughput [Mbps]', 'FontSize', 12);
ylabel('CDF', 'FontSize', 12);
legend('MRC-MRC','RZF-RZF','MMSE-MMSE','MRC-MMSE','MRC-RZF','RZF-MRC','MMSE-MRC', 'Location', 'southeast');
title('Sum Throughput Comparison', 'FontSize', 14);
set(gca, 'FontSize', 10);

% --- PLOT 2: Min Throughput Comparison ---
figure('Position', [200, 100, 800, 600]);
hold on; grid on; box on;

% Kịch bản gốc
plot(sort(min(RateMRCBothSave,[],2),'ascend'),yaxis,'r-', 'LineWidth',2);
plot(sort(min(RateRZFBothSave,[],2),'ascend'),yaxis,'m-', 'LineWidth',2);
plot(sort(min(RateMMSEBothSave,[],2),'ascend'),yaxis,'b-', 'LineWidth',2);

% Kịch bản kết hợp
plot(sort(min(RateMRCMMSESave,[],2),'ascend'),yaxis,'g--', 'LineWidth',1.5);
plot(sort(min(RateMRCRZFSave,[],2),'ascend'),yaxis,'c--', 'LineWidth',1.5);
plot(sort(min(RateRZFMRCSave,[],2),'ascend'),yaxis,'k--', 'LineWidth',1.5);
plot(sort(min(RateMMSEMRCSave,[],2),'ascend'),yaxis,'y--', 'LineWidth',1.5);

xlabel('Min Data Throughput [Mbps]', 'FontSize', 12);
ylabel('CDF', 'FontSize', 12);
legend('MRC-MRC','RZF-RZF','MMSE-MMSE','MRC-MMSE','MRC-RZF','RZF-MRC','MMSE-MRC', 'Location', 'southeast');
title('Min User Throughput Comparison', 'FontSize', 14);
set(gca, 'FontSize', 10);

% --- PLOT 3: Energy Efficiency Comparison ---
figure('Position', [300, 100, 800, 600]);
hold on; grid on; box on;

% Kịch bản gốc
plot(sort(EE_MRC_Save,'ascend')/1e6, yaxis,'r-', 'LineWidth',2);
plot(sort(EE_RZF_Save,'ascend')/1e6, yaxis,'m-', 'LineWidth',2);
plot(sort(EE_MMSE_Save,'ascend')/1e6, yaxis,'b-', 'LineWidth',2);

% Kịch bản kết hợp
plot(sort(EE_MRC_MMSE_Save,'ascend')/1e6, yaxis,'g--', 'LineWidth',1.5);
plot(sort(EE_MRC_RZF_Save,'ascend')/1e6, yaxis,'c--', 'LineWidth',1.5);
plot(sort(EE_RZF_MRC_Save,'ascend')/1e6, yaxis,'k--', 'LineWidth',1.5);
plot(sort(EE_MMSE_MRC_Save,'ascend')/1e6, yaxis,'y--', 'LineWidth',1.5);

xlabel('Energy Efficiency [Mbits/Joule]', 'FontSize', 12);
ylabel('CDF', 'FontSize', 12);
legend('MRC-MRC','RZF-RZF','MMSE-MMSE','MRC-MMSE','MRC-RZF','RZF-MRC','MMSE-MRC', 'Location', 'southeast');
title('Energy Efficiency Comparison', 'FontSize', 14);
set(gca, 'FontSize', 10);

%% Summary Statistics
fprintf('\n=== SIMULATION RESULTS SUMMARY ===\n');
fprintf('Number of Large-scale Fading Realizations: %d\n', NbrLargeFade);
fprintf('Number of Small-scale Fading Realizations: %d\n', NbrSmallFade);
fprintf('Number of APs: %d, Antennas per AP: %d\n', M, P);
fprintf('Number of Satellites: %d, Antennas per Satellite: %d\n', S, N);
fprintf('Number of Users: %d\n', K);

fprintf('\n--- Average Sum Throughput [Mbps] ---\n');
fprintf('MRC-MRC:    %.2f\n', mean(sum(RateMRCBothSave,2)));
fprintf('RZF-RZF:    %.2f\n', mean(sum(RateRZFBothSave,2)));
fprintf('MMSE-MMSE:  %.2f\n', mean(sum(RateMMSEBothSave,2)));
fprintf('MRC-MMSE:   %.2f\n', mean(sum(RateMRCMMSESave,2)));
fprintf('MRC-RZF:    %.2f\n', mean(sum(RateMRCRZFSave,2)));
fprintf('RZF-MRC:    %.2f\n', mean(sum(RateRZFMRCSave,2)));
fprintf('MMSE-MRC:   %.2f\n', mean(sum(RateMMSEMRCSave,2)));

fprintf('\n--- Average Min User Throughput [Mbps] ---\n');
fprintf('MRC-MRC:    %.2f\n', mean(min(RateMRCBothSave,[],2)));
fprintf('RZF-RZF:    %.2f\n', mean(min(RateRZFBothSave,[],2)));
fprintf('MMSE-MMSE:  %.2f\n', mean(min(RateMMSEBothSave,[],2)));
fprintf('MRC-MMSE:   %.2f\n', mean(min(RateMRCMMSESave,[],2)));
fprintf('MRC-RZF:    %.2f\n', mean(min(RateMRCRZFSave,[],2)));
fprintf('RZF-MRC:    %.2f\n', mean(min(RateRZFMRCSave,[],2)));
fprintf('MMSE-MRC:   %.2f\n', mean(min(RateMMSEMRCSave,[],2)));

fprintf('\n--- Average Energy Efficiency [Mbits/Joule] ---\n');
fprintf('MRC-MRC:    %.2f\n', mean(EE_MRC_Save)/1e6);
fprintf('RZF-RZF:    %.2f\n', mean(EE_RZF_Save)/1e6);
fprintf('MMSE-MMSE:  %.2f\n', mean(EE_MMSE_Save)/1e6);
fprintf('MRC-MMSE:   %.2f\n', mean(EE_MRC_MMSE_Save)/1e6);
fprintf('MRC-RZF:    %.2f\n', mean(EE_MRC_RZF_Save)/1e6);
fprintf('RZF-MRC:    %.2f\n', mean(EE_RZF_MRC_Save)/1e6);
fprintf('MMSE-MRC:   %.2f\n', mean(EE_MMSE_MRC_Save)/1e6);
fprintf('=====================================\n');