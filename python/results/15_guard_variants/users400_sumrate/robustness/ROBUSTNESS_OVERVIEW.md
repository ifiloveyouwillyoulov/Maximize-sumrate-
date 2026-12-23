# Tuned GA/HGA and repeated runs — §27 grid, sum-rate, 400 km² (Monday 30/11/2026)

OPS-DE = V1 (θ̂ frozen from the source channels). Tuned = best of 21 settings (default + 20-point LHD of §25) by mean rank on the 5 source channels at 8,500 calls. Repeats: 10 extra runs per test channel, compared on per-channel medians (paired Wilcoxon, 20 channels); A12 over all runs. W/T/L at p < 0.05, no Holm here.

| M/K | tuned GA = default? | tuned HGA = default? | tuned GA vs GA (test) | tuned HGA vs HGA (test) | OPS-DE vs tuned GA test / unseen | OPS-DE vs tuned HGA test / unseen | repeats: OPS-DE vs GA / HGA / GA tuned / HGA tuned (A12) |
|---|---|---|---|---|---|---|---|
| 10/50 | no | yes | T -2.3 | T +0.0 | T / T | T / W | W (0.54) / W (0.53) / T (0.50) / W (0.53) |
| 10/100 | no | no | W +25.8 | W +13.4 | T / L | L / L | W (0.56) / T (0.50) / L (0.44) / L (0.45) |
| 10/150 | no | no | W +141.2 | W +99.1 | L / L | L / L | W (0.63) / W (0.60) / L (0.31) / L (0.34) |
| 10/200 | no | no | W +17.1 | W +78.9 | L / L | L / L | W (0.53) / W (0.52) / L (0.47) / L (0.37) |
| 15/50 | no | no | T -4.2 | T -2.1 | T / T | T / T | T (0.51) / T (0.51) / T (0.51) / T (0.50) |
| 15/100 | no | no | W +73.1 | W +33.3 | L / L | L / L | W (0.54) / L (0.41) / L (0.32) / L (0.31) |
| 15/150 | no | no | W +88.6 | W +145.7 | L / L | L / L | W (0.54) / T (0.52) / L (0.36) / L (0.26) |
| 15/200 | no | no | W +7.7 | W +53.8 | L / L | L / L | W (0.52) / T (0.51) / T (0.48) / L (0.44) |

Tally (OPS-DE win / tie / loss):

| comparison | W/T/L |
|---|---|
| GA tuned, test | 0/3/5 |
| GA tuned, unseen | 0/2/6 |
| HGA tuned, test | 0/2/6 |
| HGA tuned, unseen | 1/1/6 |
| rep GA | 7/1/0 |
| rep HGA | 3/4/1 |
| rep GA tuned | 0/3/5 |
| rep HGA tuned | 1/1/6 |
