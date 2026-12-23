function r = normrnd(mu, sigma, m, n)
% Plain-Octave shim - no Statistics Toolbox needed.
if nargin < 3, m = 1; end
if nargin < 4, n = 1; end
r = mu + sigma .* randn(m, n);
end
