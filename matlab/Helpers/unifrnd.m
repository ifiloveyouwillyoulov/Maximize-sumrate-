function r = unifrnd(a, b, m, n)
% Plain-Octave shim - no Statistics Toolbox needed.
% Sits ahead of any real toolbox function if MATLAB is used later; remove it
% if that is ever undesired.
if nargin < 3, m = 1; end
if nargin < 4, n = 1; end
r = a + (b - a) .* rand(m, n);
end
