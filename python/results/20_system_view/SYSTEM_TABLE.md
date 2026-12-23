# System view at three sizes (test channels, 6,020 evaluations each, Saturday 05/12/2026)

feas = channels meeting the floor (of 20); sum = mean sum-rate over those channels (Mbps); min = mean over channels of the smallest user rate; p5 = 5th percentile of all user rates; below = % of users under 4.5 Mbps; sat = % of users served by the satellite; APs = mean number of serving APs per user; time = median run time (s, 8 runs in parallel).

| size | method | feas | sum | min | p5 | below % | sat % | APs | time (s) |
|---|---|---|---|---|---|---|---|---|---|
| 10/10 | OPS-DE | 14 | 453 | 4.13 | 4.50 | 3.0 | 48 | 3.75 | 0.54 |
| 10/10 | GA | 9 | 425 | 3.63 | 2.83 | 8.5 | 47 | 3.21 | 0.58 |
| 10/10 | HGA | 7 | 459 | 3.80 | 2.82 | 8.5 | 49 | 3.04 | 0.55 |
| 50/50 | OPS-DE | 19 | 4525 | 7.95 | 10.36 | 0.1 | 52 | 25.80 | 1.40 |
| 50/50 | GA | 19 | 4486 | 6.15 | 8.41 | 0.1 | 64 | 28.64 | 1.09 |
| 50/50 | HGA | 20 | 4385 | 6.76 | 8.48 | 0.0 | 60 | 26.44 | 1.12 |
| 70/150 | OPS-DE | 18 | 9229 | 4.44 | 6.80 | 0.2 | 50 | 35.39 | 5.22 |
| 70/150 | GA | 11 | 7947 | 3.40 | 5.29 | 0.7 | 51 | 35.26 | 3.22 |
| 70/150 | HGA | 7 | 8730 | 3.04 | 5.39 | 0.8 | 53 | 34.69 | 3.23 |
