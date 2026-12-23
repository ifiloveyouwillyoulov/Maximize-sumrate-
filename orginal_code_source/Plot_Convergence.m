clear; clc; close all;
addpath(genpath(pwd));
rng(1, 'simdTwister');

if isfile('ConvergenceResults.mat')
  load('ConvergenceResults.mat');
  fprintf('Loaded existing results from ConvergenceResults.mat\n');
else
  error('ConvergenceResults.mat not found. Please run the simulations first.');
end

% Plot convergence
figure;
plot(1:max_generations, Convergence_GA, 'r-', 'LineWidth', 2); hold on;
plot(1:max_generations, Convergence_HGA, 'b-', 'LineWidth', 2); hold on;
plot(1:max_generations, Convergence_IDE, 'g-', 'LineWidth', 2); hold on;
plot(1:max_generations, Convergence_PSO, 'm-', 'LineWidth', 2); hold on;
xlabel('Generation');
ylabel('Best Fitness (Average Rate)');
title('Convergence of Algorithms');
legend('GA', 'HGA', 'IDE', 'PSO');
grid on;