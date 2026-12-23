function Points = Landscape_GenerateValidSamplePoints(M_samples, num_sats, num_aps, num_ues, min_connections)
% Generate sample genes that are not degenerate (each user connected to at
% least min_connections access points), so the sampled fitness is not dominated
% by trivially-zero points.
%
% ABANDONED: this supports the LCI proxy below, which does NOT work. Kept only
% so the negative result is reproducible. See Landscape_ComputeLCI.m.
if nargin < 5, min_connections = 1; end
L = num_ues*(num_sats + num_aps) + num_ues;
n_bin = num_ues*(num_sats + num_aps);
Points = zeros(M_samples, L);
for s = 1:M_samples
  g = rand(1, L);
  A = reshape(g(1:n_bin), num_sats + num_aps, num_ues).';
  Ab = double(A >= 0.5);
  for k = 1:num_ues
    if sum(Ab(k,:)) < min_connections
      idx = randperm(num_sats + num_aps, min_connections);
      A(k, idx) = 0.5 + 0.5*rand(1, min_connections);   % force them above threshold
    end
  end
  g(1:n_bin) = reshape(A.', 1, n_bin);
  Points(s, :) = g;
end
end
