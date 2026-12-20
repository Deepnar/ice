# ICE's parts on the six people: evidence found

Written by `experiments/final/parts_real.py --report`; do not edit by hand. Each question once, at its last point.

Memory always fetched, where ICE fetched it anyway: 18 of 18 reads identical to ICE without its reranker.

## six people (380 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 85.5 | 51.9 | 43.3 | 31,062 | — | — | — |
| meaning, reranked | 70.1 | 54.4 | 40.6 | 31,774 | -15.3 [-19.3, -11.2] | +2.5 [-1.9, +6.8] | -2.7 [-6.6, +1.1] |
| meaning + keywords, not reranked | 52.4 | 35.3 | 14.0 | 31,833 | -33.0 [-37.5, -28.3] | -16.6 [-21.5, -11.6] | -29.3 [-34.1, -24.8] |
| meaning + keywords + reranker | 82.5 | 61.4 | 41.0 | 31,706 | -2.9 [-5.2, -0.7] | +9.5 [+5.9, +13.1] | -2.3 [-6.1, +1.3] |
| ICE without its reranker (and so without its rescue) | 57.0 | 29.6 | 27.9 | 27,483 | -28.4 [-32.7, -24.2] | -22.2 [-27.0, -17.5] | -15.4 [-20.5, -10.3] |
| ICE without its reranker, memory always fetched | 65.2 | 33.5 | 31.2 | 31,495 | -20.3 [-24.1, -16.4] | -18.3 [-23.2, -13.6] | -12.1 [-17.0, -7.1] |
| plain vector search (messages) | 64.0 | 28.0 | 29.8 | 31,475 | -21.4 [-26.2, -16.5] | -23.9 [-29.0, -18.9] | -13.6 [-18.1, -8.7] |
| meaning, not reranked, always fetched | 44.1 | 23.2 | 8.8 | 31,802 | -41.3 [-46.0, -36.7] | -28.7 [-33.6, -24.0] | -34.5 [-39.1, -29.9] |
| meaning + keywords, reranked, + facts | 86.9 | 56.1 | 48.6 | 31,143 | +1.5 [-0.0, +3.1] | +4.2 [+1.8, +6.7] | +5.3 [+2.3, +8.2] |
| meaning + keywords, reranked, + fetch decision | 82.5 | 61.4 | 41.0 | 31,706 | -2.9 [-5.2, -0.7] | +9.5 [+5.9, +13.1] | -2.3 [-6.1, +1.3] |
| meaning + keywords, reranked, + time search | 82.5 | 61.4 | 41.0 | 31,706 | -2.9 [-5.2, -0.7] | +9.5 [+5.9, +13.1] | -2.3 [-6.1, +1.3] |
| meaning + keywords, reranked, + standing notes and merges | 82.5 | 61.4 | 41.0 | 31,706 | -2.9 [-5.2, -0.7] | +9.5 [+5.9, +13.1] | -2.3 [-6.1, +1.3] |
| ICE, whole, without fading | 86.9 | 55.9 | 48.4 | 31,143 | +1.5 [-0.0, +3.1] | +4.1 [+1.7, +6.6] | +5.0 [+2.1, +8.0] |
| ICE, whole, a real 2,000-token read | 56.7 | 52.7 | 56.7 | 1,930 | -28.8 [-32.6, -24.9] | +0.8 [-3.1, +4.6] | +13.4 [+9.9, +16.9] |
| plain vector search, a real 2,000-token read | 29.8 | 23.1 | 29.8 | 1,968 | -55.7 [-60.5, -50.7] | -28.8 [-33.6, -24.1] | -13.6 [-18.1, -8.7] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +4.4 [+2.6, +6.3] | -5.3 [-8.7, -2.2] | +7.5 [+4.6, +10.7] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +4.4 [+2.6, +6.3] | -5.4 [-8.8, -2.2] | +7.3 [+4.5, +10.5] |
| meaning: reranked minus not reranked | +26.0 [+22.0, +30.1] | +31.3 [+26.9, +35.8] | +31.8 [+27.4, +36.2] |
| not reranked: meaning + keywords minus meaning | +8.3 [+4.4, +12.0] | +12.2 [+8.7, +15.7] | +5.2 [+2.1, +8.3] |
| reranked: meaning + keywords minus meaning | +12.4 [+8.9, +15.9] | +7.0 [+4.2, +9.7] | +0.4 [-1.9, +2.8] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -26.9 [-31.6, -22.0] | — | — |

## about the user's words (93 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 78.3 | 55.0 | 46.1 | 30,056 | — | — | — |
| meaning, reranked | 72.8 | 59.3 | 45.2 | 30,890 | -5.6 [-13.6, +2.1] | +4.3 [-4.8, +12.7] | -0.9 [-9.3, +7.3] |
| meaning + keywords, not reranked | 54.3 | 44.1 | 19.5 | 31,044 | -24.0 [-33.1, -15.8] | -10.9 [-21.9, -0.2] | -26.5 [-37.6, -16.0] |
| meaning + keywords + reranker | 79.0 | 64.2 | 45.2 | 30,972 | +0.7 [-3.8, +5.2] | +9.1 [+2.1, +16.3] | -0.9 [-9.1, +7.3] |
| ICE without its reranker (and so without its rescue) | 51.4 | 28.5 | 27.2 | 26,108 | -26.9 [-36.4, -17.9] | -26.5 [-36.6, -16.7] | -18.8 [-29.6, -8.2] |
| ICE without its reranker, memory always fetched | 64.2 | 38.0 | 34.6 | 30,783 | -14.2 [-22.2, -6.6] | -17.0 [-28.0, -5.9] | -11.5 [-23.3, +0.4] |
| plain vector search (messages) | 71.9 | 41.2 | 42.6 | 30,764 | -6.5 [-16.5, +3.0] | -13.8 [-24.4, -3.9] | -3.4 [-13.4, +5.6] |
| meaning, not reranked, always fetched | 55.0 | 35.5 | 13.8 | 30,925 | -23.3 [-32.3, -15.6] | -19.5 [-29.9, -8.8] | -32.3 [-42.6, -22.4] |
| meaning + keywords, reranked, + facts | 80.7 | 60.4 | 49.3 | 30,395 | +2.3 [-0.9, +5.7] | +5.4 [+0.5, +10.6] | +3.2 [-2.9, +9.5] |
| meaning + keywords, reranked, + fetch decision | 79.0 | 64.2 | 45.2 | 30,972 | +0.7 [-3.8, +5.2] | +9.1 [+2.1, +16.3] | -0.9 [-9.1, +7.3] |
| meaning + keywords, reranked, + time search | 79.0 | 64.2 | 45.2 | 30,971 | +0.7 [-3.8, +5.2] | +9.1 [+2.1, +16.3] | -0.9 [-9.1, +7.3] |
| meaning + keywords, reranked, + standing notes and merges | 79.0 | 64.2 | 45.2 | 30,972 | +0.7 [-3.8, +5.2] | +9.1 [+2.1, +16.3] | -0.9 [-9.1, +7.3] |
| ICE, whole, without fading | 80.7 | 59.9 | 48.4 | 30,396 | +2.3 [-0.9, +5.7] | +4.8 [+0.0, +9.9] | +2.3 [-3.4, +8.2] |
| ICE, whole, a real 2,000-token read | 59.3 | 57.7 | 59.3 | 1,908 | -19.0 [-26.5, -12.5] | +2.7 [-4.1, +9.5] | +13.3 [+7.3, +19.5] |
| plain vector search, a real 2,000-token read | 42.6 | 35.1 | 42.6 | 1,973 | -35.7 [-46.2, -25.8] | -19.9 [-30.1, -10.2] | -3.4 [-13.4, +5.6] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +1.6 [-1.6, +5.4] | -3.8 [-9.5, +1.6] | +4.1 [-1.8, +10.2] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +1.6 [-1.6, +5.4] | -4.3 [-9.9, +0.9] | +3.2 [-2.3, +9.1] |
| meaning: reranked minus not reranked | +17.7 [+11.3, +24.9] | +23.8 [+13.8, +33.3] | +31.4 [+21.9, +41.2] |
| not reranked: meaning + keywords minus meaning | -0.7 [-6.3, +4.8] | +8.6 [+3.0, +14.3] | +5.7 [-2.5, +13.6] |
| reranked: meaning + keywords minus meaning | +6.3 [-0.9, +13.6] | +4.8 [+0.0, +10.2] | +0.0 [-4.3, +4.3] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -16.7 [-26.0, -8.1] | — | — |

## about the assistant's words (226 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 88.3 | 52.0 | 42.9 | 31,504 | — | — | — |
| meaning, reranked | 68.5 | 52.8 | 39.6 | 32,151 | -19.8 [-25.6, -14.2] | +0.8 [-5.8, +6.8] | -3.4 [-8.6, +1.9] |
| meaning + keywords, not reranked | 51.9 | 32.2 | 12.2 | 32,180 | -36.4 [-43.1, -30.0] | -19.8 [-26.6, -12.5] | -30.7 [-36.9, -24.5] |
| meaning + keywords + reranker | 84.0 | 61.5 | 40.6 | 32,064 | -4.4 [-7.7, -1.3] | +9.5 [+4.4, +14.5] | -2.4 [-7.7, +2.9] |
| ICE without its reranker (and so without its rescue) | 58.4 | 30.6 | 27.4 | 27,389 | -29.9 [-35.7, -24.4] | -21.4 [-27.8, -14.9] | -15.5 [-22.0, -9.2] |
| ICE without its reranker, memory always fetched | 66.0 | 32.7 | 29.8 | 31,800 | -22.3 [-27.8, -17.1] | -19.3 [-25.5, -12.9] | -13.1 [-19.6, -6.7] |
| plain vector search (messages) | 59.1 | 23.0 | 25.0 | 31,724 | -29.2 [-35.4, -23.0] | -29.0 [-35.2, -22.2] | -17.9 [-24.0, -11.8] |
| meaning, not reranked, always fetched | 39.0 | 18.5 | 7.2 | 32,177 | -49.3 [-55.4, -43.2] | -33.5 [-39.6, -26.9] | -35.7 [-41.7, -29.8] |
| meaning + keywords, reranked, + facts | 89.8 | 56.5 | 50.4 | 31,498 | +1.5 [-0.4, +3.4] | +4.5 [+1.2, +7.9] | +7.5 [+3.5, +11.5] |
| meaning + keywords, reranked, + fetch decision | 84.0 | 61.5 | 40.6 | 32,064 | -4.4 [-7.7, -1.3] | +9.5 [+4.4, +14.5] | -2.4 [-7.7, +2.9] |
| meaning + keywords, reranked, + time search | 84.0 | 61.5 | 40.6 | 32,064 | -4.4 [-7.7, -1.3] | +9.5 [+4.4, +14.5] | -2.4 [-7.7, +2.9] |
| meaning + keywords, reranked, + standing notes and merges | 84.0 | 61.5 | 40.6 | 32,064 | -4.4 [-7.7, -1.3] | +9.5 [+4.4, +14.5] | -2.4 [-7.7, +2.9] |
| ICE, whole, without fading | 89.8 | 56.5 | 50.4 | 31,498 | +1.5 [-0.4, +3.4] | +4.5 [+1.2, +7.9] | +7.5 [+3.5, +11.5] |
| ICE, whole, a real 2,000-token read | 57.3 | 52.6 | 57.3 | 1,939 | -31.0 [-36.7, -25.4] | +0.6 [-5.2, +6.3] | +14.4 [+9.3, +19.6] |
| plain vector search, a real 2,000-token read | 25.0 | 19.0 | 25.0 | 1,961 | -63.3 [-69.1, -57.0] | -33.0 [-39.3, -26.8] | -17.9 [-24.0, -11.8] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +5.8 [+3.2, +8.7] | -5.0 [-9.7, -0.2] | +9.9 [+5.4, +14.2] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +5.8 [+3.2, +8.7] | -5.0 [-9.7, -0.2] | +9.9 [+5.4, +14.2] |
| meaning: reranked minus not reranked | +29.5 [+24.0, +35.2] | +34.3 [+28.2, +40.2] | +32.3 [+26.5, +38.4] |
| not reranked: meaning + keywords minus meaning | +12.8 [+7.4, +18.0] | +13.8 [+8.6, +18.8] | +5.0 [+1.1, +9.5] |
| reranked: meaning + keywords minus meaning | +15.4 [+10.8, +20.4] | +8.7 [+4.8, +12.7] | +1.0 [-2.5, +4.5] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -32.3 [-39.0, -25.3] | — | — |

## NOVEL (66 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 97.2 | 63.0 | 53.7 | 28,905 | — | — | — |
| meaning, reranked | 74.9 | 63.3 | 49.0 | 29,790 | -22.3 [-32.3, -13.5] | +0.2 [-9.1, +9.3] | -4.7 [-12.5, +3.3] |
| meaning + keywords, not reranked | 59.3 | 44.7 | 21.2 | 29,963 | -37.9 [-48.9, -27.5] | -18.3 [-27.5, -9.1] | -32.5 [-43.9, -21.7] |
| meaning + keywords + reranker | 93.0 | 70.2 | 49.6 | 29,475 | -4.3 [-9.8, +0.0] | +7.2 [+0.2, +14.6] | -4.0 [-13.1, +5.3] |
| ICE without its reranker (and so without its rescue) | 66.1 | 37.3 | 35.3 | 26,846 | -31.1 [-40.9, -21.7] | -25.7 [-37.9, -12.7] | -18.4 [-32.5, -3.5] |
| ICE without its reranker, memory always fetched | 73.7 | 40.4 | 38.3 | 29,587 | -23.5 [-32.4, -15.3] | -22.6 [-34.7, -10.4] | -15.3 [-28.9, -1.1] |
| plain vector search (messages) | 72.5 | 34.6 | 33.9 | 29,903 | -24.7 [-34.4, -15.8] | -28.4 [-40.0, -16.9] | -19.7 [-30.2, -9.5] |
| meaning, not reranked, always fetched | 62.3 | 27.3 | 14.1 | 29,809 | -34.9 [-45.7, -24.9] | -35.7 [-46.6, -24.6] | -39.5 [-51.4, -28.7] |
| meaning + keywords, reranked, + facts | 97.2 | 63.1 | 54.3 | 29,003 | +0.0 [-2.3, +2.3] | +0.1 [-4.0, +4.7] | +0.6 [-5.4, +7.1] |
| meaning + keywords, reranked, + fetch decision | 93.0 | 70.2 | 49.6 | 29,475 | -4.3 [-9.8, +0.0] | +7.2 [+0.2, +14.6] | -4.0 [-13.1, +5.3] |
| meaning + keywords, reranked, + time search | 93.0 | 70.2 | 49.6 | 29,473 | -4.3 [-9.8, +0.0] | +7.2 [+0.2, +14.6] | -4.0 [-13.1, +5.3] |
| meaning + keywords, reranked, + standing notes and merges | 93.0 | 70.2 | 49.6 | 29,475 | -4.3 [-9.8, +0.0] | +7.2 [+0.2, +14.6] | -4.0 [-13.1, +5.3] |
| ICE, whole, without fading | 97.2 | 63.1 | 54.3 | 29,006 | +0.0 [-2.3, +2.3] | +0.1 [-4.0, +4.7] | +0.6 [-5.4, +7.1] |
| ICE, whole, a real 2,000-token read | 61.0 | 55.5 | 61.0 | 1,916 | -36.3 [-46.2, -26.4] | -7.5 [-16.7, +1.1] | +7.3 [+1.9, +13.7] |
| plain vector search, a real 2,000-token read | 33.9 | 27.4 | 33.9 | 1,986 | -63.3 [-73.8, -52.2] | -35.6 [-47.2, -24.1] | -19.7 [-30.2, -9.5] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +4.3 [+0.4, +9.3] | -7.1 [-14.0, -0.2] | +4.7 [-4.2, +13.8] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +4.3 [+0.4, +9.3] | -7.1 [-14.0, -0.2] | +4.7 [-4.2, +13.8] |
| meaning: reranked minus not reranked | +12.6 [+6.2, +19.8] | +36.0 [+25.1, +47.6] | +34.8 [+23.9, +47.0] |
| not reranked: meaning + keywords minus meaning | -3.0 [-10.3, +4.8] | +17.4 [+8.6, +26.8] | +7.1 [-1.5, +15.9] |
| reranked: meaning + keywords minus meaning | +18.0 [+10.1, +27.1] | +6.9 [+2.1, +12.9] | +0.6 [-6.3, +8.0] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -27.0 [-37.4, -17.2] | — | — |

## STUDENT (54 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 80.4 | 50.9 | 41.5 | 31,789 | — | — | — |
| meaning, reranked | 61.2 | 42.9 | 35.7 | 32,338 | -19.3 [-29.4, -10.1] | -8.0 [-19.4, +3.4] | -5.8 [-16.6, +4.4] |
| meaning + keywords, not reranked | 34.7 | 16.7 | 2.7 | 32,357 | -45.8 [-59.3, -31.4] | -34.2 [-49.0, -19.9] | -38.9 [-50.3, -27.5] |
| meaning + keywords + reranker | 71.3 | 50.0 | 37.3 | 32,330 | -9.1 [-16.8, -3.2] | -0.9 [-9.6, +8.0] | -4.2 [-12.9, +4.4] |
| ICE without its reranker (and so without its rescue) | 38.0 | 15.9 | 9.2 | 20,505 | -42.4 [-55.3, -29.6] | -35.0 [-49.0, -21.1] | -32.3 [-43.0, -21.9] |
| ICE without its reranker, memory always fetched | 56.8 | 20.2 | 15.3 | 32,114 | -23.7 [-36.3, -10.5] | -30.7 [-44.4, -17.1] | -26.2 [-37.6, -16.1] |
| plain vector search (messages) | 67.3 | 14.6 | 28.5 | 31,957 | -13.1 [-26.7, +0.9] | -36.3 [-47.7, -24.7] | -13.0 [-26.9, +0.7] |
| meaning, not reranked, always fetched | 24.4 | 9.1 | 2.4 | 32,358 | -56.0 [-68.5, -43.4] | -41.8 [-55.1, -29.2] | -39.1 [-51.2, -26.7] |
| meaning + keywords, reranked, + facts | 81.3 | 52.6 | 45.1 | 31,752 | +0.9 [-0.6, +3.0] | +1.7 [-1.2, +6.0] | +3.5 [+0.1, +8.0] |
| meaning + keywords, reranked, + fetch decision | 71.3 | 50.0 | 37.3 | 32,330 | -9.1 [-16.8, -3.2] | -0.9 [-9.6, +8.0] | -4.2 [-12.9, +4.4] |
| meaning + keywords, reranked, + time search | 71.3 | 50.0 | 37.3 | 32,330 | -9.1 [-16.8, -3.2] | -0.9 [-9.6, +8.0] | -4.2 [-12.9, +4.4] |
| meaning + keywords, reranked, + standing notes and merges | 71.3 | 50.0 | 37.3 | 32,330 | -9.1 [-16.8, -3.2] | -0.9 [-9.6, +8.0] | -4.2 [-12.9, +4.4] |
| ICE, whole, without fading | 81.3 | 52.6 | 45.1 | 31,753 | +0.9 [-0.6, +3.0] | +1.7 [-1.2, +6.0] | +3.5 [+0.1, +8.0] |
| ICE, whole, a real 2,000-token read | 49.6 | 47.1 | 49.6 | 1,947 | -30.8 [-41.8, -20.4] | -3.8 [-12.6, +4.3] | +8.1 [+1.8, +15.5] |
| plain vector search, a real 2,000-token read | 28.5 | 13.5 | 28.5 | 1,984 | -51.9 [-65.3, -37.5] | -37.4 [-49.0, -25.8] | -13.0 [-26.9, +0.7] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +10.0 [+3.8, +17.6] | +2.6 [-5.7, +11.0] | +7.8 [+0.3, +15.6] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +10.0 [+3.8, +17.6] | +2.6 [-5.7, +11.0] | +7.8 [+0.3, +15.6] |
| meaning: reranked minus not reranked | +36.7 [+23.4, +50.1] | +33.8 [+21.7, +47.3] | +33.3 [+20.9, +46.2] |
| not reranked: meaning + keywords minus meaning | +10.2 [+1.1, +20.3] | +7.6 [-0.1, +16.2] | +0.2 [-5.3, +5.6] |
| reranked: meaning + keywords minus meaning | +10.2 [+2.2, +19.1] | +7.0 [+0.0, +15.1] | +1.5 [-4.3, +7.4] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -21.1 [-35.6, -6.1] | — | — |

## DEMAND (62 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 85.5 | 54.4 | 39.9 | 28,662 | — | — | — |
| meaning, reranked | 75.3 | 54.5 | 45.5 | 29,442 | -10.2 [-20.3, -0.2] | +0.1 [-10.5, +11.5] | +5.6 [-4.2, +16.1] |
| meaning + keywords, not reranked | 55.1 | 45.2 | 17.0 | 29,476 | -30.4 [-40.3, -20.9] | -9.2 [-20.8, +2.3] | -22.9 [-34.7, -10.7] |
| meaning + keywords + reranker | 86.8 | 60.3 | 46.9 | 29,419 | +1.3 [-1.8, +5.3] | +5.9 [-1.3, +14.1] | +7.1 [-1.2, +15.9] |
| ICE without its reranker (and so without its rescue) | 37.4 | 20.7 | 24.5 | 21,354 | -48.1 [-59.3, -35.6] | -33.7 [-44.6, -23.2] | -15.4 [-28.5, -1.9] |
| ICE without its reranker, memory always fetched | 53.3 | 32.8 | 31.7 | 29,310 | -32.2 [-42.8, -21.9] | -21.6 [-33.1, -9.8] | -8.1 [-21.5, +5.1] |
| plain vector search (messages) | 66.5 | 34.2 | 30.5 | 29,199 | -19.0 [-30.1, -8.3] | -20.2 [-30.8, -10.3] | -9.3 [-20.7, +1.5] |
| meaning, not reranked, always fetched | 55.1 | 40.6 | 12.9 | 29,471 | -30.4 [-40.9, -20.4] | -13.9 [-24.4, -3.9] | -27.0 [-38.3, -14.7] |
| meaning + keywords, reranked, + facts | 86.0 | 58.1 | 50.3 | 28,776 | +0.5 [+0.0, +1.6] | +3.6 [-1.1, +9.5] | +10.5 [+2.4, +18.8] |
| meaning + keywords, reranked, + fetch decision | 86.8 | 60.3 | 46.9 | 29,419 | +1.3 [-1.8, +5.3] | +5.9 [-1.3, +14.1] | +7.1 [-1.2, +15.9] |
| meaning + keywords, reranked, + time search | 86.8 | 60.3 | 46.9 | 29,419 | +1.3 [-1.8, +5.3] | +5.9 [-1.3, +14.1] | +7.1 [-1.2, +15.9] |
| meaning + keywords, reranked, + standing notes and merges | 86.8 | 60.3 | 46.9 | 29,419 | +1.3 [-1.8, +5.3] | +5.9 [-1.3, +14.1] | +7.1 [-1.2, +15.9] |
| ICE, whole, without fading | 86.0 | 57.2 | 49.0 | 28,775 | +0.5 [+0.0, +1.6] | +2.8 [-1.6, +8.3] | +9.1 [+1.6, +17.5] |
| ICE, whole, a real 2,000-token read | 54.4 | 53.1 | 54.4 | 1,907 | -31.1 [-40.7, -22.2] | -1.3 [-10.2, +7.8] | +14.5 [+6.3, +23.9] |
| plain vector search, a real 2,000-token read | 30.5 | 23.4 | 30.5 | 1,983 | -55.0 [-67.0, -43.1] | -31.1 [-42.2, -20.6] | -9.3 [-20.7, +1.5] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | -0.8 [-4.8, +2.3] | -2.3 [-8.7, +3.8] | +3.4 [+0.2, +7.6] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | -0.8 [-4.8, +2.3] | -3.1 [-9.3, +2.8] | +2.1 [-0.5, +5.7] |
| meaning: reranked minus not reranked | +20.2 [+12.2, +29.3] | +14.0 [+5.3, +22.8] | +32.6 [+21.6, +44.2] |
| not reranked: meaning + keywords minus meaning | +0.0 [-6.5, +7.5] | +4.6 [-0.7, +10.5] | +4.1 [-3.4, +11.8] |
| reranked: meaning + keywords minus meaning | +11.5 [+2.7, +20.8] | +5.8 [-1.7, +14.0] | +1.5 [-3.5, +6.5] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -23.8 [-36.2, -12.4] | — | — |

## STORY (65 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 93.0 | 56.0 | 53.9 | 30,835 | — | — | — |
| meaning, reranked | 80.0 | 64.4 | 45.6 | 31,517 | -13.0 [-21.4, -5.9] | +8.4 [-2.7, +19.2] | -8.3 [-16.2, -1.3] |
| meaning + keywords, not reranked | 71.8 | 40.9 | 17.6 | 31,541 | -21.1 [-30.4, -11.9] | -15.1 [-29.8, -1.5] | -36.4 [-48.1, -24.7] |
| meaning + keywords + reranker | 88.5 | 69.6 | 47.9 | 31,499 | -4.5 [-9.5, -0.9] | +13.7 [+4.2, +23.6] | -6.0 [-13.8, +1.4] |
| ICE without its reranker (and so without its rescue) | 77.2 | 39.0 | 27.8 | 29,898 | -15.8 [-23.7, -8.5] | -17.0 [-30.5, -4.6] | -26.1 [-38.5, -13.6] |
| ICE without its reranker, memory always fetched | 80.3 | 40.5 | 27.8 | 30,894 | -12.7 [-20.3, -6.0] | -15.4 [-28.3, -3.3] | -26.1 [-38.5, -13.6] |
| plain vector search (messages) | 56.6 | 36.5 | 34.0 | 30,651 | -36.4 [-47.6, -25.4] | -19.5 [-31.0, -8.6] | -19.9 [-29.8, -9.7] |
| meaning, not reranked, always fetched | 57.4 | 29.1 | 11.0 | 31,536 | -35.5 [-46.7, -25.4] | -26.9 [-39.3, -14.9] | -42.9 [-54.0, -32.1] |
| meaning + keywords, reranked, + facts | 92.4 | 57.5 | 54.7 | 30,849 | -0.5 [-1.5, +0.0] | +1.5 [+0.0, +3.9] | +0.8 [+0.0, +2.3] |
| meaning + keywords, reranked, + fetch decision | 88.5 | 69.6 | 47.9 | 31,499 | -4.5 [-9.5, -0.9] | +13.7 [+4.2, +23.6] | -6.0 [-13.8, +1.4] |
| meaning + keywords, reranked, + time search | 88.5 | 69.6 | 47.9 | 31,499 | -4.5 [-9.5, -0.9] | +13.7 [+4.2, +23.6] | -6.0 [-13.8, +1.4] |
| meaning + keywords, reranked, + standing notes and merges | 88.5 | 69.6 | 47.9 | 31,499 | -4.5 [-9.5, -0.9] | +13.7 [+4.2, +23.6] | -6.0 [-13.8, +1.4] |
| ICE, whole, without fading | 92.4 | 57.5 | 54.7 | 30,849 | -0.5 [-1.5, +0.0] | +1.5 [+0.0, +3.9] | +0.8 [+0.0, +2.3] |
| ICE, whole, a real 2,000-token read | 60.8 | 56.5 | 60.8 | 1,933 | -32.2 [-42.4, -22.9] | +0.5 [-8.7, +9.9] | +6.9 [-1.4, +15.4] |
| plain vector search, a real 2,000-token read | 34.0 | 30.9 | 34.0 | 1,886 | -59.0 [-70.4, -47.6] | -25.1 [-36.0, -15.3] | -19.9 [-29.8, -9.7] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +4.0 [+0.4, +8.7] | -12.1 [-21.7, -2.9] | +6.7 [-0.8, +14.4] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +4.0 [+0.4, +8.7] | -12.1 [-21.7, -2.9] | +6.7 [-0.8, +14.4] |
| meaning: reranked minus not reranked | +22.6 [+14.1, +31.8] | +35.3 [+23.3, +47.3] | +34.6 [+24.2, +45.8] |
| not reranked: meaning + keywords minus meaning | +14.4 [+3.2, +26.4] | +11.8 [+0.6, +22.7] | +6.5 [-2.1, +15.4] |
| reranked: meaning + keywords minus meaning | +8.5 [+1.3, +16.7] | +5.3 [+0.5, +11.5] | +2.3 [-1.5, +7.7] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -26.8 [-37.8, -16.2] | — | — |

## CIRCUIT (68 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 77.2 | 39.7 | 35.5 | 32,580 | — | — | — |
| meaning, reranked | 71.6 | 56.8 | 37.7 | 33,529 | -5.6 [-15.9, +4.7] | +17.1 [+6.7, +27.9] | +2.2 [-8.8, +12.9] |
| meaning + keywords, not reranked | 57.9 | 43.3 | 19.0 | 33,590 | -19.4 [-30.6, -9.1] | +3.6 [-7.1, +15.3] | -16.5 [-28.3, -4.0] |
| meaning + keywords + reranker | 78.5 | 62.7 | 37.7 | 33,552 | +1.2 [-6.6, +8.6] | +23.0 [+12.5, +33.8] | +2.2 [-8.8, +12.9] |
| ICE without its reranker (and so without its rescue) | 66.7 | 34.2 | 32.3 | 31,414 | -10.5 [-17.6, -4.4] | -5.5 [-14.7, +3.3] | -3.2 [-11.8, +5.6] |
| ICE without its reranker, memory always fetched | 71.1 | 37.1 | 36.7 | 33,249 | -6.1 [-12.8, +0.0] | -2.6 [-12.9, +7.3] | +1.2 [-8.3, +11.0] |
| plain vector search (messages) | 62.5 | 29.5 | 30.0 | 33,208 | -14.7 [-25.9, -4.1] | -10.2 [-22.9, +2.9] | -5.5 [-17.2, +6.7] |
| meaning, not reranked, always fetched | 46.6 | 25.5 | 8.8 | 33,587 | -30.6 [-42.6, -19.9] | -14.2 [-26.5, -2.2] | -26.7 [-36.6, -16.6] |
| meaning + keywords, reranked, + facts | 83.4 | 53.2 | 46.8 | 32,923 | +6.1 [-0.2, +12.5] | +13.5 [+3.9, +24.0] | +11.3 [+0.5, +22.3] |
| meaning + keywords, reranked, + fetch decision | 78.5 | 62.7 | 37.7 | 33,552 | +1.2 [-6.6, +8.6] | +23.0 [+12.5, +33.8] | +2.2 [-8.8, +12.9] |
| meaning + keywords, reranked, + time search | 78.5 | 62.7 | 37.7 | 33,553 | +1.2 [-6.6, +8.6] | +23.0 [+12.5, +33.8] | +2.2 [-8.8, +12.9] |
| meaning + keywords, reranked, + standing notes and merges | 78.5 | 62.7 | 37.7 | 33,552 | +1.2 [-6.6, +8.6] | +23.0 [+12.5, +33.8] | +2.2 [-8.8, +12.9] |
| ICE, whole, without fading | 83.4 | 53.2 | 46.8 | 32,922 | +6.1 [-0.2, +12.5] | +13.5 [+3.9, +24.0] | +11.3 [+0.5, +22.3] |
| ICE, whole, a real 2,000-token read | 63.9 | 59.0 | 63.9 | 1,926 | -13.3 [-20.0, -7.1] | +19.4 [+8.1, +31.6] | +28.4 [+17.2, +39.7] |
| plain vector search, a real 2,000-token read | 30.0 | 25.8 | 30.0 | 1,987 | -47.2 [-58.8, -36.0] | -13.9 [-25.6, -1.6] | -5.5 [-17.2, +6.7] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +4.9 [+0.5, +10.3] | -9.5 [-17.8, -0.7] | +9.1 [+1.5, +17.4] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +4.9 [+0.5, +10.3] | -9.5 [-17.8, -0.7] | +9.1 [+1.5, +17.4] |
| meaning: reranked minus not reranked | +25.1 [+16.2, +34.8] | +31.3 [+22.1, +41.3] | +28.8 [+18.4, +38.7] |
| not reranked: meaning + keywords minus meaning | +11.3 [+4.2, +19.9] | +17.8 [+9.7, +27.1] | +10.2 [+1.0, +19.7] |
| reranked: meaning + keywords minus meaning | +6.8 [-0.2, +14.5] | +5.9 [+1.5, +11.0] | +0.0 [+0.0, +0.0] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -33.9 [-46.6, -21.2] | — | — |

## VIDEO (65 questions)

| version | evidence found (%) | in ten pieces (%) | in 2,000 tokens (%) | memory tokens | found, minus whole ICE | ten pieces, minus whole ICE | 2,000 tokens, minus whole ICE |
|---|---|---|---|---|---|---|---|
| ICE, whole | 78.7 | 47.7 | 35.2 | 33,575 | — | — | — |
| meaning, reranked | 56.2 | 42.4 | 29.5 | 33,967 | -22.5 [-32.9, -12.3] | -5.3 [-17.1, +5.8] | -5.7 [-14.6, +3.2] |
| meaning + keywords, not reranked | 32.5 | 17.8 | 4.4 | 33,996 | -46.2 [-57.9, -34.2] | -29.9 [-42.1, -18.5] | -30.8 [-41.7, -21.0] |
| meaning + keywords + reranker | 75.4 | 53.1 | 26.5 | 33,908 | -3.3 [-8.3, +2.1] | +5.5 [-1.5, +12.6] | -8.7 [-17.7, +0.5] |
| ICE without its reranker (and so without its rescue) | 52.0 | 27.7 | 34.5 | 33,246 | -26.7 [-37.6, -16.3] | -20.0 [-31.4, -8.6] | -0.7 [-13.5, +11.5] |
| ICE without its reranker, memory always fetched | 53.6 | 27.7 | 34.5 | 33,767 | -25.2 [-36.1, -14.7] | -20.0 [-31.4, -8.6] | -0.7 [-13.5, +11.5] |
| plain vector search (messages) | 59.4 | 16.2 | 21.2 | 33,853 | -19.4 [-32.8, -6.5] | -31.4 [-43.6, -19.2] | -13.9 [-24.1, -4.1] |
| meaning, not reranked, always fetched | 15.5 | 5.6 | 2.6 | 33,985 | -63.2 [-73.7, -53.2] | -42.0 [-53.7, -30.8] | -32.6 [-43.6, -22.5] |
| meaning + keywords, reranked, + facts | 80.1 | 51.5 | 39.8 | 33,500 | +1.3 [-2.8, +6.2] | +3.9 [-1.5, +9.2] | +4.6 [-1.5, +11.9] |
| meaning + keywords, reranked, + fetch decision | 75.4 | 53.1 | 26.5 | 33,908 | -3.3 [-8.3, +2.1] | +5.5 [-1.5, +12.6] | -8.7 [-17.7, +0.5] |
| meaning + keywords, reranked, + time search | 75.4 | 53.1 | 26.5 | 33,908 | -3.3 [-8.3, +2.1] | +5.5 [-1.5, +12.6] | -8.7 [-17.7, +0.5] |
| meaning + keywords, reranked, + standing notes and merges | 75.4 | 53.1 | 26.5 | 33,908 | -3.3 [-8.3, +2.1] | +5.5 [-1.5, +12.6] | -8.7 [-17.7, +0.5] |
| ICE, whole, without fading | 80.1 | 51.5 | 39.8 | 33,498 | +1.3 [-2.8, +6.2] | +3.9 [-1.5, +9.2] | +4.6 [-1.5, +11.9] |
| ICE, whole, a real 2,000-token read | 48.7 | 43.7 | 48.7 | 1,950 | -30.0 [-40.7, -20.0] | -4.0 [-12.9, +4.2] | +13.5 [+6.6, +21.1] |
| plain vector search, a real 2,000-token read | 21.2 | 15.8 | 21.2 | 1,985 | -57.5 [-68.6, -45.9] | -31.9 [-44.0, -19.7] | -13.9 [-24.1, -4.1] |

| comparison | found | in ten pieces | in 2,000 tokens |
|---|---|---|---|
| meaning + keywords, reranked, + facts, minus meaning + keywords, reranked | +4.6 [+1.3, +8.4] | -1.6 [-8.3, +5.2] | +13.3 [+6.5, +20.5] |
| meaning + keywords, reranked, + fetch decision, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + time search, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| meaning + keywords, reranked, + standing notes and merges, minus meaning + keywords, reranked | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| ICE, whole, without fading, minus meaning + keywords, reranked | +4.6 [+1.3, +8.4] | -1.6 [-8.3, +5.2] | +13.3 [+6.5, +20.5] |
| meaning: reranked minus not reranked | +40.7 [+30.5, +51.4] | +36.8 [+26.7, +47.5] | +26.9 [+17.4, +37.3] |
| not reranked: meaning + keywords minus meaning | +17.0 [+6.9, +28.0] | +12.2 [+5.2, +19.6] | +1.8 [-1.5, +5.8] |
| reranked: meaning + keywords minus meaning | +19.2 [+10.1, +29.2] | +10.7 [+2.1, +19.8] | -3.0 [-11.3, +4.9] |
| real 2,000-token reads: plain vector search minus whole ICE (found) | -27.5 [-38.1, -17.1] | — | — |
