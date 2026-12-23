# Closed form vs Monte Carlo, partial association (Thursday 26/11/2026)

15 km², uma_r14, N = 100, W = 2. Random switches (each on with prob. 1/2) and power dials eta ~ U(0,1); 3000 small-scale draws. Sum rates in Mbps; error = (CF - MC) / MC.
MC assoc = a receiver is reached only by its associated users (model of GECCO '24 / TAES '25, what the closed form implements). MC all = every user reaches every receiver (physical).

| M / K | seed | switches on | users served (CF) | CF | MC assoc | error % | per-user error median % | MC all | error % |
|---|---|---|---|---|---|---|---|---|---|
| 10 / 10 | 8100 | 0.49 | 10/10 | 113.67 | 112.43 | +1.11 | 1.56 | 108.74 | +4.5 |
| 10 / 10 | 8101 | 0.55 | 10/10 | 109.63 | 109.78 | -0.14 | 0.94 | 92.63 | +18.4 |
| 10 / 10 | 8102 | 0.45 | 10/10 | 158.62 | 158.28 | +0.22 | 1.71 | 146.73 | +8.1 |
| 20 / 20 | 8100 | 0.49 | 20/20 | 422.59 | 424.60 | -0.47 | 1.51 | 344.15 | +22.8 |
| 20 / 20 | 8101 | 0.52 | 20/20 | 708.77 | 716.08 | -1.02 | 1.33 | 550.14 | +28.8 |
| 20 / 20 | 8102 | 0.48 | 20/20 | 407.67 | 407.14 | +0.13 | 0.74 | 254.59 | +60.1 |
| 30 / 24 | 8100 | 0.49 | 24/24 | 764.52 | 763.69 | +0.11 | 0.89 | 656.85 | +16.4 |
| 30 / 24 | 8101 | 0.52 | 24/24 | 719.48 | 720.31 | -0.12 | 0.95 | 591.68 | +21.6 |
| 30 / 24 | 8102 | 0.48 | 24/24 | 964.01 | 963.26 | +0.08 | 1.00 | 883.36 | +9.1 |
