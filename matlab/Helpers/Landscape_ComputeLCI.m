function [LCI_mean, LCI_std, LCI_pairs] = Landscape_ComputeLCI(FitnessMatrix)
% Landscape Correlation Index - mean Spearman rank correlation of sampled
% fitness across channel realizations.
%
%   FitnessMatrix : (N_realizations x M_samples)
%
% ####################################################################
% #  ABANDONED. DO NOT USE THIS AS A CRITERION, AND DO NOT CITE THE  #
% #  0.9 / 0.7 THRESHOLDS THAT WERE ONCE PROPOSED FOR IT.            #
% ####################################################################
%
% Validated twice, independently: LCI ranks GeoMean as the MOST stable
% objective while its ground-truth cross-transfer loss is the WORST of the
% three tested. The cause is structural, not an implementation bug: GeoMean is
% a bottleneck (min-sensitive) objective, so "which user is starved" is driven
% by the association topology - fixed by the gene, identical across channels -
% far more than by the channel data. That inflates the cross-realization
% correlation regardless of whether transfer is actually safe.
%
% The criterion actually used by Landscape Learning is the direct measurement
% in Demo_LandscapeStability.m: learn theta* on one realization, apply it to a
% different one, measure the % fitness lost against self-tuning.
%
% This file is kept so the negative result stays reproducible. Reporting a
% failed proxy is part of the contribution.
N = size(FitnessMatrix, 1);
LCI_pairs = [];
for i = 1:N
  for j = i+1:N
    ri = tiedrank_local(FitnessMatrix(i,:));
    rj = tiedrank_local(FitnessMatrix(j,:));
    c = corrcoef(ri, rj);
    LCI_pairs(end+1) = c(1,2); %#ok<AGROW>
  end
end
LCI_mean = mean(LCI_pairs);
LCI_std = std(LCI_pairs);
end

function r = tiedrank_local(x)
% Plain-Octave tied ranks - no Statistics Toolbox needed.
[~, idx] = sort(x);
r = zeros(size(x));
r(idx) = 1:numel(x);
u = unique(x);
for k = 1:numel(u)
  m = (x == u(k));
  if sum(m) > 1, r(m) = mean(r(m)); end
end
end
