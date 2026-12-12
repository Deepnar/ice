# Full LSREP — every observation counted (revision 38)

## private

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 748 | 233 | 61.8 | 55.6 … 67.6 | 22.1 | 28728 | — |
| vector | 749 | 233 | 49.8 | 43.4 … 56.2 | 13.8 | 29001 | +11.9 (746 pairs) |
| long context | 748 | 233 | 49.6 | 44.3 … 54.7 | 11.2 | 219576 | +12.1 (744 pairs) |
| Mem0 | 346 | 233 | 19.7 | 14.9 … 24.7 | 3.8 | 5435 | +43.1 (343 pairs) |
| A-Mem | 346 | 233 | 41.3 | 35.1 … 47.4 | 11.6 | 36184 | +21.6 (343 pairs) |
| Graphiti | 345 | 233 | 12.8 | 8.9 … 16.5 | 3.8 | 5255 | +50.3 (342 pairs) |

## synthetic

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 2389 | 644 | 90.1 | 88.4 … 91.8 | 34.4 | 28719 | — |
| vector | 2391 | 644 | 91.9 | 90.2 … 93.5 | 37.0 | 31434 | -1.8 (2384 pairs) |
| long context | 2375 | 645 | 86.0 | 83.9 … 87.9 | 26.0 | 148034 | +4.1 (2367 pairs) |
| Mem0 | 1043 | 645 | 76.1 | 73.1 … 78.9 | 31.8 | 5341 | +12.8 (1040 pairs) |
| A-Mem | 1043 | 645 | 80.9 | 78.2 … 83.4 | 35.0 | 10309 | +8.1 (1040 pairs) |
| Graphiti | 1043 | 645 | 63.9 | 60.5 … 67.2 | 20.7 | 5157 | +25.0 (1040 pairs) |

## six people

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|

## S8 (S1's style twin)

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 271 | 57 | 94.5 | 89.8 … 98.0 | 35.8 | 25556 | — |
| vector | 271 | 57 | 95.2 | 91.7 … 98.3 | 38.0 | 28077 | -0.7 (271 pairs) |
| long context | 265 | 57 | 94.3 | 90.3 … 97.8 | 29.1 | 128453 | +0.4 (265 pairs) |
| Mem0 | 130 | 57 | 81.5 | 73.6 … 88.3 | 40.0 | 4852 | +13.1 (130 pairs) |
| A-Mem | 130 | 57 | 88.5 | 82.8 … 93.7 | 46.2 | 12389 | +6.2 (130 pairs) |
| Graphiti | 130 | 57 | 83.1 | 75.2 … 90.0 | 20.8 | 4690 | +11.5 (130 pairs) |

Not graded yet (left out above):

- logs/final-run-main/grade-real-CIRCUIT
- logs/final-run-main/grade-real-DEMAND
- logs/final-run-main/grade-real-NOVEL
- logs/final-run-main/grade-real-STORY
- logs/final-run-main/grade-real-STUDENT
- logs/final-run-main/grade-real-VIDEO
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
- logs/z4-run-main/grade-z44p-mem0-A
- logs/z4-run-main/grade-z44p-mem0-B
- logs/z4-run-main/grade-z44p-mem0-ICE2
- logs/z4-run-main/grade-z44p-mem0-LAP
- logs/z4-run-main/grade-z44p-mem0-S1
- logs/z4-run-main/grade-z44p-mem0-S2
- logs/z4-run-main/grade-z44p-mem0-S3
- logs/z4-run-main/grade-z44p-mem0-S4
- logs/z4-run-main/grade-z44p-mem0-S5
- logs/z4-run-main/grade-z44p-mem0-S6
- logs/z4-run-main/grade-z44p-mem0-S7
- logs/z4-run-main/grade-z44p-mem0-S8
- logs/z4-run-main/grade-z44p-mem0-S9
- logs/z4-run-main/grade-z44p-mem0-SW
