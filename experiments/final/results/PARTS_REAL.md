# ICE's parts on the six people: evidence found

Written by `experiments/final/parts_real.py --report`; do not edit by hand. Each question once, at its last point.

## six people (380 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 85.5 | 51.9 | 43.3 | 31,062 | — | — | — |
| meaning alone | 70.1 | 54.4 | 40.6 | 31,774 | -15.3 [-19.5, -11.2] | +2.5 [-2.0, +7.1] | -2.7 [-6.5, +1.2] |
| meaning + keywords | 52.4 | 35.3 | 14.0 | 31,833 | -33.0 [-37.6, -28.4] | -16.6 [-21.5, -11.4] | -29.3 [-34.3, -24.5] |
| meaning + keywords + reranker | 82.5 | 61.4 | 41.0 | 31,706 | -2.9 [-5.4, -0.7] | +9.5 [+6.0, +13.1] | -2.3 [-6.0, +1.7] |
| ICE without its reranker | 57.0 | 29.6 | 27.9 | 27,483 | -28.4 [-32.7, -24.1] | -22.2 [-27.2, -17.4] | -15.4 [-20.7, -10.3] |
| plain vector search (messages) | 64.0 | 28.0 | 29.8 | 31,475 | -21.4 [-26.0, -16.7] | -23.9 [-28.7, -19.1] | -13.6 [-18.3, -8.6] |

## about the user's words (93 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 78.3 | 55.0 | 46.1 | 30,056 | — | — | — |
| meaning alone | 72.8 | 59.3 | 45.2 | 30,890 | -5.6 [-12.9, +2.5] | +4.3 [-4.3, +13.1] | -0.9 [-8.8, +7.2] |
| meaning + keywords | 54.3 | 44.1 | 19.5 | 31,044 | -24.0 [-33.0, -15.4] | -10.9 [-21.9, +0.0] | -26.5 [-37.1, -15.8] |
| meaning + keywords + reranker | 79.0 | 64.2 | 45.2 | 30,972 | +0.7 [-3.8, +5.2] | +9.1 [+2.1, +16.5] | -0.9 [-8.6, +7.3] |
| ICE without its reranker | 51.4 | 28.5 | 27.2 | 26,108 | -26.9 [-36.4, -17.6] | -26.5 [-36.7, -16.7] | -18.8 [-29.8, -7.7] |
| plain vector search (messages) | 71.9 | 41.2 | 42.6 | 30,764 | -6.5 [-16.5, +3.4] | -13.8 [-24.2, -3.6] | -3.4 [-12.2, +5.6] |

## about the assistant's words (226 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 88.3 | 52.0 | 42.9 | 31,504 | — | — | — |
| meaning alone | 68.5 | 52.8 | 39.6 | 32,151 | -19.8 [-25.6, -14.6] | +0.8 [-5.6, +7.0] | -3.4 [-8.5, +2.1] |
| meaning + keywords | 51.9 | 32.2 | 12.2 | 32,180 | -36.4 [-42.9, -30.3] | -19.8 [-26.5, -13.2] | -30.7 [-36.9, -24.8] |
| meaning + keywords + reranker | 84.0 | 61.5 | 40.6 | 32,064 | -4.4 [-7.8, -1.2] | +9.5 [+4.6, +14.8] | -2.4 [-7.6, +2.9] |
| ICE without its reranker | 58.4 | 30.6 | 27.4 | 27,389 | -29.9 [-35.5, -24.4] | -21.4 [-27.7, -15.2] | -15.5 [-22.1, -9.0] |
| plain vector search (messages) | 59.1 | 23.0 | 25.0 | 31,724 | -29.2 [-35.8, -22.6] | -29.0 [-35.4, -22.8] | -17.9 [-24.0, -11.5] |

## NOVEL (66 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 97.2 | 63.0 | 53.7 | 28,905 | — | — | — |
| meaning alone | 74.9 | 63.3 | 49.0 | 29,790 | -22.3 [-31.8, -13.4] | +0.2 [-9.1, +8.6] | -4.7 [-12.9, +3.2] |
| meaning + keywords | 59.3 | 44.7 | 21.2 | 29,963 | -37.9 [-48.6, -27.3] | -18.3 [-27.4, -9.2] | -32.5 [-44.2, -20.8] |
| meaning + keywords + reranker | 93.0 | 70.2 | 49.6 | 29,475 | -4.3 [-9.8, +0.3] | +7.2 [+0.0, +14.3] | -4.0 [-13.3, +5.4] |
| ICE without its reranker | 66.1 | 37.3 | 35.3 | 26,846 | -31.1 [-41.2, -21.8] | -25.7 [-38.1, -13.3] | -18.4 [-32.8, -4.4] |
| plain vector search (messages) | 72.5 | 34.6 | 33.9 | 29,903 | -24.7 [-34.3, -15.2] | -28.4 [-40.6, -16.7] | -19.7 [-31.2, -9.1] |

## STUDENT (54 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 80.4 | 50.9 | 41.5 | 31,789 | — | — | — |
| meaning alone | 61.2 | 42.9 | 35.7 | 32,338 | -19.3 [-29.1, -10.2] | -8.0 [-19.4, +3.8] | -5.8 [-16.8, +5.2] |
| meaning + keywords | 34.7 | 16.7 | 2.7 | 32,357 | -45.8 [-59.4, -31.7] | -34.2 [-48.8, -19.1] | -38.9 [-50.8, -27.9] |
| meaning + keywords + reranker | 71.3 | 50.0 | 37.3 | 32,330 | -9.1 [-16.7, -2.7] | -0.9 [-9.6, +7.7] | -4.2 [-13.0, +4.7] |
| ICE without its reranker | 38.0 | 15.9 | 9.2 | 20,505 | -42.4 [-55.6, -29.9] | -35.0 [-49.3, -20.9] | -32.3 [-43.7, -22.2] |
| plain vector search (messages) | 67.3 | 14.6 | 28.5 | 31,957 | -13.1 [-27.8, +1.2] | -36.3 [-49.0, -24.9] | -13.0 [-27.1, +1.5] |

## DEMAND (62 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 85.5 | 54.4 | 39.9 | 28,662 | — | — | — |
| meaning alone | 75.3 | 54.5 | 45.5 | 29,442 | -10.2 [-20.3, +0.0] | +0.1 [-11.2, +10.5] | +5.6 [-4.2, +15.7] |
| meaning + keywords | 55.1 | 45.2 | 17.0 | 29,476 | -30.4 [-40.4, -20.6] | -9.2 [-20.9, +2.0] | -22.9 [-34.0, -11.3] |
| meaning + keywords + reranker | 86.8 | 60.3 | 46.9 | 29,419 | +1.3 [-2.0, +5.4] | +5.9 [-1.2, +13.7] | +7.1 [-1.7, +15.8] |
| ICE without its reranker | 37.4 | 20.7 | 24.5 | 21,354 | -48.1 [-59.7, -36.2] | -33.7 [-44.5, -23.3] | -15.4 [-28.9, -2.5] |
| plain vector search (messages) | 66.5 | 34.2 | 30.5 | 29,199 | -19.0 [-30.5, -8.8] | -20.2 [-30.9, -10.1] | -9.3 [-20.7, +0.9] |

## STORY (65 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 93.0 | 56.0 | 53.9 | 30,835 | — | — | — |
| meaning alone | 80.0 | 64.4 | 45.6 | 31,517 | -13.0 [-20.8, -5.8] | +8.4 [-1.9, +19.0] | -8.3 [-16.3, -1.5] |
| meaning + keywords | 71.8 | 40.9 | 17.6 | 31,541 | -21.1 [-31.1, -12.6] | -15.1 [-28.8, -1.6] | -36.4 [-48.2, -25.2] |
| meaning + keywords + reranker | 88.5 | 69.6 | 47.9 | 31,499 | -4.5 [-9.6, -0.8] | +13.7 [+4.2, +23.5] | -6.0 [-13.9, +1.4] |
| ICE without its reranker | 77.2 | 39.0 | 27.8 | 29,898 | -15.8 [-24.0, -8.7] | -17.0 [-29.9, -5.1] | -26.1 [-39.0, -14.0] |
| plain vector search (messages) | 56.6 | 36.5 | 34.0 | 30,651 | -36.4 [-47.7, -25.3] | -19.5 [-30.9, -9.1] | -19.9 [-30.4, -10.1] |

## CIRCUIT (68 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 77.2 | 39.7 | 35.5 | 32,580 | — | — | — |
| meaning alone | 71.6 | 56.8 | 37.7 | 33,529 | -5.6 [-16.6, +5.2] | +17.1 [+6.8, +27.7] | +2.2 [-8.9, +13.4] |
| meaning + keywords | 57.9 | 43.3 | 19.0 | 33,590 | -19.4 [-30.4, -8.8] | +3.6 [-6.7, +14.8] | -16.5 [-28.8, -4.7] |
| meaning + keywords + reranker | 78.5 | 62.7 | 37.7 | 33,552 | +1.2 [-6.1, +8.6] | +23.0 [+12.7, +33.5] | +2.2 [-8.9, +13.4] |
| ICE without its reranker | 66.7 | 34.2 | 32.3 | 31,414 | -10.5 [-17.6, -4.4] | -5.5 [-14.3, +3.3] | -3.2 [-12.2, +5.6] |
| plain vector search (messages) | 62.5 | 29.5 | 30.0 | 33,208 | -14.7 [-25.4, -4.5] | -10.2 [-22.8, +2.3] | -5.5 [-17.3, +6.9] |

## VIDEO (65 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 78.7 | 47.7 | 35.2 | 33,575 | — | — | — |
| meaning alone | 56.2 | 42.4 | 29.5 | 33,967 | -22.5 [-33.4, -12.2] | -5.3 [-17.0, +6.3] | -5.7 [-14.4, +2.7] |
| meaning + keywords | 32.5 | 17.8 | 4.4 | 33,996 | -46.2 [-57.6, -34.4] | -29.9 [-41.4, -18.4] | -30.8 [-41.3, -21.2] |
| meaning + keywords + reranker | 75.4 | 53.1 | 26.5 | 33,908 | -3.3 [-8.3, +1.7] | +5.5 [-1.3, +12.3] | -8.7 [-17.2, +0.1] |
| ICE without its reranker | 52.0 | 27.7 | 34.5 | 33,246 | -26.7 [-37.5, -16.5] | -20.0 [-31.5, -9.1] | -0.7 [-12.7, +11.1] |
| plain vector search (messages) | 59.4 | 16.2 | 21.2 | 33,853 | -19.4 [-31.4, -6.1] | -31.4 [-43.6, -19.5] | -13.9 [-24.6, -4.3] |
