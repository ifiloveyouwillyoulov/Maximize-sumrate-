# Tuned GA/HGA and repeated runs — sizes of GECCO '26 at its 20 km², floor 4.5 Mbps (Monday 30/11/2026)

OPS-DE = V1 (θ̂ frozen from the source channels). Tuned = best of 21 settings (default + 20-point LHD of §25) by mean rank on the 5 source channels at 8,500 calls. Repeats: 10 extra runs per test channel, compared on per-channel medians (paired Wilcoxon, 20 channels); A12 over all runs. W/T/L at p < 0.05, no Holm here.

| M/K | tuned GA = default? | tuned HGA = default? | tuned GA vs GA (test) | tuned HGA vs HGA (test) | OPS-DE vs tuned GA test / unseen | OPS-DE vs tuned HGA test / unseen | repeats: OPS-DE vs GA / HGA / GA tuned / HGA tuned (A12) |
|---|---|---|---|---|---|---|---|
| 5/5 | no | no | W +0.1 | T -12.6 | T / T | T / T | W (0.53) / W (0.53) / W (0.52) / W (0.53) |
| 10/10 | no | no | T -12.9 | W +75.1 | T / T | T / T | T (0.58) / T (0.56) / T (0.56) / T (0.58) |
| 15/15 | no | no | T -42.0 | W +44.9 | W / T | W / W | W (0.69) / W (0.72) / W (0.68) / W (0.67) |
| 30/60 | no | no | W +319.2 | W +308.7 | L / L | L / L | T (0.49) / T (0.50) / L (0.38) / L (0.38) |

Tally (OPS-DE win / tie / loss):

| comparison | W/T/L |
|---|---|
| GA tuned, test | 1/2/1 |
| GA tuned, unseen | 0/3/1 |
| HGA tuned, test | 1/2/1 |
| HGA tuned, unseen | 1/2/1 |
| rep GA | 2/2/0 |
| rep HGA | 2/2/0 |
| rep GA tuned | 2/1/1 |
| rep HGA tuned | 2/1/1 |
