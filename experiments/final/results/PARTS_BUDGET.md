# Evidence found at a real memory budget, re-packed by ICE's own code (Z4, exploratory, no model)

Written by `experiments/final/parts_budget.py`; do not edit by hand. TRAPS 186. Each read passes ice_2k's own-budget check first.

## six people (380 questions)

| version | 500 | 1,000 | 2,000 | 4,000 | 8,000 | 16,000 |
|---|---|---|---|---|---|---|
| ICE, whole | 43.4 | 52.1 | 56.7 | 65.5 | 71.3 | 78.1 |
| meaning, reranked | 17.6 | 30.1 | 41.0 | 50.4 | 59.4 | 63.8 |
| meaning + keywords, not reranked | 8.7 | 10.5 | 15.3 | 19.1 | 28.8 | 39.0 |
| meaning + keywords + reranker | 17.2 | 30.0 | 41.7 | 53.8 | 63.5 | 73.9 |
| meaning, not reranked, always fetched | 7.7 | 7.7 | 9.4 | 15.2 | 21.0 | 31.9 |

Minus whole ICE:

| version | 500 | 1,000 | 2,000 | 4,000 | 8,000 | 16,000 |
|---|---|---|---|---|---|---|
| meaning, reranked | -25.8 [-30.7, -21.0] | -22.0 [-26.8, -17.4] | -15.7 [-20.0, -11.4] | -15.1 [-19.2, -10.8] | -11.8 [-15.9, -7.8] | -14.2 [-18.5, -10.3] |
| meaning + keywords, not reranked | -34.7 [-39.3, -30.1] | -41.6 [-46.2, -36.8] | -41.4 [-46.0, -36.6] | -46.4 [-51.1, -41.9] | -42.5 [-47.1, -37.8] | -39.1 [-43.7, -34.5] |
| meaning + keywords + reranker | -26.2 [-31.1, -21.4] | -22.1 [-26.6, -17.5] | -15.0 [-19.4, -10.7] | -11.6 [-15.3, -7.8] | -7.8 [-11.1, -4.5] | -4.2 [-7.1, -1.5] |
| meaning, not reranked, always fetched | -35.7 [-40.0, -31.1] | -44.4 [-49.2, -39.9] | -47.3 [-51.8, -42.6] | -50.3 [-54.9, -45.8] | -50.3 [-54.9, -45.4] | -46.2 [-50.8, -41.6] |

Reads: full_default: re-packed 380, warm_vector: re-packed 380, add_1_bm25: re-packed 380, add_2_rerank: re-packed 380, meaning_norerank_fetch: re-packed 380

## LoCoMo (1530 questions)

| version | 500 | 1,000 | 2,000 | 4,000 | 8,000 | 16,000 |
|---|---|---|---|---|---|---|
| ICE, whole | 75.7 | 82.0 | 86.5 | 89.7 | 91.4 | 92.7 |
| meaning, reranked | 69.3 | 75.3 | 78.1 | 80.5 | 81.9 | 82.2 |
| meaning + keywords, not reranked | 25.9 | 39.3 | 55.8 | 71.1 | 84.7 | 93.0 |
| meaning + keywords + reranker | 75.3 | 82.8 | 87.0 | 90.4 | 92.2 | 93.5 |
| meaning, not reranked, always fetched | 19.5 | 32.1 | 47.7 | 65.3 | 78.4 | 83.8 |

Minus whole ICE:

| version | 500 | 1,000 | 2,000 | 4,000 | 8,000 | 16,000 |
|---|---|---|---|---|---|---|
| meaning, reranked | -6.4 [-7.9, -4.9] | -6.8 [-8.1, -5.5] | -8.4 [-9.8, -7.1] | -9.2 [-10.6, -7.9] | -9.5 [-11.0, -8.2] | -10.5 [-11.9, -9.2] |
| meaning + keywords, not reranked | -49.8 [-52.2, -47.3] | -42.7 [-45.0, -40.2] | -30.7 [-33.0, -28.4] | -18.6 [-20.6, -16.5] | -6.7 [-8.0, -5.4] | +0.4 [-0.4, +1.1] |
| meaning + keywords + reranker | -0.4 [-1.4, +0.7] | +0.8 [-0.1, +1.6] | +0.5 [-0.2, +1.3] | +0.8 [+0.0, +1.5] | +0.8 [+0.1, +1.5] | +0.9 [+0.2, +1.6] |
| meaning, not reranked, always fetched | -56.2 [-58.6, -53.7] | -49.9 [-52.2, -47.5] | -38.8 [-41.1, -36.5] | -24.4 [-26.6, -22.1] | -13.0 [-14.7, -11.2] | -8.8 [-10.3, -7.4] |

Reads: full_default: re-packed 1530, warm_vector: re-packed 1532, add_1_bm25: re-packed 1530, add_2_rerank: re-packed 1530, meaning_norerank_fetch: re-packed 1532, full_default: own-budget packing differs from the saved packing 2, add_1_bm25: own-budget packing differs from the saved packing 2, add_2_rerank: own-budget packing differs from the saved packing 2
