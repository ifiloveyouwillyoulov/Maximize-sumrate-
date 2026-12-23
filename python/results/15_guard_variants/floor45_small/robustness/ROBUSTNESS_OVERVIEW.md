# Tuned GA/HGA and repeated runs — small sizes of GECCO '24 / '26, floor 4.5 Mbps, 15 km² (Monday 30/11/2026)

OPS-DE = V1 (θ̂ frozen from the source channels). Tuned = best of 21 settings (default + 20-point LHD of §25) by mean rank on the 5 source channels at 8,500 calls. Repeats: 10 extra runs per test channel, compared on per-channel medians (paired Wilcoxon, 20 channels); A12 over all runs. W/T/L at p < 0.05, no Holm here.

| M/K | tuned GA = default? | tuned HGA = default? | tuned GA vs GA (test) | tuned HGA vs HGA (test) | OPS-DE vs tuned GA test / unseen | OPS-DE vs tuned HGA test / unseen | repeats: OPS-DE vs GA / HGA / GA tuned / HGA tuned (A12) |
|---|---|---|---|---|---|---|---|
| 3/5 | no | no | T -12.9 | T -11.4 | W / W | W / W | W (0.59) / W (0.59) / W (0.58) / W (0.59) |
| 4/5 | no | no | T -2.4 | T +14.9 | W / W | W / W | W (0.57) / W (0.57) / W (0.57) / W (0.55) |
| 5/5 | no | no | W +16.2 | T -19.8 | T / W | W / W | W (0.58) / W (0.58) / W (0.58) / W (0.57) |
| 15/15 | no | no | T +29.3 | T +11.8 | T / T | W / W | W (0.61) / W (0.61) / W (0.62) / W (0.62) |

Tally (OPS-DE win / tie / loss):

| comparison | W/T/L |
|---|---|
| GA tuned, test | 2/2/0 |
| GA tuned, unseen | 3/1/0 |
| HGA tuned, test | 4/0/0 |
| HGA tuned, unseen | 4/0/0 |
| rep GA | 4/0/0 |
| rep HGA | 4/0/0 |
| rep GA tuned | 4/0/0 |
| rep HGA tuned | 4/0/0 |
