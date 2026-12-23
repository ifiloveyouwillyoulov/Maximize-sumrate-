# Step 2: one setting from the other 20 sizes (Chủ Nhật 14/12/2026)

Leave-one-size-out: `median` = median F, Cr and most common operators of the other 20
OPS-DE settings; `trend` = same, but F from a line in log(A*U). No evaluation at the size.
20 test channels, per-size Wilcoxon (0.05). `met` = channels where every user reaches 4.5 Mbps.

| size | rule | F | Cr | vs own | vs GA | vs HGA | vs full MetaDE | met (own) | mean diff vs own |
|---|---|---|---|---|---|---|---|---|---|
| 3/5 | median | 0.362 | 0.309 | tie | win | win | loss | 20 (20) | -2.7 |
| 3/5 | trend | 0.864 | 0.309 | tie | win | win | loss | 20 (20) | +1.0 |
| 4/5 | median | 0.362 | 0.309 | tie | win | win | tie | 19 (20) | -20.4 |
| 4/5 | trend | 0.761 | 0.309 | loss | win | win | loss | 20 (20) | -3.9 |
| 5/5 | median | 0.362 | 0.309 | tie | win | win | loss | 19 (20) | -16.0 |
| 5/5 | trend | 0.721 | 0.309 | tie | win | win | loss | 20 (20) | +6.7 |
| 15/15 | median | 0.362 | 0.309 | tie | win | win | loss | 10 (13) | -119.5 |
| 15/15 | trend | 0.547 | 0.309 | tie | win | win | loss | 12 (13) | -32.4 |
| 10/10 | median | 0.362 | 0.31 | tie | win | win | loss | 14 (14) | +18.2 |
| 10/10 | trend | 0.623 | 0.31 | tie | win | win | loss | 16 (14) | +62.0 |
| 20/20 | median | 0.362 | 0.309 | tie | win | win | tie | 11 (9) | +101.3 |
| 20/20 | trend | 0.502 | 0.309 | tie | win | win | tie | 10 (9) | +71.5 |
| 30/30 | median | 0.362 | 0.31 | tie | win | win | win | 16 (15) | +81.4 |
| 30/30 | trend | 0.427 | 0.31 | tie | win | win | tie | 16 (15) | +76.1 |
| 40/40 | median | 0.378 | 0.309 | tie | win | tie | win | 19 (19) | +12.7 |
| 40/40 | trend | 0.374 | 0.309 | tie | win | tie | win | 19 (19) | +17.2 |
| 50/50 | median | 0.378 | 0.31 | tie | tie | tie | win | 20 (19) | +237.1 |
| 50/50 | trend | 0.347 | 0.31 | win | win | win | win | 20 (19) | +309.7 |
| 70/70 | median | 0.362 | 0.309 | tie | tie | tie | win | 20 (20) | -116.4 |
| 70/70 | trend | 0.257 | 0.309 | tie | tie | tie | win | 20 (20) | -85.5 |
| 100/100 | median | 0.378 | 0.31 | loss | tie | tie | tie | 20 (20) | -601.2 |
| 100/100 | trend | 0.211 | 0.31 | tie | win | win | win | 20 (20) | -36.2 |
| 30/24 | median | 0.362 | 0.31 | tie | tie | tie | tie | 15 (15) | -5.9 |
| 30/24 | trend | 0.45 | 0.31 | tie | tie | win | tie | 14 (15) | -28.1 |
| 30/60 | median | 0.367 | 0.309 | win | tie | tie | tie | 13 (9) | +625.5 |
| 30/60 | trend | 0.36 | 0.309 | win | tie | tie | tie | 14 (9) | +726.9 |
| 50/70 | median | 0.378 | 0.31 | loss | tie | tie | tie | 20 (20) | -288.4 |
| 50/70 | trend | 0.312 | 0.31 | win | win | win | win | 20 (20) | +103.9 |
| 70/50 | median | 0.378 | 0.31 | tie | win | win | win | 20 (20) | +4.3 |
| 70/50 | trend | 0.299 | 0.31 | tie | win | win | win | 20 (20) | -13.8 |
| 50/100 | median | 0.378 | 0.31 | tie | tie | win | tie | 19 (16) | +566.7 |
| 50/100 | trend | 0.271 | 0.31 | win | win | win | win | 20 (16) | +1304.9 |
| 70/150 | median | 0.378 | 0.309 | loss | win | win | tie | 19 (18) | -244.2 |
| 70/150 | trend | 0.183 | 0.309 | tie | win | win | tie | 19 (18) | +251.2 |
| 60/125 | median | 0.378 | 0.31 | loss | tie | tie | loss | 18 (18) | -545.4 |
| 60/125 | trend | 0.235 | 0.31 | tie | win | win | tie | 16 (18) | -587.1 |
| 80/200 | median | 0.362 | 0.31 | loss | win | win | tie | 16 (16) | -420.3 |
| 80/200 | trend | 0.103 | 0.31 | loss | win | win | loss | 8 (16) | -4224.5 |
| 90/250 | median | 0.378 | 0.31 | loss | win | win | tie | 5 (16) | -7295.2 |
| 90/250 | trend | 0.138 | 0.31 | loss | win | win | loss | 5 (16) | -7246.2 |
| 100/300 | median | 0.378 | 0.309 | loss | win | win | tie | 1 (9) | -5802.1 |
| 100/300 | trend | 0.053 | 0.309 | loss | win | win | tie | 3 (9) | -4410.4 |

Totals (win/tie/loss of the rule's setting):

- median, S1 vs GA: 9/8/0
- median, S1 vs HGA: 9/8/0
- median, S1 vs own: 1/9/7
- median, S1 vs full MetaDE: 5/10/2
- median, S1-small vs GA: 4/0/0
- median, S1-small vs HGA: 4/0/0
- median, S1-small vs own: 0/4/0
- median, S1-small vs full MetaDE: 0/1/3
- trend, S1 vs GA: 14/3/0
- trend, S1 vs HGA: 14/3/0
- trend, S1 vs own: 4/10/3
- trend, S1 vs full MetaDE: 7/7/3
- trend, S1-small vs GA: 4/0/0
- trend, S1-small vs HGA: 4/0/0
- trend, S1-small vs own: 0/3/1
- trend, S1-small vs full MetaDE: 0/0/4

Channels meeting the floor, all 21 sizes: own 346, median 334, trend 332
