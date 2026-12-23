function RateMC = Func_MonteCarloRate_Letter(GMatrixS, GMatrixA, GEstMatrixS, GEstMatrixA, ULNoiseS, ULNoiseA, power_f, B, tau, tauc, K, L, modeS, modeA)
% Monte Carlo rate calculation for multi-antenna APs and satellites

RateMC = zeros(K, 1);

for k = 1:K
  % --- Phần đóng góp của Vệ tinh (Satellite Contribution) - Logic từ Code 2 ---
  % Khởi tạo các biến tổng hợp cho tín hiệu và nhiễu từ vệ tinh
  zkk_sat = 0; % size (1 x NbrSmallFade)
  
  % Vòng lặp qua từng vệ tinh để tổng hợp tín hiệu mong muốn
  for l = 1:L
    ukconj_s = conj(squeeze(GEstMatrixS(:, k, l, :)));  % Kích thước: (N x NbrSmallFade)
    gk_s = squeeze(GMatrixS(:, k, l, :));               % Kích thước: (N x NbrSmallFade)
    zkk_s_contrib = sum(ukconj_s .* gk_s, 1);           % Kích thước: (1 x NbrSmallFade)
    zkk_sat = zkk_sat + zkk_s_contrib;
  end
  
  % --- Phần đóng góp của AP (AP Contribution) - Logic từ Code 1 ---
  % umkconj_ap và gmk_ap có kích thước P x M x NbrSmallFade
  umkconj_ap = conj(squeeze(GEstMatrixA(:, :, k, :)));
  gmk_ap = squeeze(GMatrixA(:, :, k, :));
  % Tổng hợp trên các anten mỗi AP (chiều 1) và các AP (chiều 2)
  zkk_ap = squeeze(sum(sum(umkconj_ap .* gmk_ap, 1), 2));
  
  % --- Tín hiệu mong muốn (Desired signal) ---
  zkk = modeS * zkk_sat + modeA * zkk_ap;
  Numk = power_f(k) * abs(mean(zkk(:)))^2;
  
  % --- Tính toán nhiễu (Noise Calculation) ---
  % Nhiễu từ vệ tinh - Logic từ Code 2
  noise_sat_contrib = 0;
  for l = 1:L
    ukconj_s = conj(squeeze(GEstMatrixS(:, k, l, :))); % size (N x NbrSmallFade)
    % ULNoiseS có kích thước (N x S x NbrSmallFade)
    noise_s_contrib = sum(ukconj_s .* squeeze(ULNoiseS(:, l, :)), 1); % size (1 x NbrSmallFade)
    noise_sat_contrib = noise_sat_contrib + noise_s_contrib;
  end
  Denomk = modeS * mean(abs(noise_sat_contrib(:)).^2);
  
  noise_ap_contrib = squeeze(sum(sum(umkconj_ap .* ULNoiseA, 1), 2));
  Denomk = Denomk + modeA * mean(abs(noise_ap_contrib(:)).^2);
  
  % --- Tính toán giao thoa (Interference Calculation) ---
  for kprime = 1:K
    % Giao thoa từ vệ tinh - Logic từ Code 2
    zkkprime_sat = 0;
    for l = 1:L
      ukconj_s = conj(squeeze(GEstMatrixS(:, k, l, :)));
      gkprime_s = squeeze(GMatrixS(:, kprime, l, :));
      interference_s = sum(ukconj_s .* gkprime_s, 1);
      zkkprime_sat = zkkprime_sat + interference_s;
    end
    
    % Giao thoa từ AP - Logic từ Code 1
    gmkprime_ap = squeeze(GMatrixA(:, :, kprime, :));
    zkkprime_ap = squeeze(sum(sum(umkconj_ap .* gmkprime_ap, 1), 2));
    
    % Tổng giao thoa từ người dùng k'
    zkkprime = modeS * zkkprime_sat + modeA * zkkprime_ap;
    
    Temp = power_f(kprime) * mean(abs(zkkprime(:)).^2);
    Denomk = Denomk + Temp;
  end
  
  % Trừ đi công suất tín hiệu mong muốn đã được tính trong vòng lặp giao thoa
  Denomk = Denomk - Numk;
  
  % --- Tính toán tốc độ cuối cùng (Final Rate Calculation) - ĐÃ SỬA LỖI ---
  RateMC(k) = B * (1 - tau / tauc) * log2(1 + Numk / Denomk);
end
end