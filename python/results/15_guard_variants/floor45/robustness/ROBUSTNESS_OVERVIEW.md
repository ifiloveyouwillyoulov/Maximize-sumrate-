# Tuned GA/HGA and repeated runs — floor 4.5 Mbps, 15 km² (Monday 30/11/2026)

OPS-DE = V1 (θ̂ frozen from the source channels). Tuned = best of 21 settings (default + 20-point LHD of §25) by mean rank on the 5 source channels at 8,500 calls. Repeats: 10 extra runs per test channel, compared on per-channel medians (paired Wilcoxon, 20 channels); A12 over all runs. W/T/L at p < 0.05, no Holm here.

| M/K | tuned GA = default? | tuned HGA = default? | tuned GA vs GA (test) | tuned HGA vs HGA (test) | OPS-DE vs tuned GA test / unseen | OPS-DE vs tuned HGA test / unseen | repeats: OPS-DE vs GA / HGA / GA tuned / HGA tuned (A12) |
|---|---|---|---|---|---|---|---|
| 10/10 | no | no | T -11.3 | T -5.7 | W / W | W / T | W (0.64) / W (0.64) / W (0.62) / W (0.66) |
| 20/20 | no | yes | T +6.8 | T +0.0 | T / T | T / W | T (0.56) / W (0.57) / T (0.55) / W (0.57) |
| 30/30 | no | no | W -10.8 | T -131.3 | T / T | T / T | W (0.55) / W (0.55) / L (0.49) / T (0.50) |
| 40/40 | no | no | W +157.0 | W +192.6 | L / T | L / L | T (0.52) / T (0.52) / L (0.44) / L (0.39) |
| 50/50 | no | no | W +190.9 | W +270.8 | L / L | L / L | T (0.53) / T (0.54) / L (0.37) / L (0.34) |
| 70/70 | no | no | W +337.3 | W +292.2 | T / L | L / T | W (0.61) / T (0.60) / T (0.43) / L (0.37) |
| 100/100 | no | no | W +571.3 | W +1145.1 | L / L | L / L | T (0.51) / T (0.57) / L (0.18) / L (0.10) |
| 30/24 | no | no | W -38.5 | W -65.9 | T / T | T / T | T (0.53) / T (0.51) / L (0.49) / T (0.50) |
| 30/60 | no | no | W +581.0 | W +179.3 | L / T | T / T | T (0.52) / T (0.52) / L (0.39) / L (0.41) |
| 50/70 | no | no | W +1511.0 | W +822.2 | L / L | L / T | T (0.54) / T (0.58) / L (0.29) / L (0.36) |
| 70/50 | no | no | W +259.1 | W +269.8 | L / T | L / L | T (0.59) / W (0.63) / L (0.39) / L (0.38) |
| 50/100 | no | no | W +1404.8 | W +2294.1 | L / L | L / T | T (0.55) / T (0.60) / L (0.30) / L (0.39) |
| 70/150 | no | no | W +3848.0 | W +5156.9 | T / T | T / T | W (0.70) / W (0.74) / L (0.44) / L (0.42) |
| 60/125 | no | no | W +1941.8 | W +3232.3 | L / T | T / T | W (0.64) / W (0.68) / L (0.37) / T (0.45) |
| 80/200 | no | no | W +5855.7 | W +6141.3 | T / T | T / T | W (0.89) / W (0.88) / T (0.49) / T (0.54) |
| 90/250 | no | no | W +5945.7 | W +6513.7 | W / T | T / W | W (0.92) / W (0.96) / W (0.67) / W (0.68) |
| 100/300 | no | no | W +701.1 | W +2078.5 | W / T | T / T | W (0.97) / W (0.97) / W (0.69) / W (0.67) |

Tally (OPS-DE win / tie / loss):

| comparison | W/T/L |
|---|---|
| GA tuned, test | 3/6/8 |
| GA tuned, unseen | 1/11/5 |
| HGA tuned, test | 1/9/7 |
| HGA tuned, unseen | 2/11/4 |
| rep GA | 8/9/0 |
| rep HGA | 9/8/0 |
| rep GA tuned | 3/3/11 |
| rep HGA tuned | 4/4/9 |
