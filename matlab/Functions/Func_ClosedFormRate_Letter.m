function RateCF = Func_ClosedFormRate_Letter(RAll, PhiMatrixS, GammaMatrixA, BETAA, LoSChannels, power_f, Pus, B, tau, tauc, K, L, sigma2s, sigma2a, modeS, modeA, P, AssociationMatrix)
% Multi-satellite, multi-antenna AP closed-form rate calculation

% Inputs:
% RAll = Spatial correlation matrices between users and satellites (N x N x K x L)
% PhiMatrixS = Inverse satellite correlation matrices (N x N x K x L)
% GammaMatrixA = Variance of the AP channel estimates (M x K)
% BETAA = Large-scale fading coefficients between users and APs (M x K)
% LoSChannels = LoS channel components between users and satellites (K x N x L)
% power_f = Power allocation for each user (K)
% Pus = Uplink transmit power of each user to satellites
% B = System bandwidth
% tau = Length of pilot sequences
% tauc = Length of coherence block
% K = Number of users
% L = Number of satellites
% sigma2s = Noise variance at satellites
% sigma2a = Noise variance at APs
% modeS = Weighting factor for satellite contribution
% modeA = Weighting factor for AP contribution
% P = Number of antennas per AP
% AssociationMatrix = Matrix indicating connections between UEs and satellites/APs, size (K x (S + M))

% Outputs:
% RateCF = achievable rates for each user (K)

% Notes:
% ADDED: P - Number of antennas per AP
% AssociationMatrix is used to determine which APs / Satellites serve which UEs.
% - First num_sats columns: connections to satellites
% - Next num_aps columns: connections to APs

RateCF = zeros(K, 1);

for k = 1:K
  % Initialize aggregated terms for user k across all satellites
  LoSNormSqTotal = 0;
  TraceThetakTotal = 0;
  
  % Compute aggregated terms for numerator - sum across satellites serving user k
  for l = 1:L
    LoSNormSqTotal = LoSNormSqTotal + norm(squeeze(LoSChannels(k, :, l)), 2)^2 * AssociationMatrix(k, l);
    Thetak_s = squeeze(RAll(:, :, k, l)) * squeeze(PhiMatrixS(:, :, k, l)) * squeeze(RAll(:, :, k, l));
    % Thetak_s = squeeze(Thetak_l_Precomp(:, :, k, l));
    TraceThetakTotal = TraceThetakTotal + trace(Thetak_s) * AssociationMatrix(k, l);
  end
  
  % Numerator calculation (desired signal power)
  % MODIFIED: AP term is scaled by P, the number of antennas per AP; also added AssociationMatrix
  TempNumk = modeS * (LoSNormSqTotal + Pus * tau * TraceThetakTotal) + modeA * P * AssociationMatrix(k, L + 1:end) * GammaMatrixA(:, k);
  Numk = power_f(k) * abs(TempNumk)^2;
  
  % Denominator calculation (interference + noise)
  % MODIFIED: AP noise term is scaled by P; also added AssociationMatrix
  Denomk = modeS * (sigma2s * LoSNormSqTotal + sigma2s * Pus * tau * TraceThetakTotal) + modeA * sigma2a * P * AssociationMatrix(k, L + 1:end) * GammaMatrixA(:, k);
  
  % Interference from other users
  for kprime = 1:K
    % Inter-user interference through satellite LoS channels (only for k' ≠ k)
    if kprime ~= k
      % Tính sum trước: sum_{s=1}^S LoS_k_s^H * LoS_kprime_s (only for satellites serving both users)
      sum_LoS_cross = 0;
      for l = 1:L
        % Only consider interference if both users are served by satellite s
        LoS_kprime_s = squeeze(LoSChannels(kprime, :, l));
        LoS_k_s = squeeze(LoSChannels(k, :, l));
        sum_LoS_cross = sum_LoS_cross + AssociationMatrix(k, l) * AssociationMatrix(kprime, l) * conj(LoS_k_s) * LoS_kprime_s.';
      end
      % Lấy bình phương của sum: |sum_{s=1}^S LoS_k_s^H * LoS_kprime_s|^2
      Denomk = Denomk + modeS * power_f(kprime) * abs(sum_LoS_cross)^2;
    end
    
    % Additional satellite interference terms (for all k')
    for l = 1:L
      LoS_kprime_s = squeeze(LoSChannels(kprime, :, l));
      LoS_k_s = squeeze(LoSChannels(k, :, l));
      % Thetak_s = squeeze(Thetak_l_Precomp(:, :, k, l));
      Thetak_s = squeeze(RAll(:, :, k, l)) * squeeze(PhiMatrixS(:, :, k, l)) * squeeze(RAll(:, :, k, l));
      RAll_kprime_s = squeeze(RAll(:, :, kprime, l));
      association_factor = AssociationMatrix(k, l) * AssociationMatrix(kprime, l);
      
      % if association_factor ~= 0
      Denomk = Denomk + modeS * power_f(kprime) * Pus * tau * association_factor * abs(conj(LoS_kprime_s) * Thetak_s * LoS_kprime_s.');
      Denomk = Denomk + modeS * power_f(kprime) * association_factor * abs(conj(LoS_k_s) * RAll_kprime_s * LoS_k_s.');
      Denomk = Denomk + modeS * power_f(kprime) * Pus * tau * association_factor * trace(Thetak_s * RAll_kprime_s);
      % end
    end
    
    % MODIFIED: AP interference term with AssociationMatrix
    AP_interference = 0;
    for m = 1:size(BETAA, 1)  % M APs
      AP_interference = AP_interference + AssociationMatrix(k, L + m) * AssociationMatrix(kprime, L + m) * GammaMatrixA(m, k) * BETAA(m, kprime);
    end
    Denomk = Denomk + modeA * power_f(kprime) * P * AP_interference;
  end
  
  % BUG FIX: the trace terms are real in exact arithmetic (Hermitian PSD
  % products) but carry ~1e-18 imaginary round-off, which made every rate - and
  % every objective - complex. MATLAB sorts/compares complex numbers by
  % magnitude, so sort_population ranked a fitness of -5 above 3 on the
  % penalised objectives. Drop the round-off.
  Denomk = real(Denomk);

  % Rate calculation
  RateCF(k) = B * (1 - tau / tauc) * log2(1 + Numk / Denomk);
  if Denomk == 0
    RateCF(k) = 0;
  end
end
end