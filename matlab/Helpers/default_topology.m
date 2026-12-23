function [Satellites, APs, UEs] = default_topology(num_sats, num_aps, num_ues, area_size)
% Drop APs and UEs uniformly in a square centred on the origin, and place the
% satellites at the fixed offsets used by the recovered Demo_Convergence_Rate.m.
%
% NOTE: the satellites sit 200-400 km to the SIDE, not overhead - that sets the
% elevation angle and hence the slant range, so it matters.
if nargin < 4, area_size = 20; end          % km
APs = unifrnd(-area_size/2, area_size/2, num_aps, 2) * 1000;   % m
UEs = unifrnd(-area_size/2, area_size/2, num_ues, 2) * 1000;   % m
h0 = 400e3;
AllSats = [300e3, 300e3, h0;
           200e3, 400e3, h0;
           400e3, 200e3, h0];
Satellites = AllSats(1:num_sats, :);
end
