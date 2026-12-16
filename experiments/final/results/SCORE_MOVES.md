# How far a score moves when the memory does not

Written by `experiments/final/score_moves.py`; do not edit by hand.

## One thing changed

| what changed | questions | before | after | change | McNemar p |
|---|---|---|---|---|---|
| prompt: LoCoMo F1, Mem0's plain-retrieval prompt to its memory-system prompt | 1536 | 44.0 | 59.6 | +15.6 [+13.0, +18.7] | — |
| answering model: LoCoMo F1, GPT-4o-mini to Muse Spark 1.2 | 1538 | 51.2 | 59.6 | +8.5 [+6.5, +10.4] | — |
| answering model: LoCoMo J, GPT-4o-mini to Muse Spark 1.2 | 1538 | 77.3 | 86.0 | +8.6 [+6.6, +10.5] | 7.680988007460029e-19 |
| judge: LongMemEval, Muse Spark 1.3 to the official GPT-4o, the same answers | 100 | 88.0 | 91.0 | +3.0 [+0.0, +7.0] | 0.25 |
| dates: LongMemEval, vector search | 100 | 76.0 | 90.0 | +14.0 [+7.0, +22.0] | 0.000518798828125 |
| dates: LongMemEval, vector search at 2,000 tokens | 99 | 78.8 | 87.9 | +9.1 [+1.0, +17.2] | 0.049041748046875 |
| dates: LoCoMo J, vector search at 2,000 tokens | 1540 | 64.3 | 71.9 | +7.6 [+5.4, +10.5] | 8.09009737088242e-13 |

## The three memory systems against each other (first, then second)

| what changed | questions | before | after | change | McNemar p |
|---|---|---|---|---|---|
| LoCoMo J, amem minus mem0 | 1537 | 73.9 | 69.2 | -4.6 [-8.6, -0.8] | 0.0008617727616806884 |
| LSREP synthetic, amem minus mem0 | 1043 | 76.1 | 80.9 | +4.8 [+2.0, +7.7] | 0.0004994264864177534 |
| LSREP private, amem minus mem0 | 346 | 19.7 | 41.3 | +21.7 [+15.3, +28.4] | 1.2265535543318512e-13 |
| LoCoMo J, mem0 minus graphiti | 1537 | 55.8 | 73.9 | +18.1 [+12.1, +24.5] | 9.125251362648241e-32 |
| LSREP synthetic, mem0 minus graphiti | 1042 | 63.9 | 76.1 | +12.2 [+9.1, +15.3] | 5.530815654052173e-16 |
| LSREP private, mem0 minus graphiti | 345 | 12.8 | 19.7 | +7.0 [+2.2, +12.0] | 0.0018415547884925443 |
| LoCoMo J, amem minus graphiti | 1536 | 55.8 | 69.3 | +13.5 [+8.6, +18.4] | 8.49788819825082e-18 |
| LSREP synthetic, amem minus graphiti | 1042 | 63.9 | 80.9 | +17.0 [+13.6, +20.3] | 3.0792433103304954e-27 |
| LSREP private, amem minus graphiti | 345 | 12.8 | 41.4 | +28.7 [+22.1, +35.4] | 8.124346519772117e-21 |

## Real conversations: long context, then vector search

| what changed | questions | before | after | change | McNemar p |
|---|---|---|---|---|---|
| at 25% | 96 | 70.8 | 62.5 | -8.3 [-16.7, +0.0] | 0.09625244140625 |
| at 100% | 96 | 21.9 | 58.3 | +36.5 [+26.0, +46.9] | 1.0479197953827679e-08 |
| evidence inside 256K | 1079 | 70.5 | 54.3 | -16.2 [-20.4, -12.0] | 1.932315747181162e-23 |
| evidence beyond 256K | 829 | 14.1 | 44.9 | +30.8 [+25.6, +36.1] | 1.5245848766922308e-51 |

## What the papers print for LoCoMo (GPT-4o-mini)

| system | overall F1, from the categories | overall J printed | J from the categories as headed | J under the data's names |
|---|---|---|---|---|
| Mem0 | 45.1 | 66.88 | 62.14 | 66.88 |
| Mem0, graph | 46.14 | 68.44 | 61.36 | 68.44 |
| Zep | 43.57 | 65.99 | 56.32 | 65.99 |
| LangMem | 36.88 | 58.1 | 52.08 | 58.11 |
| OpenAI | 31.93 | 52.9 | 51.1 | 52.9 |
| A-Mem, re-run by Mem0's authors | 29.96 | 48.38 | 38.95 | 48.38 |
| A-Mem | 39.65 | — | — | — |
| Whole conversation | 31.21 | — | — | — |
