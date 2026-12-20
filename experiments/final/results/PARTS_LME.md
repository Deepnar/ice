# ICE's parts on LongMemEval-S: evidence found

Written by `experiments/final/parts_lme.py --report`; do not edit by hand. Evidence found only: nothing answered. FINAL's 100-question slice, the questions with evidence.

## 95 questions

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 90.9 | 85.5 | 74.4 | 6,495 | — | — | — |
| meaning, reranked | 89.2 | 86.3 | 72.3 | 7,202 | -1.6 [-6.0, +1.8] | +0.8 [-3.6, +4.7] | -2.1 [-5.8, +1.1] |
| meaning + keywords, not reranked | 93.6 | 87.3 | 63.0 | 7,977 | +2.7 [-2.8, +8.7] | +1.8 [-5.3, +8.8] | -11.5 [-19.5, -3.2] |
| meaning + keywords + reranker | 96.7 | 92.3 | 77.8 | 7,955 | +5.8 [+2.0, +10.4] | +6.9 [+2.8, +11.5] | +3.3 [+0.5, +7.0] |
| ICE without its reranker (and so without its rescue) | 65.0 | 58.3 | 44.0 | 5,227 | -25.9 [-34.4, -17.3] | -27.2 [-36.5, -18.0] | -30.4 [-39.5, -21.4] |
| ICE without its reranker, memory always fetched | 90.1 | 81.3 | 61.4 | 7,415 | -0.8 [-7.3, +6.0] | -4.2 [-12.6, +4.0] | -13.0 [-21.5, -4.3] |
| ICE, whole, its own 2K reads | 70.8 | 70.3 | 70.8 | 1,622 | -20.0 [-26.0, -14.2] | -15.2 [-20.3, -10.4] | -3.6 [-7.0, -0.6] |
| plain vector search | 99.3 | 88.4 | 95.9 | 7,996 | +8.4 [+4.1, +13.4] | +2.9 [-2.6, +8.8] | +21.5 [+14.0, +29.1] |
| meaning, reranked, always fetched | 97.0 | 93.0 | 77.8 | 7,957 | +6.1 [+2.1, +10.7] | +7.5 [+3.4, +12.2] | +3.3 [+0.5, +7.0] |
| meaning, not reranked, always fetched | 88.4 | 83.2 | 56.1 | 7,975 | -2.5 [-9.4, +4.6] | -2.2 [-10.2, +5.4] | -18.3 [-26.2, -10.4] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning: reranked minus not reranked | +8.6 [+3.8, +14.1] | +9.7 [+3.3, +16.3] | +21.6 [+14.3, +28.9] |
| not reranked: meaning + keywords minus meaning | +5.2 [+1.7, +9.4] | +4.0 [-0.4, +8.9] | +6.8 [+1.6, +12.6] |
| reranked: meaning + keywords minus meaning | -0.3 [-1.6, +0.8] | -0.6 [-2.1, +0.5] | +0.0 [+0.0, +0.0] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | +25.1 [+17.7, +32.4] | — | — |
