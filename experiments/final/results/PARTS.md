# ICE's parts on S9, and 2,000 tokens against 2,000 tokens

Written by `experiments/final/parts.py`; do not edit by hand.

S9: 260 asks; 11 with a wrong-month key left out.

| version | n | ACC | tokens | evidence found | in ten pieces | ACC minus the whole system | found minus the whole | ten pieces minus the whole |
|---|---|---|---|---|---|---|---|---|
| full | 259 | 90.3 | 30603 | 99.2 | 89.1 | — | — | — |
| loo_rerank | 259 | 81.5 | 28542 | 90.4 | 73.6 | -8.9 [-12.9, -5.4] p 0.0001 | -8.8 [-12.3, -5.5] p 0.0001 | -15.5 [-21.6, -9.4] p 0.0001 |
| loo_bm25 | 258 | 88.8 | 30306 | 98.7 | 88.7 | -1.6 [-4.0, +0.8] p 0.3469 | -0.4 [-1.3, +0.0] p 1.0 | -0.4 [-1.3, +0.0] p 1.0 |
| loo_codex | 259 | 89.6 | 33064 | 98.7 | 90.4 | -0.8 [-3.0, +1.2] p 0.7309 | -0.4 [-1.3, +0.0] p 1.0 | +1.3 [-0.4, +3.3] p 0.3802 |
| loo_gate | 259 | 90.7 | 31151 | 99.2 | 89.1 | +0.4 [+0.0, +1.2] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| loo_temporal | 259 | 90.7 | 30603 | 99.6 | 89.1 | +0.4 [+0.0, +1.2] p 1.0 | +0.4 [+0.0, +1.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| loo_maintenance | 259 | 90.7 | 30521 | 99.2 | 89.1 | +0.4 [-2.4, +3.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| addback_summaries | 260 | 90.8 | 30751 | 99.2 | 88.3 | +0.4 [-2.1, +3.1] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | -0.8 [-2.1, +0.0] p 0.4989 |
| instr_relevance | 259 | 90.7 | 30664 | 99.2 | 89.1 | +0.4 [-2.6, +3.5] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| full_default | 259 | 90.7 | 30676 | 99.2 | 89.1 | +0.4 [-2.3, +3.1] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| warm_vector | 259 | 88.8 | 31376 | 98.3 | 90.8 | -1.6 [-4.5, +1.1] p 0.4265 | -0.8 [-2.1, +0.0] p 0.4935 | +1.7 [+0.0, +3.8] p 0.219 |
| add_1_bm25 | 260 | 89.6 | 33665 | 99.2 | 81.6 | -0.8 [-3.8, +2.4] p 0.8208 | +0.0 [-1.2, +1.2] p 1.0 | -7.5 [-12.5, -2.6] p 0.0058 |
| add_2_rerank | 259 | 91.5 | 33617 | 99.6 | 90.8 | +1.2 [-1.6, +3.8] p 0.5836 | +0.4 [+0.0, +1.3] p 1.0 | +1.7 [+0.4, +3.5] p 0.1257 |
| add_3_codex | 259 | 91.5 | 31069 | 99.6 | 89.1 | +1.2 [-1.5, +4.2] p 0.5904 | +0.4 [+0.0, +1.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| add_7_gate | 259 | 91.1 | 30521 | 99.6 | 89.1 | +0.8 [-2.0, +3.8] p 0.7949 | +0.4 [+0.0, +1.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| add_9_temporal | 259 | 90.7 | 30521 | 99.2 | 89.1 | +0.4 [-2.4, +3.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| bare_vector | 259 | 86.9 | 34002 | — | — | -3.5 [-6.7, -0.8] p 0.0344 | — | — |
| long_context | 258 | 87.2 | 167128 | — | — | -3.5 [-6.6, -0.8] p 0.0339 | — | — |
| recent_only | 260 | 10.4 | 4133 | — | — | -79.9 [-85.0, -74.4] p 0.0001 | — | — |

Built up one part at a time, each against the version before it: add_1_bm25 +0.8 [-1.2, +3.1] p 0.7275; add_2_rerank +1.9 [-0.8, +4.6] p 0.232; add_3_codex +0.0 [-2.8, +2.7] p 1.0; add_7_gate -0.4 [-1.2, +0.0] p 1.0; add_9_temporal -0.4 [-1.2, +0.0] p 1.0.

**synthetic, 2,000 tokens of memory** (1042 graded, 63 about time)

- ICE 2K minus vector 2K, dates: 85.6 against 84.3, +1.2 [-1.0, +3.5] p 0.3035 (1041 asks)
- ICE 2K minus vector 2K, dates, without time: 86.1 against 84.8, +1.3 [-0.9, +3.7] p 0.2932 (978 asks)
- ICE 2K minus vector 2K, no dates: 85.6 against 82.2, +3.4 [+1.1, +5.7] p 0.0056 (1040 asks)
- ICE 2K minus vector 2K, no dates, without time: 86.1 against 85.2, +0.9 [-1.2, +3.2] p 0.4667 (977 asks)

**private, 2,000 tokens of memory** (346 graded, 61 about time)

- ICE 2K minus vector 2K, dates: 50.6 against 30.3, +20.2 [+12.6, +27.3] p 0.0001 (346 asks)
- ICE 2K minus vector 2K, dates, without time: 54.7 against 30.2, +24.6 [+16.5, +32.9] p 0.0001 (285 asks)
- ICE 2K minus vector 2K, no dates: 50.6 against 33.5, +17.1 [+9.3, +24.7] p 0.0001 (346 asks)
- ICE 2K minus vector 2K, no dates, without time: 54.7 against 33.3, +21.4 [+12.8, +30.2] p 0.0001 (285 asks)

