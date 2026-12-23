function [allowed, decision] = LandscapeTransferPolicy(median_loss, p90_loss, n_realizations, same_configuration)
%LANDSCAPETRANSFERPOLICY Conservative gate for cross-realization transfer.
% Transfer is opt-in: all checks must pass before theta* may be reused.
% Thresholds must be declared before inspecting the benchmark result.

if nargin < 4, same_configuration = true; end
max_median_loss = 1.0; % percent
max_p90_loss = 5.0;     % percent
min_realizations = 6;

checks = struct();
checks.enough_realizations = n_realizations >= min_realizations;
checks.same_configuration = same_configuration;
checks.median_within_limit = median_loss <= max_median_loss;
checks.p90_within_limit = p90_loss <= max_p90_loss;
allowed = checks.enough_realizations && checks.same_configuration && ...
          checks.median_within_limit && checks.p90_within_limit;

decision = struct('allowed', allowed, 'median_loss', median_loss, ...
                  'p90_loss', p90_loss, 'realizations', n_realizations, ...
                  'checks', checks);
if allowed
  decision.reason = 'approved';
else
  decision.reason = 'one or more landscape policy checks failed';
end
end
