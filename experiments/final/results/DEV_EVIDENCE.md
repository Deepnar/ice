# What ICE's development showed about its parts

Written by `experiments/final/dev_evidence.py`; do not edit by hand. Development evidence: the two development histories (WORLD = B, and C), which ICE was tuned on. Intervals as FINAL's (per question, whole families resampled).

## B

Per-point score agrees with the fixed judge on 208 of 230 checked answers; a true extra detail changed no grade (20 of 20).

| part added (fixed order) | per point | judge's correct |
|---|---|---|
| keyword search in, reranker off | +10.4 [+2.2, +18.6] | +6.4 [-2.4, +14.7] |
| reranker | +5.2 [-0.6, +11.4] | +1.2 [-5.7, +8.8] |
| facts | +0.0 [-4.4, +4.7] | -2.3 [-7.4, +2.8] |
| turn summaries | -5.8 [-12.0, +0.0] | -2.3 [-9.4, +4.4] |
| conversation notes | -2.3 [-7.1, +2.4] | -5.8 [-12.4, +0.6] |
| procedures | +1.7 [-3.5, +7.0] | +6.4 [+0.0, +12.8] |
| source check (fault, fixed later) | -4.6 [-8.6, -1.2] | -4.0 [-8.1, -1.1] |
| clusters | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| time leg | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| maintenance | -1.2 [-5.0, +3.0] | -2.3 [-9.2, +4.4] |

| part removed from full ICE (full minus without) | per point | judge's correct |
|---|---|---|
| keyword search | +0.0 [-4.9, +4.8] | +3.5 [-2.4, +9.3] |
| reranker | -1.7 [-7.1, +3.0] | +0.6 [-5.8, +7.0] |
| facts | -1.7 [-6.0, +2.3] | -3.5 [-9.3, +3.3] |
| turn summaries | -4.6 [-10.9, +1.7] | -2.9 [-10.1, +4.4] |
| conversation notes | -1.2 [-5.5, +2.9] | +1.2 [-6.0, +8.2] |
| procedures | +0.6 [-2.9, +3.9] | -1.2 [-7.6, +4.6] |
| source check (fault) | -4.0 [-7.5, -1.1] | -1.7 [-5.0, +0.6] |
| clusters | +0.0 [+0.0, +0.0] | +0.6 [+0.0, +1.8] |
| time leg | +0.0 [+0.0, +0.0] | +0.6 [+0.0, +1.8] |
| maintenance | -1.2 [-5.0, +3.0] | -2.3 [-9.2, +4.4] |

Per point: warm_vector 48.6, add_1_bm25 59.2, add_2_rerank 64.2, add_3_codex 64.4, full 52.0, bare_vector 60.7

| retest (grade-2) | correct | minus shipped |
|---|---|---|
| shipped (256 candidates) | 61.3 | — |
| retest_c256_no_summaries | 68.2 | +7.0 [+0.0, +13.8] |
| retest_c256_order | 59.8 | -1.7 [-5.7, +2.3] |
| retest_c256_originals_first | 65.9 | +4.6 [-1.1, +11.1] |
| retest_c256_policy | 63.6 | +2.3 [-3.2, +8.2] |
| retest_c256_wide_originals | 64.2 | +2.3 [-4.7, +9.6] |

Frozen ICE 69.0, plain search 56.9: +12.1 [+5.7, +19.6] (grade-2, 174 questions).

Answer turns in the prompt by candidate pool: 64 81.1, 128 85.5, 256 90.8, 512 90.8, z2:bare_vector 87.5

Stored items judged against their source turns (a second judge agrees on 82.3%):

| kind | faithful | complete | current | valid |
|---|---|---|---|---|
| turn_summary | 95/100 | 63/100 | 10/13 | — |
| conversation_note | 91/100 | 30/100 | 22/33 | — |
| procedural | 74/100 | — | — | — |
| session_summary | 8/44 | 0/44 | 34/36 | — |
| codex_fact | 99/100 | — | 11/15 | — |
| entity_link | — | — | — | 79/99 |
| cluster | 91/94 | — | — | 91/94 |

## C

Per-point score agrees with the fixed judge on 48 of 52 checked answers; a true extra detail changed no grade (8 of 8).

| part added (fixed order) | per point | judge's correct |
|---|---|---|
| keyword search in, reranker off | -5.4 [-16.2, +4.4] | -2.7 [-11.0, +4.7] |
| reranker | +4.0 [-6.9, +15.3] | +5.4 [-2.8, +14.1] |
| facts | -5.3 [-11.2, -1.3] | -1.3 [-9.7, +5.6] |
| turn summaries | +6.7 [-1.4, +15.1] | +5.3 [-4.0, +15.7] |
| conversation notes | +1.3 [-5.7, +7.9] | -1.3 [-10.0, +7.3] |
| procedures | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| source check (fault, fixed later) | -2.7 [-6.9, +0.0] | +0.0 [+0.0, +0.0] |
| clusters | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| time leg | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| maintenance | +0.0 [-5.5, +5.6] | -1.3 [-8.1, +5.5] |

| part removed from full ICE (full minus without) | per point | judge's correct |
|---|---|---|
| keyword search | +2.7 [-6.0, +12.5] | +4.0 [-4.0, +12.0] |
| reranker | +9.3 [-1.3, +19.2] | +6.7 [-3.6, +16.2] |
| facts | +2.7 [-5.6, +11.0] | -2.7 [-9.6, +4.0] |
| turn summaries | +5.3 [-2.4, +12.7] | +4.0 [-4.0, +12.0] |
| conversation notes | +0.0 [-6.6, +6.5] | -1.3 [-8.8, +6.5] |
| procedures | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| source check (fault) | -4.0 [-9.2, +0.0] | -4.0 [-9.2, +0.0] |
| clusters | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| time leg | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| maintenance | +0.0 [-5.5, +5.6] | -1.3 [-8.1, +5.5] |

Per point: warm_vector 46.7, add_1_bm25 40.5, add_2_rerank 45.3, add_3_codex 40.0, full 45.3, bare_vector 30.7

| retest (grade-2) | correct | minus shipped |
|---|---|---|
| shipped (256 candidates) | 50.0 | — |
| retest_c256_no_summaries | 52.0 | +2.7 [-4.3, +10.3] |
| retest_c256_order | 55.4 | +6.9 [+0.0, +13.9] |
| retest_c256_originals_first | 48.0 | -1.4 [-7.7, +4.2] |
| retest_c256_policy | 48.0 | -1.4 [-7.7, +4.2] |
| retest_c256_wide_originals | 52.1 | +2.8 [-5.8, +11.6] |

Frozen ICE 52.0, plain search 26.7: +25.3 [+14.1, +37.5] (grade-2, 75 questions).

Answer turns in the prompt by candidate pool: 64 58.1, 256 84.0, z2:bare_vector 33.9

Stored items judged against their source turns (a second judge agrees on 78.7%):

| kind | faithful | complete | current | valid |
|---|---|---|---|---|
| turn_summary | 85/100 | 62/100 | 37/51 | — |
| conversation_note | 76/99 | 48/93 | 48/69 | — |
| procedural | 35/38 | — | — | — |
| session_summary | 3/12 | — | — | — |
| codex_fact | 99/100 | — | 58/65 | — |
| entity_link | — | — | — | 80/99 |
| cluster | 17/19 | — | — | 17/19 |

## One development store (67 reviewed questions)

| automatic cluster scoping, floor | clusters | answer turns kept | questions losing one |
|---|---|---|---|
| 0.0 | 4 | 106/108 | 2 |
| 0.45 | 12 | 102/108 | 6 |
| 0.5 | 17 | 101/108 | 7 |
| 0.55 | 38 | 89/108 | 15 |

| codex arm | answer turns in the prompt | questions with every one | codex tokens |
|---|---|---|---|
| retrieval-compare:legacy | 101/108 | 62/67 | 54,767 |
| retrieval-compare:facts | 101/108 | 61/67 | 2,904 |
| retrieval-compare:no_codex | 102/108 | 62/67 | 0 |
| retrieval-compare-final:facts | 101/108 | 61/67 | 2,981 |
| retrieval-compare-final:no_codex | 102/108 | 62/67 | 0 |
