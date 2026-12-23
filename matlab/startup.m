% startup.m - put every subfolder on the path. Run this first:  >> startup
here = fileparts(mfilename('fullpath'));
addpath(genpath(here));
fprintf('Meta-DE paths added (Algorithms, Functions, Helpers).\n');
fprintf('Layout mirrors the lost repo. Files marked "NEW" are the rebuilt\n');
fprintf('contribution: Alg_PDE, Alg_MetaDE_*, Func_ObjectiveRate_{Geomean,QoS,\n');
fprintf('BackhaulConstrained}, Demo_LandscapeStability, Demo_BaselineProbe.\n\n');
fprintf('Start with:  Demo_MonteCarloClosedForm_Letter   (validates the rate)\n');
