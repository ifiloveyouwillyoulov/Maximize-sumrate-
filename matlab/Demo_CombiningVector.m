% Demo Multi-Satellite Monte-Carlo - So sánh các phương pháp Combining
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
K = 10;         % Number of users
N = 100;        % Number of antennas per satellite
S = 2;          % Number of satellites (Đa vệ tinh)
P = 2;          % Number of antennas per AP (AP nhiều anten)

% Simulation parameters
NbrLargeFade = 200; % Number of large-scale fading realizations
NbrSmallFade = 200;   % Number of small-scale fading realizations
D = 20; % km2

% Communication parameters
f = 20000;      % Frequency in MHz
fc = f/1e3;     % in GHz
lambdaWave = 3e8/(fc*1e9); % Wavelength in m
dH = lambdaWave; % Antenna spacing
MH = sqrt(N);   % Assuming square array for satellites
B = 100;        % Bandwidth in MHz
tau = K;        % Number of pilots
tauc = 5000;    % Length of coherence block

% AP and user heights
hbs = 35;       % AP height in m
hut = 1.5;      % user height in m
h = 5;          % Average building
W = 20;         % Average street width
L1 = 161.04 - 7.1*log10(W) + 7.5*log10(h) - (24.37 - 3.7*(h/hbs)^2)*log10(hbs) ...
     - (3.2*((log10(hut))^2) - 4.97) - (43.42 - 3.1*log10(hbs))*3;

% Power and noise parameters
power_fmax = 10^(5/10); % Maximum transmit power
GA = 5; % gain at AP in dBi %<-- Đồng bộ với file MonteCarlo
GSRX = 26.9;    % gain at satellite in dBi
NFA = 7;        % noise figure at AP
NFS = 1.2;      % noise figure at satellite
Pda = power_fmax; % downlink power at AP
Pds = power_fmax; % downlink power at sat
Pua = Pda;      % uplink power at AP
Pus = Pds;      % uplink power at sat
StepVal = 1; %<-- Đồng bộ với file MonteCarlo
sigma2a = StepVal*(10^((-203.975+10*log10(B*10^6)+NFA)/10))/(10^(2*GA/10));
sigma2s = StepVal*(10^((-203.975+10*log10(B*10^6)+NFS)/10))/(10^((GA+GSRX)/10));

%% ADDED: Energy Efficiency Parameters (from Demo_MonteCarloClosedForm_Letter.m)
gamma = 0.4;                  % Power amplifier efficiency
P_tc_UE = 0.1;                % Circuit power per UE (W)
P_tc_AP = 0.2;                % Circuit power per AP antenna (W)
P_tc_SAT = 0.6;               % Circuit power per satellite antenna (W)
P_0_AP = 0.825;               % Fixed backhaul power per AP (W)
P_bt_AP = 0.25e-9;            % Traffic-dependent power per AP (W per bit/s)
P_0_SAT = 1.0;                % Fixed feeder power per satellite (W)
P_bt_SAT = 10e-9;             % Traffic-dependent power per satellite (W per bit/s)

% Satellite parameters
RE = 6371e3; % Earth radius
h0 = 400e3; % Satellite altitude

% Define multiple satellite positions
SatellitePositions = [
    300e3, 300e3, h0;     % Satellite 1
    200e3, 400e3, h0;     % Satellite 2
    400e3, 200e3, h0      % Satellite 3
];

% Shadow fading parameters
sigma_shda = 8; % in dB
sigma_shds = 2.7; % in dB
xi = ((15*pi)/180)^2; % 15 degree
sigmav1 = xi;

% Initialize result storage matrices (THAY ĐỔI ĐỂ SO SÁNH COMBINERS)
GMatrixS = zeros(N,K,S,NbrSmallFade);
GMatrixA = zeros(P,M,K,NbrSmallFade);

RateMMSEBothSave = zeros(NbrLargeFade,K);
RateRZFBothSave = zeros(NbrLargeFade,K);
RateMRCBothSave = zeros(NbrLargeFade,K);
RateMRCMMSEBothSave = zeros(NbrLargeFade,K);
RateMRCRZFBothSave = zeros(NbrLargeFade,K);
RateRZFMRCSave = zeros(NbrLargeFade,K);
RateMMSEMRCSave = zeros(NbrLargeFade,K);


%% ADDED: Initialize result storage for Energy Efficiency
EE_MRC_Save = zeros(NbrLargeFade,1);
EE_RZF_Save = zeros(NbrLargeFade,1);
EE_MMSE_Save = zeros(NbrLargeFade,1);
EE_MRCMMSE_Save = zeros(NbrLargeFade,1);
EE_MRCRZF_Save = zeros(NbrLargeFade,1);
EE_RZFMRC_Save = zeros(NbrLargeFade,1);
EE_MMSEMRC_Save = zeros(NbrLargeFade,1);


for IterLarge =1:NbrLargeFade
    if mod(IterLarge, 10) == 0
        IterLarge
    end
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
    AssociationMatrix = ones(K, S + M);
    [CMatrixA, GammaMatrixA, GammaMatrixS, PhiMatrixS, PhiMatrixA] =  Func_C_Gamma_Letter_CV(M,N,K,S,P,Pua,Pus, tau, BETAA, RAll,sigma2a, sigma2s, AssociationMatrix);
    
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
%% Compute Combining Vectors for each small-scale fading realization
for IterLoop = 1:NbrSmallFade
    % Satellite Combining Vectors (1 satellite với N antennas)
    for s = 1:S
        TempS = squeeze(GEstMatrixS(:,:,s,IterLoop));  % N x K
        % GammaMatrixS_NN: NxN diagonal matrix for MMSE
        GammaMatrixS_NN = zeros(N,N);
        for k = 1:K
            GammaMatrixS_NN = GammaMatrixS_NN + squeeze(GammaMatrixS(:,:,k,s));
        end
        GEstMatrixS_RZF(:,:,s,IterLoop)  = TempS * pinv(TempS'*TempS + (sigma2s/power_fmax)*eye(K)); % Use pinv for stability
        GEstMatrixS_MMSE(:,:,s,IterLoop) = inv(TempS*TempS' + GammaMatrixS_NN + (sigma2s/power_fmax)*eye(N))*TempS;
    end
    
    % AP Combining Vectors (M APs, mỗi AP có P antennas)
    for m = 1:M
        TempA = squeeze(GEstMatrixA(:, m, :, IterLoop));  % Kích thước là [P, K]
        % GammaMatrixA_diag: PxP diagonal matrix for MMSE
        GammaMatrixA_PP = zeros(P,P);
        for k = 1:K
            GammaMatrixA_PP = GammaMatrixA_PP + squeeze(PhiMatrixA(:,:,m,k));
        end
        
        Result_RZF = TempA * pinv(TempA'*TempA + (sigma2a/power_fmax)*eye(K)); % Use pinv for stability (K > P)
        Result_MMSE = inv(TempA*TempA' + GammaMatrixA_PP + (sigma2a/power_fmax)*eye(P))*TempA;

        GEstMatrixA_RZF(:,m,:,IterLoop)  = Result_RZF;
        GEstMatrixA_MMSE(:,m,:,IterLoop) = Result_MMSE;    
    end
end

    
   %% Both Satellite and AP
   modeS = 1; modeA =1;
   % MRC-MRC
   RateMRCBothSave(IterLarge,:)   = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, S, modeS, modeA);
   % RZF-RZF
   RateRZFBothSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_RZF, GEstMatrixA_RZF,ULNoiseS, ULNoiseA, power_f,B,tau,tauc,K,S,modeS,modeA);
   % MMSE-MMSE
   RateMMSEBothSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_MMSE, GEstMatrixA_MMSE,ULNoiseS, ULNoiseA, power_f,B,tau,tauc,K,S,modeS,modeA);
   
   %% ADDED: Hybrid Scenarios
   % MRC-MMSE (Sat=MRC, AP=MMSE)
   RateMRCMMSEBothSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA_MMSE, ULNoiseS, ULNoiseA, power_f,B,tau,tauc,K,S,modeS,modeA);
   % MRC-RZF (Sat=MRC, AP=RZF)
   RateMRCRZFBothSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA_RZF, ULNoiseS, ULNoiseA, power_f,B,tau,tauc,K,S,modeS,modeA);
   % RZF-MRC (Sat=RZF, AP=MRC)
   RateRZFMRCSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_RZF, GEstMatrixA, ULNoiseS, ULNoiseA, power_f,B,tau,tauc,K,S,modeS,modeA);
   % MMSE-MRC (Sat=MMSE, AP=MRC)
   RateMMSEMRCSave(IterLarge,:) = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS_MMSE, GEstMatrixA, ULNoiseS, ULNoiseA, power_f,B,tau,tauc,K,S,modeS,modeA);


   %% ADDED: Energy Efficiency Calculation (Based on Monte Carlo Rates)
    % --- Power Consumption Calculation (Fixed part) ---
    P_user = sum(power_f / gamma + P_tc_UE);
    P_AP_circuit = M * P * P_tc_AP;
    P_SAT_circuit = S * N * P_tc_SAT;
    
    % --- EE for MRC (Both) ---
    SumRate_MRC_bps = sum(RateMRCBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_MRC = M * (P_0_AP + P_bt_AP * (SumRate_MRC_bps / M)); % Assume rate is split evenly
    P_feeder_SAT_MRC = S * (P_0_SAT + P_bt_SAT * (SumRate_MRC_bps / S)); % Assume rate is split evenly
    P_total_MRC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MRC + P_feeder_SAT_MRC;
    if P_total_MRC > 0
        EE_MRC_Save(IterLarge) = SumRate_MRC_bps / P_total_MRC;
    end
    
    % --- EE for RZF (Both) ---
    SumRate_RZF_bps = sum(RateRZFBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_RZF = M * (P_0_AP + P_bt_AP * (SumRate_RZF_bps / M));
    P_feeder_SAT_RZF = S * (P_0_SAT + P_bt_SAT * (SumRate_RZF_bps / S));
    P_total_RZF = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_RZF + P_feeder_SAT_RZF;
    if P_total_RZF > 0
        EE_RZF_Save(IterLarge) = SumRate_RZF_bps / P_total_RZF;
    end
    
    % --- EE for MMSE (Both) ---
    SumRate_MMSE_bps = sum(RateMMSEBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_MMSE = M * (P_0_AP + P_bt_AP * (SumRate_MMSE_bps / M));
    P_feeder_SAT_MMSE = S * (P_0_SAT + P_bt_SAT * (SumRate_MMSE_bps / S));
    P_total_MMSE = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MMSE + P_feeder_SAT_MMSE;
    if P_total_MMSE > 0
        EE_MMSE_Save(IterLarge) = SumRate_MMSE_bps / P_total_MMSE;
    end
    
    %% ADDED: EE for Hybrid Scenarios
    % --- EE for MRC-MMSE ---
    SumRate_MRCMMSE_bps = sum(RateMRCMMSEBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_MRCMMSE = M * (P_0_AP + P_bt_AP * (SumRate_MRCMMSE_bps / M));
    P_feeder_SAT_MRCMMSE = S * (P_0_SAT + P_bt_SAT * (SumRate_MRCMMSE_bps / S));
    P_total_MRCMMSE = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MRCMMSE + P_feeder_SAT_MRCMMSE;
    if P_total_MRCMMSE > 0
        EE_MRCMMSE_Save(IterLarge) = SumRate_MRCMMSE_bps / P_total_MRCMMSE;
    end
    
    % --- EE for MRC-RZF ---
    SumRate_MRCRZF_bps = sum(RateMRCRZFBothSave(IterLarge,:)) * 1e6;
    P_fh_AP_MRCRZF = M * (P_0_AP + P_bt_AP * (SumRate_MRCRZF_bps / M));
    P_feeder_SAT_MRCRZF = S * (P_0_SAT + P_bt_SAT * (SumRate_MRCRZF_bps / S));
    P_total_MRCRZF = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MRCRZF + P_feeder_SAT_MRCRZF;
    if P_total_MRCRZF > 0
        EE_MRCRZF_Save(IterLarge) = SumRate_MRCRZF_bps / P_total_MRCRZF;
    end

    % --- EE for RZF-MRC ---
    SumRate_RZFMRC_bps = sum(RateRZFMRCSave(IterLarge,:)) * 1e6;
    P_fh_AP_RZFMRC = M * (P_0_AP + P_bt_AP * (SumRate_RZFMRC_bps / M));
    P_feeder_SAT_RZFMRC = S * (P_0_SAT + P_bt_SAT * (SumRate_RZFMRC_bps / S));
    P_total_RZFMRC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_RZFMRC + P_feeder_SAT_RZFMRC;
    if P_total_RZFMRC > 0
        EE_RZFMRC_Save(IterLarge) = SumRate_RZFMRC_bps / P_total_RZFMRC;
    end

    % --- EE for MMSE-MRC ---
    SumRate_MMSEMRC_bps = sum(RateMMSEMRCSave(IterLarge,:)) * 1e6;
    P_fh_AP_MMSEMRC = M * (P_0_AP + P_bt_AP * (SumRate_MMSEMRC_bps / M));
    P_feeder_SAT_MMSEMRC = S * (P_0_SAT + P_bt_SAT * (SumRate_MMSEMRC_bps / S));
    P_total_MMSEMRC = P_user + P_AP_circuit + P_SAT_circuit + P_fh_AP_MMSEMRC + P_feeder_SAT_MMSEMRC;
    if P_total_MMSEMRC > 0
        EE_MMSEMRC_Save(IterLarge) = SumRate_MMSEMRC_bps / P_total_MMSEMRC;
    end
end

% --- UPDATED PLOT 1 ---
yaxis = linspace(0,1,NbrLargeFade);
figure;
hold on; grid on; box on;
plot(sort(sum(RateMRCBothSave,2),'ascend'),yaxis,'r-', 'LineWidth',1);
plot(sort(sum(RateRZFBothSave,2),'ascend'),yaxis,'m-x','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(sum(RateMMSEBothSave,2),'ascend'),yaxis,'b-o','MarkerIndices', 1:100:NbrLargeFade);
%% ADDED: Plots for Hybrid Scenarios
plot(sort(sum(RateMRCMMSEBothSave,2),'ascend'),yaxis,'g-s','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(sum(RateMRCRZFBothSave,2),'ascend'),yaxis,'c-d','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(sum(RateRZFMRCSave,2),'ascend'),yaxis,'k:p','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(sum(RateMMSEMRCSave,2),'ascend'),yaxis,'y--^','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);

xlabel('Sum Data Throughput [Mbps]');
ylabel('CDF');
%% ADDED: Updated Legend
legend('MRC-MRC','RZF-RZF','MMSE-MMSE', 'MRC-MMSE', 'MRC-RZF', 'RZF-MRC', 'MMSE-MRC');
grid on; box on;
% -----------------------


% --- UPDATED PLOT 2 ---
yaxis = linspace(0,1,NbrLargeFade);
figure;
hold on; grid on; box on;
plot(sort(min(RateMRCBothSave,[],2),'ascend'),yaxis,'r--', 'LineWidth',1);
plot(sort(min(RateRZFBothSave,[],2),'ascend'),yaxis,'m--x','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(min(RateMMSEBothSave,[],2),'ascend'),yaxis,'b--o','MarkerIndices', 1:100:NbrLargeFade);
%% ADDED: Plots for Hybrid Scenarios
plot(sort(min(RateMRCMMSEBothSave,[],2),'ascend'),yaxis,'g--s','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(min(RateMRCRZFBothSave,[],2),'ascend'),yaxis,'c--d','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(min(RateRZFMRCSave,[],2),'ascend'),yaxis,'k:p','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(min(RateMMSEMRCSave,[],2),'ascend'),yaxis,'y--^','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);

xlabel('Min Data Throughput [Mbps]');
ylabel('CDF');
%% ADDED: Updated Legend
legend('MRC-MRC','RZF-RZF','MMSE-MMSE', 'MRC-MMSE', 'MRC-RZF', 'RZF-MRC', 'MMSE-MRC');
grid on; box on;
% -----------------------

%% ADDED: PLOT 3 (Energy Efficiency)
figure;
hold on; grid on; box on;
plot(sort(EE_MRC_Save,'ascend')/1e6, yaxis,'r-', 'LineWidth',1); % Convert to Mbits/Joule
plot(sort(EE_RZF_Save,'ascend')/1e6, yaxis,'m-x','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(EE_MMSE_Save,'ascend')/1e6, yaxis,'b-o','MarkerIndices', 1:100:NbrLargeFade);
%% ADDED: Plots for Hybrid Scenarios
plot(sort(EE_MRCMMSE_Save,'ascend')/1e6, yaxis,'g-s','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(EE_MRCRZF_Save,'ascend')/1e6, yaxis,'c-d','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(EE_RZFMRC_Save,'ascend')/1e6, yaxis,'k:p','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);
plot(sort(EE_MMSEMRC_Save,'ascend')/1e6, yaxis,'y--^','MarkerIndices', 1:100:NbrLargeFade, 'LineWidth',1);

xlabel('Energy Efficiency [Mbits/Joule]');
ylabel('CDF');
%% ADDED: Updated Legend
legend('MRC-MRC','RZF-RZF','MMSE-MMSE', 'MRC-MMSE', 'MRC-RZF', 'RZF-MRC', 'MMSE-MRC');
grid on; box on;
title('Energy Efficiency Comparison');
% -----------------------