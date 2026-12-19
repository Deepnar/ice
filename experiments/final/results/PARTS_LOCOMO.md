# ICE's parts on LoCoMo: evidence found

Written by `experiments/final/parts_locomo.py --report`; do not edit by hand. Evidence found only: nothing answered. Every LoCoMo question with evidence, once.

Memory always fetched, where ICE fetched it anyway: 30 of 30 reads identical to ICE without its reranker.

## ten conversations (1532 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 92.9 | 83.5 | 86.4 | 16,946 | — | — | — |
| meaning, reranked | 82.1 | 76.2 | 78.0 | 10,432 | -10.8 [-12.2, -9.3] | -7.3 [-8.7, -6.0] | -8.3 [-9.7, -7.0] |
| meaning + keywords, not reranked | 93.5 | 46.9 | 55.7 | 16,517 | +0.7 [-0.0, +1.4] | -36.6 [-38.9, -34.3] | -30.6 [-32.9, -28.5] |
| meaning + keywords + reranker | 93.5 | 84.4 | 86.9 | 16,517 | +0.7 [-0.0, +1.4] | +0.9 [+0.3, +1.5] | +0.6 [-0.0, +1.3] |
| ICE without its reranker (and so without its rescue) | 51.3 | 26.7 | 30.3 | 9,481 | -41.6 [-44.0, -39.1] | -56.8 [-59.1, -54.4] | -56.0 [-58.3, -53.6] |
| ICE without its reranker, memory always fetched | 94.3 | 45.6 | 53.9 | 17,218 | +1.4 [+0.9, +2.0] | -37.9 [-40.2, -35.5] | -32.5 [-34.7, -30.3] |
| ICE, whole, its own 2K reads | 86.4 | 83.6 | 86.4 | 1,741 | -6.5 [-7.5, -5.5] | +0.1 [-0.5, +0.8] | +0.1 [-0.5, +0.6] |
| plain vector search (messages, undated) | 97.3 | 67.4 | 84.8 | 24,121 | +4.4 [+3.5, +5.3] | -16.1 [-17.9, -14.3] | -1.6 [-3.1, -0.2] |
| meaning, reranked, always fetched | 83.8 | 77.4 | 79.5 | 10,672 | -9.1 [-10.6, -7.6] | -6.1 [-7.5, -4.7] | -6.8 [-8.3, -5.4] |
| meaning, not reranked, always fetched | 83.8 | 38.3 | 47.7 | 10,672 | -9.1 [-10.6, -7.6] | -45.2 [-47.6, -42.9] | -38.7 [-41.0, -36.4] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning: reranked minus not reranked | +0.0 [+0.0, +0.0] | +39.1 [+36.8, +41.6] | +31.9 [+29.6, +34.1] |
| not reranked: meaning + keywords minus meaning | +9.8 [+8.4, +11.1] | +8.6 [+6.9, +10.3] | +8.1 [+6.3, +9.8] |
| reranked: meaning + keywords minus meaning | +9.8 [+8.4, +11.1] | +7.0 [+5.8, +8.3] | +7.4 [+6.2, +8.8] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -1.7 [-3.1, -0.2] | — | — |

## multi_hop questions (282 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 91.6 | 67.1 | 74.1 | 16,823 | — | — | — |
| meaning, reranked | 74.4 | 58.8 | 63.6 | 10,295 | -17.2 [-20.2, -14.3] | -8.3 [-11.2, -5.9] | -10.5 [-13.5, -7.9] |
| meaning + keywords, not reranked | 92.0 | 33.4 | 41.1 | 16,539 | +0.4 [-0.9, +2.0] | -33.6 [-38.5, -29.1] | -33.0 [-37.9, -28.3] |
| meaning + keywords + reranker | 92.0 | 67.8 | 74.1 | 16,539 | +0.4 [-0.9, +2.0] | +0.7 [-0.1, +1.6] | +0.0 [-0.9, +1.1] |
| ICE without its reranker (and so without its rescue) | 37.8 | 15.5 | 18.8 | 7,062 | -53.8 [-59.2, -48.3] | -51.6 [-56.5, -46.8] | -55.3 [-60.2, -50.4] |
| ICE without its reranker, memory always fetched | 93.4 | 31.0 | 40.0 | 17,169 | +1.8 [+0.4, +3.5] | -36.0 [-40.8, -31.4] | -34.1 [-38.9, -29.3] |
| ICE, whole, its own 2K reads | 73.7 | 67.7 | 73.7 | 1,741 | -17.9 [-21.0, -14.9] | +0.7 [-0.9, +2.0] | -0.4 [-2.0, +1.1] |
| plain vector search (messages, undated) | 99.0 | 44.5 | 73.3 | 23,981 | +7.4 [+5.3, +9.8] | -22.6 [-26.5, -18.8] | -0.8 [-4.5, +3.1] |
| meaning, reranked, always fetched | 76.0 | 59.6 | 64.8 | 10,590 | -15.6 [-18.8, -12.5] | -7.4 [-10.2, -5.1] | -9.3 [-12.2, -6.5] |
| meaning, not reranked, always fetched | 76.0 | 23.9 | 32.3 | 10,590 | -15.6 [-18.8, -12.5] | -43.1 [-48.0, -38.6] | -41.8 [-46.5, -37.2] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning: reranked minus not reranked | +0.0 [+0.0, +0.0] | +35.7 [+31.3, +40.2] | +32.5 [+28.5, +36.8] |
| not reranked: meaning + keywords minus meaning | +16.0 [+13.2, +18.9] | +9.5 [+6.9, +12.2] | +8.8 [+5.9, +11.6] |
| reranked: meaning + keywords minus meaning | +16.0 [+13.2, +18.9] | +8.2 [+6.0, +10.7] | +9.3 [+6.7, +12.1] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -0.3 [-4.1, +3.3] | — | — |

## open_domain questions (89 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 72.0 | 47.5 | 54.5 | 15,580 | — | — | — |
| meaning, reranked | 59.9 | 43.8 | 48.6 | 8,873 | -12.2 [-18.1, -7.0] | -3.7 [-8.9, +0.9] | -5.9 [-11.1, -1.5] |
| meaning + keywords, not reranked | 81.7 | 20.2 | 30.5 | 16,696 | +9.7 [+3.9, +16.5] | -27.3 [-37.3, -17.5] | -24.0 [-33.8, -14.0] |
| meaning + keywords + reranker | 81.7 | 54.0 | 61.8 | 16,696 | +9.7 [+3.9, +16.5] | +6.6 [+2.3, +11.3] | +7.3 [+2.2, +12.9] |
| ICE without its reranker (and so without its rescue) | 21.9 | 9.0 | 9.6 | 4,695 | -50.1 [-60.0, -40.6] | -38.5 [-47.9, -29.4] | -44.9 [-54.4, -35.7] |
| ICE without its reranker, memory always fetched | 82.1 | 23.3 | 32.9 | 17,423 | +10.1 [+4.5, +16.9] | -24.2 [-34.3, -14.3] | -21.6 [-31.1, -12.0] |
| ICE, whole, its own 2K reads | 53.1 | 48.0 | 53.1 | 1,598 | -18.9 [-25.5, -12.5] | +0.6 [-0.6, +2.0] | -1.3 [-5.0, +1.9] |
| plain vector search (messages, undated) | 96.4 | 44.0 | 64.3 | 24,583 | +24.3 [+16.7, +32.6] | -3.5 [-11.7, +3.9] | +9.8 [+2.6, +17.4] |
| meaning, reranked, always fetched | 70.0 | 48.8 | 57.6 | 10,318 | -2.0 [-9.0, +5.5] | +1.3 [-4.0, +6.2] | +3.1 [-3.3, +9.7] |
| meaning, not reranked, always fetched | 70.0 | 18.3 | 24.1 | 10,318 | -2.0 [-9.0, +5.5] | -29.2 [-38.8, -19.8] | -30.3 [-39.9, -20.8] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning: reranked minus not reranked | +0.0 [+0.0, +0.0] | +30.5 [+22.3, +39.2] | +33.4 [+24.4, +42.6] |
| not reranked: meaning + keywords minus meaning | +11.8 [+6.6, +17.9] | +1.9 [-3.8, +7.7] | +6.3 [-0.8, +13.9] |
| reranked: meaning + keywords minus meaning | +11.8 [+6.6, +17.9] | +5.2 [+0.5, +10.6] | +4.2 [-2.0, +10.8] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | +11.2 [+3.3, +19.2] | — | — |

## single_hop questions (841 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 95.9 | 91.6 | 93.4 | 17,337 | — | — | — |
| meaning, reranked | 86.8 | 84.2 | 85.2 | 10,749 | -9.1 [-11.1, -7.3] | -7.4 [-9.4, -5.7] | -8.2 [-10.0, -6.4] |
| meaning + keywords, not reranked | 95.6 | 52.0 | 61.1 | 16,619 | -0.4 [-0.8, +0.0] | -39.7 [-43.2, -36.2] | -32.3 [-35.6, -29.2] |
| meaning + keywords + reranker | 95.6 | 91.9 | 93.2 | 16,619 | -0.4 [-0.8, +0.0] | +0.2 [-0.2, +0.7] | -0.1 [-0.6, +0.2] |
| ICE without its reranker (and so without its rescue) | 54.0 | 29.8 | 33.4 | 9,992 | -41.9 [-45.2, -38.8] | -61.9 [-65.3, -58.6] | -59.9 [-63.2, -56.8] |
| ICE without its reranker, memory always fetched | 95.9 | 50.4 | 58.5 | 17,337 | +0.0 [+0.0, +0.0] | -41.2 [-44.6, -37.8] | -34.9 [-38.2, -31.5] |
| ICE, whole, its own 2K reads | 93.5 | 91.6 | 93.5 | 1,755 | -2.4 [-3.6, -1.5] | +0.0 [-0.8, +0.8] | +0.1 [-0.6, +0.8] |
| plain vector search (messages, undated) | 97.3 | 74.5 | 89.7 | 24,280 | +1.4 [+0.7, +2.1] | -17.1 [-19.8, -14.3] | -3.7 [-5.5, -1.9] |
| meaning, reranked, always fetched | 86.8 | 84.2 | 85.2 | 10,749 | -9.1 [-11.1, -7.3] | -7.4 [-9.4, -5.7] | -8.2 [-10.0, -6.4] |
| meaning, not reranked, always fetched | 86.8 | 43.7 | 53.8 | 10,749 | -9.1 [-11.1, -7.3] | -48.0 [-51.4, -44.6] | -39.6 [-43.1, -36.3] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning: reranked minus not reranked | +0.0 [+0.0, +0.0] | +40.5 [+37.2, +43.9] | +31.4 [+28.3, +34.6] |
| not reranked: meaning + keywords minus meaning | +8.8 [+7.0, +10.7] | +8.3 [+5.7, +10.8] | +7.3 [+4.8, +9.8] |
| reranked: meaning + keywords minus meaning | +8.8 [+7.0, +10.7] | +7.7 [+5.9, +9.6] | +8.1 [+6.3, +9.9] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -3.8 [-5.6, -2.1] | — | — |

## temporal questions (320 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 91.8 | 86.6 | 87.5 | 16,405 | — | — | — |
| meaning, reranked | 82.8 | 79.6 | 80.1 | 10,153 | -9.0 [-12.1, -6.1] | -7.0 [-9.7, -4.4] | -7.4 [-10.5, -4.7] |
| meaning + keywords, not reranked | 92.9 | 52.7 | 61.7 | 16,180 | +1.1 [-0.9, +3.4] | -34.0 [-39.2, -28.6] | -25.9 [-31.1, -20.8] |
| meaning + keywords + reranker | 92.9 | 87.8 | 88.7 | 16,180 | +1.1 [-0.9, +3.4] | +1.1 [-0.9, +3.2] | +1.1 [-0.9, +3.2] |
| ICE without its reranker (and so without its rescue) | 64.1 | 33.7 | 38.2 | 11,603 | -27.7 [-32.6, -22.9] | -53.0 [-58.7, -47.5] | -49.4 [-55.1, -43.9] |
| ICE without its reranker, memory always fetched | 94.3 | 51.9 | 59.9 | 16,891 | +2.5 [+0.9, +4.4] | -34.7 [-40.1, -29.4] | -27.7 [-33.1, -22.3] |
| ICE, whole, its own 2K reads | 88.4 | 86.5 | 88.4 | 1,743 | -3.4 [-5.3, -1.7] | -0.1 [-1.5, +1.1] | +0.8 [+0.1, +1.6] |
| plain vector search (messages, undated) | 96.0 | 75.2 | 87.6 | 23,695 | +4.2 [+2.2, +6.5] | -11.5 [-15.5, -7.3] | +0.1 [-3.0, +3.1] |
| meaning, reranked, always fetched | 86.6 | 83.1 | 83.8 | 10,638 | -5.3 [-8.6, -2.0] | -3.5 [-6.6, -0.6] | -3.8 [-6.9, -0.8] |
| meaning, not reranked, always fetched | 86.6 | 42.3 | 51.8 | 10,638 | -5.3 [-8.6, -2.0] | -44.3 [-49.8, -38.7] | -35.8 [-41.2, -30.4] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning: reranked minus not reranked | +0.0 [+0.0, +0.0] | +40.8 [+35.4, +46.5] | +32.0 [+27.1, +37.2] |
| not reranked: meaning + keywords minus meaning | +6.3 [+3.6, +9.3] | +10.4 [+6.6, +14.2] | +9.9 [+6.2, +14.0] |
| reranked: meaning + keywords minus meaning | +6.3 [+3.6, +9.3] | +4.6 [+2.2, +7.2] | +5.0 [+2.3, +7.6] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -0.8 [-3.9, +2.3] | — | — |
