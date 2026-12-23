# ICE against vector search, two answering models (judge for all: gpt56terra)

ACC (%); differences in points with a 95% interval over families. Vector search has no dates, except Muse's on the six people.

## Qwen3.6 alone

| histories | questions | qwen: ICE | qwen: vector | difference |
|---|---|---|---|---|
| Synthetic (8) | 1030 | 70.9 | 71.4 | -0.5 [-3.1, +2.1] |
| Synthetic (8), without questions about time | 967 | 73.5 | 74.0 | -0.5 [-3.1, +2.0] |
| The author's (5) | 341 | 23.5 | 16.1 | +7.3 [+2.3, +12.5] |
| The author's (5), without questions about time | 280 | 26.4 | 18.6 | +7.9 [+2.2, +13.6] |
| Six people (6) | 1351 | 31.2 | 25.9 | +5.3 [+2.3, +8.4] |
| Six people (6), without questions about time | 1161 | 35.2 | 29.1 | +6.1 [+2.6, +9.7] |
| Real conversations (11) | 1692 | 29.7 | 23.9 | +5.7 [+3.1, +8.4] |
| Real conversations (11), without questions about time | 1441 | 33.5 | 27.1 | +6.5 [+3.5, +9.6] |

## Both models, the same questions

| histories | questions | qwen: ICE | qwen: vector | difference | muse: ICE | muse: vector | difference | change |
|---|---|---|---|---|---|---|---|---|
| Synthetic (8) | 1024 | 70.7 | 71.4 | -0.7 [-3.2, +1.9] | 85.3 | 84.0 | +1.3 [-0.6, +3.1] | -2.0 [-5.1, +1.2] |
| Synthetic (8), without questions about time | 961 | 73.4 | 74.1 | -0.7 [-3.4, +1.8] | 86.7 | 87.1 | -0.4 [-2.2, +1.3] | -0.3 [-3.5, +2.8] |
| The author's (5) | 336 | 23.5 | 16.4 | +7.1 [+2.1, +12.4] | 58.0 | 44.9 | +13.1 [+6.5, +19.8] | -6.0 [-13.0, +1.0] |
| The author's (5), without questions about time | 276 | 26.4 | 18.8 | +7.6 [+1.8, +13.5] | 60.9 | 44.2 | +16.7 [+9.1, +24.2] | -9.1 [-16.7, -1.4] |
| Six people (6) | 1342 | 31.1 | 26.0 | +5.1 [+2.1, +8.2] | 55.2 | 44.8 | +10.4 [+6.4, +14.5] | -5.3 [-9.2, -1.4] |
| Six people (6), without questions about time | 1153 | 35.2 | 29.2 | +6.0 [+2.5, +9.5] | 58.9 | 47.9 | +11.0 [+6.6, +15.6] | -5.0 [-9.2, -0.9] |
| Real conversations (11) | 1678 | 29.6 | 24.1 | +5.5 [+2.9, +8.2] | 55.8 | 44.8 | +11.0 [+7.5, +14.5] | -5.4 [-8.8, -2.0] |
| Real conversations (11), without questions about time | 1429 | 33.5 | 27.2 | +6.3 [+3.3, +9.4] | 59.3 | 47.2 | +12.1 [+8.4, +16.0] | -5.8 [-9.5, -2.2] |

## Muse's answers, two judges (Muse's own judge in the registered run, and this run's)

| histories | questions | agree on ICE's | agree on vector's | own judge: ICE | vector | difference | this judge: ICE | vector | difference | change |
|---|---|---|---|---|---|---|---|---|---|---|
| Synthetic (8) | 1038 | 94.6 | 95.4 | 88.9 | 87.6 | +1.3 [-0.3, +3.0] | 85.3 | 83.9 | +1.3 [-0.5, +3.2] | +0.0 [-1.9, +1.8] |
| The author's (5) | 341 | 89.7 | 87.1 | 63.0 | 51.9 | +11.1 [+5.4, +17.0] | 58.1 | 44.9 | +13.2 [+6.7, +19.7] | +2.1 [-2.6, +6.7] |
| Six people (6) | 1381 | 89.7 | 92.0 | 61.0 | 50.8 | +10.1 [+6.1, +14.3] | 55.6 | 44.8 | +10.8 [+6.9, +14.8] | +0.7 [-1.6, +3.0] |
