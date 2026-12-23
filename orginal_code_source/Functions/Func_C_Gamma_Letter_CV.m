function [CMatrixA, GammaMatrixA,GammaMatrixS, PhiMatrixS, PhiMatrixA] = Func_C_Gamma_Letter_CV(N, M, K, L, P, Pua, Pus, tau, BETAA, RAll, sigma2a, sigma2s, AssociationMatrix)

CMatrixA = zeros(N,K);       % AP channel estimation coefficients
GammaMatrixA = zeros(N,K);   % Variance of the AP channel estimates
GammaMatrixS = zeros(M,M,K,L); % Variance of the satellite channel estimates
PhiMatrixS = zeros(M,M,K,L); % Inverse satellite correlation matrices
PhiMatrixA = zeros(P,P,N,K); % Inverse AP correlation matrices (NEW)

IM = eye(M);
IP = eye(P); % NEW: Identity matrix for AP antennas

for k = 1:K
    %% AP channel estimation coefficients (C and Gamma are scalar per AP)
    for m = 1:N
        Numcmk = sqrt(Pua*tau) * BETAA(m,k) * AssociationMatrix(k, L + m); % Only consider if AP m serves user k
        Denocmk = Pua*tau*sum(BETAA(m,k)) * AssociationMatrix(k, L + m) + sigma2a; % Based on g_nk ~ CN(0, beta*I)
        CMatrixA(m,k) = Numcmk/Denocmk;
        if Denocmk == 0
            CMatrixA(m,k) = 0;
        end
        GammaMatrixA(m,k) = Numcmk*CMatrixA(m,k);
        
        % NEW: Calculate PhiMatrixA for APs (NLoS only model)
        % This matrix is analogous to PhiMatrixS for satellites but for APs.
        % It assumes an uncorrelated Rayleigh fading channel model: G_nk = beta_nk * I_P
        R_A_mk = BETAA(m,k) * IP;
        PhiMatrixA(:,:,m,k) = inv(Pua*tau*R_A_mk + sigma2a*IP)*BETAA(m,k)*sigma2a; % Store the scaled inverse
    end
    
    %% Satellite channel estimation for each satellite (unchanged)
    for l = 1:L
        if AssociationMatrix(k, l) == 0
            PhiMatrixS(:,:,k,l) = IM * sigma2s;
        else
            PhiMatrixS(:,:,k,l) = inv(Pus*tau*squeeze(RAll(:,:,k,l))*AssociationMatrix(k, l) + sigma2s*IM);
        end
        GammaMatrixS(:,:,k,l) = squeeze(RAll(:,:,k,l)) - (Pus*tau)*squeeze(RAll(:,:,k,l))*squeeze(PhiMatrixS(:,:,k,l))*squeeze(RAll(:,:,k,l));
    end
end
end