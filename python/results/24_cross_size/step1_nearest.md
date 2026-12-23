# Step 1: borrow the setting of a nearest size (Chủ Nhật 14/12/2026)

Borrowed setting vs reference on the 20 test channels, per-size Wilcoxon (0.05).
Score J: sum rate (Mbps) when every user meets 4.5 Mbps, else minus the total shortfall.
`own` = the size's own OPS-DE setting; GA/HGA at 6,020 evaluations; fresh = full MetaDE.

| size | donor | vs own | vs GA | vs HGA | vs full MetaDE | mean score diff vs own |
|---|---|---|---|---|---|---|
| 3/5 | 4/5 | tie | win | win | loss | +4.5 |
| 3/5 | 5/5 | tie | win | win | loss | +2.4 |
| 4/5 | 5/5 | loss | tie | win | loss | -10.5 |
| 4/5 | 3/5 | loss | win | win | loss | -15.3 |
| 5/5 | 4/5 | tie | win | win | loss | +0.8 |
| 5/5 | 3/5 | tie | win | win | loss | -5.2 |
| 15/15 | 5/5 | tie | win | win | loss | -90.1 |
| 15/15 | 4/5 | tie | win | win | tie | -95.0 |
| 10/10 | 20/20 | tie | win | win | loss | +68.8 |
| 10/10 | 30/24 | tie | win | win | loss | +26.1 |
| 20/20 | 30/24 | tie | win | win | tie | +46.1 |
| 20/20 | 30/30 | tie | win | win | tie | +88.4 |
| 30/30 | 30/24 | loss | win | tie | tie | -30.8 |
| 30/30 | 40/40 | tie | win | win | tie | -9.3 |
| 40/40 | 50/50 | loss | tie | tie | tie | -67.9 |
| 40/40 | 30/30 | tie | tie | tie | tie | -45.3 |
| 50/50 | 40/40 | tie | tie | win | win | +274.7 |
| 50/50 | 50/70 | tie | tie | tie | tie | +188.3 |
| 70/70 | 50/70 | win | win | win | win | +67.6 |
| 70/70 | 70/50 | tie | win | win | win | +56.4 |
| 100/100 | 70/70 | tie | win | win | win | +60.1 |
| 100/100 | 70/150 | tie | win | win | win | +90.6 |
| 30/24 | 30/30 | tie | tie | win | tie | +53.3 |
| 30/24 | 20/20 | loss | tie | tie | loss | -63.5 |
| 30/60 | 40/40 | win | tie | tie | tie | +543.2 |
| 30/60 | 50/70 | tie | tie | tie | tie | +694.9 |
| 50/70 | 50/50 | tie | tie | tie | win | -5.1 |
| 50/70 | 70/70 | tie | tie | tie | win | -8.9 |
| 70/50 | 50/50 | tie | win | win | win | -19.7 |
| 70/50 | 70/70 | tie | win | win | win | -24.8 |
| 50/100 | 60/125 | tie | tie | win | tie | +575.2 |
| 50/100 | 50/70 | win | tie | win | win | +1167.8 |
| 70/150 | 60/125 | tie | win | win | tie | -201.5 |
| 70/150 | 80/200 | tie | win | win | tie | +196.5 |
| 60/125 | 70/150 | tie | win | win | tie | +164.6 |
| 60/125 | 50/100 | tie | win | win | tie | -664.4 |
| 80/200 | 90/250 | tie | win | win | tie | +886.5 |
| 80/200 | 70/150 | win | win | win | tie | +797.0 |
| 90/250 | 100/300 | tie | win | win | tie | -1976.2 |
| 90/250 | 80/200 | loss | win | win | tie | -2164.9 |
| 100/300 | 90/250 | tie | win | win | win | -507.8 |
| 100/300 | 80/200 | tie | win | win | win | +1321.3 |

Totals (win/tie/loss of the borrowed setting):

- S1 vs GA: 22/12/0
- S1 vs HGA: 25/9/0
- S1 vs own: 4/26/4
- S1 vs full MetaDE: 12/19/3
- S1-small vs GA: 7/1/0
- S1-small vs HGA: 8/0/0
- S1-small vs own: 0/6/2
- S1-small vs full MetaDE: 0/1/7
