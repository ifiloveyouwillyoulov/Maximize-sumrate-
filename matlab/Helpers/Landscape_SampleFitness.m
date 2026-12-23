function F = Landscape_SampleFitness(Points, obj_func)
% Evaluate a fixed set of sample genes under one objective / one channel
% realization. Rows of Points are genes; F is the fitness vector.
%
% ABANDONED: see Landscape_ComputeLCI.m.
M = size(Points, 1);
F = zeros(M, 1);
for s = 1:M
  F(s) = obj_func(Points(s, :));
end
end
