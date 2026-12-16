# Full LSREP — every observation counted (revision 38)

Written by `experiments/final/union.py`; do not edit by hand. The combined findings are still to be written (ROADMAP, combined-findings).

## private

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 748 | 233 | 61.8 | 55.6 … 67.6 | 22.1 | 28728 | — |
| vector | 749 | 233 | 49.8 | 43.4 … 56.2 | 13.8 | 29001 | +11.9 (746 pairs) |
| long context | 748 | 233 | 49.6 | 44.3 … 54.7 | 11.2 | 219576 | +12.1 (744 pairs) |
| Mem0 | 752 | 233 | 20.7 | 15.6 … 25.9 | 6.4 | 5203 | +40.9 (748 pairs) |
| A-Mem | 346 | 233 | 41.3 | 35.1 … 47.4 | 11.6 | 36184 | +21.6 (343 pairs) |
| Graphiti | 345 | 233 | 12.8 | 8.9 … 16.5 | 3.8 | 5255 | +50.3 (342 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 752 | 233 | 61.8 | 49.8 | 49.6 | +11.9 [+6.2, +17.5] p 0.0002 | +12.1 [+6.8, +17.2] p 0.0001 |
| all, strict (SCA) | 752 | 233 | 22.1 | 13.8 | 11.2 | +8.2 [+3.7, +12.4] p 0.0007 | +10.9 [+7.2, +14.6] p 0.0001 |
| evidence inside 256K | 446 | 185 | 70.0 | 56.8 | 71.6 | +13.4 [+6.6, +20.0] p 0.0004 | -1.6 [-7.3, +3.7] p 0.6310 |
| evidence inside 256K, strict (SCA) | 446 | 185 | 27.9 | 15.8 | 16.9 | +12.0 [+6.5, +17.6] p 0.0001 | +11.1 [+5.6, +16.2] p 0.0001 |
| evidence beyond 256K | 242 | 109 | 54.2 | 39.0 | 10.8 | +15.0 [+5.2, +26.1] p 0.0043 | +43.3 [+34.7, +52.8] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 242 | 109 | 14.6 | 11.2 | 1.7 | +3.3 [-2.9, +9.9] p 0.3935 | +13.0 [+8.0, +18.7] p 0.0001 |
| changed facts | 90 | 36 | 52.2 | 54.4 | 52.2 | -2.2 [-14.0, +8.6] p 0.8519 | +0.0 [-19.3, +17.4] p 1.0000 |
| never said | 64 | 24 | 32.8 | 42.2 | 42.2 | -9.4 [-22.5, +1.4] p 0.2598 | -9.4 [-21.4, +1.4] p 0.2475 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| A | 201 | 64 | 63.0 | 46.0 | 67.5 | +16.6 [+6.5, +26.8] p 0.0046 | -4.5 [-14.3, +5.4] p 0.4322 |
| SW | 44 | 20 | 84.1 | 86.4 | 84.1 | -2.3 [-13.2, +5.9] p 1.0000 | +0.0 [-12.1, +10.9] p 1.0000 |
| LAP | 26 | 14 | 84.0 | 65.4 | 73.1 | +20.0 [+0.0, +45.8] p 0.2593 | +12.0 [+0.0, +25.9] p 0.2602 |
| ICE2 | 241 | 72 | 51.4 | 39.8 | 31.8 | +11.6 [+1.4, +22.8] p 0.0427 | +19.7 [+11.6, +28.0] p 0.0001 |
| B | 240 | 63 | 64.7 | 54.6 | 43.5 | +10.1 [-0.4, +20.9] p 0.0823 | +20.7 [+11.9, +29.7] p 0.0001 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| aggregation | 20 | 7 | 20.0 | 15.0 | 15.0 | +5.0 [+0.0, +18.8] p 1.0000 | +5.0 [+0.0, +16.7] p 1.0000 |
| cumulative | 36 | 15 | 14.7 | 2.9 | 8.6 | +11.8 [+0.0, +27.8] p 0.4937 | +6.1 [-13.3, +30.3] p 0.7481 |
| fact_recall | 131 | 41 | 94.6 | 67.9 | 73.3 | +26.9 [+13.8, +40.6] p 0.0001 | +21.5 [+13.5, +29.3] p 0.0001 |
| messy_variant | 105 | 31 | 69.2 | 51.4 | 51.4 | +17.3 [+1.2, +33.9] p 0.0828 | +18.3 [+2.5, +34.3] p 0.0613 |
| multi_hop | 30 | 8 | 63.3 | 53.3 | 46.7 | +10.0 [+2.6, +23.1] p 0.2476 | +16.7 [-6.7, +41.4] p 0.5023 |
| negative | 64 | 24 | 32.8 | 42.2 | 42.2 | -9.4 [-22.5, +1.4] p 0.2598 | -9.4 [-21.4, +1.4] p 0.2475 |
| preference | 25 | 7 | 88.0 | 100.0 | 64.0 | -12.0 [-36.4, +0.0] p 0.4957 | +24.0 [-13.6, +44.4] p 0.3108 |
| procedure_advice | 117 | 33 | 66.7 | 41.4 | 51.3 | +25.0 [+6.6, +43.0] p 0.0130 | +14.8 [+1.0, +27.2] p 0.0538 |
| temporal | 124 | 38 | 53.2 | 42.7 | 40.6 | +10.5 [-1.7, +23.8] p 0.1691 | +12.2 [-0.9, +24.4] p 0.0969 |
| update | 100 | 29 | 52.0 | 57.6 | 49.0 | -5.1 [-17.6, +6.9] p 0.5441 | +3.0 [-13.5, +17.9] p 0.8050 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 67.1 | 16.7 | 46512 |
| vector | 78.1 | 13.3 | 58236 |
| long context | 82.8 | 13.3 | 442703 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 70.6 (34) | 61.7 (94) | 63.4 (164) | 59.3 (226) |
| ICE, only the families introduced by 25% | 70.6 | 63.6 | 60.6 | 57.6 |
| vector | 66.7 (33) | 48.4 (95) | 51.5 (163) | 47.6 (227) |
| vector, only the families introduced by 25% | 66.7 | 59.4 | 58.1 | 56.2 |
| long context | 64.7 (34) | 46.3 (95) | 48.8 (164) | 39.8 (226) |
| long context, only the families introduced by 25% | 64.7 | 27.3 | 33.3 | 21.2 |
| Mem0 | 26.5 (34) | 18.9 (95) | 21.3 (164) | 22.9 (227) |
| Mem0, only the families introduced by 25% | 26.5 | 27.3 | 27.3 | 36.4 |

## synthetic

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 2389 | 644 | 90.1 | 88.4 … 91.8 | 34.4 | 28719 | — |
| vector | 2391 | 644 | 91.9 | 90.2 … 93.5 | 37.0 | 31434 | -1.8 (2384 pairs) |
| long context | 2375 | 645 | 86.0 | 83.9 … 87.9 | 26.0 | 148034 | +4.1 (2367 pairs) |
| Mem0 | 1043 | 645 | 76.1 | 73.1 … 78.9 | 31.8 | 5341 | +12.8 (1040 pairs) |
| A-Mem | 1043 | 645 | 80.9 | 78.2 … 83.4 | 35.0 | 10309 | +8.1 (1040 pairs) |
| Graphiti | 1043 | 645 | 63.9 | 60.5 … 67.2 | 20.7 | 5157 | +25.0 (1040 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 2397 | 645 | 90.1 | 91.9 | 86.0 | -1.8 [-2.9, -0.7] p 0.0014 | +4.1 [+2.5, +5.7] p 0.0001 |
| all, strict (SCA) | 2397 | 645 | 34.4 | 37.0 | 26.0 | -2.5 [-4.9, +0.0] p 0.0517 | +8.5 [+5.9, +11.1] p 0.0001 |
| evidence inside 256K | 2092 | 554 | 92.8 | 94.3 | 94.5 | -1.5 [-2.5, -0.6] p 0.0026 | -1.7 [-2.9, -0.6] p 0.0050 |
| evidence inside 256K, strict (SCA) | 2092 | 554 | 34.3 | 36.7 | 28.5 | -2.4 [-5.0, +0.2] p 0.0901 | +5.9 [+3.2, +8.6] p 0.0002 |
| evidence beyond 256K | 194 | 119 | 78.9 | 85.6 | 9.4 | -6.7 [-13.4, -0.5] p 0.0694 | +69.3 [+61.0, +76.5] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 194 | 119 | 41.8 | 45.4 | 2.1 | -3.6 [-12.2, +4.9] p 0.4667 | +39.1 [+31.2, +47.0] p 0.0001 |
| changed facts | 451 | 129 | 89.8 | 94.0 | 93.7 | -4.2 [-7.4, -1.4] p 0.0088 | -3.8 [-7.0, -0.8] p 0.0235 |
| never said | 111 | 111 | 58.6 | 56.4 | 57.8 | +1.8 [-3.6, +7.3] p 0.7504 | +0.9 [-5.5, +6.4] p 1.0000 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| S1 | 271 | 57 | 94.1 | 95.9 | 96.3 | -1.8 [-4.2, +0.4] p 0.2253 | -2.2 [-5.2, +0.4] p 0.2200 |
| S2 | 221 | 68 | 92.7 | 92.8 | 93.6 | +0.0 [-2.6, +2.5] p 1.0000 | -0.9 [-4.2, +1.9] p 0.7770 |
| S3 | 143 | 51 | 93.0 | 92.3 | 92.3 | +0.7 [-3.1, +4.1] p 1.0000 | +0.7 [-1.6, +3.1] p 1.0000 |
| S4 | 381 | 91 | 82.9 | 88.4 | 58.5 | -5.5 [-10.1, -1.0] p 0.0259 | +24.4 [+18.8, +29.7] p 0.0001 |
| S5 | 253 | 70 | 94.1 | 96.0 | 94.9 | -2.0 [-5.7, +1.5] p 0.4193 | -0.8 [-3.6, +1.8] p 0.7842 |
| S6 | 156 | 39 | 88.3 | 90.8 | 91.2 | -2.7 [-6.7, +0.7] p 0.3202 | -2.7 [-7.4, +1.2] p 0.3784 |
| S7 | 310 | 71 | 97.7 | 97.7 | 98.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [-0.9, +1.0] p 1.0000 |
| S9 | 662 | 198 | 86.4 | 87.8 | 83.5 | -1.4 [-3.2, +0.5] p 0.2065 | +2.9 [+0.0, +5.8] p 0.0664 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| attribution | 158 | 42 | 98.1 | 98.7 | 98.7 | -0.6 [-3.9, +1.8] p 1.0000 | -0.6 [-4.0, +1.7] p 1.0000 |
| fact_recall | 1072 | 275 | 91.8 | 93.0 | 81.9 | -1.2 [-2.8, +0.3] p 0.1600 | +9.9 [+7.3, +12.6] p 0.0001 |
| hypothetical | 66 | 18 | 98.5 | 98.5 | 95.5 | +0.0 [-4.3, +4.5] p 1.0000 | +3.0 [-3.1, +11.1] p 0.7506 |
| negative | 88 | 88 | 58.0 | 57.5 | 56.8 | +0.0 [-6.9, +5.8] p 1.0000 | +1.1 [-5.7, +8.0] p 1.0000 |
| preference | 226 | 46 | 91.1 | 96.4 | 91.7 | -5.5 [-9.5, -1.8] p 0.0161 | -0.5 [-5.4, +4.4] p 1.0000 |
| temporal | 194 | 63 | 79.9 | 80.4 | 76.2 | -0.5 [-4.3, +3.2] p 1.0000 | +3.6 [-1.1, +8.7] p 0.2430 |
| update | 593 | 113 | 91.7 | 94.4 | 94.2 | -2.7 [-5.1, -0.5] p 0.0305 | -2.6 [-4.9, -0.3] p 0.0453 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 62.3 | 7.3 | 31882 |
| vector | 60.4 | 5.1 | 34210 |
| long context | 71.3 | 4.7 | 172174 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 94.6 (166) | 92.8 (346) | 90.2 (471) | 86.6 (642) |
| ICE, only the families introduced by 25% | 94.6 | 88.4 | 92.2 | 94.6 |
| vector | 95.2 (166) | 94.0 (348) | 93.8 (469) | 87.6 (643) |
| vector, only the families introduced by 25% | 95.2 | 94.0 | 93.9 | 94.6 |
| long context | 95.7 (163) | 94.5 (345) | 82.9 (468) | 74.6 (638) |
| long context, only the families introduced by 25% | 95.7 | 95.0 | 76.5 | 69.4 |

## six people

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 1387 | 442 | 61.1 | 56.8 … 65.4 | 18.8 | 30931 | — |
| vector | 1388 | 442 | 50.7 | 46.1 … 55.3 | 14.9 | 32060 | +10.2 (1385 pairs) |
| long context | 1388 | 442 | 44.9 | 41.4 … 48.6 | 10.2 | 239516 | +16.0 (1385 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 1390 | 442 | 61.1 | 50.7 | 44.9 | +10.2 [+5.9, +14.2] p 0.0001 | +16.0 [+12.5, +19.7] p 0.0001 |
| all, strict (SCA) | 1390 | 442 | 18.8 | 14.9 | 10.2 | +3.9 [+1.1, +6.8] p 0.0136 | +8.5 [+5.9, +11.1] p 0.0001 |
| evidence inside 256K | 643 | 332 | 65.1 | 52.4 | 69.8 | +12.5 [+7.1, +17.6] p 0.0001 | -4.8 [-9.1, -0.6] p 0.0315 |
| evidence inside 256K, strict (SCA) | 643 | 332 | 22.3 | 15.9 | 18.9 | +6.4 [+2.4, +10.4] p 0.0021 | +3.3 [-0.8, +7.4] p 0.1367 |
| evidence beyond 256K | 593 | 269 | 58.4 | 46.9 | 15.3 | +11.3 [+5.6, +17.1] p 0.0004 | +43.0 [+37.3, +49.0] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 593 | 269 | 17.3 | 14.0 | 2.0 | +3.2 [-1.1, +7.3] p 0.1823 | +15.2 [+11.6, +19.1] p 0.0001 |
| changed facts | 122 | 54 | 41.8 | 36.1 | 38.5 | +5.7 [-4.1, +16.5] p 0.3800 | +3.3 [-5.6, +11.6] p 0.5994 |
| never said | 154 | 62 | 54.5 | 58.4 | 54.9 | -3.9 [-9.6, +1.3] p 0.2392 | -0.7 [-8.1, +6.4] p 1.0000 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| STORY | 267 | 77 | 52.3 | 30.4 | 30.0 | +21.5 [+11.2, +32.1] p 0.0004 | +22.2 [+14.6, +29.6] p 0.0001 |
| NOVEL | 264 | 77 | 71.9 | 66.7 | 60.2 | +4.9 [-1.2, +11.6] p 0.1871 | +11.4 [+2.9, +19.1] p 0.0112 |
| VIDEO | 204 | 76 | 62.6 | 52.9 | 37.8 | +9.4 [-1.5, +21.6] p 0.1541 | +24.6 [+16.5, +32.6] p 0.0001 |
| CIRCUIT | 262 | 78 | 58.0 | 58.4 | 46.7 | -0.4 [-8.6, +7.3] p 1.0000 | +11.1 [+2.0, +19.3] p 0.0225 |
| STUDENT | 180 | 64 | 69.4 | 54.8 | 57.8 | +14.5 [+4.0, +25.7] p 0.0190 | +11.7 [+4.2, +18.7] p 0.0086 |
| DEMAND | 213 | 70 | 54.0 | 41.3 | 38.2 | +12.7 [+0.5, +24.6] p 0.0594 | +15.6 [+4.4, +26.7] p 0.0178 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| aggregation | 58 | 21 | 29.3 | 20.7 | 22.8 | +8.6 [-15.5, +32.7] p 0.6067 | +5.3 [-7.3, +18.9] p 0.6185 |
| cumulative | 84 | 36 | 27.7 | 15.5 | 14.3 | +12.0 [+0.0, +25.0] p 0.1123 | +13.2 [+1.3, +26.4] p 0.0836 |
| fact_recall | 267 | 76 | 80.2 | 64.0 | 55.1 | +16.1 [+6.8, +25.7] p 0.0015 | +25.1 [+17.1, +32.6] p 0.0001 |
| messy_variant | 124 | 40 | 61.8 | 59.7 | 50.8 | +1.6 [-12.8, +15.9] p 0.9181 | +10.6 [-1.7, +22.3] p 0.1427 |
| multi_hop | 121 | 35 | 66.1 | 59.5 | 49.6 | +6.6 [-5.2, +19.7] p 0.3877 | +16.5 [+1.6, +30.2] p 0.0528 |
| negative | 154 | 62 | 54.5 | 58.4 | 54.9 | -3.9 [-9.6, +1.3] p 0.2392 | -0.7 [-8.1, +6.4] p 1.0000 |
| preference | 80 | 19 | 84.8 | 87.5 | 60.0 | -3.8 [-13.9, +6.9] p 0.6479 | +24.1 [+9.0, +36.4] p 0.0134 |
| procedure_advice | 166 | 44 | 75.3 | 49.4 | 54.8 | +25.6 [+10.9, +41.7] p 0.0032 | +20.5 [+11.1, +30.2] p 0.0004 |
| temporal | 197 | 60 | 52.8 | 36.5 | 25.9 | +16.2 [+4.0, +29.7] p 0.0219 | +26.9 [+16.0, +37.0] p 0.0001 |
| update | 139 | 49 | 41.0 | 35.2 | 38.9 | +5.8 [-5.2, +16.7] p 0.3796 | +2.2 [-7.6, +10.6] p 0.7540 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 68.9 | 37.7 | 50650 |
| vector | 74.4 | 27.9 | 63209 |
| long context | 81.6 | 22.9 | 533625 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 67.1 (76) | 66.7 (150) | 60.1 (288) | 55.9 (417) |
| ICE, only the families introduced by 25% | 67.1 | 74.3 | 72.5 | 67.2 |
| vector | 60.0 (75) | 54.0 (150) | 47.9 (290) | 47.7 (417) |
| vector, only the families introduced by 25% | 60.0 | 58.0 | 57.4 | 59.1 |
| long context | 69.7 (76) | 53.0 (149) | 37.4 (289) | 32.1 (417) |
| long context, only the families introduced by 25% | 69.7 | 48.6 | 21.7 | 20.9 |

## S8 (S1's style twin)

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 271 | 57 | 94.5 | 89.8 … 98.0 | 35.8 | 25556 | — |
| vector | 271 | 57 | 95.2 | 91.7 … 98.3 | 38.0 | 28077 | -0.7 (271 pairs) |
| long context | 265 | 57 | 94.3 | 90.3 … 97.8 | 29.1 | 128453 | +0.4 (265 pairs) |
| Mem0 | 130 | 57 | 81.5 | 73.6 … 88.3 | 40.0 | 4852 | +13.1 (130 pairs) |
| A-Mem | 130 | 57 | 88.5 | 82.8 … 93.7 | 46.2 | 12389 | +6.2 (130 pairs) |
| Graphiti | 130 | 57 | 83.1 | 75.2 … 90.0 | 20.8 | 4690 | +11.5 (130 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 271 | 57 | 94.5 | 95.2 | 94.3 | -0.7 [-4.3, +1.9] p 0.8341 | +0.4 [-1.7, +2.8] p 1.0000 |
| all, strict (SCA) | 271 | 57 | 35.8 | 38.0 | 29.1 | -2.2 [-9.2, +4.7] p 0.6038 | +6.0 [-1.2, +13.2] p 0.1420 |
| evidence inside 256K | 257 | 47 | 95.7 | 96.1 | 95.6 | -0.4 [-3.6, +2.2] p 1.0000 | +0.4 [-1.2, +2.6] p 1.0000 |
| evidence inside 256K, strict (SCA) | 257 | 47 | 37.4 | 37.4 | 28.7 | +0.0 [-6.8, +7.3] p 1.0000 | +8.0 [+0.4, +15.5] p 0.0551 |
| changed facts | 145 | 32 | 94.5 | 94.5 | 94.4 | +0.0 [-5.6, +4.1] p 1.0000 | +0.7 [-2.1, +4.2] p 1.0000 |
| never said | 14 | 14 | 71.4 | 78.6 | 71.4 | -7.1 [-21.4, +0.0] p 1.0000 | +0.0 [-21.4, +21.4] p 1.0000 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| S8 | 271 | 57 | 94.5 | 95.2 | 94.3 | -0.7 [-4.3, +1.9] p 0.8341 | +0.4 [-1.7, +2.8] p 1.0000 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| attribution | 15 | 3 | 100.0 | 100.0 | 100.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [+0.0, +0.0] p 1.0000 |
| fact_recall | 28 | 6 | 100.0 | 100.0 | 100.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [+0.0, +0.0] p 1.0000 |
| hypothetical | 4 | 1 | 100.0 | 100.0 | 100.0 | — | — |
| negative | 10 | 10 | 70.0 | 70.0 | 70.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [-30.0, +30.0] p 1.0000 |
| preference | 7 | 1 | 85.7 | 100.0 | 85.7 | — | — |
| temporal | 17 | 6 | 94.1 | 94.1 | 88.2 | +0.0 [-15.8, +18.8] p 1.0000 | +5.9 [+0.0, +21.4] p 1.0000 |
| update | 190 | 30 | 94.7 | 95.3 | 95.1 | -0.5 [-4.8, +2.6] p 1.0000 | +0.0 [-2.4, +2.9] p 1.0000 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 62.0 | 2.8 | 27053 |
| vector | 60.2 | 5.5 | 29491 |
| long context | 68.7 | 4.9 | 136160 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 100.0 (19) | 89.5 (38) | 93.2 (44) | 93.0 (57) |
| ICE, only the families introduced by 25% | 100.0 | 94.7 | 94.7 | 100.0 |
| vector | 94.7 (19) | 89.5 (38) | 95.5 (44) | 93.0 (57) |
| vector, only the families introduced by 25% | 94.7 | 94.7 | 94.7 | 100.0 |
| long context | 100.0 (19) | 89.5 (38) | 95.3 (43) | 90.9 (55) |
| long context, only the families introduced by 25% | 100.0 | 94.7 | 100.0 | 100.0 |

## Suites together (S8 left out)

### all 19 histories

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |
|---|---|---|---|---|---|---|---|
| ICE | 4524 | 1319 | 76.5 | 74.5 … 78.6 | 27.6 | 29398 | 76.0 |
| vector | 4528 | 1319 | 72.3 | 69.9 … 74.7 | 26.4 | 31224 | 70.5 |
| long context | 4511 | 1320 | 67.3 | 65.2 … 69.4 | 18.7 | 188045 | 67.3 |

ICE is ahead of vector in 10 of 19 histories and of long context in 12.

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 84.1 (276) | 81.2 (590) | 76.1 (923) | 71.8 (1285) |
| ICE, only the families introduced by 25% | 84.1 | 81.7 | 83.2 | 83.1 |
| vector | 82.1 (274) | 76.6 (593) | 71.9 (922) | 67.6 (1287) |
| vector, only the families introduced by 25% | 82.1 | 80.5 | 80.2 | 81.1 |
| long context | 84.6 (273) | 76.2 (589) | 62.5 (921) | 54.6 (1281) |
| long context, only the families introduced by 25% | 84.6 | 74.2 | 56.8 | 50.8 |

| first ask after the answer changed, every question | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 203 | 147 | 29 | 27 |
| vector | 203 | 149 | 23 | 31 |
| long context | 203 | 156 | 17 | 30 |

| first ask after the answer changed, asked of every system | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 85 | 68 | 7 | 10 |
| vector | 85 | 74 | 3 | 8 |
| long context | 85 | 73 | 2 | 10 |
| Mem0 | 85 | 49 | 19 | 17 |
| A-Mem | 85 | 61 | 10 | 14 |
| Graphiti | 85 | 43 | 11 | 31 |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 4539 | 1320 | 76.5 | 72.3 | 67.3 | +4.1 [+2.4, +5.8] p 0.0001 | +9.1 [+7.5, +10.7] p 0.0001 |
| all, strict (SCA) | 4539 | 1320 | 27.6 | 26.4 | 18.7 | +1.2 [-0.7, +3.0] p 0.1867 | +8.9 [+7.3, +10.6] p 0.0001 |
| evidence inside 256K | 3181 | 1071 | 84.0 | 80.6 | 86.3 | +3.4 [+1.8, +5.0] p 0.0001 | -2.4 [-3.8, -1.0] p 0.0009 |
| evidence inside 256K, strict (SCA) | 3181 | 1071 | 31.0 | 29.6 | 24.9 | +1.4 [-0.7, +3.6] p 0.1915 | +6.1 [+4.0, +8.2] p 0.0001 |
| evidence beyond 256K | 1029 | 497 | 61.3 | 52.3 | 13.2 | +8.8 [+4.3, +13.1] p 0.0002 | +48.0 [+43.8, +52.0] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 1029 | 497 | 21.3 | 19.3 | 1.9 | +1.9 [-1.4, +5.2] p 0.2777 | +19.2 [+16.2, +22.2] p 0.0001 |
| changed facts | 663 | 219 | 75.8 | 78.0 | 77.8 | -2.1 [-5.6, +1.2] p 0.2392 | -2.0 [-5.6, +1.8] p 0.3311 |
| never said | 329 | 197 | 51.7 | 54.6 | 53.4 | -3.0 [-6.9, +0.9] p 0.1722 | -1.8 [-6.5, +2.9] p 0.5303 |

| evidence this many tokens back | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| <32K | 845 | 476 | 92.1 | 93.5 | 93.8 | -1.3 [-2.9, +0.3] p 0.1365 | -1.6 [-3.3, +0.2] p 0.1013 |
| 32K-128K | 1540 | 912 | 83.5 | 80.2 | 86.1 | +3.3 [+1.2, +5.2] p 0.0014 | -2.6 [-4.4, -0.7] p 0.0091 |
| 128K-512K | 1500 | 731 | 71.5 | 62.9 | 48.8 | +8.6 [+5.5, +11.6] p 0.0001 | +22.6 [+19.5, +25.8] p 0.0001 |
| >512K | 325 | 190 | 50.9 | 41.4 | 9.6 | +9.3 [+2.2, +16.4] p 0.0184 | +41.2 [+34.4, +48.3] p 0.0001 |

### real people (six + private)

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |
|---|---|---|---|---|---|---|---|
| ICE | 2135 | 675 | 61.3 | 57.9 … 64.7 | 20.0 | 30159 | 65.0 |
| vector | 2137 | 675 | 50.4 | 46.6 … 54.1 | 14.5 | 30988 | 54.2 |
| long context | 2136 | 675 | 46.5 | 43.6 … 49.5 | 10.5 | 232533 | 51.9 |

ICE is ahead of vector in 9 of 11 histories and of long context in 9.

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 68.2 (110) | 64.8 (244) | 61.3 (452) | 57.1 (643) |
| ICE, only the families introduced by 25% | 68.2 | 70.9 | 68.6 | 64.0 |
| vector | 62.0 (108) | 51.8 (245) | 49.2 (453) | 47.7 (644) |
| vector, only the families introduced by 25% | 62.0 | 58.4 | 57.6 | 58.2 |
| long context | 68.2 (110) | 50.4 (244) | 41.5 (453) | 34.8 (643) |
| long context, only the families introduced by 25% | 68.2 | 41.8 | 25.5 | 21.0 |

| first ask after the answer changed, every question | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 90 | 39 | 26 | 25 |
| vector | 90 | 38 | 21 | 31 |
| long context | 90 | 47 | 15 | 28 |

| first ask after the answer changed, asked of every system | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 27 | 13 | 6 | 8 |
| vector | 27 | 17 | 2 | 8 |
| long context | 27 | 17 | 1 | 9 |
| Mem0 | 27 | 6 | 7 | 14 |
| A-Mem | 27 | 14 | 3 | 10 |
| Graphiti | 27 | 3 | 7 | 17 |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 2142 | 675 | 61.3 | 50.4 | 46.5 | +10.8 [+7.7, +14.1] p 0.0001 | +14.6 [+11.6, +17.6] p 0.0001 |
| all, strict (SCA) | 2142 | 675 | 20.0 | 14.5 | 10.5 | +5.4 [+2.9, +7.9] p 0.0001 | +9.3 [+7.2, +11.5] p 0.0001 |
| evidence inside 256K | 1089 | 517 | 67.1 | 54.2 | 70.5 | +12.8 [+8.8, +16.8] p 0.0001 | -3.5 [-7.0, -0.1] p 0.0510 |
| evidence inside 256K, strict (SCA) | 1089 | 517 | 24.6 | 15.8 | 18.1 | +8.7 [+5.5, +11.9] p 0.0001 | +6.5 [+3.2, +9.7] p 0.0004 |
| evidence beyond 256K | 835 | 378 | 57.2 | 44.6 | 14.1 | +12.4 [+7.4, +17.2] p 0.0001 | +43.1 [+38.3, +48.1] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 835 | 378 | 16.5 | 13.2 | 1.9 | +3.2 [-0.5, +6.8] p 0.0994 | +14.6 [+11.6, +17.7] p 0.0001 |
| changed facts | 212 | 90 | 46.2 | 43.9 | 44.3 | +2.4 [-5.5, +10.3] p 0.6339 | +1.9 [-7.8, +11.1] p 0.7773 |
| never said | 218 | 86 | 48.2 | 53.7 | 51.1 | -5.5 [-10.8, -0.4] p 0.0565 | -3.2 [-9.5, +3.1] p 0.4093 |

| evidence this many tokens back | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| <32K | 56 | 52 | 67.9 | 62.5 | 75.0 | +5.4 [-5.8, +16.7] p 0.5498 | -7.1 [-16.7, +1.9] p 0.2982 |
| 32K-128K | 572 | 415 | 67.0 | 56.4 | 71.6 | +10.6 [+5.9, +15.3] p 0.0001 | -4.6 [-8.9, -0.2] p 0.0525 |
| 128K-512K | 971 | 464 | 64.0 | 48.4 | 41.4 | +15.4 [+11.2, +19.8] p 0.0001 | +22.4 [+18.4, +26.6] p 0.0001 |
| >512K | 325 | 190 | 50.9 | 41.4 | 9.6 | +9.3 [+2.2, +16.4] p 0.0184 | +41.2 [+34.4, +48.3] p 0.0001 |

### synthetic

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |
|---|---|---|---|---|---|---|---|
| ICE | 2389 | 644 | 90.1 | 88.4 … 91.8 | 34.4 | 28719 | 91.1 |
| vector | 2391 | 644 | 91.9 | 90.2 … 93.5 | 37.0 | 31434 | 92.7 |
| long context | 2375 | 645 | 86.0 | 83.9 … 87.9 | 26.0 | 148034 | 88.5 |

ICE is ahead of vector in 1 of 8 histories and of long context in 3.

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 94.6 (166) | 92.8 (346) | 90.2 (471) | 86.6 (642) |
| ICE, only the families introduced by 25% | 94.6 | 88.4 | 92.2 | 94.6 |
| vector | 95.2 (166) | 94.0 (348) | 93.8 (469) | 87.6 (643) |
| vector, only the families introduced by 25% | 95.2 | 94.0 | 93.9 | 94.6 |
| long context | 95.7 (163) | 94.5 (345) | 82.9 (468) | 74.6 (638) |
| long context, only the families introduced by 25% | 95.7 | 95.0 | 76.5 | 69.4 |

| first ask after the answer changed, every question | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 113 | 108 | 3 | 2 |
| vector | 113 | 111 | 2 | 0 |
| long context | 113 | 109 | 2 | 2 |

| first ask after the answer changed, asked of every system | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 58 | 55 | 1 | 2 |
| vector | 58 | 57 | 1 | 0 |
| long context | 58 | 56 | 1 | 1 |
| Mem0 | 58 | 43 | 12 | 3 |
| A-Mem | 58 | 47 | 7 | 4 |
| Graphiti | 58 | 40 | 4 | 14 |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 2397 | 645 | 90.1 | 91.9 | 86.0 | -1.8 [-2.9, -0.7] p 0.0014 | +4.1 [+2.5, +5.7] p 0.0001 |
| all, strict (SCA) | 2397 | 645 | 34.4 | 37.0 | 26.0 | -2.5 [-4.9, +0.0] p 0.0517 | +8.5 [+5.9, +11.1] p 0.0001 |
| evidence inside 256K | 2092 | 554 | 92.8 | 94.3 | 94.5 | -1.5 [-2.5, -0.6] p 0.0026 | -1.7 [-2.9, -0.6] p 0.0050 |
| evidence inside 256K, strict (SCA) | 2092 | 554 | 34.3 | 36.7 | 28.5 | -2.4 [-5.0, +0.2] p 0.0901 | +5.9 [+3.2, +8.6] p 0.0002 |
| evidence beyond 256K | 194 | 119 | 78.9 | 85.6 | 9.4 | -6.7 [-13.4, -0.5] p 0.0694 | +69.3 [+61.0, +76.5] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 194 | 119 | 41.8 | 45.4 | 2.1 | -3.6 [-12.2, +4.9] p 0.4667 | +39.1 [+31.2, +47.0] p 0.0001 |
| changed facts | 451 | 129 | 89.8 | 94.0 | 93.7 | -4.2 [-7.4, -1.4] p 0.0088 | -3.8 [-7.0, -0.8] p 0.0235 |
| never said | 111 | 111 | 58.6 | 56.4 | 57.8 | +1.8 [-3.6, +7.3] p 0.7504 | +0.9 [-5.5, +6.4] p 1.0000 |

| evidence this many tokens back | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| <32K | 789 | 424 | 93.9 | 95.7 | 95.1 | -1.8 [-3.2, -0.5] p 0.0237 | -1.2 [-2.8, +0.5] p 0.2417 |
| 32K-128K | 968 | 497 | 93.2 | 94.2 | 94.6 | -1.0 [-2.3, +0.2] p 0.1540 | -1.5 [-2.9, +0.0] p 0.0713 |
| 128K-512K | 529 | 267 | 85.4 | 89.4 | 62.4 | -4.0 [-7.2, -0.7] p 0.0273 | +22.9 [+18.3, +27.4] p 0.0001 |

Not graded yet (left out above):

- logs/final-run-main/grade-v30k-4p-A
- logs/final-run-main/grade-v30k-4p-B
- logs/final-run-main/grade-v30k-4p-ICE2
- logs/final-run-main/grade-v30k-4p-LAP
- logs/final-run-main/grade-v30k-4p-S1
- logs/final-run-main/grade-v30k-4p-S2
- logs/final-run-main/grade-v30k-4p-S3
- logs/final-run-main/grade-v30k-4p-S4
- logs/final-run-main/grade-v30k-4p-S5
- logs/final-run-main/grade-v30k-4p-S6
- logs/final-run-main/grade-v30k-4p-S7
- logs/final-run-main/grade-v30k-4p-S8
- logs/final-run-main/grade-v30k-4p-S9
- logs/final-run-main/grade-v30k-4p-SW
- logs/final-run-main/grade-v30k-A
- logs/final-run-main/grade-v30k-B
- logs/final-run-main/grade-v30k-CIRCUIT
- logs/final-run-main/grade-v30k-DEMAND
- logs/final-run-main/grade-v30k-ICE2
- logs/final-run-main/grade-v30k-LAP
- logs/final-run-main/grade-v30k-NOVEL
- logs/final-run-main/grade-v30k-S1
- logs/final-run-main/grade-v30k-S2
- logs/final-run-main/grade-v30k-S3
- logs/final-run-main/grade-v30k-S4
- logs/final-run-main/grade-v30k-S5
- logs/final-run-main/grade-v30k-S6
- logs/final-run-main/grade-v30k-S7
- logs/final-run-main/grade-v30k-S8
- logs/final-run-main/grade-v30k-S9
- logs/final-run-main/grade-v30k-STORY
- logs/final-run-main/grade-v30k-STUDENT
- logs/final-run-main/grade-v30k-SW
- logs/final-run-main/grade-v30k-VIDEO
- logs/z4-run-main/grade-z4-amem-CIRCUIT
- logs/z4-run-main/grade-z4-amem-DEMAND
- logs/z4-run-main/grade-z4-amem-NOVEL
- logs/z4-run-main/grade-z4-amem-STORY
- logs/z4-run-main/grade-z4-amem-STUDENT
- logs/z4-run-main/grade-z4-amem-VIDEO
- logs/z4-run-main/grade-z4-graphiti-CIRCUIT
- logs/z4-run-main/grade-z4-graphiti-DEMAND
- logs/z4-run-main/grade-z4-graphiti-NOVEL
- logs/z4-run-main/grade-z4-graphiti-STORY
- logs/z4-run-main/grade-z4-graphiti-STUDENT
- logs/z4-run-main/grade-z4-graphiti-VIDEO
- logs/z4-run-main/grade-z4-mem0-CIRCUIT
- logs/z4-run-main/grade-z4-mem0-DEMAND
- logs/z4-run-main/grade-z4-mem0-NOVEL
- logs/z4-run-main/grade-z4-mem0-STORY
- logs/z4-run-main/grade-z4-mem0-STUDENT
- logs/z4-run-main/grade-z4-mem0-VIDEO
- logs/z4-run-main/grade-z44p-amem-A
- logs/z4-run-main/grade-z44p-amem-B
- logs/z4-run-main/grade-z44p-amem-ICE2
- logs/z4-run-main/grade-z44p-amem-LAP
- logs/z4-run-main/grade-z44p-amem-S1
- logs/z4-run-main/grade-z44p-amem-S2
- logs/z4-run-main/grade-z44p-amem-S3
- logs/z4-run-main/grade-z44p-amem-S4
- logs/z4-run-main/grade-z44p-amem-S5
- logs/z4-run-main/grade-z44p-amem-S6
- logs/z4-run-main/grade-z44p-amem-S7
- logs/z4-run-main/grade-z44p-amem-S8
- logs/z4-run-main/grade-z44p-amem-S9
- logs/z4-run-main/grade-z44p-amem-SW
- logs/z4-run-main/grade-z44p-graphiti-A
- logs/z4-run-main/grade-z44p-graphiti-B
- logs/z4-run-main/grade-z44p-graphiti-ICE2
- logs/z4-run-main/grade-z44p-graphiti-LAP
- logs/z4-run-main/grade-z44p-graphiti-S1
- logs/z4-run-main/grade-z44p-graphiti-S2
- logs/z4-run-main/grade-z44p-graphiti-S3
- logs/z4-run-main/grade-z44p-graphiti-S4
- logs/z4-run-main/grade-z44p-graphiti-S5
- logs/z4-run-main/grade-z44p-graphiti-S6
- logs/z4-run-main/grade-z44p-graphiti-S7
- logs/z4-run-main/grade-z44p-graphiti-S8
- logs/z4-run-main/grade-z44p-graphiti-S9
- logs/z4-run-main/grade-z44p-graphiti-SW
- logs/z4-run-main/grade-z44p-mem0-S1 (graded, not used: the suite is incomplete)
- logs/z4-run-main/grade-z44p-mem0-S2
- logs/z4-run-main/grade-z44p-mem0-S3
- logs/z4-run-main/grade-z44p-mem0-S4
- logs/z4-run-main/grade-z44p-mem0-S5
- logs/z4-run-main/grade-z44p-mem0-S6
- logs/z4-run-main/grade-z44p-mem0-S7
- logs/z4-run-main/grade-z44p-mem0-S8
- logs/z4-run-main/grade-z44p-mem0-S9
