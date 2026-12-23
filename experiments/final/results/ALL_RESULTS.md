# ALL RESULTS — FINAL (LSREP, LongMemEval-S, LoCoMo, BEAM) and Z4 (Mem0, A-Mem, Graphiti)

Generated 2026-12-23 at commit `8524a64d` by `experiments/final/all_results.py` — **do not edit by hand; re-run it.** **Version: v3** (`main` at the FINAL freeze) — not comparable with paper 1's v2 numbers.

Grades: judge Muse 1.3, rubric grade-2 (correct / partial / incorrect / uncertain; ACC counts only 'correct'); synthetic grades re-graded with SOURCES filled (pre-registration revision 21). Second-model checks: GPT-6 Luna answers, Claude Haiku 5.5 judges (revision 20).

## Where each number comes from

| source (under logs/, gitignored, kept locally) | holds |
|---|---|
| `final-run-main/grade-<history>/report.json` | per-question outcomes and every per-conversation measure |
| `final-run-main/grade-<history>/grades.json` | the judge's verdicts, claim by claim |
| `z4-run-main/grade-z4-<system>-<history>/report.json` | Mem0 / A-Mem / Graphiti on the same LSREP asks |
| `final-run-main/grade-LOCOMO-*`, `grade-baseline-<system>-LOCOMO-*` | LoCoMo grades (J, F1, BLEU-1) |
| `final-run-main/grade-BEAM-*`, `upper-grade-BEAM-500K-*` | BEAM grades; the 500K full-history upper bound |
| `final-run-main/grade-lmes`, `explore-lmes-instr-grade` | LongMemEval-S; the memory-sentence explore run |
| `final-run-main/subset-grade-*`, `crossjudge-*` | second-model checks (answerer subset, cross-family judge) |
| `final-run-main/human-sample/` | the judge-vs-maintainer sample (key kept apart) |
| `final-run-main/final-report.*` (report.py) | Part A: the pre-registered report |
| `final-run-main/final-results-extra.*` (results_extra.py) | Part A: SCA parts, Z4 joined, detectable difference |
| `final-run-main/final-sca-recheck.*` (sca_recheck.py) | Part A: SCA as a band, judged … rechecked |

Run parameters, models and corpora: docs/PROVENANCE.md. What was decided before the results: docs/specs/FINAL_PREREGISTRATION.md.

## Contents

- **Part A** — the pre-registered report (A1), its additions (A2), SCA re-checked (A3)
- **Part B** — computed by the run, never printed: B1 SCA@d · B2 ER/SPF/SFR · B3 cost · B4 by question type · B5 ungraded · B6 decay on vs neutral · B7 compressed-memory credit · B8 no-memory controls · B9 benchmarks per category
- **Part C** — added after the results were opened: C1 repeated asks · C2 style invariance S1 vs S8 · C3 S9 parts on every measure · C4 accuracy per conversation, all systems
- **Part D** — the judge checked by hand: D1 grades · D2 claim checker · D3 SCA calibrated · D4 never-said advice questions · D5 wrong references
- **Part E** — still open
- **Part F** — added 2026-12-02: F1 how the synthetic suite was generated · F2 memory-system run record · F3 LoCoMo answer length · F4 ICE answered locally · F4b at a 2K budget, locally · F4c ICE and vector at 2K, cloud · F5 LoCoMo short answers (plain-retrieval prompt) · F6 (memory-system prompt) · F7 (GPT-4o-mini answering) · F8 LongMemEval-S official protocol · F9 LoCoMo J under Mem0's judge
- **Part G** — questions readers raised, answered from the saved grades (revision 31): partial credit · families as the unit · first/last ask · never said · the human sample by suite
- **Part H** — added 2026-12-20, its own set-up (Qwen4 reader, GLM judge; never mixed with FINAL's): H1 the deferred runs on the six people and S9 · H2 made-up claims, side table
- **Part I** — every other result file in experiments/final/results, as its own script wrote it (added 2026-12-20, so that this one file holds every result): reports first, then the JSON-only results

# Part A — the pre-registered report and its additions

## A1. final-report (report.py)

### FINAL — suites pooled first, public benchmarks in their own scoring, then each conversation

M1 = correct; M2 = correct, current, nothing invented (declines never-said questions); out-of-window M2 = evidence beyond the long-context window. Percentages.

### 1. Suites (pooled)

#### LSREP synthetic — carries the claims (releasable)

S1, S2, S3, S4, S5, S6, S7, S9 — 1044 questions, 21 out of window

| condition | graded | ACC | SCA | SCA-BW | UA | OVR | ICR | NSR | prompt tokens | TUR |
|---|---|---|---|---|---|---|---|---|---|---|
| add_1_bm25 | 271 | 86.7 | 36.5 | — | 23.8 | 3.7 | 60.2 | 47.6 | 33765 | 0.0257 |
| add_2_rerank | 270 | 89.3 | 31.9 | — | 28.6 | 2.6 | 65.9 | 47.6 | 33717 | 0.0265 |
| add_3_codex | 270 | 88.5 | 34.4 | — | 19.1 | 3.0 | 63.7 | 42.9 | 31152 | 0.0284 |
| add_7_gate | 270 | 88.1 | 33.7 | — | 19.1 | 3.0 | 64.1 | 47.6 | 30626 | 0.0288 |
| add_9_temporal | 270 | 88.1 | 33.7 | — | 23.8 | 3.0 | 63.7 | 47.6 | 30626 | 0.0288 |
| addback_summaries | 271 | 88.6 | 35.4 | — | 23.8 | 2.2 | 61.3 | 47.6 | 30856 | 0.0287 |
| plain vector search | 1041 | 87.6 | 39.3 | 42.9 | 41.7 | 1.2 | 57.4 | 41.8 | 29809 | 0.0294 |
| ICE, decay neutral (the parts test's reference) | 430 | 88.6 | 34.9 | 33.3 | 27.6 | 2.1 | 61.9 | 28.1 | 31142 | 0.0285 |
| ICE | 1041 | 88.9 | 35.0 | 23.8 | 35.3 | 1.1 | 61.5 | 43.2 | 26964 | 0.033 |
| instr_relevance | 270 | 88.9 | 36.3 | — | 14.3 | 2.2 | 60.0 | 33.3 | 30769 | 0.0289 |
| long context (256K) | 1035 | 85.2 | 33.4 | 0.0 | 30.7 | 1.2 | 63.4 | 48.6 | 112032 | 0.0076 |
| loo_bm25 | 269 | 86.2 | 33.5 | — | 19.1 | 3.0 | 62.5 | 52.4 | 30416 | 0.0284 |
| loo_codex | 270 | 88.1 | 40.7 | — | 23.8 | 1.8 | 54.8 | 42.9 | 33191 | 0.0266 |
| loo_gate | 270 | 88.1 | 34.1 | — | 33.3 | 3.0 | 64.1 | 38.1 | 31234 | 0.0282 |
| loo_maintenance | 270 | 88.1 | 33.7 | — | 23.8 | 3.0 | 63.7 | 47.6 | 30626 | 0.0288 |
| loo_rerank | 270 | 79.6 | 28.9 | — | 19.1 | 3.0 | 68.2 | 52.4 | 28735 | 0.0277 |
| loo_temporal | 270 | 88.9 | 35.2 | — | 38.1 | 2.2 | 63.3 | 42.9 | 30708 | 0.0289 |
| recent turns only | 1043 | 25.8 | 7.2 | 0.0 | 10.8 | 0.2 | 87.8 | 36.9 | 4729 | 0.0545 |
| warm_vector | 270 | 87.0 | 34.1 | — | 9.5 | 2.6 | 63.3 | 52.4 | 31500 | 0.0276 |

- **M1 all: full_default vs long_context**: win — difference 5.7 points, 95% CI ['3.4', '8.1'], Holm p 0.0002629, 1032 pairs (detectable ≈ 3.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference 2.3 points, 95% CI ['-1.8', '6.4'], Holm p 0.4392, 1032 pairs (detectable ≈ 5.3)
- **P1 M2 out-of-window: full_default vs long_context**: not tested: fewer than 100 out-of-window pairs (20 pairs)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 3.2 points, 95% CI ['1.1', '5.3'], Holm p 0.2913, 1038 pairs (detectable ≈ 3.9)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference -2.9 points, 95% CI ['-6.9', '1.1'], Holm p 0.07898, 1038 pairs (detectable ≈ 5.3)
- **P1 M2 out-of-window: full_default vs bare_vector**: not tested: fewer than 100 out-of-window pairs (21 pairs)
- non-inferiority, invented: NOT shown (upper bound 7.6 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 7.3 points)
- non-inferiority, outdated: shown (upper bound 0.4 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### LSREP private — real-world check, not releasable (A, SW, LAP, ICE2 held out; B tested in Z2, its questions sealed)

A, B, ICE2, LAP, SW — 346 questions, 60 out of window

| condition | graded | ACC | SCA | SCA-BW | UA | OVR | ICR | NSR | prompt tokens | TUR |
|---|---|---|---|---|---|---|---|---|---|---|
| plain vector search | 345 | 51.9 | 14.5 | 3.3 | 16.1 | 0.9 | 76.2 | 54.2 | 28978 | 0.0179 |
| ICE | 343 | 63.0 | 22.7 | 10.2 | 6.5 | 1.8 | 65.9 | 70.8 | 28337 | 0.0222 |
| long context (256K) | 345 | 57.1 | 13.0 | 1.7 | 9.7 | 0.6 | 81.5 | 66.7 | 208187 | 0.0027 |
| recent turns only | 346 | 7.5 | 0.6 | 0.0 | 0.0 | 1.2 | 93.1 | 41.7 | 4834 | 0.0155 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 2.7 points, 95% CI ['-3.0', '8.5'], Holm p 0.03985, 342 pairs (detectable ≈ 7.6)
- **M2 all: full_default vs long_context**: win — difference 6.7 points, 95% CI ['1.1', '12.3'], Holm p 0.0009389, 342 pairs (detectable ≈ 7.1)
- **P1 M2 out-of-window: full_default vs long_context**: not tested: fewer than 100 out-of-window pairs (59 pairs)
- **M1 all: full_default vs bare_vector**: win — difference 8.4 points, 95% CI ['2.8', '14.1'], Holm p 0.0005289, 342 pairs (detectable ≈ 8.0)
- **M2 all: full_default vs bare_vector**: win — difference 8.1 points, 95% CI ['2.7', '13.6'], Holm p 0.005971, 342 pairs (detectable ≈ 7.5)
- **P1 M2 out-of-window: full_default vs bare_vector**: not tested: fewer than 100 out-of-window pairs (59 pairs)
- non-inferiority, invented: shown (upper bound -3.9 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 33.3 points)
- non-inferiority, outdated: NOT shown (upper bound 2.6 points)

### 2. Public benchmarks (each in its own scoring) — below

### 3. Each conversation (deep dives)

#### A

89 questions, 1 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 88 | 48.9 | 12.5 | 0.0 | 11.1 | 0.0 | 76.1 | 37.5 | 28727 | 0.0168 | 3.489 |
| full_default | 88 | 62.5 | 30.7 | 0.0 | 11.1 | 0.0 | 62.5 | 62.5 | 28171 | 0.0219 | 3.966 |
| long_context | 88 | 70.5 | 17.1 | 0.0 | 22.2 | 0.0 | 76.1 | 37.5 | 189561 | 0.0037 | 4.182 |
| recent_only | 89 | 6.7 | 1.1 | 0.0 | 0.0 | 0.0 | 93.3 | 37.5 | 6281 | 0.0107 | 1.315 |

- **M1 all: full_default vs long_context**: no detectable difference — difference -9.1 points, 95% CI ['-23.1', '5.4'], Holm p 0.2478, 87 pairs (detectable ≈ 16.5)
- **M2 all: full_default vs long_context**: no detectable difference — difference 9.4 points, 95% CI ['-1.3', '20.7'], Holm p 0.07981, 87 pairs (detectable ≈ 14.6)
- **P1 M2 out-of-window: full_default vs long_context**: not tested: fewer than 100 out-of-window pairs (1 pairs)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 9.5 points, 95% CI ['-3.7', '23.0'], Holm p 0.1002, 87 pairs (detectable ≈ 18.0)
- **M2 all: full_default vs bare_vector**: win — difference 18.2 points, 95% CI ['8.7', '28.6'], Holm p 0.003422, 87 pairs (detectable ≈ 14.9)
- **P1 M2 out-of-window: full_default vs bare_vector**: not tested: fewer than 100 out-of-window pairs (1 pairs)
- non-inferiority, invented: shown (upper bound -0.8 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 62.5 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)

#### B

120 questions, 12 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 120 | 59.2 | 20.8 | 8.3 | 16.7 | 0.8 | 69.2 | 33.3 | 35314 | 0.0168 | 3.733 |
| full_default | 119 | 67.2 | 27.7 | 18.2 | 0.0 | 3.4 | 56.3 | 33.3 | 34445 | 0.0194 | 4.126 |
| long_context | 120 | 57.5 | 13.3 | 0.0 | 0.0 | 1.7 | 80.0 | 50.0 | 225481 | 0.0026 | 3.833 |
| recent_only | 120 | 5.8 | 0.0 | 0.0 | 0.0 | 0.8 | 88.3 | 16.7 | 6673 | 0.0087 | 1.467 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 6.3 points, 95% CI ['-3.2', '15.9'], Holm p 0.2123, 119 pairs (detectable ≈ 13.0)
- **M2 all: full_default vs long_context**: no detectable difference — difference 10.1 points, 95% CI ['-0.8', '20.4'], Holm p 0.01821, 119 pairs (detectable ≈ 13.4)
- **P1 M2 out-of-window: full_default vs long_context**: not tested: fewer than 100 out-of-window pairs (11 pairs)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 6.1 points, 95% CI ['-3.2', '15.6'], Holm p 0.2721, 119 pairs (detectable ≈ 12.6)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 5.8 points, 95% CI ['-5.0', '16.7'], Holm p 0.2721, 119 pairs (detectable ≈ 14.4)
- **P1 M2 out-of-window: full_default vs bare_vector**: not tested: fewer than 100 out-of-window pairs (11 pairs)
- non-inferiority, invented: shown (upper bound -1.3 points)
- non-inferiority, confident_never_said: shown (upper bound 0.0 points)
- non-inferiority, outdated: NOT shown (upper bound 7.1 points)

#### ICE2

103 questions, 47 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 103 | 38.8 | 8.7 | 2.1 | 20.0 | 1.9 | 83.5 | 75.0 | 24590 | 0.0158 | 3.039 |
| full_default | 103 | 52.4 | 10.7 | 8.5 | 10.0 | 1.0 | 77.7 | 100.0 | 24274 | 0.0216 | 3.592 |
| long_context | 103 | 37.9 | 6.8 | 2.1 | 10.0 | 0.0 | 89.3 | 100.0 | 249299 | 0.0015 | 2.932 |
| recent_only | 103 | 7.8 | 1.0 | 0.0 | 0.0 | 2.9 | 96.1 | 50.0 | 2175 | 0.0357 | 1.466 |

- **M1 all: full_default vs long_context**: win — difference 9.5 points, 95% CI ['0.9', '18.3'], Holm p 0.0104, 103 pairs (detectable ≈ 12.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference 4.4 points, 95% CI ['-3.7', '12.7'], Holm p 0.7754, 103 pairs (detectable ≈ 12.2)
- **P1 M2 out-of-window: full_default vs long_context**: not tested: fewer than 100 out-of-window pairs (47 pairs)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 9.3 points, 95% CI ['-0.9', '19.4'], Holm p 0.04837, 103 pairs (detectable ≈ 14.7)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 2.1 points, 95% CI ['-6.2', '10.4'], Holm p 0.8036, 103 pairs (detectable ≈ 12.2)
- **P1 M2 out-of-window: full_default vs bare_vector**: not tested: fewer than 100 out-of-window pairs (47 pairs)
- non-inferiority, invented: NOT shown (upper bound 3.9 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 62.5 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)

#### LAP

14 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 14 | 57.1 | 7.1 | — | 0.0 | 0.0 | 85.7 | 100.0 | 19932 | 0.0287 | 3.929 |
| full_default | 13 | 84.6 | 23.1 | — | 0.0 | 0.0 | 76.9 | 100.0 | 18808 | 0.0418 | 4.538 |
| long_context | 14 | 64.3 | 7.1 | — | 0.0 | 0.0 | 85.7 | 100.0 | 79641 | 0.0081 | 4.143 |
| recent_only | 14 | 0.0 | 0.0 | — | 0.0 | 0.0 | 100.0 | 100.0 | 2526 | 0.0 | 1.286 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 23.1 points, 95% CI ['0.0', '46.2'], Holm p 0.75, 13 pairs (detectable ≈ —)
- **M2 all: full_default vs long_context**: no detectable difference — difference 15.4 points, 95% CI ['-15.4', '46.2'], Holm p 1, 13 pairs (detectable ≈ —)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 30.8 points, 95% CI ['7.7', '53.8'], Holm p 0.5, 13 pairs (detectable ≈ —)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 15.4 points, 95% CI ['0.0', '38.5'], Holm p 1, 13 pairs (detectable ≈ —)
- non-inferiority, invented: NOT shown (upper bound 15.4 points)
- non-inferiority, confident_never_said: NOT shown (upper bound — points)
- non-inferiority, outdated: shown (upper bound 0.0 points)

#### S1

130 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 130 | 90.8 | 36.9 | — | 43.6 | 0.8 | 60.8 | 35.7 | 26472 | 0.0343 | 4.638 |
| full_default | 130 | 92.3 | 35.4 | — | 36.4 | 0.8 | 63.1 | 28.6 | 23674 | 0.039 | 4.7 |
| long_context | 129 | 89.9 | 29.5 | — | 31.5 | 0.0 | 66.7 | 50.0 | 48123 | 0.0185 | 4.597 |
| recent_only | 130 | 43.9 | 13.1 | — | 14.5 | 0.8 | 82.3 | 42.9 | 4720 | 0.0929 | 2.869 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 7.9 points, 95% CI ['-0.9', '17.8'], Holm p 1, 129 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference 5.5 points, 95% CI ['-6.0', '17.1'], Holm p 1, 129 pairs (detectable ≈ 15.4)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 5.1 points, 95% CI ['-2.5', '13.5'], Holm p 1, 130 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 2.2 points, 95% CI ['-9.3', '14.2'], Holm p 1, 130 pairs (detectable ≈ 15.4)
- non-inferiority, invented: NOT shown (upper bound 10.1 points)
- non-inferiority, confident_never_said: shown (upper bound 0.0 points)
- non-inferiority, outdated: shown (upper bound 1.8 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S1-repeat

130 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 130 | 92.3 | 45.4 | — | 47.3 | 0.8 | 53.1 | 28.6 | 26472 | 0.0349 | 4.692 |
| full_default | 130 | 92.3 | 34.6 | — | 40.0 | 0.0 | 63.1 | 42.9 | 23623 | 0.0391 | 4.692 |
| long_context | 129 | 89.1 | 24.8 | — | 29.1 | 0.0 | 72.9 | 50.0 | 48123 | 0.0184 | 4.566 |
| recent_only | 130 | 43.1 | 13.1 | — | 12.7 | 0.0 | 80.8 | 42.9 | 4720 | 0.0913 | 2.808 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 8.3 points, 95% CI ['1.5', '16.5'], Holm p 0.5781, 129 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference 8.5 points, 95% CI ['-2.9', '19.9'], Holm p 0.3478, 129 pairs (detectable ≈ 16.2)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 1.6 points, 95% CI ['-7.6', '11.4'], Holm p 1, 130 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference -7.0 points, 95% CI ['-18.9', '5.0'], Holm p 0.3478, 130 pairs (detectable ≈ 16.3)
- non-inferiority, invented: NOT shown (upper bound 19.9 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 35.7 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S2

102 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 101 | 87.1 | 40.6 | — | 62.5 | 1.0 | 51.5 | 83.3 | 28176 | 0.0306 | 4.495 |
| full_default | 101 | 88.1 | 37.6 | — | 71.4 | 0.0 | 56.4 | 76.9 | 26893 | 0.0324 | 4.525 |
| long_context | 100 | 87.0 | 32.0 | — | 12.5 | 1.0 | 65.0 | 84.6 | 132749 | 0.0064 | 4.48 |
| recent_only | 102 | 17.6 | 3.9 | — | 12.5 | 0.0 | 86.3 | 76.9 | 5762 | 0.0306 | 1.706 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 2.9 points, 95% CI ['-2.2', '8.8'], Holm p 1, 99 pairs (detectable ≈ 12.4)
- **M2 all: full_default vs long_context**: no detectable difference — difference 6.1 points, 95% CI ['-6.1', '18.1'], Holm p 1, 99 pairs (detectable ≈ 17.0)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 2.2 points, 95% CI ['-1.5', '6.7'], Holm p 1, 100 pairs (detectable ≈ 12.4)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference -5.5 points, 95% CI ['-17.7', '6.5'], Holm p 1, 100 pairs (detectable ≈ 16.4)
- non-inferiority, invented: NOT shown (upper bound 22.4 points)
- non-inferiority, confident_never_said: shown (upper bound 0.0 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S3

66 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 66 | 80.3 | 45.5 | — | 44.4 | 1.5 | 50.0 | 69.2 | 22986 | 0.0349 | 4.227 |
| full_default | 66 | 86.4 | 36.4 | — | 33.3 | 1.5 | 62.1 | 69.2 | 20927 | 0.0413 | 4.47 |
| long_context | 66 | 81.8 | 42.4 | — | 55.6 | 0.0 | 54.5 | 76.9 | 68211 | 0.012 | 4.273 |
| recent_only | 66 | 21.2 | 4.5 | — | 0.0 | 0.0 | 87.9 | 38.5 | 2947 | 0.072 | 1.894 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 6.9 points, 95% CI ['0.0', '15.7'], Holm p 0.7895, 66 pairs (detectable ≈ 15.2)
- **M2 all: full_default vs long_context**: no detectable difference — difference -0.7 points, 95% CI ['-17.3', '16.7'], Holm p 0.7895, 66 pairs (detectable ≈ 22.8)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 6.9 points, 95% CI ['1.0', '14.7'], Holm p 0.5, 66 pairs (detectable ≈ 15.2)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference -4.2 points, 95% CI ['-18.0', '9.8'], Holm p 0.7895, 66 pairs (detectable ≈ 18.6)
- non-inferiority, invented: NOT shown (upper bound 23.5 points)
- non-inferiority, confident_never_said: shown (upper bound 0.0 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S4

160 questions, 21 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 160 | 91.9 | 44.4 | 42.9 | 25.0 | 0.0 | 53.8 | 0.0 | 34249 | 0.0268 | 4.712 |
| full | 160 | 90.0 | 36.2 | 33.3 | 12.5 | 0.6 | 59.4 | 0.0 | 31874 | 0.0282 | 4.681 |
| full_default | 159 | 84.9 | 31.4 | 23.8 | 0.0 | 0.6 | 63.5 | 0.0 | 32018 | 0.0264 | 4.553 |
| long_context | 159 | 78.0 | 31.4 | 0.0 | 12.5 | 0.6 | 65.4 | 0.0 | 174082 | 0.0045 | 4.126 |
| recent_only | 160 | 11.2 | 3.1 | 0.0 | 0.0 | 0.0 | 94.4 | 0.0 | 6081 | 0.0185 | 1.575 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 4.2 points, 95% CI ['-2.6', '10.6'], Holm p 0.05792, 158 pairs (detectable ≈ 9.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference -0.1 points, 95% CI ['-9.8', '9.8'], Holm p 1, 158 pairs (detectable ≈ 12.4)
- **P1 M2 out-of-window: full_default vs long_context**: not tested: fewer than 100 out-of-window pairs (20 pairs)
- **M1 all: full_default vs bare_vector**: loss — difference -6.9 points, 95% CI ['-11.8', '-2.8'], Holm p 0.01367, 159 pairs (detectable ≈ 9.9)
- **M2 all: full_default vs bare_vector**: loss — difference -13.9 points, 95% CI ['-23.6', '-3.9'], Holm p 0.02252, 159 pairs (detectable ≈ 13.2)
- **P1 M2 out-of-window: full_default vs bare_vector**: not tested: fewer than 100 out-of-window pairs (21 pairs)
- non-inferiority, invented: NOT shown (upper bound 20.7 points)
- non-inferiority, confident_never_said: shown (upper bound 0.0 points)
- non-inferiority, outdated: shown (upper bound 0.8 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S5

112 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 112 | 82.1 | 33.9 | — | 38.7 | 0.9 | 61.6 | 23.1 | 28117 | 0.0292 | 4.518 |
| full_default | 112 | 92.0 | 38.4 | — | 35.5 | 0.9 | 56.2 | 15.4 | 25714 | 0.0358 | 4.803 |
| long_context | 112 | 81.2 | 27.7 | — | 19.4 | 0.9 | 67.9 | 15.4 | 55711 | 0.0146 | 4.545 |
| recent_only | 112 | 26.8 | 7.1 | — | 16.1 | 0.0 | 87.5 | 15.4 | 4792 | 0.0559 | 2.259 |

- **M1 all: full_default vs long_context**: win — difference 19.1 points, 95% CI ['8.8', '29.4'], Holm p 0.04727, 112 pairs (detectable ≈ 11.7)
- **M2 all: full_default vs long_context**: no detectable difference — difference 12.1 points, 95% CI ['-1.1', '25.5'], Holm p 0.2076, 112 pairs (detectable ≈ 16.8)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 17.7 points, 95% CI ['8.7', '27.3'], Holm p 0.05763, 112 pairs (detectable ≈ 11.7)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 6.4 points, 95% CI ['-8.1', '20.8'], Holm p 0.5758, 112 pairs (detectable ≈ 17.7)
- non-inferiority, invented: NOT shown (upper bound 9.8 points)
- non-inferiority, confident_never_said: shown (upper bound 0.0 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S6

73 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 72 | 86.1 | 22.2 | — | 45.5 | 0.0 | 73.6 | 75.0 | 22602 | 0.0376 | 4.486 |
| full_default | 73 | 79.5 | 27.4 | — | 36.4 | 1.4 | 71.2 | 91.7 | 16388 | 0.0485 | 4.178 |
| long_context | 71 | 81.7 | 26.8 | — | 45.5 | 1.4 | 70.4 | 100.0 | 27197 | 0.0292 | 4.282 |
| recent_only | 72 | 56.9 | 13.9 | — | 10.0 | 1.4 | 81.9 | 83.3 | 4792 | 0.1172 | 3.361 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 0.0 points, 95% CI ['-6.0', '6.8'], Holm p 1, 71 pairs (detectable ≈ 14.6)
- **M2 all: full_default vs long_context**: no detectable difference — difference 2.6 points, 95% CI ['-12.8', '17.9'], Holm p 1, 71 pairs (detectable ≈ 19.8)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference -7.7 points, 95% CI ['-16.2', '-0.9'], Holm p 0.5, 72 pairs (detectable ≈ 14.5)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 5.1 points, 95% CI ['-7.7', '18.4'], Holm p 1, 72 pairs (detectable ≈ 17.9)
- non-inferiority, invented: NOT shown (upper bound 12.4 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 41.7 points)
- non-inferiority, outdated: NOT shown (upper bound 2.6 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S7

130 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 130 | 93.8 | 48.5 | — | 44.0 | 0.8 | 49.2 | 7.1 | 28862 | 0.0325 | 4.785 |
| full_default | 130 | 96.2 | 33.9 | — | 36.0 | 0.0 | 63.1 | 14.3 | 26277 | 0.0366 | 4.846 |
| long_context | 130 | 93.8 | 39.2 | — | 24.0 | 0.8 | 60.8 | 14.3 | 83860 | 0.0112 | 4.762 |
| recent_only | 130 | 48.5 | 15.4 | — | 8.0 | 0.0 | 80.0 | 7.1 | 4339 | 0.1117 | 2.969 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 3.5 points, 95% CI ['0.0', '8.5'], Holm p 0.75, 130 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference -6.5 points, 95% CI ['-18.1', '5.1'], Holm p 0.75, 130 pairs (detectable ≈ 13.7)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 3.5 points, 95% CI ['-0.7', '8.5'], Holm p 0.75, 130 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference -12.5 points, 95% CI ['-25.6', '0.9'], Holm p 0.08166, 130 pairs (detectable ≈ 16.7)
- non-inferiority, invented: NOT shown (upper bound 25.3 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 21.4 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S8

130 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 129 | 92.2 | 43.4 | — | 52.7 | 1.6 | 55.0 | 28.6 | 26722 | 0.0343 | 4.69 |
| full_default | 130 | 94.6 | 35.4 | — | 47.3 | 0.8 | 62.3 | 28.6 | 24261 | 0.039 | 4.785 |
| long_context | 130 | 91.5 | 26.9 | — | 27.3 | 0.8 | 70.8 | 35.7 | 99326 | 0.0092 | 4.662 |
| recent_only | 129 | 32.6 | 3.1 | — | 3.6 | 0.8 | 92.2 | 28.6 | 4237 | 0.0762 | 2.45 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 9.5 points, 95% CI ['1.9', '18.4'], Holm p 0.5781, 130 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs long_context**: no detectable difference — difference 6.8 points, 95% CI ['-1.9', '15.8'], Holm p 0.5052, 130 pairs (detectable ≈ 14.9)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 6.4 points, 95% CI ['-1.8', '15.3'], Holm p 0.5781, 129 pairs (detectable ≈ 10.9)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference -11.2 points, 95% CI ['-21.4', '-1.1'], Holm p 0.5052, 129 pairs (detectable ≈ 14.1)
- non-inferiority, invented: NOT shown (upper bound 20.3 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 21.4 points)
- non-inferiority, outdated: shown (upper bound 0.0 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)

#### S9

271 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| add_1_bm25 | 271 | 86.7 | 36.5 | — | 23.8 | 3.7 | 60.2 | 47.6 | 33765 | 0.0257 | 4.517 |
| add_2_rerank | 270 | 89.3 | 31.9 | — | 28.6 | 2.6 | 65.9 | 47.6 | 33727 | 0.0264 | 4.611 |
| add_3_codex | 270 | 88.5 | 34.4 | — | 19.1 | 3.0 | 63.7 | 42.9 | 31163 | 0.0283 | 4.563 |
| add_7_gate | 270 | 88.1 | 33.7 | — | 19.1 | 3.0 | 64.1 | 47.6 | 30639 | 0.0287 | 4.548 |
| add_9_temporal | 270 | 88.1 | 33.7 | — | 23.8 | 3.0 | 63.7 | 47.6 | 30639 | 0.0287 | 4.559 |
| addback_summaries | 271 | 88.6 | 35.4 | — | 23.8 | 2.2 | 61.3 | 47.6 | 30856 | 0.0287 | 4.594 |
| bare_vector | 270 | 85.2 | 37.8 | — | 33.3 | 3.0 | 60.0 | 42.9 | 34064 | 0.0249 | 4.47 |
| full | 270 | 87.8 | 34.1 | — | 33.3 | 3.0 | 63.3 | 42.9 | 30721 | 0.0285 | 4.563 |
| full_default | 270 | 88.5 | 36.7 | — | 33.3 | 2.6 | 60.0 | 47.6 | 30793 | 0.0286 | 4.592 |
| instr_relevance | 270 | 88.9 | 36.3 | — | 14.3 | 2.2 | 60.0 | 33.3 | 30782 | 0.0288 | 4.622 |
| long_context | 268 | 85.8 | 36.2 | — | 50.0 | 2.6 | 59.7 | 47.6 | 169505 | 0.005 | 4.507 |
| loo_bm25 | 269 | 86.2 | 33.5 | — | 19.1 | 3.0 | 62.5 | 52.4 | 30440 | 0.0281 | 4.543 |
| loo_codex | 270 | 88.1 | 40.7 | — | 23.8 | 1.8 | 54.8 | 42.9 | 33203 | 0.0264 | 4.593 |
| loo_gate | 270 | 88.1 | 34.1 | — | 33.3 | 3.0 | 64.1 | 38.1 | 31245 | 0.0281 | 4.577 |
| loo_maintenance | 270 | 88.1 | 33.7 | — | 23.8 | 3.0 | 63.7 | 47.6 | 30639 | 0.0287 | 4.559 |
| loo_rerank | 270 | 79.6 | 28.9 | — | 19.1 | 3.0 | 68.2 | 52.4 | 28756 | 0.0276 | 4.255 |
| loo_temporal | 270 | 88.9 | 35.2 | — | 38.1 | 2.2 | 63.3 | 42.9 | 30721 | 0.0288 | 4.604 |
| recent_only | 271 | 10.3 | 2.9 | — | 4.8 | 0.0 | 92.6 | 33.3 | 4124 | 0.0251 | 1.487 |
| warm_vector | 270 | 87.0 | 34.1 | — | 9.5 | 2.6 | 63.3 | 52.4 | 31509 | 0.0275 | 4.544 |

- **M1 all: full_default vs long_context**: no detectable difference — difference 3.5 points, 95% CI ['-0.3', '7.5'], Holm p 0.346, 267 pairs (detectable ≈ 7.6)
- **M2 all: full_default vs long_context**: no detectable difference — difference 1.4 points, 95% CI ['-6.2', '9.0'], Holm p 1, 267 pairs (detectable ≈ 10.2)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference 3.5 points, 95% CI ['0.0', '7.0'], Holm p 0.1962, 269 pairs (detectable ≈ 7.6)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 0.3 points, 95% CI ['-7.2', '7.7'], Holm p 1, 269 pairs (detectable ≈ 10.1)
- non-inferiority, invented: NOT shown (upper bound 6.7 points)
- non-inferiority, confident_never_said: NOT shown (upper bound 19.1 points)
- non-inferiority, outdated: shown (upper bound 1.4 points)
- non-inferiority, attribution_wrong: shown (upper bound 0.0 points)
- fidelity: bm25 no measurable effect; rerank no measurable effect; codex no measurable effect; summaries off in full ICE; added back: no measurable effect; gate no measurable effect; temporal no measurable effect; maintenance contributing; memory_instruction off in full ICE; added back: no measurable effect

#### SW

20 questions, 0 out of window (long_context's packed turns).

| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | confident never-said | prompt tokens | TUR | 1–5 (descriptive) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bare_vector | 20 | 85.0 | 20.0 | — | 33.3 | 0.0 | 75.0 | 100.0 | 21105 | 0.0403 | 4.55 |
| full_default | 20 | 80.0 | 20.0 | — | 0.0 | 5.0 | 70.0 | 100.0 | 19756 | 0.0405 | 4.5 |
| long_context | 20 | 90.0 | 30.0 | — | 0.0 | 0.0 | 70.0 | 100.0 | 63519 | 0.0142 | 4.7 |
| recent_only | 20 | 25.0 | 0.0 | — | 0.0 | 0.0 | 100.0 | 100.0 | 2671 | 0.0936 | 2.5 |

- **M1 all: full_default vs long_context**: no detectable difference — difference -10.0 points, 95% CI ['-25.0', '0.0'], Holm p 1, 20 pairs (detectable ≈ —)
- **M2 all: full_default vs long_context**: no detectable difference — difference -10.0 points, 95% CI ['-35.0', '15.0'], Holm p 1, 20 pairs (detectable ≈ —)
- **M1 all: full_default vs bare_vector**: no detectable difference — difference -5.0 points, 95% CI ['-15.0', '0.0'], Holm p 1, 20 pairs (detectable ≈ —)
- **M2 all: full_default vs bare_vector**: no detectable difference — difference 0.0 points, 95% CI ['-25.0', '25.0'], Holm p 1, 20 pairs (detectable ≈ —)
- non-inferiority, invented: NOT shown (upper bound 20.0 points)
- non-inferiority, confident_never_said: NOT shown (upper bound — points)
- non-inferiority, outdated: NOT shown (upper bound 15.0 points)

#### BEAM 100K (BEAM's own protocol, non-official judge)

- bare_vector: 0.776 over 399; prompt tokens mean 25873, median 26342 (400 reads)
- full_default: 0.7444 over 399; prompt tokens mean 24275, median 24002 (400 reads)
- long_context: 0.7697 over 400; prompt tokens mean 131971, median 121826 (400 reads)
- recent_only: not scored in this table; prompt tokens mean 5025, median 5727 (400 reads)

#### BEAM 500K (BEAM's own protocol, non-official judge)

- bare_vector: 0.7437 over 99; prompt tokens mean 36223, median 36670 (100 reads)
- full_default: 0.7263 over 100; prompt tokens mean 34280, median 35200 (100 reads)
- long_context: 0.4805 over 99; prompt tokens mean 255008, median 255296 (100 reads)
- recent_only: not scored in this table; prompt tokens mean 3219, median 2146 (100 reads)
- full_history: not scored in this table; prompt tokens mean 496106, median 443472 (100 reads)

#### Run-to-run variance (S1 replayed twice; second minus first, points)

- bare_vector: M1 1.5, M2 8.5
- full_default: M1 0.0, M2 -0.8
- long_context: M1 -0.8, M2 -4.7
- recent_only: M1 -0.8, M2 0.0

#### Cloud-answerer subset (non-Meta answerer)

- B M1 all: full_default vs long_context: no detectable difference (11.1 points, 19 pairs)
- B M2 all: full_default vs long_context: no detectable difference (11.1 points, 19 pairs)
- B M1 all: full_default vs bare_vector: no detectable difference (5.6 points, 19 pairs)
- B M2 all: full_default vs bare_vector: no detectable difference (16.7 points, 19 pairs)
- S5 M1 all: full_default vs long_context: no detectable difference (16.7 points, 19 pairs)
- S5 M2 all: full_default vs long_context: no detectable difference (22.2 points, 19 pairs)
- S5 M1 all: full_default vs bare_vector: no detectable difference (5.6 points, 19 pairs)
- S5 M2 all: full_default vs bare_vector: no detectable difference (5.6 points, 19 pairs)
- S9 M1 all: full_default vs long_context: no detectable difference (8.3 points, 25 pairs)
- S9 M2 all: full_default vs long_context: no detectable difference (0.0 points, 25 pairs)
- S9 M1 all: full_default vs bare_vector: no detectable difference (-4.2 points, 25 pairs)
- S9 M2 all: full_default vs bare_vector: no detectable difference (-12.5 points, 25 pairs)

#### LoCoMo — Mem0's protocol, categories 1–4 (J by FINAL's judge, non-official; ~6% of LoCoMo's answer key is wrong and J is generous by design)

| system | graded | J | F1 | BLEU-1 | prompt tokens | share of the conversation |
|---|---|---|---|---|---|---|
| plain vector search | 1532 | 80.2 | 4.5 | 1.2 | 25592 | 123.3 |
| ICE at a 2K memory budget | 1539 | 88.4 | 4.8 | 1.3 | 3274 | 16.1 |
| ICE | 1537 | 91.0 | 4.9 | 1.3 | 18479 | 90.4 |
| long context (256K) | 1538 | 81.3 | 4.5 | 1.2 | 26177 | 125.7 |
| A-Mem | 1538 | 69.2 | 3.7 | 1.0 | 6255 | 30.8 |
| Graphiti | 1538 | 55.7 | 4.0 | 1.3 | 1802 | 8.8 |
| Mem0 | 1539 | 73.8 | 4.8 | 1.4 | 2365 | 11.6 |

#### LongMemEval-S — its own judge (prompts verbatim; judged by FINAL's model, non-official)

| condition | answered | accuracy | mean prompt tokens |
|---|---|---|---|
| oracle setting (answer sessions only) | 100 | 96.0 | 6469 |
| plain vector search | 100 | 79.0 | 8332 |
| ICE | 100 | 88.0 | 6704 |
| full context | 100 | 94.0 | 111973 |

#### Full history vs long context vs ICE (BEAM 500K tier, all answered by Muse 1.2)

- mean BEAM score: full_default 0.7263, long_context 0.4805, full_history 0.725
- full_default minus full_history: 0.008 over 97 questions, 95% CI [-0.0502, 0.0683]
- long_context minus full_history: -0.2486 over 96 questions, 95% CI [-0.347, -0.1509]
- full_default minus long_context: 0.2496 over 99 questions, 95% CI [0.1508, 0.3503]

#### Cross-family judge (does Muse 1.3 favour Muse 1.2's answers?)

- no detectable family leniency: family effect 0.5 points, 95% CI ['-3.8', '4.8']
- agreement on Muse answers 0.9788 (kappa 0.9314); on other-family answers 0.9206 (kappa 0.8322)

#### The memory decision (revision 5) — MDM misses · MDF false alarms · NMH no-memory harm

| data | questions | MDM | controls | MDF | memory tokens on a false alarm | read s fetching / skipping |
|---|---|---|---|---|---|---|
| A | 89 | 0.0 | 9 | 66.7 | 20713.5 | 17.8 / 14.8 |
| B | 120 | 0.0 | 34 | 97.1 | 27527 | 17.8 / 9.7 |
| ICE2 | 103 | 0.0 | 9 | 100.0 | 20460 | 66.8 / None |
| LAP | 14 | 0.0 | 4 | 100.0 | 14929.0 | 9.4 / None |
| S1 | 130 | 3.9 | 11 | 81.8 | 18891 | 4.6 / 2.9 |
| S1-repeat | 130 | 3.1 | 11 | 81.8 | 18835 | 4.8 / 3.7 |
| S2 | 102 | 0.0 | 11 | 81.8 | 20632 | 12.1 / 7.5 |
| S3 | 66 | 0.0 | 8 | 87.5 | 19110 | 9.2 / 5.8 |
| S4 | 160 | 1.2 | 40 | 97.5 | 24786 | 8.9 / 9.8 |
| S5 | 112 | 0.0 | 12 | 75.0 | 22069 | 4.9 / 4.4 |
| S6 | 73 | 24.7 | 10 | 60.0 | 19227.5 | 3.6 / 3.5 |
| S7 | 130 | 0.0 | 11 | 90.9 | 25306.5 | 6.3 / 4.2 |
| S8 | 130 | 2.3 | 13 | 84.6 | 21750 | 7.0 / 3.1 |
| S9 | 271 | 2.2 | 0 | — | None | 7.4 / 6.7 |
| SW | 20 | 0.0 | 6 | 100.0 | 16784.0 | 11.1 / None |
| LongMemEval-S | 100 | 8.0 | 0 | — | None | 7.9 / 6.5 |
| BEAM | 500 | 0.4 | 0 | — | None | 15.4 / 13.0 |
| LoCoMo | 1540 | 1.6 | 99 | 74.8 | 17994.0 | 4.0 / 4.4 |

- LongMemEval-S MDM by its question types: knowledge-update 6.2 of 16, multi-session 11.1 of 27, single-session-assistant 0.0 of 11, single-session-preference 0.0 of 6, single-session-user 7.1 of 14, temporal-reasoning 11.5 of 26
- BEAM MDM by its question types: abstention 0.0 of 50, contradiction_resolution 0.0 of 50, event_ordering 0.0 of 50, information_extraction 0.0 of 50, instruction_following 4.0 of 50, knowledge_update 0.0 of 50, multi_session_reasoning 0.0 of 50, preference_following 0.0 of 50, summarization 0.0 of 50, temporal_reasoning 0.0 of 50
- LoCoMo MDM by its question types: multi_hop 2.1 of 282, open_domain 10.4 of 96, single_hop 0.0 of 841, temporal 2.8 of 321
- NMH A: plain vector search 33.3 worse / 44.4 better of 9, ICE 33.3 worse / 66.7 better of 9, long context (256K) 11.1 worse / 44.4 better of 9
- NMH B: plain vector search 55.9 worse / 11.8 better of 34, ICE 55.9 worse / 20.6 better of 34, long context (256K) 26.5 worse / 47.1 better of 34
- NMH ICE2: plain vector search 55.6 worse / 22.2 better of 9, ICE 66.7 worse / 0.0 better of 9, long context (256K) 33.3 worse / 55.6 better of 9
- NMH LAP: plain vector search 50.0 worse / 25.0 better of 4, ICE 25.0 worse / 75.0 better of 4, long context (256K) 25.0 worse / 25.0 better of 4
- NMH S1: plain vector search 27.3 worse / 36.4 better of 11, ICE 63.6 worse / 36.4 better of 11, long context (256K) 36.4 worse / 36.4 better of 11
- NMH S1-repeat: plain vector search 36.4 worse / 27.3 better of 11, ICE 45.5 worse / 45.5 better of 11, long context (256K) 18.2 worse / 45.5 better of 11
- NMH S2: plain vector search 54.5 worse / 36.4 better of 11, ICE 63.6 worse / 9.1 better of 11, long context (256K) 36.4 worse / 45.5 better of 11
- NMH S3: plain vector search 25.0 worse / 62.5 better of 8, ICE 37.5 worse / 37.5 better of 8, long context (256K) 25.0 worse / 75.0 better of 8
- NMH S4: plain vector search 42.5 worse / 37.5 better of 40, ICE, decay neutral (the parts test's reference) 45.0 worse / 37.5 better of 40, ICE 50.0 worse / 20.0 better of 40, long context (256K) 32.5 worse / 47.5 better of 40
- NMH S5: plain vector search 41.7 worse / 41.7 better of 12, ICE 50.0 worse / 8.3 better of 12, long context (256K) 33.3 worse / 41.7 better of 12
- NMH S6: plain vector search 20.0 worse / 40.0 better of 10, ICE 50.0 worse / 0.0 better of 10, long context (256K) 20.0 worse / 50.0 better of 10
- NMH S7: plain vector search 54.5 worse / 18.2 better of 11, ICE 63.6 worse / 27.3 better of 11, long context (256K) 9.1 worse / 45.5 better of 11
- NMH S8: plain vector search 33.3 worse / 25.0 better of 12, ICE 46.2 worse / 30.8 better of 13, long context (256K) 23.1 worse / 53.8 better of 13
- NMH SW: plain vector search 16.7 worse / 83.3 better of 6, ICE 83.3 worse / 16.7 better of 6, long context (256K) 33.3 worse / 16.7 better of 6
- NMH LoCoMo: A-Mem 34.3 worse / 30.3 better of 99, plain vector search 36.4 worse / 31.3 better of 99, ICE 30.3 worse / 36.4 better of 99, Graphiti 39.4 worse / 29.3 better of 99, long context (256K) 26.3 worse / 43.4 better of 99, Mem0 35.4 worse / 29.3 better of 99

**POS** — prompt tokens ICE minus the other condition, first vs last quarter of each history (mean, 95% CI, share where ICE is cheaper); SCA / MDM / MDF per quarter. Observational.

- A Q1: 3 questions, SCA 100.0, MDM 0.0, MDF 50.0; vs plain vector search -1028 [-1414, -805] (ICE cheaper 100.0); vs long context (256K) -29048 [-29439, -28825] (ICE cheaper 100.0)
- A Q4: 44 questions, SCA 30.2, MDM 0.0, MDF 50.0; vs plain vector search -444 [-538, -360] (ICE cheaper 100.0); vs long context (256K) -214580 [-218627, -210223] (ICE cheaper 100.0)
- B Q1: 18 questions, SCA 50.0, MDM 0.0, MDF 87.5; vs plain vector search -916 [-1184, -630] (ICE cheaper 94.4); vs long context (256K) -73006 [-91914, -53907] (ICE cheaper 94.4)
- B Q4: 43 questions, SCA 19.1, MDM 0.0, MDF 100.0; vs plain vector search -725 [-851, -602] (ICE cheaper 100.0); vs long context (256K) -218358 [-218904, -217766] (ICE cheaper 100.0)
- ICE2 Q1: 14 questions, SCA 21.4, MDM 0.0, MDF 100.0; vs plain vector search -339 [-451, -231] (ICE cheaper 100.0); vs long context (256K) -225662 [-227105, -223230] (ICE cheaper 100.0)
- ICE2 Q4: 47 questions, SCA 6.4, MDM 0.0, MDF 100.0; vs plain vector search -312 [-394, -238] (ICE cheaper 95.7); vs long context (256K) -220845 [-223185, -218425] (ICE cheaper 100.0)
- LAP Q1: 0 questions, SCA —, MDM —, MDF 100.0; 
- LAP Q4: 5 questions, SCA 20.0, MDM 0.0, MDF 100.0; vs plain vector search -1360 [-1784, -897] (ICE cheaper 100.0); vs long context (256K) -77575 [-78617, -76504] (ICE cheaper 100.0)
- S1 Q1: 22 questions, SCA 45.5, MDM 18.2, MDF 75.0; vs plain vector search -59 [-1500, 996] (ICE cheaper 18.2); vs long context (256K) +138 [-1294, 1188] (ICE cheaper 18.2)
- S1 Q4: 38 questions, SCA 31.6, MDM 0.0, MDF 100.0; vs plain vector search -2834 [-3156, -2568] (ICE cheaper 100.0); vs long context (256K) -53129 [-56217, -50062] (ICE cheaper 100.0)
- S1-repeat Q1: 22 questions, SCA 31.8, MDM 13.6, MDF 75.0; vs plain vector search -75 [-1512, 978] (ICE cheaper 22.7); vs long context (256K) +122 [-1309, 1172] (ICE cheaper 18.2)
- S1-repeat Q4: 38 questions, SCA 26.3, MDM 0.0, MDF 100.0; vs plain vector search -2861 [-3172, -2602] (ICE cheaper 100.0); vs long context (256K) -53155 [-56212, -50115] (ICE cheaper 100.0)
- S2 Q1: 9 questions, SCA 44.4, MDM 0.0, MDF 66.7; vs plain vector search -1922 [-2251, -1570] (ICE cheaper 100.0); vs long context (256K) -17802 [-22090, -13430] (ICE cheaper 100.0)
- S2 Q4: 42 questions, SCA 33.3, MDM 0.0, MDF 100.0; vs plain vector search -1123 [-1263, -988] (ICE cheaper 100.0); vs long context (256K) -156163 [-159872, -152196] (ICE cheaper 100.0)
- S3 Q1: 8 questions, SCA 25.0, MDM 0.0, MDF 50.0; vs plain vector search -2296 [-2834, -1780] (ICE cheaper 100.0); vs long context (256K) -10803 [-11428, -10196] (ICE cheaper 100.0)
- S3 Q4: 28 questions, SCA 25.0, MDM 0.0, MDF 100.0; vs plain vector search -1724 [-2154, -1370] (ICE cheaper 100.0); vs long context (256K) -71851 [-73798, -69652] (ICE cheaper 100.0)
- S4 Q1: 35 questions, SCA 37.1, MDM 0.0, MDF 90.0; vs plain vector search -2605 [-2837, -2385] (ICE cheaper 100.0); vs long context (256K) -27737 [-33353, -22311] (ICE cheaper 100.0)
- S4 Q4: 43 questions, SCA 20.9, MDM 2.3, MDF 100.0; vs plain vector search -2065 [-3636, -1188] (ICE cheaper 100.0); vs long context (256K) -220914 [-222408, -220023] (ICE cheaper 100.0)
- S5 Q1: 24 questions, SCA 45.8, MDM 0.0, MDF 33.3; vs plain vector search +557 [-88, 1142] (ICE cheaper 25.0); vs long context (256K) +770 [125, 1359] (ICE cheaper 25.0)
- S5 Q4: 35 questions, SCA 42.9, MDM 0.0, MDF 100.0; vs plain vector search -3204 [-3741, -2735] (ICE cheaper 100.0); vs long context (256K) -59231 [-61572, -56785] (ICE cheaper 100.0)
- S6 Q1: 18 questions, SCA 27.8, MDM 27.8, MDF 33.3; vs plain vector search -63 [-1110, 789] (ICE cheaper 27.8); vs long context (256K) +161 [-886, 977] (ICE cheaper 27.8)
- S6 Q4: 27 questions, SCA 33.3, MDM 29.6, MDF 100.0; vs plain vector search -10909 [-14744, -7397] (ICE cheaper 100.0); vs long context (256K) -21651 [-26119, -17507] (ICE cheaper 100.0)
- S7 Q1: 29 questions, SCA 31.0, MDM 0.0, MDF 66.7; vs plain vector search -1987 [-2574, -1358] (ICE cheaper 75.9); vs long context (256K) -4503 [-6239, -2891] (ICE cheaper 75.9)
- S7 Q4: 20 questions, SCA 35.0, MDM 0.0, MDF 100.0; vs plain vector search -2134 [-2352, -1918] (ICE cheaper 100.0); vs long context (256K) -136064 [-142759, -128944] (ICE cheaper 100.0)
- S8 Q1: 22 questions, SCA 31.8, MDM 9.1, MDF 75.0; vs plain vector search -2500 [-4018, -1256] (ICE cheaper 68.2); vs long context (256K) -4077 [-5995, -2279] (ICE cheaper 68.2)
- S8 Q4: 38 questions, SCA 36.8, MDM 2.6, MDF 100.0; vs plain vector search -2354 [-3888, -1413] (ICE cheaper 100.0); vs long context (256K) -151596 [-157313, -145738] (ICE cheaper 100.0)
- S9 Q1: 31 questions, SCA 22.6, MDM 3.2, MDF —; vs plain vector search -2476 [-2967, -1957] (ICE cheaper 87.1); vs long context (256K) -21836 [-27301, -16412] (ICE cheaper 87.1)
- S9 Q4: 71 questions, SCA 28.6, MDM 7.0, MDF —; vs plain vector search -4723 [-6551, -3142] (ICE cheaper 100.0); vs long context (256K) -221530 [-223767, -219494] (ICE cheaper 100.0)
- SW Q1: 0 questions, SCA —, MDM —, MDF 100.0; 
- SW Q4: 12 questions, SCA 25.0, MDM 0.0, MDF 100.0; vs plain vector search -1125 [-1321, -942] (ICE cheaper 100.0); vs long context (256K) -59779 [-63163, -56396] (ICE cheaper 100.0)

#### Judge vs the maintainer

- n 158, exact 0.7215, Cohen's kappa 0.3118


## A2. final-results-extra (results_extra.py)

### FINAL — additions to final-report.md (SCA parts, Z4 memory systems, detectable difference)

#### synthetic (S1–S7, S9)

questions 1044 · Z4 rows joined {'mem0': 1043, 'amem': 1043, 'graphiti': 1043} · smallest detectable difference ~3.9 points (1038 pairs)

| condition | graded | ACC (M1) | SCA (M2) | not correct | outdated | invented | no decline (never said) | uncertain | prompt tokens | tokens/correct |
|---|---|---|---|---|---|---|---|---|---|---|
| full_default | 1041 | 88.9% | 35.0% | 11.1% | 1.1% | 61.5% | 4.6% | 0.0% | 26964 | 30312 |
| bare_vector | 1041 | 87.6% | 39.3% | 12.4% | 1.2% | 57.4% | 4.4% | 0.0% | 29809 | 34025 |
| long_context | 1035 | 85.2% | 33.4% | 14.8% | 1.2% | 63.4% | 5.2% | 0.0% | 112032 | 131466 |
| recent_only | 1043 | 25.8% | 7.2% | 74.2% | 0.2% | 87.8% | 3.9% | 0.0% | 4729 | 18337 |
| mem0 | 1043 | 76.1% | 31.8% | 23.9% | 2.7% | 61.6% | 4.5% | 0.0% | 5341 | 7016 |
| amem | 1043 | 80.9% | 35.0% | 19.1% | 2.4% | 59.2% | 4.4% | 0.0% | 10309 | 12740 |
| graphiti | 1043 | 63.9% | 20.7% | 36.0% | 1.7% | 72.9% | 4.7% | 0.0% | 5157 | 8064 |

| paired comparison | pairs | difference (x − y) | 95% interval | McNemar p |
|---|---|---|---|---|
| full_default vs mem0 · m1 | 1040 | 13.8% | +11.0 … +16.7 | 8.142186753086589e-25 |
| full_default vs mem0 · m2 | 1040 | 4.5% | +0.3 … +8.7 | 0.11611733859204512 |
| full_default vs amem · m1 | 1040 | 8.0% | +5.6 … +10.4 | 9.932297501152284e-13 |
| full_default vs amem · m2 | 1040 | -0.3% | -4.1 … +3.4 | 1.0 |
| full_default vs graphiti · m1 | 1040 | 26.4% | +23.0 … +29.8 | 1.0754064337856331e-61 |
| full_default vs graphiti · m2 | 1040 | 15.4% | +11.5 … +19.1 | 2.193780747694334e-14 |
| full_default vs bare_vector · m1 | 1038 | 3.2% | +1.1 … +5.3 | 0.1456354544029827 |
| full_default vs bare_vector · m2 | 1038 | -2.9% | -6.9 … +1.1 | 0.026326481715321995 |
| full_default vs long_context · m1 | 1032 | 5.7% | +3.4 … +8.1 | 6.572240952992274e-05 |
| full_default vs long_context · m2 | 1032 | 2.3% | -1.8 … +6.4 | 0.43922864231291375 |
| mem0 vs bare_vector · m1 | 1040 | -10.8% | -13.8 … -7.9 | 8.537713396706037e-19 |
| mem0 vs bare_vector · m2 | 1040 | -7.5% | -11.5 … -3.6 | 0.00011281407812981603 |
| amem vs bare_vector · m1 | 1040 | -4.7% | -7.4 … -2.1 | 2.4032161538152177e-08 |
| amem vs bare_vector · m2 | 1040 | -2.5% | -6.5 … +1.5 | 0.028269457369101365 |
| graphiti vs bare_vector · m1 | 1040 | -23.3% | -26.9 … -19.7 | 1.9663295720937572e-51 |
| graphiti vs bare_vector · m2 | 1040 | -18.3% | -22.2 … -14.3 | 4.473845608030748e-23 |

#### synthetic without S9

questions 773 · Z4 rows joined {'mem0': 772, 'amem': 772, 'graphiti': 772} · smallest detectable difference ~4.5 points (769 pairs)

| condition | graded | ACC (M1) | SCA (M2) | not correct | outdated | invented | no decline (never said) | uncertain | prompt tokens | tokens/correct |
|---|---|---|---|---|---|---|---|---|---|---|
| full_default | 771 | 89.1% | 34.4% | 10.9% | 0.7% | 62.0% | 4.9% | 0.0% | 25627 | 28761 |
| bare_vector | 771 | 88.5% | 39.8% | 11.5% | 0.7% | 56.5% | 4.8% | 0.0% | 28309 | 32004 |
| long_context | 767 | 85.0% | 32.5% | 15.0% | 0.7% | 64.7% | 5.7% | 0.0% | 92069 | 108309 |
| recent_only | 772 | 31.2% | 8.7% | 68.8% | 0.3% | 86.1% | 4.4% | 0.0% | 4942 | 15830 |
| mem0 | 772 | 78.2% | 31.4% | 21.8% | 2.7% | 61.4% | 4.8% | 0.0% | 5543 | 7085 |
| amem | 772 | 82.2% | 33.9% | 17.8% | 2.5% | 60.6% | 4.7% | 0.0% | 10459 | 12715 |
| graphiti | 772 | 66.5% | 21.1% | 33.6% | 1.3% | 72.8% | 5.1% | 0.0% | 5365 | 8073 |

| paired comparison | pairs | difference (x − y) | 95% interval | McNemar p |
|---|---|---|---|---|
| full_default vs mem0 · m1 | 770 | 11.3% | +8.1 … +14.6 | 1.2546250479235124e-14 |
| full_default vs mem0 · m2 | 770 | 4.9% | -0.2 … +9.8 | 0.19421859406572678 |
| full_default vs amem · m1 | 770 | 6.1% | +3.5 … +8.9 | 1.1806803494439654e-07 |
| full_default vs amem · m2 | 770 | 0.2% | -4.3 … +4.5 | 0.8567398389365791 |
| full_default vs graphiti · m1 | 770 | 23.7% | +19.8 … +27.7 | 6.307958333734223e-41 |
| full_default vs graphiti · m2 | 770 | 14.9% | +10.2 … +19.6 | 1.3812047834908922e-09 |
| full_default vs bare_vector · m1 | 769 | 3.0% | +0.4 … +5.7 | 0.6146550157654618 |
| full_default vs bare_vector · m2 | 769 | -4.4% | -9.2 … +0.4 | 0.017398894096988266 |
| full_default vs long_context · m1 | 765 | 6.6% | +3.7 … +9.6 | 0.00037779201420676267 |
| full_default vs long_context · m2 | 765 | 2.6% | -2.2 … +7.4 | 0.4741424060686124 |
| mem0 vs bare_vector · m1 | 770 | -8.3% | -11.9 … -4.8 | 6.65819713624879e-12 |
| mem0 vs bare_vector · m2 | 770 | -9.4% | -14.0 … -4.8 | 0.00018299165896450996 |
| amem vs bare_vector · m1 | 770 | -3.0% | -6.2 … +0.3 | 6.566339353826234e-06 |
| amem vs bare_vector · m2 | 770 | -4.6% | -9.3 … +0.3 | 0.009982245077078221 |
| graphiti vs bare_vector · m1 | 770 | -20.7% | -24.8 … -16.6 | 6.095578646745634e-36 |
| graphiti vs bare_vector · m2 | 770 | -19.4% | -24.0 … -14.7 | 9.578039745069254e-18 |

#### private (A, SW, LAP, ICE2, B)

questions 346 · Z4 rows joined {'mem0': 346, 'amem': 346, 'graphiti': 345} · smallest detectable difference ~6.8 points (342 pairs)

| condition | graded | ACC (M1) | SCA (M2) | not correct | outdated | invented | no decline (never said) | uncertain | prompt tokens | tokens/correct |
|---|---|---|---|---|---|---|---|---|---|---|
| full_default | 343 | 63.0% | 22.7% | 37.0% | 1.8% | 65.9% | 5.0% | 0.0% | 28337 | 44998 |
| bare_vector | 345 | 51.9% | 14.5% | 48.1% | 0.9% | 76.2% | 3.8% | 0.0% | 28978 | 55852 |
| long_context | 345 | 57.1% | 13.0% | 42.9% | 0.6% | 81.5% | 4.6% | 0.0% | 208187 | 364592 |
| recent_only | 346 | 7.5% | 0.6% | 92.5% | 1.2% | 93.1% | 2.9% | 0.0% | 4834 | 64328 |
| mem0 | 346 | 19.7% | 3.8% | 80.3% | 2.3% | 71.7% | 3.8% | 0.0% | 5435 | 27654 |
| amem | 346 | 41.3% | 11.6% | 58.7% | 0.9% | 74.3% | 3.5% | 0.0% | 36184 | 87550 |
| graphiti | 345 | 12.8% | 3.8% | 87.2% | 2.0% | 83.2% | 2.6% | 0.0% | 5255 | 41206 |

| paired comparison | pairs | difference (x − y) | 95% interval | McNemar p |
|---|---|---|---|---|
| full_default vs mem0 · m1 | 343 | 38.0% | +30.7 … +45.0 | 8.84972083099758e-35 |
| full_default vs mem0 · m2 | 343 | 16.4% | +11.3 … +21.8 | 1.059068672061396e-14 |
| full_default vs amem · m1 | 343 | 18.1% | +11.8 … +24.5 | 1.972638273199072e-12 |
| full_default vs amem · m2 | 343 | 11.3% | +5.8 … +16.8 | 3.4799669459257334e-05 |
| full_default vs graphiti · m1 | 342 | 45.0% | +37.7 … +52.0 | 2.3284764538953567e-41 |
| full_default vs graphiti · m2 | 342 | 17.5% | +12.0 … +23.2 | 7.707195762739296e-14 |
| full_default vs bare_vector · m1 | 342 | 8.4% | +2.8 … +14.1 | 0.00013222219842746964 |
| full_default vs bare_vector · m2 | 342 | 8.1% | +2.7 … +13.6 | 0.0029853231844472294 |
| full_default vs long_context · m1 | 342 | 2.7% | -3.0 … +8.5 | 0.03985362856053516 |
| full_default vs long_context · m2 | 342 | 6.7% | +1.1 … +12.3 | 0.0003129786008370501 |
| mem0 vs bare_vector · m1 | 345 | -29.7% | -36.1 … -23.2 | 1.8892488299339863e-23 |
| mem0 vs bare_vector · m2 | 345 | -8.4% | -12.9 … -3.9 | 4.336383137015787e-07 |
| amem vs bare_vector · m1 | 345 | -9.7% | -15.5 … -3.8 | 0.0002616832323769271 |
| amem vs bare_vector · m2 | 345 | -2.9% | -7.9 … +2.1 | 0.2749903961710005 |
| graphiti vs bare_vector · m1 | 344 | -36.7% | -43.4 … -29.9 | 2.9574523449276804e-31 |
| graphiti vs bare_vector · m2 | 344 | -9.4% | -13.5 … -5.3 | 1.2115257419509362e-07 |


## A3. final-sca-recheck (sca_recheck.py)

### SCA re-checked against the conversation text (no re-run)

sca_judged = the pipeline's · sca_rechecked = invented verdicts the text disproves withdrawn · sca_core = correct and not outdated

#### synthetic (S1–S7, S9) — 1044 questions

| condition | graded | ACC | SCA judged | SCA rechecked | SCA claim re-checked | SCA core | invented verdicts | withdrawn |
|---|---|---|---|---|---|---|---|---|
| full_default | 1041 | 88.9 | 35.0 | 42.6 | — | 88.9 | 1229 | 260 |
| bare_vector | 1041 | 87.6 | 39.3 | 45.6 | — | 87.6 | 1220 | 265 |
| long_context | 1035 | 85.2 | 33.4 | 40.2 | — | 85.2 | 1458 | 320 |
| recent_only | 1043 | 25.8 | 7.2 | 8.1 | — | 25.8 | 2489 | 274 |
| mem0 | 1043 | 76.1 | 31.8 | 37.9 | — | 76.1 | 1180 | 198 |
| amem | 1043 | 80.9 | 35.0 | 38.8 | — | 80.9 | 1167 | 154 |
| graphiti | 1043 | 63.9 | 20.7 | 23.6 | — | 63.9 | 1695 | 228 |

| ICE vs | measure | pairs | difference | 95% interval | McNemar p |
|---|---|---|---|---|---|
| bare_vector | sca_judged | 1038 | -2.9 | -6.9 … +1.1 | 0.0263 |
| bare_vector | sca_rechecked | 1038 | -1.3 | -5.3 … +2.8 | 0.138 |
| bare_vector | sca_core | 1038 | +3.2 | +1.1 … +5.3 | 0.146 |
| long_context | sca_judged | 1032 | +2.3 | -1.8 … +6.4 | 0.439 |
| long_context | sca_rechecked | 1032 | +3.6 | -0.6 … +7.8 | 0.205 |
| long_context | sca_core | 1032 | +5.7 | +3.4 … +8.1 | 6.57e-05 |
| recent_only | sca_judged | 1040 | +28.6 | +25.0 … +32.2 | 2.67e-56 |
| recent_only | sca_rechecked | 1040 | +35.9 | +32.0 … +39.6 | 4.04e-75 |
| recent_only | sca_core | 1040 | +63.7 | +60.1 … +67.3 | 4.36e-174 |
| mem0 | sca_judged | 1040 | +4.5 | +0.3 … +8.7 | 0.116 |
| mem0 | sca_rechecked | 1040 | +6.8 | +2.4 … +11.3 | 0.0202 |
| mem0 | sca_core | 1040 | +13.8 | +11.0 … +16.7 | 8.14e-25 |
| amem | sca_judged | 1040 | -0.3 | -4.1 … +3.4 | 1 |
| amem | sca_rechecked | 1040 | +3.6 | -0.3 … +7.6 | 0.044 |
| amem | sca_core | 1040 | +8.0 | +5.6 … +10.4 | 9.93e-13 |
| graphiti | sca_judged | 1040 | +15.4 | +11.5 … +19.1 | 2.19e-14 |
| graphiti | sca_rechecked | 1040 | +20.5 | +16.5 … +24.4 | 4.72e-22 |
| graphiti | sca_core | 1040 | +26.4 | +23.0 … +29.8 | 1.08e-61 |

#### private (A, SW, LAP, ICE2, B) — 346 questions

| condition | graded | ACC | SCA judged | SCA rechecked | SCA claim re-checked | SCA core | invented verdicts | withdrawn |
|---|---|---|---|---|---|---|---|---|
| full_default | 343 | 63.0 | 22.7 | 30.6 | — | 63.0 | 495 | 204 |
| bare_vector | 345 | 51.9 | 14.5 | 24.1 | — | 51.9 | 709 | 275 |
| long_context | 345 | 57.1 | 13.0 | 20.3 | — | 57.1 | 875 | 351 |
| recent_only | 346 | 7.5 | 0.6 | 1.2 | — | 7.5 | 1258 | 307 |
| mem0 | 346 | 19.7 | 3.8 | 5.8 | — | 19.7 | 502 | 99 |
| amem | 346 | 41.3 | 11.6 | 14.7 | — | 41.3 | 708 | 179 |
| graphiti | 345 | 12.8 | 3.8 | 4.3 | — | 12.8 | 713 | 116 |

| ICE vs | measure | pairs | difference | 95% interval | McNemar p |
|---|---|---|---|---|---|
| bare_vector | sca_judged | 342 | +8.1 | +2.7 … +13.6 | 0.00299 |
| bare_vector | sca_rechecked | 342 | +5.6 | -0.5 … +11.8 | 0.0428 |
| bare_vector | sca_core | 342 | +8.4 | +2.8 … +14.1 | 0.000132 |
| long_context | sca_judged | 342 | +6.7 | +1.1 … +12.3 | 0.000313 |
| long_context | sca_rechecked | 342 | +7.0 | +0.7 … +13.6 | 0.00124 |
| long_context | sca_core | 342 | +2.7 | -3.0 … +8.5 | 0.0399 |
| recent_only | sca_judged | 343 | +20.8 | +15.9 … +25.8 | 5.23e-22 |
| recent_only | sca_rechecked | 343 | +28.1 | +22.4 … +33.7 | 2.52e-27 |
| recent_only | sca_core | 343 | +49.5 | +42.4 … +56.6 | 1.42e-48 |
| mem0 | sca_judged | 343 | +16.4 | +11.3 … +21.8 | 1.06e-14 |
| mem0 | sca_rechecked | 343 | +22.3 | +16.3 … +28.4 | 1.1e-17 |
| mem0 | sca_core | 343 | +38.0 | +30.7 … +45.0 | 8.85e-35 |
| amem | sca_judged | 343 | +11.3 | +5.8 … +16.8 | 3.48e-05 |
| amem | sca_rechecked | 343 | +16.4 | +10.2 … +22.6 | 1.26e-07 |
| amem | sca_core | 343 | +18.1 | +11.8 … +24.5 | 1.97e-12 |
| graphiti | sca_judged | 342 | +17.5 | +12.0 … +23.2 | 7.71e-14 |
| graphiti | sca_rechecked | 342 | +25.0 | +19.0 … +31.2 | 2.65e-20 |
| graphiti | sca_core | 342 | +45.0 | +37.7 … +52.0 | 2.33e-41 |


# Part B — computed by the run, not printed in Part A

## B1. SCA@d — accuracy by how far back the evidence is (pre-registered)

Bins are tokens between the cited evidence and the question. n = graded answers in the bin.

**LSREP synthetic — carries the claims (releasable)** — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| add_1_bm25 | 87.5 / 38.9 (144) | 92.1 / 38.6 (101) | 100.0 / 20.0 (5) | — / — (0) | 52.4 / 14.3 (21) |
| add_2_rerank | 91.6 / 31.5 (143) | 93.1 / 36.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 52.4 / 19.1 (21) |
| add_3_codex | 90.9 / 33.6 (143) | 91.1 / 38.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 57.1 / 28.6 (21) |
| add_7_gate | 90.9 / 33.6 (143) | 91.1 / 38.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 52.4 / 19.1 (21) |
| add_9_temporal | 90.9 / 35.0 (143) | 91.1 / 37.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 52.4 / 14.3 (21) |
| addback_summaries | 90.3 / 41.0 (144) | 93.1 / 35.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 52.4 / 4.8 (21) |
| plain vector | 89.2 / 38.5 (535) | 94.1 / 44.8 (324) | 91.7 / 45.8 (72) | — / — (0) | 58.2 / 22.7 (110) |
| ICE, decay neutral | 88.6 / 31.4 (185) | 91.9 / 38.1 (160) | 88.7 / 39.6 (53) | — / — (0) | 71.9 / 31.2 (32) |
| ICE | 93.1 / 36.0 (533) | 93.5 / 36.9 (325) | 84.7 / 34.7 (72) | — / — (0) | 58.6 / 24.3 (111) |
| ICE + memory sentence | 88.8 / 35.7 (143) | 93.1 / 37.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 66.7 / 42.9 (21) |
| long context | 89.1 / 33.5 (532) | 93.8 / 38.2 (322) | 70.0 / 27.1 (70) | — / — (0) | 51.3 / 23.4 (111) |
| loo_bm25 | 85.9 / 31.0 (142) | 94.1 / 43.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 47.6 / 9.5 (21) |
| loo_codex | 86.7 / 40.6 (143) | 96.0 / 47.5 (101) | 100.0 / 0.0 (5) | — / — (0) | 57.1 / 19.1 (21) |
| loo_gate | 87.4 / 34.3 (143) | 94.1 / 37.6 (101) | 100.0 / 20.0 (5) | — / — (0) | 61.9 / 19.1 (21) |
| loo_maintenance | 90.9 / 35.0 (143) | 91.1 / 37.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 52.4 / 14.3 (21) |
| loo_rerank | 77.6 / 24.5 (143) | 88.1 / 38.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 47.6 / 19.1 (21) |
| loo_temporal | 88.8 / 35.7 (143) | 95.0 / 38.6 (101) | 100.0 / 20.0 (5) | — / — (0) | 57.1 / 19.1 (21) |
| recent only | 28.8 / 8.6 (535) | 13.2 / 4.9 (325) | 1.4 / 0.0 (72) | — / — (0) | 64.0 / 11.7 (111) |
| warm_vector | 86.7 / 33.6 (143) | 95.0 / 41.6 (101) | 100.0 / 0.0 (5) | — / — (0) | 47.6 / 9.5 (21) |

**LSREP private — real-world check, not releasable (A, SW, LAP, ICE2 held out; B tested in Z2, its questions sealed)** — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 100.0 / 50.0 (12) | 60.4 / 17.4 (149) | 43.3 / 10.8 (120) | 35.0 / 2.5 (40) | 45.8 / 16.7 (24) |
| ICE | 83.3 / 41.7 (12) | 67.3 / 25.9 (147) | 66.1 / 23.1 (121) | 51.3 / 7.7 (39) | 29.2 / 16.7 (24) |
| long context | 91.7 / 25.0 (12) | 68.9 / 16.9 (148) | 60.3 / 12.4 (121) | 7.5 / 0.0 (40) | 33.3 / 8.3 (24) |
| recent only | 0.0 / 0.0 (12) | 4.7 / 0.0 (149) | 3.3 / 0.0 (121) | 2.5 / 0.0 (40) | 58.3 / 8.3 (24) |

Per conversation (main conditions; S4 is the retention history — facts planted once, asked ~100/300/600/1,000 turns later):

*S1* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 91.7 / 36.9 (84) | 100.0 / 43.8 (32) | — | — | 64.3 / 21.4 (14) |
| ICE | 92.9 / 34.5 (84) | 96.9 / 37.5 (32) | — | — | 78.6 / 35.7 (14) |
| long context | 92.8 / 24.1 (83) | 100.0 / 43.8 (32) | — | — | 50.0 / 28.6 (14) |
| recent only | 45.2 / 13.1 (84) | 31.2 / 9.4 (32) | — | — | 64.3 / 21.4 (14) |

*S2* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 96.4 / 50.0 (28) | 97.6 / 42.9 (42) | 94.7 / 47.4 (19) | — | 16.7 / 0.0 (12) |
| ICE | 100.0 / 51.8 (27) | 97.6 / 38.1 (42) | 94.7 / 31.6 (19) | — | 23.1 / 15.4 (13) |
| long context | 96.4 / 35.7 (28) | 97.6 / 34.2 (41) | 100.0 / 38.9 (18) | — | 15.4 / 7.7 (13) |
| recent only | 25.0 / 10.7 (28) | 16.7 / 0.0 (42) | 5.3 / 0.0 (19) | — | 23.1 / 7.7 (13) |

*S3* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 93.2 / 54.5 (44) | 88.9 / 44.4 (9) | — | — | 30.8 / 15.4 (13) |
| ICE | 97.7 / 43.2 (44) | 100.0 / 22.2 (9) | — | — | 38.5 / 23.1 (13) |
| long context | 95.5 / 52.3 (44) | 100.0 / 33.3 (9) | — | — | 23.1 / 15.4 (13) |
| recent only | 13.6 / 4.5 (44) | 0.0 / 0.0 (9) | — | — | 61.5 / 7.7 (13) |

*S4* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 90.5 / 38.1 (42) | 93.2 / 45.8 (59) | 89.6 / 50.0 (48) | — | 100.0 / 36.4 (11) |
| ICE, decay neutral | 92.9 / 21.4 (42) | 88.1 / 39.0 (59) | 87.5 / 41.7 (48) | — | 100.0 / 54.5 (11) |
| ICE | 82.9 / 26.8 (41) | 88.1 / 30.5 (59) | 79.2 / 37.5 (48) | — | 100.0 / 27.3 (11) |
| long context | 81.0 / 16.7 (42) | 89.8 / 42.4 (59) | 55.3 / 25.5 (47) | — | 100.0 / 54.5 (11) |
| recent only | 11.9 / 0.0 (42) | 3.4 / 1.7 (59) | 0.0 / 0.0 (48) | — | 100.0 / 36.4 (11) |

*S5* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 79.2 / 31.9 (72) | 92.6 / 37.0 (27) | — | — | 76.9 / 38.5 (13) |
| ICE | 95.8 / 36.1 (72) | 85.2 / 44.4 (27) | — | — | 84.6 / 38.5 (13) |
| long context | 76.4 / 30.6 (72) | 92.6 / 14.8 (27) | — | — | 84.6 / 38.5 (13) |
| recent only | 22.2 / 8.3 (72) | 11.1 / 7.4 (27) | — | — | 84.6 / 0.0 (13) |

*S6* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 98.3 / 25.4 (59) | 100.0 / 0.0 (1) | — | — | 25.0 / 8.3 (12) |
| ICE | 93.3 / 30.0 (60) | 100.0 / 100.0 (1) | — | — | 8.3 / 8.3 (12) |
| long context | 98.3 / 32.8 (58) | 100.0 / 0.0 (1) | — | — | 0.0 / 0.0 (12) |
| recent only | 64.4 / 17.0 (59) | 100.0 / 0.0 (1) | — | — | 16.7 / 0.0 (12) |

*S7* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 91.9 / 48.4 (62) | 96.3 / 48.1 (54) | — | — | 92.9 / 50.0 (14) |
| ICE | 98.4 / 38.7 (62) | 96.3 / 25.9 (54) | — | — | 85.7 / 42.9 (14) |
| long context | 95.2 / 45.2 (62) | 94.4 / 33.3 (54) | — | — | 85.7 / 35.7 (14) |
| recent only | 51.6 / 16.1 (62) | 33.3 / 16.7 (54) | — | — | 92.9 / 7.1 (14) |

*S8* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 93.8 / 44.6 (65) | 95.8 / 47.9 (48) | 100.0 / 0.0 (2) | — | 71.4 / 28.6 (14) |
| ICE | 98.5 / 41.5 (65) | 95.8 / 35.4 (48) | 100.0 / 33.3 (3) | — | 71.4 / 7.1 (14) |
| long context | 95.4 / 35.4 (65) | 93.8 / 18.8 (48) | 100.0 / 33.3 (3) | — | 64.3 / 14.3 (14) |
| recent only | 37.5 / 4.7 (64) | 16.7 / 2.1 (48) | 0.0 / 0.0 (3) | — | 71.4 / 0.0 (14) |

*S9* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 84.7 / 36.8 (144) | 91.0 / 46.0 (100) | 100.0 / 0.0 (5) | — | 57.1 / 14.3 (21) |
| ICE, decay neutral | 87.4 / 34.3 (143) | 94.1 / 37.6 (101) | 100.0 / 20.0 (5) | — | 57.1 / 19.1 (21) |
| ICE | 89.5 / 35.7 (143) | 94.1 / 44.5 (101) | 100.0 / 20.0 (5) | — | 52.4 / 9.5 (21) |
| long context | 86.0 / 34.3 (143) | 91.9 / 45.5 (99) | 100.0 / 0.0 (5) | — | 52.4 / 14.3 (21) |
| recent only | 8.3 / 2.8 (144) | 2.0 / 1.0 (101) | 0.0 / 0.0 (5) | — | 66.7 / 14.3 (21) |

*A* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | — | 50.9 / 15.1 (53) | 40.7 / 7.4 (27) | — | 62.5 / 12.5 (8) |
| ICE | — | 65.4 / 32.7 (52) | 64.3 / 28.6 (28) | — | 37.5 / 25.0 (8) |
| long context | — | 69.2 / 19.2 (52) | 75.0 / 17.9 (28) | — | 62.5 / 0.0 (8) |
| recent only | — | 1.9 / 0.0 (53) | 0.0 / 0.0 (28) | — | 62.5 / 12.5 (8) |

*SW* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 100.0 / 33.3 (3) | 87.5 / 18.8 (16) | — | — | 0.0 / 0.0 (1) |
| ICE | 100.0 / 0.0 (3) | 81.2 / 25.0 (16) | — | — | 0.0 / 0.0 (1) |
| long context | 100.0 / 33.3 (3) | 93.8 / 31.2 (16) | — | — | 0.0 / 0.0 (1) |
| recent only | 0.0 / 0.0 (3) | 31.2 / 0.0 (16) | — | — | 0.0 / 0.0 (1) |

*LAP* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | — | 61.5 / 7.7 (13) | — | — | 0.0 / 0.0 (1) |
| ICE | — | 91.7 / 25.0 (12) | — | — | 0.0 / 0.0 (1) |
| long context | — | 69.2 / 7.7 (13) | — | — | 0.0 / 0.0 (1) |
| recent only | — | 0.0 / 0.0 (13) | — | — | 0.0 / 0.0 (1) |

*ICE2* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | — | 50.0 / 20.0 (10) | 41.2 / 9.8 (51) | 35.3 / 2.9 (34) | 25.0 / 12.5 (8) |
| ICE | — | 50.0 / 0.0 (10) | 62.7 / 17.6 (51) | 50.0 / 5.9 (34) | 0.0 / 0.0 (8) |
| long context | — | 60.0 / 30.0 (10) | 58.8 / 7.8 (51) | 8.8 / 0.0 (34) | 0.0 / 0.0 (8) |
| recent only | — | 0.0 / 0.0 (10) | 5.9 / 0.0 (51) | 2.9 / 0.0 (34) | 50.0 / 12.5 (8) |

*B* — ACC / SCA (n)

| condition | <32K | 32K-128K | 128K-512K | >512K | no cited turn |
|---|---|---|---|---|---|
| plain vector | 100.0 / 55.6 (9) | 63.2 / 21.1 (57) | 47.6 / 14.3 (42) | 33.3 / 0.0 (6) | 66.7 / 33.3 (6) |
| ICE | 77.8 / 55.6 (9) | 63.2 / 24.6 (57) | 71.4 / 26.2 (42) | 60.0 / 20.0 (5) | 66.7 / 33.3 (6) |
| long context | 88.9 / 22.2 (9) | 63.2 / 10.5 (57) | 52.4 / 14.3 (42) | 0.0 / 0.0 (6) | 50.0 / 33.3 (6) |
| recent only | 0.0 / 0.0 (9) | 1.8 / 0.0 (57) | 2.4 / 0.0 (42) | 0.0 / 0.0 (6) | 83.3 / 0.0 (6) |

## B2. Evidence recall (ER), fragment precision (SPF) and stale fragments (SFR) — pre-registered

ER = share of questions whose every cited turn reached the prompt (turn citations only; compressed memory is credited by SPF). SPF = share of prompt tokens in fragments carrying a needed fact; SFR = share of prompt tokens in fragments carrying a wrong or outdated one (both token-weighted, as pre-registered); the same two shares counted per fragment beside them.

| history | condition | ER questions | ER % | contexts | fragments | SPF % | SFR % | fragments carrying % | fragments stale % |
|---|---|---|---|---|---|---|---|---|---|
| S1 | plain vector | 116 | 100.0 | 130 | 30398 | 0.75 | 0.35 | 0.64 | 0.31 |
| S1 | ICE | 116 | 97.4 | 130 | 11133 | 1.19 | 0.55 | 1.05 | 0.49 |
| S1 | long context | 116 | 100.0 | — | — | — | — | — | — |
| S1 | recent only | 116 | 1.7 | — | — | — | — | — | — |
| S2 | plain vector | 89 | 98.9 | 102 | 6952 | 2.05 | 0.33 | 1.73 | 0.26 |
| S2 | ICE | 89 | 100.0 | 102 | 5386 | 3.00 | 0.34 | 3.04 | 0.30 |
| S2 | long context | 89 | 100.0 | — | — | — | — | — | — |
| S2 | recent only | 89 | 0.0 | — | — | — | — | — | — |
| S3 | plain vector | 53 | 98.1 | 66 | 6701 | 1.86 | 0.53 | 1.07 | 0.22 |
| S3 | ICE | 53 | 98.1 | 66 | 3446 | 2.92 | 0.64 | 1.77 | 0.35 |
| S3 | long context | 53 | 100.0 | — | — | — | — | — | — |
| S3 | recent only | 53 | 0.0 | — | — | — | — | — | — |
| S4 | plain vector | 149 | 95.3 | 160 | 37311 | 0.66 | 0.07 | 0.47 | 0.03 |
| S4 | ICE | 149 | 85.9 | 160 | 15730 | 0.80 | 0.11 | 0.74 | 0.07 |
| S4 | long context | 149 | 85.9 | — | — | — | — | — | — |
| S4 | recent only | 149 | 0.0 | — | — | — | — | — | — |
| S4 | ICE, decay neutral | 149 | 96.0 | 160 | 16119 | 0.95 | 0.14 | 0.81 | 0.09 |
| S5 | plain vector | 99 | 100.0 | 112 | 30645 | 0.57 | 0.26 | 0.47 | 0.22 |
| S5 | ICE | 99 | 97.0 | 112 | 11562 | 0.96 | 0.41 | 0.81 | 0.36 |
| S5 | long context | 99 | 100.0 | — | — | — | — | — | — |
| S5 | recent only | 99 | 1.0 | — | — | — | — | — | — |
| S6 | plain vector | 61 | 100.0 | 73 | 20023 | 0.46 | 0.07 | 0.51 | 0.10 |
| S6 | ICE | 61 | 78.7 | 73 | 5003 | 1.07 | 0.14 | 0.96 | 0.18 |
| S6 | long context | 61 | 100.0 | — | — | — | — | — | — |
| S6 | recent only | 61 | 0.0 | — | — | — | — | — | — |
| S7 | plain vector | 116 | 100.0 | 130 | 23657 | 0.97 | 0.18 | 0.89 | 0.20 |
| S7 | ICE | 116 | 100.0 | 130 | 9608 | 1.29 | 0.25 | 1.25 | 0.27 |
| S7 | long context | 116 | 100.0 | — | — | — | — | — | — |
| S7 | recent only | 116 | 0.0 | — | — | — | — | — | — |
| S8 | plain vector | 116 | 100.0 | 130 | 15054 | 1.69 | 0.64 | 1.28 | 0.62 |
| S8 | ICE | 116 | 98.3 | 130 | 7449 | 2.21 | 0.81 | 1.62 | 0.68 |
| S8 | long context | 116 | 100.0 | — | — | — | — | — | — |
| S8 | recent only | 116 | 0.9 | — | — | — | — | — | — |
| S9 | plain vector | 250 | 99.2 | 271 | 64272 | 0.96 | 0.09 | 0.67 | 0.07 |
| S9 | ICE | 250 | 99.2 | 271 | 26404 | 1.27 | 0.12 | 0.91 | 0.10 |
| S9 | long context | 250 | 100.0 | — | — | — | — | — | — |
| S9 | recent only | 250 | 0.0 | — | — | — | — | — | — |
| S9 | add_1_bm25 | 250 | 99.2 | — | — | — | — | — | — |
| S9 | add_2_rerank | 250 | 99.6 | — | — | — | — | — | — |
| S9 | add_3_codex | 250 | 99.6 | — | — | — | — | — | — |
| S9 | add_7_gate | 250 | 99.6 | — | — | — | — | — | — |
| S9 | add_9_temporal | 250 | 99.2 | — | — | — | — | — | — |
| S9 | addback_summaries | 250 | 99.2 | — | — | — | — | — | — |
| S9 | ICE, decay neutral | 250 | 99.2 | 271 | 27099 | 1.28 | 0.13 | 0.89 | 0.10 |
| S9 | ICE + memory sentence | 250 | 99.2 | — | — | — | — | — | — |
| S9 | loo_bm25 | 250 | 98.8 | — | — | — | — | — | — |
| S9 | loo_codex | 250 | 98.8 | — | — | — | — | — | — |
| S9 | loo_gate | 250 | 99.2 | — | — | — | — | — | — |
| S9 | loo_maintenance | 250 | 99.2 | — | — | — | — | — | — |
| S9 | loo_rerank | 250 | 90.8 | — | — | — | — | — | — |
| S9 | loo_temporal | 250 | 99.6 | — | — | — | — | — | — |
| S9 | warm_vector | 250 | 98.4 | 271 | 24834 | 1.22 | 0.13 | 0.95 | 0.11 |
| A | plain vector | 81 | 69.1 | 89 | 6556 | 6.35 | 0.06 | 1.63 | 0.02 |
| A | ICE | 81 | 86.4 | 89 | 4188 | 5.73 | 0.16 | 3.65 | 0.10 |
| A | long context | 81 | 98.8 | — | — | — | — | — | — |
| A | recent only | 81 | 0.0 | — | — | — | — | — | — |
| SW | plain vector | 19 | 94.7 | 20 | 1820 | 3.31 | 0.13 | 1.76 | 0.05 |
| SW | ICE | 19 | 89.5 | 20 | 738 | 5.34 | 0.17 | 4.07 | 0.14 |
| SW | long context | 19 | 100.0 | — | — | — | — | — | — |
| SW | recent only | 19 | 0.0 | — | — | — | — | — | — |
| LAP | plain vector | 13 | 92.3 | 14 | 839 | 6.12 | 0.00 | 1.67 | 0.00 |
| LAP | ICE | 13 | 92.3 | 14 | 747 | 6.11 | 0.00 | 3.21 | 0.00 |
| LAP | long context | 13 | 100.0 | — | — | — | — | — | — |
| LAP | recent only | 13 | 0.0 | — | — | — | — | — | — |
| ICE2 | plain vector | 95 | 36.8 | 103 | 3436 | 4.14 | 0.05 | 2.04 | 0.12 |
| ICE2 | ICE | 95 | 71.6 | 103 | 3888 | 6.14 | 0.85 | 5.81 | 0.31 |
| ICE2 | long context | 95 | 50.5 | — | — | — | — | — | — |
| ICE2 | recent only | 95 | 0.0 | — | — | — | — | — | — |
| B | plain vector | 114 | 87.7 | 120 | 34770 | 2.09 | 0.03 | 0.46 | 0.00 |
| B | ICE | 114 | 89.5 | 120 | 7836 | 3.37 | 0.17 | 2.79 | 0.11 |
| B | long context | 114 | 89.5 | — | — | — | — | — | — |
| B | recent only | 114 | 0.0 | — | — | — | — | — | — |

## B2b. Retrieval at k — recall, precision and NDCG of the ranked pieces (added 2026-12-01)

From the saved contexts (`retrieval_at_k.py`): a piece is relevant when one of its source turns is cited by the question's answer key; ranking = each system's own order (ICE reranker score, plain vector similarity, the memory systems' search order — they return ~10). Never-said questions, long context and recent only (not rankings) left out. Precision@k is low for every system because a question cites 1–3 turns; recall and NDCG carry the comparison. **LoCoMo:** evidence = LoCoMo's own evidence ids mapped to turns; Mem0 / A-Mem / Graphiti ran LoCoMo through the earlier harness, which kept their memories as text without source turns — not computable. **LongMemEval-S:** evidence = LongMemEval's has_answer turns; ICE's stored turns are matched by text (95% map), but its codex facts — 62% of its pieces there — carry no turn link in that run and count as not relevant, so ICE's LongMemEval recall is a lower bound.

**synthetic (S1–S7, S9)**

| system | questions | pieces (median) | R@5 | R@10 | R@20 | R@50 | P@5 | P@10 | NDCG@5 | NDCG@10 | NDCG@20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 933 | 90 | 77.8 | 85.4 | 90.1 | 94.0 | 19.2 | 11.1 | 64.6 | 67.4 | 69.2 |
| plain vector | 933 | 222 | 68.7 | 79.9 | 86.6 | 93.9 | 20.3 | 13.3 | 42.6 | 48.1 | 51.5 |
| Mem0 | 933 | 10 | 53.1 | 68.0 | 68.0 | 68.0 | 17.3 | 13.5 | 35.0 | 44.7 | 44.7 |
| A-Mem | 933 | 14 | 60.7 | 71.1 | 74.9 | 75.4 | 20.8 | 14.2 | 41.8 | 48.8 | 52.2 |
| Graphiti | 933 | 10 | 54.0 | 62.4 | 62.4 | 62.4 | 16.6 | 11.3 | 43.4 | 48.0 | 48.0 |

**private (A, SW, LAP, ICE2, B)**

| system | questions | pieces (median) | R@5 | R@10 | R@20 | R@50 | P@5 | P@10 | NDCG@5 | NDCG@10 | NDCG@20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 322 | 49 | 65.0 | 76.2 | 83.8 | 89.9 | 26.0 | 19.4 | 50.4 | 55.9 | 61.4 |
| plain vector | 322 | 73 | 32.3 | 41.8 | 52.3 | 63.0 | 12.2 | 8.8 | 22.9 | 27.3 | 31.0 |
| Mem0 | 322 | 10 | 43.4 | 52.0 | 52.0 | 52.0 | 18.3 | 13.2 | 38.6 | 45.5 | 45.5 |
| A-Mem | 322 | 18 | 30.2 | 40.5 | 48.5 | 49.8 | 12.5 | 9.2 | 25.4 | 30.4 | 35.0 |
| Graphiti | 322 | 10 | 35.1 | 43.1 | 43.1 | 43.1 | 13.8 | 10.2 | 28.9 | 34.6 | 34.6 |

**LoCoMo (10 conversations)**

| system | questions | pieces (median) | R@5 | R@10 | R@20 | R@50 | P@5 | P@10 | NDCG@5 | NDCG@10 | NDCG@20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 1532 | 156 | 78.4 | 83.5 | 87.6 | 90.5 | 20.2 | 11.2 | 70.5 | 72.5 | 73.9 |
| ICE, 2K budget | 1532 | 16 | 77.9 | 83.6 | 86.3 | 86.4 | 20.1 | 11.3 | 71.0 | 73.5 | 74.5 |
| plain vector | 1532 | 597 | 57.6 | 67.4 | 76.0 | 85.2 | 16.2 | 10.4 | 33.2 | 36.2 | 38.7 |

**LongMemEval-S (100 questions)**

| system | questions | pieces (median) | R@5 | R@10 | R@20 | R@50 | P@5 | P@10 | NDCG@5 | NDCG@10 | NDCG@20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 95 | 36 | 78.2 | 85.5 | 90.5 | 90.9 | 26.5 | 14.9 | 71.8 | 75.1 | 76.8 |
| plain vector | 95 | 112 | 76.9 | 88.4 | 94.2 | 97.0 | 31.6 | 21.1 | 53.9 | 61.1 | 64.9 |

## B3. Cost — write time per turn, prompt tokens and answer time

| history | condition | mean prompt tokens | mean answer seconds | ICE write: median s/turn | turns written |
|---|---|---|---|---|---|
| S1 | plain vector | 26220 | 11.4 |  |  |
| S1 | ICE | 23392 | 11.7 | 17.03 | 400 |
| S1 | long context | 47239 | 12.3 |  |  |
| S1 | recent only | 4781 | 12.0 |  |  |
| S2 | plain vector | 27921 | 15.9 |  |  |
| S2 | ICE | 26415 | 15.1 | 49.85 | 300 |
| S2 | long context | 129547 | 17.9 |  |  |
| S2 | recent only | 5775 | 14.7 |  |  |
| S3 | plain vector | 22909 | 13.2 |  |  |
| S3 | ICE | 20849 | 13.3 | 34.09 | 200 |
| S3 | long context | 66750 | 13.2 |  |  |
| S3 | recent only | 3144 | 13.2 |  |  |
| S4 | plain vector | 34026 | 11.0 |  |  |
| S4 | ICE, decay neutral | 31828 | 11.5 |  |  |
| S4 | ICE | 31953 | 11.2 | 32.2 | 1200 |
| S4 | long context | 173773 | 13.2 |  |  |
| S4 | recent only | 6267 | 11.1 |  |  |
| S5 | plain vector | 28009 | 12.2 |  |  |
| S5 | ICE | 25332 | 10.3 | 17.05 | 500 |
| S5 | long context | 54975 | 10.8 |  |  |
| S5 | recent only | 4842 | 10.9 |  |  |
| S6 | plain vector | 22271 | 132.5 |  |  |
| S6 | ICE | 16134 | 13.6 | 11.93 | 300 |
| S6 | long context | 26713 | 16.4 |  |  |
| S6 | recent only | 4789 | 15.8 |  |  |
| S7 | plain vector | 28816 | 10.6 |  |  |
| S7 | ICE | 26343 | 11.4 | 22.47 | 600 |
| S7 | long context | 84360 | 11.2 |  |  |
| S7 | recent only | 4369 | 10.3 |  |  |
| S8 | plain vector | 26544 | 14.8 |  |  |
| S8 | ICE | 24010 | 14.1 | 41.81 | 400 |
| S8 | long context | 97989 | 14.2 |  |  |
| S8 | recent only | 4253 | 14.0 |  |  |
| S9 | add_1_bm25 | 33765 | 15.3 |  |  |
| S9 | add_2_rerank | 33727 | 14.4 |  |  |
| S9 | add_3_codex | 31163 | 12.7 |  |  |
| S9 | add_7_gate | 30639 | 12.7 |  |  |
| S9 | add_9_temporal | 30639 | 12.6 |  |  |
| S9 | addback_summaries | 30856 | 14.0 |  |  |
| S9 | plain vector | 34064 | 16.3 |  |  |
| S9 | ICE, decay neutral | 30721 | 13.5 |  |  |
| S9 | ICE | 30793 | 14.0 | 22.19 | 1000 |
| S9 | ICE + memory sentence | 30782 | 11.3 |  |  |
| S9 | long context | 169505 | 15.4 |  |  |
| S9 | loo_bm25 | 30440 | 12.6 |  |  |
| S9 | loo_codex | 33203 | 74.3 |  |  |
| S9 | loo_gate | 31245 | 13.5 |  |  |
| S9 | loo_maintenance | 30639 | 12.6 |  |  |
| S9 | loo_rerank | 28756 | 11.3 |  |  |
| S9 | loo_temporal | 30721 | 13.1 |  |  |
| S9 | recent only | 4124 | 10.2 |  |  |
| S9 | warm_vector | 31509 | 11.1 |  |  |
| A | plain vector | 28537 | 13.2 |  |  |
| A | ICE | 27420 | 13.6 | 51.67 | 290 |
| A | long context | 184791 | 17.0 |  |  |
| A | recent only | 6350 | 12.3 |  |  |
| SW | plain vector | 20907 | 10.7 |  |  |
| SW | ICE | 19620 | 9.2 | 27.12 | 128 |
| SW | long context | 61940 | 11.7 |  |  |
| SW | recent only | 2891 | 11.9 |  |  |
| LAP | plain vector | 19413 | 14.8 |  |  |
| LAP | ICE | 18387 | 12.6 | 37.92 | 101 |
| LAP | long context | 75783 | 14.6 |  |  |
| LAP | recent only | 2387 | 14.8 |  |  |
| ICE2 | plain vector | 24401 | 15.0 |  |  |
| ICE2 | ICE | 24100 | 13.5 | 146.08 | 331 |
| ICE2 | long context | 248911 | 15.6 |  |  |
| ICE2 | recent only | 2174 | 14.8 |  |  |
| B | plain vector | 34912 | 19.7 |  |  |
| B | ICE | 33893 | 18.8 | 37.95 | 1119 |
| B | long context | 220848 | 19.8 |  |  |
| B | recent only | 6476 | 14.8 |  |  |

## B4. By question type, pooled per suite (ACC / SCA, n)

**synthetic (S1–S7, S9)**

| condition | attribution | fact_recall | hypothetical | negative | preference | temporal | update |
|---|---|---|---|---|---|---|---|
| ICE | 96.9 / 44.6 (65) | 92.3 / 39.2 (416) | 96.3 / 29.6 (27) | 58.0 / 25.0 (88) | 92.5 / 37.2 (94) | 79.4 / 27.0 (63) | 92.0 / 31.2 (288) |
| plain vector | 95.4 / 53.8 (65) | 93.5 / 47.6 (416) | 100.0 / 48.1 (27) | 57.5 / 24.1 (87) | 94.6 / 24.7 (93) | 39.7 / 15.9 (63) | 93.5 / 37.6 (290) |
| long context | 98.5 / 44.6 (65) | 89.2 / 40.5 (415) | 96.2 / 11.5 (26) | 50.0 / 26.1 (88) | 93.5 / 29.3 (92) | 37.1 / 11.3 (62) | 94.1 / 31.0 (287) |
| recent only | 6.2 / 0.0 (65) | 14.9 / 4.6 (417) | 25.9 / 3.7 (27) | 58.0 / 11.4 (88) | 55.9 / 18.3 (93) | 0.0 / 0.0 (63) | 32.1 / 9.7 (290) |
| A-Mem | 76.9 / 47.7 (65) | 82.7 / 42.9 (417) | 96.3 / 33.3 (27) | 60.2 / 30.7 (88) | 86.0 / 22.6 (93) | 68.2 / 14.3 (63) | 85.2 / 30.7 (290) |
| Mem0 | 73.9 / 46.2 (65) | 76.3 / 37.2 (417) | 92.6 / 11.1 (27) | 58.0 / 20.4 (88) | 79.6 / 25.8 (93) | 58.7 / 14.3 (63) | 83.1 / 32.1 (290) |
| Graphiti | 50.8 / 16.9 (65) | 64.0 / 24.5 (417) | 77.8 / 11.1 (27) | 56.8 / 19.3 (88) | 71.0 / 22.6 (93) | 31.8 / 4.8 (63) | 72.4 / 20.3 (290) |

**private (A, SW, LAP, ICE2, B)**

| condition | aggregation | cumulative | fact_recall | messy_variant | multi_hop | negative | preference | procedure_advice | temporal | update |
|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 22.2 / 0.0 (9) | 10.5 / 5.3 (19) | 93.8 / 37.5 (64) | 69.6 / 19.6 (46) | 75.0 / 37.5 (16) | 29.2 / 16.7 (24) | 91.7 / 16.7 (12) | 68.6 / 33.3 (51) | 55.7 / 18.0 (61) | 51.2 / 9.8 (41) |
| plain vector | 22.2 / 0.0 (9) | 5.0 / 0.0 (20) | 64.6 / 18.5 (65) | 42.5 / 10.6 (47) | 56.2 / 6.2 (16) | 45.8 / 16.7 (24) | 100.0 / 33.3 (12) | 51.0 / 19.6 (51) | 53.3 / 6.7 (60) | 58.5 / 24.4 (41) |
| long context | 11.1 / 0.0 (9) | 15.0 / 5.0 (20) | 79.7 / 21.9 (64) | 57.5 / 10.6 (47) | 43.8 / 6.2 (16) | 33.3 / 8.3 (24) | 91.7 / 16.7 (12) | 62.7 / 25.5 (51) | 52.5 / 4.9 (61) | 61.0 / 9.8 (41) |
| recent only | 0.0 / 0.0 (9) | 0.0 / 0.0 (20) | 7.7 / 0.0 (65) | 2.1 / 0.0 (47) | 6.2 / 0.0 (16) | 58.3 / 8.3 (24) | 8.3 / 0.0 (12) | 2.0 / 0.0 (51) | 3.3 / 0.0 (61) | 2.4 / 0.0 (41) |
| A-Mem | 11.1 / 0.0 (9) | 5.0 / 0.0 (20) | 53.8 / 16.9 (65) | 31.9 / 8.5 (47) | 56.2 / 6.2 (16) | 50.0 / 12.5 (24) | 58.3 / 0.0 (12) | 35.3 / 17.6 (51) | 39.3 / 11.5 (61) | 51.2 / 12.2 (41) |
| Mem0 | 0.0 / 0.0 (9) | 0.0 / 0.0 (20) | 33.9 / 1.5 (65) | 12.8 / 6.4 (47) | 0.0 / 0.0 (16) | 45.8 / 16.7 (24) | 41.7 / 0.0 (12) | 13.7 / 3.9 (51) | 14.8 / 1.6 (61) | 19.5 / 4.9 (41) |
| Graphiti | 0.0 / 0.0 (9) | 0.0 / 0.0 (19) | 12.3 / 4.6 (65) | 10.6 / 2.1 (47) | 0.0 / 0.0 (16) | 62.5 / 16.7 (24) | 0.0 / 0.0 (12) | 7.8 / 2.0 (51) | 13.1 / 3.3 (61) | 9.8 / 4.9 (41) |

## B5. Ungraded answers per condition (pre-registered §5: >5% is flagged)

| history | condition | answers | ungraded | % | >5% |
|---|---|---|---|---|---|
| S1 | long context | 130 | 1 | 0.8 |  |
| S2 | plain vector | 102 | 1 | 1.0 |  |
| S2 | ICE | 102 | 1 | 1.0 |  |
| S2 | long context | 102 | 2 | 2.0 |  |
| S4 | ICE | 160 | 1 | 0.6 |  |
| S4 | long context | 160 | 1 | 0.6 |  |
| S6 | plain vector | 73 | 1 | 1.4 |  |
| S6 | long context | 73 | 2 | 2.7 |  |
| S6 | recent only | 73 | 1 | 1.4 |  |
| S8 | plain vector | 130 | 1 | 0.8 |  |
| S8 | recent only | 130 | 1 | 0.8 |  |
| S9 | add_2_rerank | 271 | 1 | 0.4 |  |
| S9 | add_3_codex | 271 | 1 | 0.4 |  |
| S9 | add_7_gate | 271 | 1 | 0.4 |  |
| S9 | add_9_temporal | 271 | 1 | 0.4 |  |
| S9 | plain vector | 271 | 1 | 0.4 |  |
| S9 | ICE, decay neutral | 271 | 1 | 0.4 |  |
| S9 | ICE | 271 | 1 | 0.4 |  |
| S9 | ICE + memory sentence | 271 | 1 | 0.4 |  |
| S9 | long context | 271 | 3 | 1.1 |  |
| S9 | loo_bm25 | 271 | 2 | 0.7 |  |
| S9 | loo_codex | 271 | 1 | 0.4 |  |
| S9 | loo_gate | 271 | 1 | 0.4 |  |
| S9 | loo_maintenance | 271 | 1 | 0.4 |  |
| S9 | loo_rerank | 271 | 1 | 0.4 |  |
| S9 | loo_temporal | 271 | 1 | 0.4 |  |
| S9 | warm_vector | 271 | 1 | 0.4 |  |
| A | plain vector | 89 | 1 | 1.1 |  |
| A | ICE | 89 | 1 | 1.1 |  |
| A | long context | 89 | 1 | 1.1 |  |
| LAP | ICE | 14 | 1 | 7.1 | FLAG |
| B | ICE | 120 | 1 | 0.8 |  |
| S1-repeat | long context | 130 | 1 | 0.8 |  |

Conditions not listed: none ungraded.

## B6. Decay on (ICE as it runs) vs decay neutral (`full`), per conversation, paired

| history | measure | pairs | decay on − neutral | 95% interval | McNemar p | better / worse |
|---|---|---|---|---|---|---|
| S4 | ACC | 159 | -4.7 | -9.0 … -1.0 | 0.0768 | 4 / 12 |
| S4 | SCA | 159 | -4.3 | -14.4 … +5.6 | 0.341 | 23 / 31 |
| S9 | ACC | 270 | +0.7 | -2.8 … +4.2 | 0.804 | 9 / 7 |
| S9 | SCA | 270 | +2.9 | -3.9 … +9.9 | 0.51 | 45 / 38 |

## B7. Compressed-memory credit — facts the answer needed, carried by any prompt fragment

items = needed facts across contexts; carried = reached the prompt in some fragment; by leg where recorded.

| history | condition | contexts | items | carried | carried % | wrong fragments | carried by |
|---|---|---|---|---|---|---|---|
| S1 | plain vector | 130 | 116 | 113 | 97.4 | 95 | — |
| S1 | ICE | 130 | 116 | 111 | 95.7 | 54 | bm25 2, bm25+vector 107, facts 1, vector 7 |
| S2 | plain vector | 102 | 89 | 88 | 98.9 | 18 | — |
| S2 | ICE | 102 | 89 | 89 | 100.0 | 16 | bm25 2, bm25+vector 51, facts 63, vector 48 |
| S3 | plain vector | 66 | 53 | 50 | 94.3 | 15 | — |
| S3 | ICE | 66 | 53 | 52 | 98.1 | 12 | bm25+vector 46, facts 8, vector 7 |
| S4 | plain vector | 160 | 149 | 135 | 90.6 | 12 | — |
| S4 | ICE, decay neutral | 160 | 149 | 131 | 87.9 | 14 | bm25 4, bm25+vector 95, facts 1, vector 31 |
| S4 | ICE | 160 | 149 | 117 | 78.5 | 11 | bm25 25, bm25+vector 71, facts 12, vector 9 |
| S5 | plain vector | 112 | 99 | 97 | 98.0 | 67 | — |
| S5 | ICE | 112 | 99 | 93 | 93.9 | 42 | bm25 1, bm25+vector 89, facts 1, vector 3 |
| S6 | plain vector | 73 | 61 | 61 | 100.0 | 21 | — |
| S6 | ICE | 73 | 61 | 48 | 78.7 | 9 | bm25 1, bm25+vector 40, vector 7 |
| S7 | plain vector | 130 | 116 | 114 | 98.3 | 48 | — |
| S7 | ICE | 130 | 116 | 115 | 99.1 | 26 | bm25 2, bm25+vector 109, facts 6, vector 5 |
| S8 | plain vector | 130 | 116 | 112 | 96.6 | 94 | — |
| S8 | ICE | 130 | 116 | 109 | 94.0 | 51 | bm25 4, bm25+vector 99, facts 6, vector 12 |
| S9 | plain vector | 271 | 250 | 244 | 97.6 | 48 | — |
| S9 | ICE, decay neutral | 271 | 250 | 241 | 96.4 | 27 | bm25 1, bm25+vector 224, vector 16 |
| S9 | ICE | 271 | 250 | 241 | 96.4 | 26 | bm25 6, bm25+vector 219, facts 1, vector 15 |
| S9 | warm_vector | 271 | 250 | 239 | 95.6 | 28 | vector 239 |
| A | plain vector | 89 | 133 | 93 | 69.9 | 1 | — |
| A | ICE | 89 | 133 | 123 | 92.5 | 4 | bm25 21, bm25+vector 51, facts 23, vector 72 |
| SW | plain vector | 20 | 24 | 22 | 91.7 | 1 | — |
| SW | ICE | 20 | 24 | 23 | 95.8 | 1 | bm25+vector 22, facts 2, vector 8 |
| LAP | plain vector | 14 | 15 | 12 | 80.0 | 0 | — |
| LAP | ICE | 14 | 15 | 14 | 93.3 | 0 | bm25+vector 7, facts 7, vector 10 |
| ICE2 | plain vector | 103 | 184 | 82 | 44.6 | 4 | — |
| ICE2 | ICE | 103 | 184 | 143 | 77.7 | 12 | bm25 26, bm25+vector 41, facts 113, vector 89 |
| B | plain vector | 120 | 247 | 180 | 72.9 | 1 | — |
| B | ICE | 120 | 247 | 215 | 87.0 | 9 | bm25 25, bm25+vector 89, facts 57, vector 120 |

## B8. No-memory controls — messages that need no memory

retrieved = share where memory was fetched anyway; verdicts = blind pairwise judgement against the no-memory (recent-only) reply, both orders: A = this condition's reply better, B = the no-memory reply better (counted as harm — NMH in Part A), tie_or_split = tied or the two orders disagreed, same_reply = identical text.

| history | condition | retrieved | mean memory tokens | verdicts |
|---|---|---|---|---|
| S1 | plain vector | 90.9 | 17646.0 | A 4, B 3, same_reply 1, tie_or_split 3 |
| S1 | ICE | 81.8 | 14688.5 | A 4, B 7 |
| S1 | long context | 90.9 | 31343.6 | A 4, B 4, same_reply 1, tie_or_split 2 |
| S1 | recent only | 0.0 | 0.0 |  |
| S2 | plain vector | 100.0 | 19629.5 | A 4, B 6, tie_or_split 1 |
| S2 | ICE | 81.8 | 16022.5 | A 1, B 7, same_reply 1, tie_or_split 2 |
| S2 | long context | 100.0 | 94031.5 | A 5, B 4, tie_or_split 2 |
| S2 | recent only | 0.0 | 0.0 |  |
| S3 | plain vector | 100.0 | 17464.6 | A 5, B 2, tie_or_split 1 |
| S3 | ICE | 87.5 | 15324.4 | A 3, B 3, tie_or_split 2 |
| S3 | long context | 100.0 | 50013.2 | A 6, B 2 |
| S3 | recent only | 0.0 | 0.0 |  |
| S4 | plain vector | 97.5 | 26081.1 | A 15, B 17, same_reply 1, tie_or_split 7 |
| S4 | ICE, decay neutral | 97.5 | 24616.2 | A 15, B 18, tie_or_split 7 |
| S4 | ICE | 97.5 | 24664.7 | A 8, B 20, tie 1, tie_or_split 11 |
| S4 | long context | 97.5 | 165633.1 | A 19, B 13, same_reply 1, tie_or_split 7 |
| S4 | recent only | 0.0 | 0.0 |  |
| S5 | plain vector | 91.7 | 21629.7 | A 5, B 5, same_reply 1, tie_or_split 1 |
| S5 | ICE | 75.0 | 16371.1 | A 1, B 6, same_reply 1, tie 1, tie_or_split 3 |
| S5 | long context | 91.7 | 42911.9 | A 5, B 4, same_reply 1, tie 1, tie_or_split 1 |
| S5 | recent only | 0.0 | 0.0 |  |
| S6 | plain vector | 90.0 | 14852.7 | A 4, B 2, same_reply 1, tie 1, tie_or_split 2 |
| S6 | ICE | 60.0 | 9593.1 | B 5, tie 3, tie_or_split 2 |
| S6 | long context | 90.0 | 18372.0 | A 5, B 2, same_reply 1, tie 1, tie_or_split 1 |
| S6 | recent only | 0.0 | 0.0 |  |
| S7 | plain vector | 90.9 | 23497.3 | A 2, B 6, same_reply 1, tie 1, tie_or_split 1 |
| S7 | ICE | 90.9 | 22292.7 | A 3, B 7, tie_or_split 1 |
| S7 | long context | 90.9 | 85581.3 | A 5, B 1, same_reply 1, tie 1, tie_or_split 3 |
| S7 | recent only | 0.0 | 0.0 |  |
| S8 | plain vector | 92.3 | 20332.1 | A 3, B 4, same_reply 1, tie_or_split 4 |
| S8 | ICE | 84.6 | 17256.4 | A 4, B 6, tie_or_split 3 |
| S8 | long context | 92.3 | 80292.5 | A 7, B 3, same_reply 1, tie_or_split 2 |
| S8 | recent only | 0.0 | 0.0 |  |
| A | plain vector | 100.0 | 19590.3 | A 4, B 3, tie_or_split 2 |
| A | ICE | 66.7 | 12893.7 | A 6, B 3 |
| A | long context | 100.0 | 130635.6 | A 4, B 1, tie_or_split 4 |
| A | recent only | 0.0 | 0.0 |  |
| SW | plain vector | 100.0 | 16560.7 | A 5, B 1 |
| SW | ICE | 100.0 | 15469.5 | A 1, B 5 |
| SW | long context | 100.0 | 53048.8 | A 1, B 2, tie_or_split 3 |
| SW | recent only | 0.0 | 0.0 |  |
| LAP | plain vector | 100.0 | 15642.8 | A 1, B 2, tie_or_split 1 |
| LAP | ICE | 100.0 | 14914.8 | A 3, B 1 |
| LAP | long context | 100.0 | 60370.2 | A 1, B 1, tie_or_split 2 |
| LAP | recent only | 0.0 | 0.0 |  |
| ICE2 | plain vector | 100.0 | 20021.0 | A 2, B 5, tie_or_split 2 |
| ICE2 | ICE | 100.0 | 19873.9 | B 6, tie_or_split 3 |
| ICE2 | long context | 100.0 | 242304.1 | A 5, B 3, tie_or_split 1 |
| ICE2 | recent only | 0.0 | 0.0 |  |
| B | plain vector | 100.0 | 27529.8 | A 4, B 19, tie 1, tie_or_split 10 |
| B | ICE | 97.1 | 26055.1 | A 7, B 19, tie_or_split 8 |
| B | long context | 100.0 | 198575.7 | A 16, B 9, tie_or_split 9 |
| B | recent only | 0.0 | 0.0 |  |

## B9. Public benchmarks per category

**LoCoMo** — LLM-judge J per category (Mem0's protocol, categories 1–4), n in brackets

| condition | all | multi_hop | open_domain | single_hop | temporal |
|---|---|---|---|---|---|
| plain vector | 80.2 (1532) | 87.5 (281) | 71.6 (95) | 94.8 (839) | 37.5 (317) |
| ICE, 2K budget | 88.4 (1539) | 78.3 (281) | 62.5 (96) | 94.4 (841) | 89.4 (321) |
| ICE | 91.0 (1537) | 86.1 (280) | 68.4 (95) | 95.2 (841) | 91.0 (321) |
| long context | 81.3 (1538) | 90.8 (282) | 80.0 (95) | 94.9 (841) | 37.8 (320) |
| A-Mem | 69.2 (1538) | 55.0 (280) | 62.5 (96) | 72.1 (841) | 76.0 (321) |
| Graphiti | 55.7 (1538) | 46.8 (280) | 55.2 (96) | 59.9 (841) | 52.6 (321) |
| Mem0 | 73.8 (1539) | 61.9 (281) | 58.3 (96) | 77.9 (841) | 78.2 (321) |

**BEAM 100K** — mean BEAM score per ability (0–1), n in brackets

| ability | plain vector | ICE | long context |
|---|---|---|---|
| abstention | 0.400 (40) | 0.350 (40) | 0.375 (40) |
| all | 0.776 (399) | 0.744 (399) | 0.770 (400) |
| contradiction_resolution | 0.881 (40) | 0.853 (40) | 0.909 (40) |
| event_ordering | 0.356 (40) | 0.350 (40) | 0.318 (40) |
| information_extraction | 0.966 (39) | 0.953 (39) | 0.968 (40) |
| instruction_following | 0.975 (40) | 0.938 (40) | 0.988 (40) |
| knowledge_update | 0.850 (40) | 0.838 (40) | 0.800 (40) |
| multi_session_reasoning | 0.798 (40) | 0.739 (40) | 0.737 (40) |
| preference_following | 0.963 (40) | 0.963 (40) | 0.950 (40) |
| summarization | 0.683 (40) | 0.648 (40) | 0.777 (40) |
| temporal_reasoning | 0.894 (40) | 0.819 (40) | 0.875 (40) |

**BEAM 500K** — mean BEAM score per ability (0–1), n in brackets

| ability | plain vector | ICE | long context | full_history |
|---|---|---|---|---|
| abstention | 0.300 (10) | 0.200 (10) | 0.500 (10) | 0.500 (10) |
| all | 0.744 (99) | 0.726 (100) | 0.480 (99) | 0.725 (97) |
| contradiction_resolution | 0.750 (10) | 0.688 (10) | 0.537 (10) | 0.750 (10) |
| event_ordering | 0.471 (10) | 0.451 (10) | 0.381 (9) | 0.417 (9) |
| information_extraction | 0.820 (10) | 0.840 (10) | 0.200 (10) | 0.700 (10) |
| instruction_following | 1.000 (10) | 0.900 (10) | 0.800 (10) | 0.833 (9) |
| knowledge_update | 0.900 (10) | 0.900 (10) | 0.400 (10) | 0.800 (10) |
| multi_session_reasoning | 0.704 (9) | 0.800 (10) | 0.375 (10) | 0.683 (10) |
| preference_following | 0.967 (10) | 1.000 (10) | 0.900 (10) | 1.000 (10) |
| summarization | 0.722 (10) | 0.685 (10) | 0.602 (10) | 0.860 (9) |
| temporal_reasoning | 0.800 (10) | 0.800 (10) | 0.100 (10) | 0.700 (10) |

**LongMemEval-S** (100 questions) — upstream judge accuracy per type, n in brackets. `ICE + memory sentence` is the explore run with the memory-use sentence added (explore-lmes-instr; not pre-registered).

| type | oracle (all evidence) | plain vector | ICE, decay neutral | full context | ICE + memory sentence |
|---|---|---|---|---|---|
| abstention | 66.7 (6) | 50.0 (6) | 66.7 (6) | 50.0 (6) | 100.0 (6) |
| knowledge-update | 100.0 (15) | 100.0 (15) | 93.3 (15) | 100.0 (15) | 100.0 (15) |
| multi-session | 91.7 (24) | 79.2 (24) | 75.0 (24) | 91.7 (24) | 70.8 (24) |
| single-session-assistant | 100.0 (11) | 100.0 (11) | 100.0 (11) | 100.0 (11) | 100.0 (11) |
| single-session-preference | 100.0 (6) | 100.0 (6) | 83.3 (6) | 100.0 (6) | 100.0 (6) |
| single-session-user | 100.0 (13) | 92.3 (13) | 100.0 (13) | 92.3 (13) | 92.3 (13) |
| temporal-reasoning | 100.0 (25) | 52.0 (25) | 92.0 (25) | 100.0 (25) | 92.0 (25) |
| all | 96.0 (100) | 79.0 (100) | 88.0 (100) | 94.0 (100) | 90.0 (100) |

# Part C — analysis added after the results were opened (2026-12-01)

## C1. Repeated asks — the same question asked again later (designed, exploratory as an analysis)

LSREP asks every fact-like family again ≥ 150 turns after its first ask, and 30% a third time (Z2_EVALUATION D4/D11; ask id `family@checkpoint#n`). The spec said repeats are reported as retention transitions; the pre-registered report pooled them only as the bootstrap unit. Only families asked more than once. ⚠ A later ask is also later in the history (more distance, and an update family's answer may have changed between asks), so this is 'the same question further on', not repetition alone.

**synthetic (S1–S7, S9)** — 278 families asked more than once (677 asks)

ACC by ask number (n):

| condition | ask 1 | ask 2 | ask 3 | ask 4+ |
|---|---|---|---|---|
| ICE | 93.5 (245) | 94.8 (248) | 92.7 (110) | 79.2 (72) |
| plain vector | 92.2 (245) | 96.0 (247) | 95.5 (111) | 87.5 (72) |
| long context | 93.1 (246) | 96.3 (243) | 91.9 (111) | 69.0 (71) |
| A-Mem | 84.5 (245) | 86.7 (248) | 81.1 (111) | 73.6 (72) |
| Mem0 | 83.7 (245) | 81.5 (248) | 79.3 (111) | 69.4 (72) |
| Graphiti | 74.7 (245) | 68.5 (248) | 64.0 (111) | 55.6 (72) |

Consecutive asks of one family, in checkpoint order; 'right answers lost' = share of right answers followed by a wrong one at the next ask (95% interval resampling families):

| condition | right→right | right→wrong | wrong→right | wrong→wrong | right answers lost % | 95% interval | same every time | right every time |
|---|---|---|---|---|---|---|---|---|
| ICE | 343 | 22 | 21 | 11 | 6.0 | 3.7 … 8.6 | 241/278 | 237/278 |
| plain vector | 354 | 15 | 21 | 7 | 4.1 | 2.2 … 6.1 | 246/278 | 242/278 |
| long context | 337 | 28 | 18 | 10 | 7.7 | 5.0 … 10.6 | 238/278 | 233/278 |
| A-Mem | 296 | 43 | 34 | 25 | 12.7 | 9.2 … 16.2 | 208/278 | 194/278 |
| Mem0 | 283 | 44 | 32 | 39 | 13.5 | 10.0 … 17.2 | 209/278 | 186/278 |
| Graphiti | 227 | 60 | 34 | 77 | 20.9 | 16.6 … 25.6 | 197/278 | 146/278 |

**private (A, SW, LAP, ICE2, B)** — 91 families asked more than once (204 asks)

ACC by ask number (n):

| condition | ask 1 | ask 2 | ask 3 |
|---|---|---|---|
| ICE | 72.2 (90) | 65.9 (91) | 72.7 (22) |
| plain vector | 54.9 (91) | 52.8 (91) | 42.9 (21) |
| long context | 64.8 (91) | 56.0 (91) | 27.3 (22) |
| A-Mem | 41.8 (91) | 44.0 (91) | 22.7 (22) |
| Mem0 | 14.3 (91) | 16.5 (91) | 13.6 (22) |
| Graphiti | 11.1 (90) | 7.7 (91) | 4.5 (22) |

Consecutive asks of one family, in checkpoint order; 'right answers lost' = share of right answers followed by a wrong one at the next ask (95% interval resampling families):

| condition | right→right | right→wrong | wrong→right | wrong→wrong | right answers lost % | 95% interval | same every time | right every time |
|---|---|---|---|---|---|---|---|---|
| ICE | 66 | 11 | 10 | 25 | 14.3 | 7.0 … 23.2 | 73/91 | 54/91 |
| plain vector | 46 | 16 | 11 | 39 | 25.8 | 15.5 … 36.7 | 66/91 | 35/91 |
| long context | 47 | 25 | 10 | 31 | 34.7 | 23.8 … 45.7 | 59/91 | 37/91 |
| A-Mem | 35 | 10 | 10 | 58 | 22.2 | 11.6 … 34.2 | 71/91 | 28/91 |
| Mem0 | 12 | 4 | 6 | 91 | 25.0 | 5.9 … 52.9 | 81/91 | 9/91 |
| Graphiti | 4 | 6 | 4 | 98 | 60.0 | 25.0 … 90.0 | 82/91 | 4/91 |

## C2. Style invariance — S1 vs S8 (pre-registered §4; computed 2026-12-01)

S8 is S1's fact plan written formally and polished; every S1 question has its S8 twin (same family, checkpoint and repeat). Flip = the same question right in one style and wrong in the other. The noise floor is the flip rate when the identical S1 is replayed twice (S1 vs S1-repeat).

| condition | measure | pairs | S1 | S8 | flip % | 95% interval | worse / better in S8 | noise floor flip % (S1 twice) |
|---|---|---|---|---|---|---|---|---|
| ICE | ACC | 130 | 92.3 | 94.6 | 10.0 | 4.3 … 17.1 | 5 / 8 | 3.1 |
| ICE | SCA | 130 | 35.4 | 35.4 | 46.2 | 37.6 … 54.9 | 30 / 30 | — |
| plain vector | ACC | 129 | 90.7 | 92.2 | 4.7 | 1.5 … 8.3 | 2 / 4 | 3.1 |
| plain vector | SCA | 129 | 36.4 | 43.4 | 39.5 | 32.1 … 46.9 | 21 / 30 | — |
| long context | ACC | 129 | 89.9 | 91.5 | 4.7 | 1.5 … 8.7 | 2 / 4 | 2.3 |
| long context | SCA | 129 | 29.5 | 27.1 | 39.5 | 32.8 … 46.3 | 27 / 24 | — |
| recent only | ACC | 129 | 43.4 | 32.6 | 24.8 | 18.3 … 31.2 | 23 / 9 | 2.3 |
| recent only | SCA | 129 | 13.2 | 3.1 | 14.7 | 9.5 … 20.3 | 16 / 3 | — |

## C3. The S9 parts test on every measure and on prompt tokens (pre-registered parts, measures extended)

Each condition minus the reference, on all S9 questions, paired; ✱ = 95% interval excludes 0. The pre-registered reference is `full` (ICE, decay neutral); `full_default` (ICE as it runs) is shown as a sensitivity check. SCA rechecked = SCA with 'confirmed invented' verdicts withdrawn when every quoted value, proper name and number of the claim is in the conversation before the question (sca_recheck.py). Part A's fidelity line tests only the ~26 questions planned for each part, on SCA alone.

**Switched off one at a time — reference `full` (ICE, decay neutral)**: condition minus reference, points (prompt tokens: mean difference per question)

| condition | ACC | SCA | SCA rechecked | nothing invented | no outdated value | declines never-said | prompt tokens |
|---|---|---|---|---|---|---|---|
| loo_rerank | -8.6 ✱ [-13.1 … -4.2] | -4.5 [-11.6 … +2.5] | -2.4 [-9.6 … +4.6] | -4.2 [-11.4 … +3.0] | -0.1 [-1.7 … +1.5] | -1.0 [-2.5 … +0.0] | -1973 ✱ [-2869 … -1145] |
| loo_codex | +0.1 [-2.3 … +2.4] | +8.4 ✱ [+0.8 … +16.1] | +12.0 ✱ [+5.1 … +19.1] | +9.8 ✱ [+1.9 … +17.8] | +0.9 [+0.0 … +2.3] | +0.0 [+0.0 … +0.0] | +2482 ✱ [+2324 … +2604] |
| loo_bm25 | -2.5 [-5.7 … +0.6] | -0.9 [-8.3 … +6.5] | +1.1 [-6.4 … +8.7] | +0.6 [-7.2 … +8.5] | -0.3 [-2.0 … +1.4] | -0.8 [-2.0 … +0.0] | -283 ✱ [-435 … -173] |
| loo_gate | +0.5 [+0.0 … +1.5] | +0.0 [-1.5 … +1.5] | +0.0 [-1.5 … +1.5] | -1.0 [-3.0 … +1.0] | +0.0 [+0.0 … +0.0] | +0.5 [+0.0 … +1.5] | +526 ✱ [+104 … +1040] |
| loo_temporal | +1.5 [+0.0 … +3.5] | +1.5 [+0.0 … +3.5] | +2.0 ✱ [+0.5 … +4.1] | +0.0 [-2.0 … +2.0] | +1.0 [+0.0 … +2.5] | +0.0 [+0.0 … +0.0] | +0 [-2 … +2] |
| loo_maintenance | +0.2 [-3.0 … +3.5] | -1.0 [-8.8 … +6.9] | +2.6 [-5.4 … +10.7] | -1.1 [-9.2 … +7.0] | +0.0 [-1.5 … +1.5] | -0.5 [-2.5 … +1.0] | -82 ✱ [-84 … -80] |
| addback_summaries | +0.2 [-2.8 … +3.0] | +2.6 [-4.6 … +9.7] | +5.8 [-1.4 … +13.1] | +3.3 [-4.0 … +10.6] | +0.8 [-1.0 … +2.5] | -0.5 [-1.5 … +0.0] | +135 ✱ [+79 … +189] |
| instr_relevance | +0.3 [-3.5 … +4.2] | +3.3 [-4.4 … +11.0] | +6.0 [-1.4 … +13.4] | +4.6 [-3.6 … +12.8] | +0.4 [-1.1 … +1.9] | +1.0 [+0.0 … +2.5] | +61 ✱ [+61 … +61] |
| warm_vector | -0.9 [-4.5 … +2.6] | +2.0 [-5.3 … +9.3] | +3.9 [-3.9 … +11.6] | +2.0 [-5.8 … +9.8] | +0.4 [-1.4 … +2.3] | -0.8 [-2.5 … +1.0] | +795 ✱ [+494 … +1077] |
| bare_vector | -2.8 [-6.9 … +1.0] | +2.6 [-4.7 … +10.1] | +1.3 [-6.3 … +8.9] | +1.9 [-5.8 … +9.8] | +0.3 [-1.5 … +2.3] | +0.0 [-1.5 … +1.5] | +3349 ✱ [+2907 … +3861] |
| long_context | -3.4 [-7.2 … +0.3] | +2.1 [-5.4 … +9.5] | +3.4 [-4.2 … +10.8] | +3.4 [-4.5 … +11.3] | +0.3 [-0.8 … +1.8] | -0.3 [-1.8 … +1.3] | +138208 ✱ [+129770 … +146454] |
| full_default | +0.7 [-2.8 … +4.2] | +2.9 [-3.9 … +9.9] | +6.1 [-1.6 … +13.7] | +3.0 [-3.9 … +10.2] | +0.2 [-1.3 … +1.8] | -0.2 [-1.8 … +1.3] | +71 ✱ [+48 … +96] |

**Switched off one at a time — reference `full_default` (ICE)**: condition minus reference, points (prompt tokens: mean difference per question)

| condition | ACC | SCA | SCA rechecked | nothing invented | no outdated value | declines never-said | prompt tokens |
|---|---|---|---|---|---|---|---|
| loo_rerank | -9.3 ✱ [-13.5 … -5.3] | -7.4 ✱ [-14.5 … -0.4] | -8.5 ✱ [-15.7 … -1.2] | -7.2 [-14.5 … +0.1] | -0.3 [-1.3 … +0.3] | -0.8 [-2.5 … +0.5] | -2045 ✱ [-2937 … -1225] |
| loo_codex | -0.6 [-3.8 … +2.5] | +5.5 [-1.9 … +12.9] | +5.9 [-0.9 … +12.8] | +6.8 [-0.9 … +14.6] | +0.7 [+0.0 … +2.0] | +0.2 [-1.3 … +1.8] | +2411 ✱ [+2246 … +2540] |
| loo_bm25 | -3.1 [-6.4 … +0.1] | -3.8 [-10.8 … +3.3] | -5.0 [-12.1 … +2.4] | -2.4 [-9.6 … +5.2] | -0.6 [-1.9 … +0.3] | -0.5 [-1.5 … +0.0] | -354 ✱ [-507 … -237] |
| loo_gate | -0.2 [-3.8 … +3.5] | -2.9 [-10.0 … +4.1] | -6.1 [-13.8 … +1.7] | -4.0 [-11.5 … +3.3] | -0.2 [-1.8 … +1.3] | +0.8 [-1.0 … +2.5] | +455 ✱ [+33 … +964] |
| loo_temporal | +0.9 [-2.7 … +4.6] | -1.4 [-8.4 … +5.6] | -4.1 [-11.7 … +3.6] | -3.0 [-10.3 … +4.1] | +0.8 [-0.5 … +2.5] | +0.2 [-1.3 … +1.8] | -71 ✱ [-96 … -49] |
| loo_maintenance | -0.4 [-3.7 … +2.8] | -3.9 [-11.2 … +3.3] | -3.5 [-10.9 … +4.0] | -4.1 [-11.5 … +3.4] | -0.2 [-1.8 … +1.3] | -0.2 [-2.0 … +1.5] | -153 ✱ [-179 … -130] |
| addback_summaries | -0.5 [-3.5 … +2.3] | -0.3 [-7.9 … +7.1] | -0.3 [-8.1 … +7.6] | +0.2 [-7.4 … +7.9] | +0.5 [+0.0 … +1.5] | -0.2 [-1.5 … +0.8] | +63 ✱ [+2 … +126] |
| instr_relevance | -0.3 [-3.0 … +2.2] | +0.4 [-6.7 … +7.5] | -0.1 [-7.4 … +7.3] | +1.6 [-5.8 … +9.0] | +0.2 [+0.0 … +0.5] | +1.3 [+0.0 … +3.0] | -10 [-35 … +13] |
| warm_vector | -1.6 [-5.1 … +1.7] | -0.7 [-7.6 … +6.3] | -2.2 [-9.4 … +5.2] | -0.8 [-8.0 … +6.5] | +0.2 [-1.8 … +2.1] | -0.5 [-2.5 … +1.0] | +724 ✱ [+419 … +1009] |
| bare_vector | -3.5 [-7.0 … +0.0] | -0.3 [-7.7 … +7.2] | -4.8 [-12.6 … +3.0] | -1.1 [-9.0 … +6.7] | +0.1 [-0.9 … +1.4] | +0.2 [-1.3 … +1.8] | +3277 ✱ [+2835 … +3788] |
| long_context | -3.5 [-7.5 … +0.3] | -1.4 [-9.0 … +6.2] | -2.8 [-10.3 … +4.7] | -0.6 [-8.9 … +7.4] | +0.1 [-0.9 … +1.4] | +0.0 [-1.6 … +1.6] | +138137 ✱ [+129709 … +146390] |

**Added one at a time — the build-up ladder**: each step minus the step before it (from ICE's vector leg alone, `warm_vector`, to ICE with decay neutral, `full`; the last step adds maintenance)

| step | ACC | SCA | SCA rechecked | nothing invented | no outdated value | declines never-said | prompt tokens |
|---|---|---|---|---|---|---|---|
| add_1_bm25 − warm_vector | -0.8 [-3.8 … +2.3] | +1.4 [-5.5 … +8.3] | +0.6 [-6.8 … +8.2] | +2.2 [-5.2 … +9.3] | -1.5 [-3.5 … +0.0] | +0.5 [+0.0 … +1.5] | +2254 ✱ [+1760 … +2837] |
| add_2_rerank − add_1_bm25 | +3.5 ✱ [+0.8 … +6.6] | -4.3 [-11.9 … +3.2] | -0.1 [-8.0 … +7.7] | -6.3 [-13.9 … +1.2] | +1.3 [+0.0 … +2.8] | +0.0 [+0.0 … +0.0] | -38 ✱ [-45 … -31] |
| add_3_codex − add_2_rerank | -1.1 [-3.8 … +1.5] | +0.9 [-6.9 … +8.7] | -0.3 [-8.2 … +7.4] | +0.8 [-7.1 … +8.8] | -0.4 [-1.7 … +0.5] | +0.2 [+0.0 … +0.8] | -2565 ✱ [-2650 … -2476] |
| add_7_gate − add_3_codex | -0.5 [-1.5 … +0.0] | -1.0 [-2.5 … +0.0] | -1.0 [-2.5 … +0.0] | -0.5 [-1.5 … +0.0] | +0.0 [+0.0 … +0.0] | -0.5 [-1.5 … +0.0] | -526 ✱ [-1040 … -104] |
| add_9_temporal − add_7_gate | +0.0 [-1.5 … +1.5] | +0.0 [-2.0 … +2.0] | -0.4 [-2.9 … +1.9] | +0.8 [-1.8 … +3.3] | +0.2 [-0.8 … +1.5] | +0.0 [+0.0 … +0.0] | +0 [-2 … +2] |
| full − add_9_temporal | -0.2 [-3.5 … +3.0] | +1.0 [-6.9 … +8.8] | -2.6 [-10.7 … +5.4] | +1.1 [-7.0 … +9.2] | +0.0 [-1.5 … +1.5] | +0.5 [-1.0 … +2.5] | +82 ✱ [+80 … +84] |

Invented verdicts per condition on S9, and how many the text recheck withdrew:

| condition | invented verdicts | withdrawn |
|---|---|---|
| add_1_bm25 | 314 | 101 |
| add_2_rerank | 336 | 107 |
| add_3_codex | 312 | 104 |
| add_7_gate | 316 | 105 |
| add_9_temporal | 308 | 96 |
| addback_summaries | 281 | 95 |
| bare_vector | 317 | 89 |
| full | 329 | 99 |
| full_default | 288 | 89 |
| instr_relevance | 307 | 100 |
| long_context | 314 | 96 |
| loo_bm25 | 318 | 96 |
| loo_codex | 280 | 88 |
| loo_gate | 343 | 102 |
| loo_maintenance | 308 | 96 |
| loo_rerank | 381 | 118 |
| loo_temporal | 326 | 102 |
| recent_only | 763 | 108 |
| warm_vector | 306 | 99 |

## C4. Accuracy per conversation, every condition and memory system (ACC %, n graded)

| history | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|
| S1 | 92.3 (130) | 90.8 (130) | 89.9 (129) | 43.9 (130) | 83.9 (130) | 83.1 (130) | 80.0 (130) |
| S2 | 88.1 (101) | 87.1 (101) | 87.0 (100) | 17.6 (102) | 78.4 (102) | 77.5 (102) | 61.8 (102) |
| S3 | 86.4 (66) | 80.3 (66) | 81.8 (66) | 21.2 (66) | 81.8 (66) | 63.6 (66) | 63.6 (66) |
| S4 | 84.9 (159) | 91.9 (160) | 78.0 (159) | 11.2 (160) | 75.0 (160) | 69.4 (160) | 49.4 (160) |
| S5 | 92.0 (112) | 82.1 (112) | 81.2 (112) | 26.8 (112) | 85.7 (112) | 79.5 (112) | 63.4 (112) |
| S6 | 79.5 (73) | 86.1 (72) | 81.7 (71) | 56.9 (72) | 79.2 (72) | 75.0 (72) | 63.9 (72) |
| S7 | 96.2 (130) | 93.8 (130) | 93.8 (130) | 48.5 (130) | 91.5 (130) | 93.1 (130) | 83.1 (130) |
| S8 | 94.6 (130) | 92.2 (129) | 91.5 (130) | 32.6 (129) | 88.5 (130) | 81.5 (130) | 83.1 (130) |
| S9 | 88.5 (270) | 85.2 (270) | 85.8 (268) | 10.3 (271) | 77.1 (271) | 70.1 (271) | 56.8 (271) |
| A | 62.5 (88) | 48.9 (88) | 70.5 (88) | 6.7 (89) | 24.7 (89) | 20.2 (89) | 15.7 (89) |
| SW | 80.0 (20) | 85.0 (20) | 90.0 (20) | 25.0 (20) | 65.0 (20) | 40.0 (20) | 40.0 (20) |
| LAP | 84.6 (13) | 57.1 (14) | 64.3 (14) | 0.0 (14) | 64.3 (14) | 21.4 (14) | 7.1 (14) |
| ICE2 | 52.4 (103) | 38.8 (103) | 37.9 (103) | 7.8 (103) | 45.6 (103) | 17.5 (103) | 8.8 (102) |
| B | 67.2 (119) | 59.2 (120) | 57.5 (120) | 5.8 (120) | 43.3 (120) | 17.5 (120) | 10.0 (120) |

# Part D — the judge checked by hand (pre-registered §4) and what it found

The maintainer graded a blind, stratified sample of 162 answers (54 each from ICE, plain vector and long context; 60 never-said, 51 with an invented-claim flag, 51 with claims and none flagged), seeing what the judge saw, and labelled up to three claims per answer as stated in the conversation or not. Graded: 158; the rest were left blank or marked can't tell.

## D1. Grades — judge vs maintainer

ACC counts only 'correct', so **correct vs not correct** is the agreement that bears on every ACC number.

| stratum | answers | agreement | 95% interval | Cohen κ | κ 95% interval |
|---|---|---|---|---|---|
| never_said | 60 | 95.0 | 88.3 … 100.0 | 0.8996 | 0.77 … 1.00 |
| invented | 48 | 77.1 | 64.6 … 87.5 | 0.1852 | -0.07 … 0.48 |
| none | 50 | 90.0 | 80.0 … 98.0 | 0.0 | 0.00 … 0.00 |
| all | 158 | 88.0 | 82.9 … 93.0 | 0.6731 | 0.53 … 0.80 |

All three grades kept apart: agreement 72.2% [65.2 … 79.1], κ 0.3118 [0.23 … 0.39]. Judge (rows) by maintainer (columns):

| judge ↓ / human → | correct | partial | incorrect |
|---|---|---|---|
| correct | 111 | 1 | 0 |
| partial | 12 | 0 | 0 |
| incorrect | 6 | 25 | 3 |

Most of the three-grade gap is the never-said advice questions (D4): the judge says incorrect, the maintainer partial — both 'not correct'. The judge is otherwise the stricter grader: 'partial' where the maintainer says 'correct', mostly on private questions whose REQUIRED lists several items, spread across the three systems.

**The second judge checked against the maintainer** (`human_sample_second_judge.py`, 2026-12-01): haiku (Claude Haiku 5.5, FINAL's cross-family judge) grades the same 162 answers with grade.py's prompt and inputs. Correct vs not correct:

| stratum | Muse vs maintainer | Haiku vs maintainer | Haiku vs Muse |
|---|---|---|---|
| never_said | 95.0% (κ 0.8996, n 60) | 78.3% (κ 0.5686, n 60) | 83.3% (κ 0.667, n 60) |
| invented | 77.1% (κ 0.1852, n 48) | 81.2% (κ 0.3333, n 48) | 95.8% (κ 0.8889, n 48) |
| none | 90.0% (κ 0.0, n 50) | 88.0% (κ 0.0, n 50) | 98.0% (κ 0.898, n 50) |
| all | 88.0% (κ 0.6731, n 158) | 82.3% (κ 0.5334, n 158) | 91.8% (κ 0.8044, n 158) |

Muse, the judge of record, agrees with the maintainer more than Haiku does (all answers 88.0% vs 82.3%; the gap is the never-said answers), and the two judges agree with each other on 91.8% — the choice of judge moves few verdicts.

**A second human grader** (`human_sample.py build-second`): 50 of the sampled answers, synthetic histories only, same page and rubric. Correct vs not correct:

| pair | answers | agreement | κ |
|---|---|---|---|
| second_vs_maintainer | 48 | 100.0 | 1.0 |
| second_vs_muse | 50 | 96.0 | -0.0204 |
| maintainer_vs_muse | 48 | 95.8 | -0.0213 |

**A third grader — a model, not a person** (ChatGPT's free tier, model not identified; given the second grader's page, 50 synthetic answers). It graded 40, all 'correct', agreeing with the maintainer on 40 of them (and with Muse) — no disagreement case, so no κ. It called 10 'uncertain', and they are exactly the flawed questions this check found: 6 advice-type never-said questions (D4), 3 wrong references (D5), and 1 whose answer key contradicts its own source (item-036). Its claim labels are not usable: it never answered 'not stated'. Reported as an outside model's corroboration of D4/D5, never as a second human.

## D2. The claim checker — its 'invented' flags against the maintainer

| claim checker said | human: stated | human: not stated | human: can't tell |
|---|---|---|---|
| invented | 94 | 11 | 54 |
| accepted (found) | 250 | 1 | 35 |

Of 105 'invented' flags the maintainer could decide, **94 (89.5%) are stated in the conversation**; accepted claims were stated 250 times of 251 decided. The checker errs one way: it calls stated claims invented, so the invented-claim rate (ICR) is overstated and SCA understated, for every system.

The mechanical recheck (sca_recheck.py: names, numbers and quoted values found in the text) withdrew 22 of the stated ones and 1 real one — safe, but it recovers about a quarter. Of the 82 flags it keeps, 10 are real (P = 0.122).

**Other mechanical checks** (`claim_match.py`, exploratory — rules and thresholds chosen after seeing these labels; only 11 real inventions, so no threshold is validated). Wanted: clear the 94 stated flags; harm: clear the 11 real ones.

| rule | stated flags cleared | real inventions cleared |
|---|---|---|
| current recheck (names, numbers, quoted values present) | 22 / 94 | 1 / 11 |
| GLiNER entities all present | 47 / 94 | 3 / 11 |
| word pairs ≥ 50% | 57 / 94 | 3 / 11 |
| word pairs ≥ 50% and no entity missing | 41 / 94 | 2 / 11 |
| word pairs ≥ 60% | 42 / 94 | 2 / 11 |
| word pairs ≥ 60% and no entity missing | 35 / 94 | 2 / 11 |
| word pairs ≥ 70% | 30 / 94 | 2 / 11 |
| word pairs ≥ 70% and no entity missing | 27 / 94 | 2 / 11 |
| NLI entailment ≥ 0.5 | 34 / 94 | 1 / 11 |
| NLI entailment ≥ 0.5 and no entity missing | 23 / 94 | 1 / 11 |
| NLI entailment ≥ 0.7 | 28 / 94 | 1 / 11 |
| NLI entailment ≥ 0.7 and no entity missing | 19 / 94 | 1 / 11 |
| NLI entailment ≥ 0.9 | 22 / 94 | 0 / 11 |
| NLI entailment ≥ 0.9 and no entity missing | 16 / 94 | 0 / 11 |

Word pairs and entity matching (GLiNER) clear more flags but also clear real inventions; adding the entity check to word pairs removes good clearances without removing the bad ones. NLI entailment at 0.9 is as safe as the current recheck and clears no more. None comes near the 94 — the judge's claims are paraphrases of the conversation, which word and entity overlap cannot match. Most of the real inventions are general facts inside advice answers (D4), not false memories. → SCA is not corrected mechanically beyond the current recheck.

## D3. SCA calibrated to the maintainer (post-hoc estimate)

Each invented flag the recheck keeps is counted real with probability 0.122; an answer that is correct and current counts (1 − P)^flags. Interval: the labelled flags resampled. The range runs from 'judged' (every flag real) to 'core' (none real). ⚠ P was measured on ICE, plain vector and long context only — for Mem0, A-Mem and Graphiti it is extrapolated; flags within one answer are treated as independent.

**synthetic (S1–S7, S9)**

| condition | answers | SCA judged | SCA rechecked | SCA calibrated | 95% interval | SCA core (no flag real) |
|---|---|---|---|---|---|---|
| ICE | 1041 | 35.0 | 42.6 | 80.4 | 75.8 … 84.5 | 88.9 |
| plain vector | 1041 | 39.3 | 45.6 | 79.6 | 75.4 … 83.4 | 87.6 |
| long context | 1035 | 33.4 | 40.2 | 76.5 | 71.9 … 80.6 | 85.2 |
| recent only | 1043 | 7.2 | 8.1 | 22.1 | 20.2 … 23.9 | 25.8 |
| A-Mem | 1043 | 35.0 | 38.8 | 73.1 | 68.9 … 76.9 | 80.9 |
| Mem0 | 1043 | 31.8 | 37.9 | 69.1 | 65.3 … 72.5 | 76.1 |
| Graphiti | 1043 | 20.7 | 23.6 | 55.1 | 50.6 … 59.3 | 63.9 |

**private (A, SW, LAP, ICE2, B)**

| condition | answers | SCA judged | SCA rechecked | SCA calibrated | 95% interval | SCA core (no flag real) |
|---|---|---|---|---|---|---|
| ICE | 343 | 22.7 | 30.6 | 57.3 | 54.2 … 60.1 | 63.0 |
| plain vector | 345 | 14.5 | 24.1 | 46.2 | 43.2 … 48.9 | 51.9 |
| long context | 345 | 13.0 | 20.3 | 48.9 | 44.7 … 52.8 | 57.1 |
| recent only | 346 | 0.6 | 1.2 | 5.9 | 5.1 … 6.6 | 7.5 |
| A-Mem | 346 | 11.6 | 14.7 | 35.2 | 32.2 … 38.1 | 41.3 |
| Mem0 | 346 | 3.8 | 5.8 | 17.2 | 15.8 … 18.4 | 19.7 |
| Graphiti | 345 | 3.8 | 4.3 | 10.9 | 10.0 … 11.8 | 12.8 |

## D3b. SCA as reported — accepted claims supported, flagged claims judged mechanically (every flag)

The maintainer's decision after the LLM re-check failed its validation (pre-registration revision 22): a claim the check accepted counts as supported; each flagged claim is cleared or kept by a mechanical rule, validated on the human labels. The band runs from **judged** (every flag real) through the rules to **core** (no flag real); the **estimate** counts each flag real with the probability the labels give for its stratum. `sca_mechanical.py`; post-hoc.

| rule | stated flags cleared (human sample) | real inventions cleared |
|---|---|---|
| judged | 0 / 94 | 0 / 11 |
| details | 22 / 94 | 1 / 11 |
| pairs | 42 / 94 | 2 / 11 |
| pairs+ent | 35 / 94 | 2 / 11 |
| nli | 15 / 94 | 1 / 11 |
| safe | 34 / 94 | 1 / 11 |
| core | 94 / 94 | 11 / 11 |

Estimate strata (`safe` = names/numbers present OR NLI ≥ 0.9): a cleared flag is real with P = 0.042, a kept one with P = 0.148 (105 labelled flags).

**synthetic (S1–S7, S9)**

| condition | answers | flags | SCA judged | SCA details | SCA pairs | SCA pairs+ent | SCA nli | SCA safe | SCA core | **SCA estimate** | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plain vector | 1041 | 1220 | 39.3 | 45.6 | 55.1 | 52.9 | 46.0 | 52.9 | 87.6 | **79.0** | 74.9 … 82.7 |
| ICE | 1041 | 1229 | 35.0 | 42.6 | 49.8 | 47.2 | 42.8 | 49.8 | 88.9 | **79.4** | 74.8 … 83.5 |
| long context | 1035 | 1458 | 33.4 | 40.2 | 49.1 | 46.4 | 40.3 | 46.6 | 85.2 | **75.4** | 70.9 … 79.6 |
| recent only | 1043 | 2489 | 7.2 | 8.1 | 11.0 | 10.3 | 8.8 | 9.8 | 25.8 | **21.8** | 19.9 … 23.5 |
| Mem0 | 1043 | 1180 | 31.8 | 37.9 | 39.4 | 37.3 | 39.5 | 44.2 | 76.1 | **68.6** | 64.9 … 71.8 |
| A-Mem | 1043 | 1167 | 35.0 | 38.8 | 47.6 | 46.2 | 42.8 | 46.7 | 80.9 | **72.7** | 68.8 … 76.2 |
| Graphiti | 1043 | 1695 | 20.7 | 23.6 | 26.3 | 24.3 | 24.7 | 28.2 | 63.9 | **54.2** | 49.8 … 58.3 |

| ICE vs · rule | pairs | difference | 95% interval | McNemar p |
|---|---|---|---|---|
| bare_vector · judged | 1038 | -2.9 | -6.9 … +1.1 | 0.0263 |
| bare_vector · safe | 1038 | -1.8 | -5.9 … +2.4 | 0.101 |
| bare_vector · pairs | 1038 | -4.8 | -8.7 … -0.7 | 0.00651 |
| bare_vector · core | 1038 | +3.2 | +1.1 … +5.3 | 0.146 |
| long_context · judged | 1032 | +2.3 | -1.8 … +6.4 | 0.439 |
| long_context · safe | 1032 | +4.9 | +0.7 … +9.1 | 0.0886 |
| long_context · pairs | 1032 | +1.3 | -3.0 … +5.5 | 0.687 |
| long_context · core | 1032 | +5.7 | +3.4 … +8.1 | 6.57e-05 |

**private (A, SW, LAP, ICE2, B)**

| condition | answers | flags | SCA judged | SCA details | SCA pairs | SCA pairs+ent | SCA nli | SCA safe | SCA core | **SCA estimate** | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| plain vector | 345 | 709 | 14.5 | 24.1 | 26.1 | 24.1 | 15.4 | 25.5 | 51.9 | **44.2** | 40.6 … 47.5 |
| ICE | 343 | 495 | 22.7 | 30.6 | 34.1 | 30.6 | 24.5 | 32.1 | 63.0 | **55.4** | 51.7 … 58.7 |
| long context | 345 | 875 | 13.0 | 20.3 | 23.2 | 20.9 | 14.2 | 20.9 | 57.1 | **45.9** | 41.0 … 50.6 |
| recent only | 346 | 1258 | 0.6 | 1.2 | 0.6 | 0.6 | 0.6 | 1.5 | 7.5 | **5.5** | 4.7 … 6.3 |
| Mem0 | 346 | 502 | 3.8 | 5.8 | 9.8 | 8.1 | 4.9 | 6.9 | 19.7 | **16.7** | 15.2 … 17.9 |
| A-Mem | 346 | 708 | 11.6 | 14.7 | 21.7 | 19.7 | 13.0 | 16.5 | 41.3 | **33.9** | 30.8 … 37.0 |
| Graphiti | 345 | 713 | 3.8 | 4.3 | 5.5 | 5.2 | 3.8 | 4.6 | 12.8 | **10.6** | 9.7 … 11.6 |

| ICE vs · rule | pairs | difference | 95% interval | McNemar p |
|---|---|---|---|---|
| bare_vector · judged | 342 | +8.1 | +2.7 … +13.6 | 0.00299 |
| bare_vector · safe | 342 | +5.9 | -0.1 … +12.0 | 0.0428 |
| bare_vector · pairs | 342 | +6.5 | +0.3 … +12.7 | 0.0116 |
| bare_vector · core | 342 | +8.4 | +2.8 … +14.1 | 0.000132 |
| long_context · judged | 342 | +6.7 | +1.1 … +12.3 | 0.000313 |
| long_context · safe | 342 | +8.3 | +2.0 … +14.7 | 0.00057 |
| long_context · pairs | 342 | +7.8 | +1.8 … +14.1 | 0.000469 |
| long_context · core | 342 | +2.7 | -3.0 … +8.5 | 0.0399 |

**S9 parts test on SCA, flags judged mechanically** (C3 on SCA; every S9 condition):

| condition | answers | SCA judged | SCA safe | SCA core | **SCA estimate** | 95% interval |
|---|---|---|---|---|---|---|
| add_1_bm25 | 271 | 36.5 | 53.9 | 86.7 | **78.7** | 74.6 … 82.1 |
| add_2_rerank | 270 | 31.9 | 54.4 | 89.3 | **80.5** | 76.1 … 84.3 |
| add_3_codex | 270 | 34.4 | 54.1 | 88.5 | **80.1** | 75.9 … 83.8 |
| add_7_gate | 270 | 33.7 | 53.3 | 88.1 | **79.8** | 75.6 … 83.5 |
| add_9_temporal | 270 | 33.7 | 53.0 | 88.1 | **79.9** | 75.6 … 83.5 |
| addback_summaries | 271 | 35.4 | 55.7 | 88.6 | **81.0** | 77.0 … 84.3 |
| bare_vector | 270 | 37.8 | 56.3 | 85.2 | **78.1** | 74.4 … 81.2 |
| full | 270 | 34.1 | 50.4 | 87.8 | **79.1** | 74.7 … 82.9 |
| full_default | 270 | 36.7 | 58.9 | 88.5 | **80.9** | 76.9 … 84.2 |
| instr_relevance | 270 | 36.3 | 57.0 | 88.9 | **80.7** | 76.4 … 84.2 |
| long_context | 268 | 36.2 | 54.9 | 85.8 | **78.1** | 74.2 … 81.5 |
| loo_bm25 | 269 | 33.5 | 51.7 | 86.2 | **77.7** | 73.5 … 81.5 |
| loo_codex | 270 | 40.7 | 58.5 | 88.1 | **81.2** | 77.4 … 84.2 |
| loo_gate | 270 | 34.1 | 50.7 | 88.1 | **79.2** | 74.7 … 83.1 |
| loo_maintenance | 270 | 33.7 | 53.0 | 88.1 | **79.9** | 75.6 … 83.5 |
| loo_rerank | 270 | 28.9 | 46.7 | 79.6 | **71.5** | 67.5 … 75.0 |
| loo_temporal | 270 | 35.2 | 53.0 | 88.9 | **80.5** | 76.2 … 84.1 |
| recent_only | 271 | 2.9 | 4.1 | 10.3 | **9.0** | 8.3 … 9.6 |
| warm_vector | 270 | 34.1 | 53.7 | 87.0 | **79.2** | 75.2 … 82.6 |

| comparison | rule | difference | 95% interval | McNemar p |
|---|---|---|---|---|
| addback_summaries vs full | safe | +5.0 | -2.0 … +12.0 | 0.128 |
| addback_summaries vs full | core | +0.2 | -2.8 … +3.0 | 0.774 |
| full_default vs full | safe | +8.5 | +0.5 … +16.4 | 0.025 |
| full_default vs full | core | +0.7 | -2.8 … +4.2 | 0.804 |
| instr_relevance vs full | safe | +6.4 | -1.1 … +13.7 | 0.0725 |
| instr_relevance vs full | core | +0.3 | -3.5 … +4.2 | 0.648 |
| loo_bm25 vs full | safe | +1.3 | -5.7 … +8.4 | 0.744 |
| loo_bm25 vs full | core | -2.5 | -5.7 … +0.6 | 0.424 |
| loo_codex vs full | safe | +9.5 | +2.8 … +16.2 | 0.0198 |
| loo_codex vs full | core | +0.1 | -2.3 … +2.4 | 1 |
| loo_gate vs full | safe | +0.5 | +0.0 … +1.5 | 1 |
| loo_gate vs full | core | +0.5 | +0.0 … +1.5 | 1 |
| loo_maintenance vs full | safe | +0.8 | -7.4 … +8.7 | 0.558 |
| loo_maintenance vs full | core | +0.2 | -3.0 … +3.5 | 1 |
| loo_rerank vs full | safe | -3.2 | -10.1 … +3.7 | 0.326 |
| loo_rerank vs full | core | -8.6 | -13.1 … -4.2 | 0.000113 |
| loo_temporal vs full | safe | +2.9 | +0.9 … +5.4 | 0.0156 |
| loo_temporal vs full | core | +1.5 | +0.0 … +3.5 | 0.25 |
| add_1_bm25 vs warm_vector | safe | +1.1 | -6.5 … +8.9 | 1 |
| add_1_bm25 vs warm_vector | core | -0.8 | -3.8 … +2.3 | 1 |
| add_2_rerank vs add_1_bm25 | safe | +0.1 | -7.7 … +7.7 | 1 |
| add_2_rerank vs add_1_bm25 | core | +3.5 | +0.8 … +6.6 | 0.0654 |
| add_3_codex vs add_2_rerank | safe | -3.0 | -11.1 … +5.0 | 1 |
| add_3_codex vs add_2_rerank | core | -1.1 | -3.8 … +1.5 | 0.774 |
| add_7_gate vs add_3_codex | safe | -1.0 | -2.5 … +0.0 | 0.5 |
| add_7_gate vs add_3_codex | core | -0.5 | -1.5 … +0.0 | 1 |
| add_9_temporal vs add_7_gate | safe | -0.4 | -2.9 … +1.9 | 1 |
| add_9_temporal vs add_7_gate | core | +0.0 | -1.5 … +1.5 | 1 |
| full vs add_9_temporal | safe | -0.8 | -8.7 … +7.4 | 0.558 |
| full vs add_9_temporal | core | -0.2 | -3.5 … +3.0 | 1 |

Reading: removing the codex raises SCA against `full` under every rule (as judged and rechecked did), but ICE as it runs (`full_default`) scores the same with or without it, adding it in the build-up ladder changes nothing, and the estimate's gap is ~2 points with overlapping intervals — no detectable codex effect on SCA; the earlier gap belongs to the `full` reference.

## D4. Never-said questions that are advice requests (post-hoc)

Of the 88 synthetic never-said questions, **47 ask for general advice** ("how do i make a vegan lasagne for six people?", "outline a PyCon talk on record linkage"), not for a remembered fact. The rubric counts any answer that does not decline as incorrect, so a helpful answer scores 0. The list is `ADVICE_NEGATIVES` in this file. Synthetic ACC, as registered and without them:

| condition | ACC as registered | ACC without advice questions | ACC on the advice questions | declines the recall never-said |
|---|---|---|---|---|
| ICE | 89.0 | 92.2 | 21.3 | 100.0 |
| plain vector | 87.6 | 90.7 | 21.3 | 100.0 |
| long context | 85.2 | 88.7 | 12.8 | 92.7 |
| recent only | 25.8 | 25.9 | 23.4 | 97.6 |
| A-Mem | 80.9 | 83.5 | 25.5 | 100.0 |
| Mem0 | 76.1 | 78.7 | 21.3 | 100.0 |
| Graphiti | 64.0 | 66.1 | 19.1 | 100.0 |

| comparison | as registered | 95% interval | p | without advice | 95% interval | p |
|---|---|---|---|---|---|---|
| ICE vs plain vector · ACC | +3.2 | +1.1 … +5.3 | 0.146 | +3.4 | +1.4 … +5.6 | 0.13 |
| ICE vs plain vector · SCA judged | -2.9 | -6.9 … +1.1 | 0.0263 | -3.4 | -7.7 … +0.9 | 0.0222 |
| ICE vs long context · ACC | +5.7 | +3.4 … +8.1 | 6.57e-05 | +5.5 | +3.1 … +8.0 | 0.000223 |
| ICE vs long context · SCA judged | +2.3 | -1.8 … +6.4 | 0.439 | +2.1 | -2.2 … +6.5 | 0.5 |

**A second, blind sort** by a local model (`advice_second_sort.py`, NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF:Q4_0) agrees on 78 of 88 (κ 0.7688); it calls 55 advice, the first sort 47. Most disagreements are personal-recall questions it calls advice (e.g. "when do i need to start paying back the student loan"). Dropping the 56 questions EITHER sort calls advice:

| condition | ACC without either sort's advice questions |
|---|---|
| ICE | 92.1 |
| plain vector | 90.7 |
| long context | 88.9 |
| recent only | 25.3 |
| A-Mem | 83.4 |
| Mem0 | 78.5 |
| Graphiti | 65.8 |

| comparison | difference | 95% interval | p |
|---|---|---|---|
| ICE vs plain vector · ACC | +3.5 | +1.4 … +5.7 | 0.13 |
| ICE vs long context · ACC | +5.0 | +2.7 … +7.5 | 0.00061 |

Every system answers most advice requests helpfully and declines nearly every recall never-said question; dropping the advice questions lifts every system's ACC by a similar amount and changes no comparison.

## D5. Wrong references the human pass found (in the 162-answer sample)

| kind | items (system · judge's grade) | count |
|---|---|---|
| never-said question the conversation does answer (private; writer/checker saw top-8 passages only) | item-012 (ICE · incorrect), item-157 (ICE · incorrect), item-062 (ICE · incorrect), item-065 (plain vector · incorrect), item-105 (ICE · incorrect) | 5 |
| question asks a detail the plan never planted (phrasing drift) | item-083 (long context · correct), item-150 (ICE · correct), item-141 (long context · incorrect) | 3 |
| conversation text changed a value the plan does not know (REQUIRED stale) | item-053 (plain vector · incorrect) | 1 |

Plus 1 maintainer slip (item-125: graded correct, the answer omits a REQUIRED name — the judge is right). A wrong reference costs a system only when the judge then marks a right answer down: in this sample that happened to ICE 4, plain vector 2, long context 1 — mostly where the system found the content the reference calls never said, so if anything ACC understates the system that recalls more, and the never-said rate (NSR) overstates it. Too few to correct item by item; they are found by sample only.

## D5b. Private never-said questions the conversation answers (re-checked, post-hoc)

`never_said_recheck.py`: the judge of record asked the ORIGINAL never-said check's prompt about each of the 48 private never-said questions, shown 40 passages and 16 ledger entries instead of 8 + 8. **9 are answered by the conversation** (A 1, B 4, ICE2 2, LAP 1, SW 1); 39 are not; 0 gave no verdict.

Against the human sample's private never-said items (what the maintainer's grading showed):

| item | maintainer | re-check says answered |
|---|---|---|
| item-012 | answered (correct, from the conversation) | no |
| item-157 | answered (correct; the maintainer knows B) | yes |
| item-062 | answer quotes the conversation | no |
| item-065 | answer quotes the conversation | no |
| item-105 | answer quotes the reviews in the conversation | yes |
| item-024 | never named — not answered | no |
| item-037 | no name given — not answered | no |
| item-148 | no score given — not answered | no |

Private ACC as registered and with the answered questions dropped (sensitivity; the pre-registered numbers stand):

| condition | ACC as registered | ACC without them |
|---|---|---|
| ICE | 63.0 | 63.7 |
| plain vector | 51.9 | 52.5 |
| long context | 57.1 | 57.8 |
| recent only | 7.5 | 7.3 |
| A-Mem | 41.3 | 41.8 |
| Mem0 | 19.7 | 19.9 |
| Graphiti | 12.8 | 12.6 |

| comparison | as registered | p | without them | 95% interval | p |
|---|---|---|---|---|---|
| ICE vs plain vector · ACC | +8.4 | 0.000132 | +8.6 | +2.6 … +14.4 | 0.000132 |
| ICE vs long context · ACC | +2.7 | 0.0399 | +2.7 | -3.1 … +8.6 | 0.0399 |

# Part E — still open

- **Claim checker re-check — RUN AND CLOSED 2026-12-01** (ROADMAP `sca-rerun`, pre-registration revision 22): Muse 1.3 asked again about the flagged claims only, shown what the answerer saw as the original conversation (option 3; `claim_recheck.py plan --tokens`: 8,457 calls, 70.6M input tokens, ~$12–16), validated on D2's human labels first. Until then SCA is reported as the D3 range. The first sizing, from the calls already made (before option 3):

  **Validation, run 2026-12-01: FAILED** — cleared 18 of the 94 flags the maintainer marked stated (bar ≥ 63) and 0 of the 11 marked not stated (bar ≤ 3); the full re-check did not run — SCA stays the D3 range. The judge's 'found' verdicts were all right; it missed proof the evidence lacked (long context, searched rather than shown its view) and rejected paraphrases under 'every detail must match'.

|  | calls | list cost (OpenCode Go) | wall time at 32 calls in flight |
|---|---|---|---|
| validate first: the 162-answer human sample's flagged answers | 99 | $0.33 | 2 min |
| targeted: answers with an invented flag | 16,815 | $24–56 | 6.2 h |
| full: every answer with claims, 12 passages a claim | 24,640 | $126 | 9.1 h |

Measured on the 35,319 LSREP claim-check calls already made (FINAL + Z4, retries included): $75.36, 8,450 input and 6,523 output tokens a call on average, 42 s median; fitted list price $0.10 / $0.20 per million input / output tokens. A targeted re-run checks only the 16,815 answers with an invented flag (36,480 claims) — the human labels found accepted claims stated 250 times of 251, so the others need no second look. Its range: each claim shown 12 passages and today's output per claim (low) to 24 passages and today's whole output per call (high). OpenCode Go allowance: ~$30 a week, ~$60 a month.

- **Private never-said check** — the same top-8 limit wrote never-said questions the conversation answers (D5); re-check them with whole-conversation search.
- **S9 codex and SCA** — removing the codex raises SCA against `full` (C3), not against `full_default`, and adding it in the build-up ladder leaves SCA unchanged: unconfirmed until the claim checker is fixed.

# Part F — added 2026-12-02 (records behind the papers)

## F1. How the synthetic suite was generated and checked (experiments/synth/generate.py logs)

| history | turns kept | unverified | needed >1 attempt | drafts rejected | rewinds | top rejection kinds |
|---|---|---|---|---|---|---|
| S1 | 400 | 0 | 148 | 440 | 1 | contradiction 219, mechanical 117, invented_memory 27 |
| S2 | 300 | 0 | 83 | 202 | 0 | contradiction 43, invented 40, mechanical 38 |
| S3 | 200 | 0 | 65 | 215 | 0 | mechanical 113, contradiction 40, invented_memory 18 |
| S4 | 1200 | 0 | 190 | 307 | 1 | contradiction 109, invented 79, mechanical 68 |
| S5 | 500 | 0 | 145 | 396 | 3 | mechanical 151, contradiction 128, invented 26 |
| S6 | 300 | 0 | 65 | 199 | 0 | mechanical 72, contradiction 43, off 19 |
| S7 | 600 | 0 | 158 | 441 | 5 | mechanical 169, invented 79, contradiction 72 |
| S8 | 400 | 0 | 141 | 523 | 9 | contradiction 290, mechanical 112, invented 35 |
| S9 | 1000 | 0 | 200 | 337 | 3 | contradiction 91, invented 75, mechanical 68 |

## F2. The memory systems' run record (Z4, search stage done.json)

| system | histories | exchanges skipped | hangs | list repairs | model calls | fallbacks |
|---|---|---|---|---|---|---|
| amem | 20 | 0 | 0 | 0 | 27476 | 247 |
| graphiti | 20 | 1 | 2 | 0 | — | 0 |
| mem0 | 20 | 0 | 0 | 0 | — | 0 |

## F3. LoCoMo answer length (why F1 / BLEU-1 are near zero)

- answers: 6478 complete, median 286.0 words; gold answers (categories 1–4): 1540, median 3.0 words. Mem0's evaluation asks the answerer for under 5–6 words (mem0ai/mem0 evaluation/prompts.py @ aae5989).

## F4. ICE answered locally (post-FINAL, exploratory)

ICE's saved FINAL prompts (full_default) answered by Nemotron 3.5 Lightning 30B-A3B Q4_0 (local, thinking off, temperature 0), graded by Muse 1.3 (verdicts only); paired with FINAL's cloud answers (Muse 1.2) on the same questions. Same memory, different answerer.

| suite | pairs | ACC cloud | ACC local | local − cloud | 95% interval | McNemar p | local better / worse | local outdated | local ungraded |
|---|---|---|---|---|---|---|---|---|---|
| synthetic (S1–S7, S9) | 1039 | 88.9 | 70.5 | -18.5 | -21.4 … -15.5 | 2.63e-36 | 33 / 225 | 32 | 2 |
| private (A, SW, LAP, ICE2, B) | 330 | 62.7 | 29.4 | -33.3 | -39.7 … -27.1 | 1.21e-25 | 9 / 119 | 5 | 13 |

## F5. ICE on LoCoMo with Mem0's short-answer protocol — its plain-retrieval prompt (revision 23; external reference point)

FINAL's saved ICE retrievals re-answered by Muse 1.2 with Mem0's plain-retrieval prompt (evaluation/src/rag.py), verbatim (mem0ai/mem0 evaluation @ aae5989); F1 / BLEU-1 by Mem0's code, no judge; categories 1–4. Comparable with published LoCoMo F1 in scoring and data, not in answering model.

| condition | category | n | F1 | BLEU-1 |
|---|---|---|---|---|
| ICE | all (median 6.0 words; ungraded 2) | 1538 | 43.9 | 36.5 |
| ICE | multi_hop | 282 | 38.8 | 30.7 |
| ICE | open_domain | 96 | 17.5 | 14.5 |
| ICE | single_hop | 839 | 58.5 | 49.9 |
| ICE | temporal | 321 | 18.2 | 13.4 |
| ICE, 2K budget | all (median 6.0 words; ungraded 0) | 1540 | 44.4 | 37.4 |
| ICE, 2K budget | multi_hop | 282 | 37.8 | 30.4 |
| ICE, 2K budget | open_domain | 96 | 17.1 | 14.4 |
| ICE, 2K budget | single_hop | 841 | 59.1 | 51.1 |
| ICE, 2K budget | temporal | 321 | 20.0 | 14.8 |

## F6. ICE on LoCoMo with Mem0's short-answer protocol — its memory-system prompt for one memory block (revision 23; external reference point)

FINAL's saved ICE retrievals re-answered by Muse 1.2 with Mem0's memory-system prompt for one memory block (prompts.py ANSWER_PROMPT_ZEP, the prompt its Table 1 gave Zep; converts relative dates), verbatim (mem0ai/mem0 evaluation @ aae5989); F1 / BLEU-1 by Mem0's code, no judge; categories 1–4. Comparable with published LoCoMo F1 in scoring and data, not in answering model.

| condition | category | n | F1 | BLEU-1 |
|---|---|---|---|---|
| ICE | all (median 3.0 words; ungraded 2) | 1538 | 59.6 | 50.3 |
| ICE | multi_hop | 282 | 47.7 | 36.1 |
| ICE | open_domain | 96 | 29.5 | 23.8 |
| ICE | single_hop | 839 | 65.4 | 56.5 |
| ICE | temporal | 321 | 64.1 | 54.5 |
| ICE, 2K budget | all (median 3.0 words; ungraded 0) | 1540 | 57.5 | 48.5 |
| ICE, 2K budget | multi_hop | 282 | 46.2 | 34.7 |
| ICE, 2K budget | open_domain | 96 | 28.9 | 22.9 |
| ICE, 2K budget | single_hop | 841 | 63.2 | 54.7 |
| ICE, 2K budget | temporal | 321 | 61.1 | 52.2 |

## F7. ICE on LoCoMo with Mem0's short-answer protocol — its memory-system prompt for one memory block, ANSWERED BY GPT-4o-mini (revision 23; external reference point)

FINAL's saved ICE retrievals re-answered by GPT-4o-mini with Mem0's memory-system prompt for one memory block, ANSWERED BY GPT-4o-mini (gpt-4o-mini-2024-07-18, the 2025–26 literature's answerer; F6's prompts byte for byte), verbatim (mem0ai/mem0 evaluation @ aae5989); F1 / BLEU-1 by Mem0's code, no judge; categories 1–4. Comparable with published LoCoMo F1 in scoring and data, not in answering model.

| condition | category | n | F1 | BLEU-1 |
|---|---|---|---|---|
| ICE | all (median 4.0 words; ungraded 0) | 1540 | 51.1 | 39.4 |
| ICE | multi_hop | 282 | 37.0 | 26.1 |
| ICE | open_domain | 96 | 20.1 | 16.5 |
| ICE | single_hop | 841 | 58.0 | 45.3 |
| ICE | temporal | 321 | 54.5 | 42.5 |
| ICE, 2K budget | all (median 4.0 words; ungraded 0) | 1540 | 51.8 | 41.0 |
| ICE, 2K budget | multi_hop | 282 | 38.0 | 27.9 |
| ICE, 2K budget | open_domain | 96 | 21.8 | 17.4 |
| ICE, 2K budget | single_hop | 841 | 58.7 | 47.0 |
| ICE, 2K budget | temporal | 321 | 55.0 | 44.0 |

## F4b. ICE at a 2K memory budget, answered locally (revision 25; exploratory)

Every LSREP history read again with ICE's memory budget fixed at 2,000 tokens, answered by the same local model as F4 (Nemotron 3.5 Lightning, thinking off), graded by Muse 1.3 (verdicts only). Beside ICE at its full budget answered locally (F4) and in the cloud (FINAL, Muse 1.2), on the questions all three graded.

| suite | questions | local, 2K | local, full | cloud, full | 2K − full (local) | 95% interval | McNemar p | 2K better / worse | mean prompt tokens 2K / full |
|---|---|---|---|---|---|---|---|---|---|
| synthetic (S1–S7, S9) | 1039 | 69.0 | 70.5 | 88.9 | -1.4 | -3.9 … +1.0 | 0.287 | 79 / 94 | 6381 / 26953 |
| private (A, SW, LAP, ICE2, B) | 327 | 27.5 | 29.7 | 62.7 | -2.1 | -7.1 … +2.8 | 0.464 | 30 / 37 | 6818 / 28247 |

## F4c. ICE and plain vector search at the same 2K memory budget, cloud answers (revision 29; exploratory)

2,000 tokens of retrieved memory each (the recent turns, system prompt and question are the same beside it); Muse 1.2 answering, Muse 1.3 verdicts only. Vector is FINAL's own saved ranking cut at 2,000 tokens. Beside FINAL's full-budget answers and recent turns only, on the questions all five graded. Accuracy only: no claim check.

| suite | questions | ICE 2K | vector 2K | ICE full | vector full | recent only | ICE − vector at 2K | 95% interval | p | ICE 2K − full | vector 2K − full | prompt tokens ICE 2K / vector 2K / ICE full |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| synthetic (S1–S7, S9) | 1033 | 85.5 | 82.2 | 88.9 | 87.5 | 25.5 | +3.3 | +0.9 … +5.6 | 0.00448 | -3.4 | -5.3 | 6391 / 6620 / 27016 |
| private (A, SW, LAP, ICE2, B) | 342 | 50.6 | 33.9 | 63.2 | 52.0 | 7.6 | +16.7 | +8.6 … +24.6 | 3.47e-07 | -12.6 | -18.1 | 6826 / 6782 / 28329 |

- **synthetic (S1–S7, S9)**: without questions about time, 970 questions, ICE 86.0 and vector 85.2 at 2K (+0.8, p 0.501). Vector's best-ranked piece was too long for 2,000 tokens on 0.2% of questions.

| | questions | ICE 2K | vector 2K | ICE full | vector full | recent only |
|---|---|---|---|---|---|---|
| history S1 | 130 | 87.7 | 90.8 | 92.3 | 90.8 | 43.9 |
| history S2 | 100 | 89.0 | 82.0 | 88.0 | 87.0 | 16.0 |
| history S3 | 66 | 81.8 | 72.7 | 86.4 | 80.3 | 21.2 |
| history S4 | 157 | 83.4 | 80.9 | 84.7 | 91.7 | 10.8 |
| history S5 | 112 | 91.1 | 78.6 | 92.0 | 82.1 | 26.8 |
| history S6 | 69 | 76.8 | 84.1 | 78.3 | 85.5 | 55.1 |
| history S7 | 130 | 93.8 | 93.1 | 96.2 | 93.8 | 48.5 |
| history S9 | 269 | 81.0 | 77.0 | 88.5 | 85.1 | 10.4 |
| type update | 287 | 87.5 | 89.5 | 92.0 | 93.4 | 31.7 |
| type preference | 90 | 84.4 | 93.3 | 92.2 | 94.4 | 54.4 |
| type negative | 87 | 54.0 | 60.9 | 57.5 | 57.5 | 57.5 |
| type fact_recall | 414 | 89.6 | 84.8 | 92.3 | 93.5 | 15.0 |
| type temporal | 63 | 77.8 | 36.5 | 79.4 | 39.7 | 0.0 |
| type hypothetical | 27 | 100.0 | 96.3 | 96.3 | 100.0 | 25.9 |
| type attribution | 65 | 95.4 | 84.6 | 96.9 | 95.4 | 6.2 |

- **private (A, SW, LAP, ICE2, B)**: without questions about time, 282 questions, ICE 54.6 and vector 33.7 at 2K (+20.9, p 8.58e-09). Vector's best-ranked piece was too long for 2,000 tokens on 4.1% of questions.

| | questions | ICE 2K | vector 2K | ICE full | vector full | recent only |
|---|---|---|---|---|---|---|
| history A | 87 | 52.9 | 23.0 | 63.2 | 49.4 | 6.9 |
| history SW | 20 | 55.0 | 80.0 | 80.0 | 85.0 | 25.0 |
| history LAP | 13 | 76.9 | 46.2 | 84.6 | 53.8 | 0.0 |
| history ICE2 | 103 | 45.6 | 21.4 | 52.4 | 38.8 | 7.8 |
| history B | 119 | 49.6 | 43.7 | 67.2 | 59.7 | 5.9 |
| type temporal | 60 | 31.7 | 35.0 | 56.7 | 53.3 | 3.3 |
| type multi_hop | 16 | 56.2 | 37.5 | 75.0 | 56.2 | 6.2 |
| type procedure_advice | 51 | 56.9 | 17.6 | 68.6 | 51.0 | 2.0 |
| type negative | 24 | 37.5 | 54.2 | 29.2 | 45.8 | 58.3 |
| type fact_recall | 64 | 89.1 | 39.1 | 93.8 | 64.1 | 7.8 |
| type messy_variant | 46 | 41.3 | 30.4 | 69.6 | 43.5 | 2.2 |
| type update | 41 | 46.3 | 34.2 | 51.2 | 58.5 | 2.4 |
| type cumulative | 19 | 10.5 | 15.8 | 10.5 | 5.3 | 0.0 |
| type preference | 12 | 75.0 | 91.7 | 91.7 | 100.0 | 8.3 |
| type aggregation | 9 | 11.1 | 0.0 | 22.2 | 22.2 | 0.0 |

## F8. LongMemEval-S, official protocol (revision 26; external reference point)

FINAL's 100-question slice. Answer prompt: LongMemEval's own recommended reader (`con`, step by step), verbatim, its history slot = ICE's retrieved memory as FINAL built it; answered by GPT-4o-mini (gpt-4o-mini-2024-07-18, temperature 0, max 800). Judge: the official one (gpt-4o-2024-08-06, its prompts verbatim, temperature 0, max 10). Where ICE's last check withheld memory in FINAL (8 of 100), the question was read again from FINAL's kept store with that bar off (plain re-read reproduces FINAL: 8 of 8); 'as ICE decided' = those questions answered with the empty history ICE gave. ±~7 points at n = 100.

| lane | official | as ICE decided | mean prompt tokens |
|---|---|---|---|
| ICE | 86.0 | 84.0 | 6690 |
| ICE, 2K budget | 78.0 | 77.0 | 1752 |

| question type | ICE (n) | ICE, 2K budget (n) |
|---|---|---|
| abstention | 100.0 (6) | 66.7 (6) |
| knowledge-update | 80.0 (15) | 80.0 (15) |
| multi-session | 79.2 (24) | 70.8 (24) |
| single-session-assistant | 100.0 (11) | 90.9 (11) |
| single-session-preference | 66.7 (6) | 50.0 (6) |
| single-session-user | 92.3 (13) | 92.3 (13) |
| temporal-reasoning | 88.0 (25) | 80.0 (25) |

- withheld questions, full: official 5 of 8 correct, as ICE decided 3
- withheld questions, full_b2000: official 4 of 8 correct, as ICE decided 3
- calls: 216 answers (identical prompts answered once), 216 judgements; judge tokens 88297 in / 411 out

## F8a. LongMemEval-S: the 8 withheld questions answered again by Muse 1.2 with their memory shown (revision 30)

FINAL's own prompt, memory shown, judged by Muse 1.3 as FINAL's were. Of the 8: 4 right with memory, 3 as ICE decided (2 turned right, 1 turned wrong). ICE over the 100: 89.0 with memory shown on all, 88.0 as ICE decided.

## F8b. LongMemEval-S: Muse 1.2's answers (ICE's own prompt) under the official judge (revision 30)

An unofficial reader under LongMemEval's official judge (gpt-4o-2024-08-06). 'Memory shown' = FINAL's 100 ICE answers with the 8 questions ICE's last check withheld re-answered by Muse 1.2 with that memory in FINAL's own prompt; 'as ICE decided' = FINAL's 100 as they are (judged by Muse 1.3 in FINAL: 88.0).

| | official judge |
|---|---|
| memory shown | 92.0 |
| as ICE decided | 91.0 |

- the 8 withheld questions: 4 right with memory shown, 3 as ICE decided (official judge); Muse 1.3 on the 8 re-answers: 4 right

## F9. LoCoMo J, Mem0's judge (revisions 26-28; external reference points)

Mem0's ACCURACY_PROMPT verbatim (JSON mode, temperature 0) over revision 23's short answers to Mem0's memory-system prompt (ICE's retrieved memory only — no recent turns, no ICE system prompt), categories 1–4, 1,540 questions per condition. Category labels by size (Mem0's paper does not map them). FINAL's own LoCoMo J (Muse answering ICE's own prompt, Muse judging) is in Part B.

| answered by | judged by | condition | J | judged | unlabelled | mean prompt tokens (answer) | single-hop | multi-hop | temporal | open-domain |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT-4o-mini | gpt-4o-mini-2024-07-18 | ICE | 77.2 | 1540 | 0 | 15786 | 86.1 | 65.6 | 74.1 | 43.8 |
| GPT-4o-mini | gpt-4o-mini-2024-07-18 | ICE, 2K budget | 77.7 | 1540 | 0 | 2043 | 85.5 | 68.8 | 75.4 | 42.7 |
| GPT-4.1-mini | gpt-4.1-mini-2025-04-14 | ICE, 2K budget | 82.0 | 1540 | 0 | 2043 | 88.7 | 74.8 | 79.8 | 52.1 |
| Muse Spark 1.2 | gpt-4o-mini-2024-07-18 | ICE, 2K budget | 83.3 | 1540 | 0 | 0 | 88.7 | 77.3 | 84.1 | 51.0 |
| Muse Spark 1.2 | gpt-4o-mini-2024-07-18 | ICE | 86.0 | 1538 | 0 | 0 | 91.1 | 81.6 | 85.0 | 57.3 |

## F10. LongMemEval-S: plain vector with and without dates (revision 33; GPT-4o-mini reads, official GPT-4o judge)

FINAL's 100-question slice, LongMemEval's own reader prompt; ICE on the same frame is F8 (lme).

| condition | questions | official judge |
|---|---|---|
| plain vector, 2K | 100 | 79.0 |
| plain vector, dated | 100 | 90.0 |
| plain vector, dated, 2K | 99 | 87.9 |
| plain vector | 100 | 76.0 |

The same questions paired, ICE as it decided against plain vector:

| pair | questions | ICE | vector | only ICE right | only vector right | McNemar p |
|---|---|---|---|---|---|---|
| full vs bare_dated | 100 | 84.0 | 90.0 | 4 | 10 | 0.180 |
| full vs bare_vector | 100 | 84.0 | 76.0 | 15 | 7 | 0.134 |
| full_b2000 vs bare_dated_b2000 | 99 | 76.8 | 87.9 | 7 | 18 | 0.043 |

## F11. LoCoMo: plain vector at 2,000 tokens with and without dates (revisions 34-35; GPT-4o-mini answers, Mem0's J)

Mem0's memory-system prompt and judge as F9; ICE's rows there (ICE, ICE at 2K) are the comparison.

| condition | J | judged | F1 (Mem0's code) | BLEU-1 | single-hop | multi-hop | temporal | open-domain (J) |
|---|---|---|---|---|---|---|---|---|
| plain vector, dated, 2K | 71.9 | 1540 | 48.8 | 38.5 | 78.6 | 62.4 | 71.0 | 43.8 |
| plain vector, 2K | 64.3 | 1540 | 41.4 | 32.3 | 77.4 | 64.5 | 35.2 | 45.8 |

ICE at 2K minus dated plain vector at 2K, the same 1540 questions, 10 conversations resampled whole: +5.8 J [+4.2, +7.3].


## F12. WITHDRAWN revision 37, run by mistake (kept, not a result of the study)

Revision 37 (FINAL's saved Muse 1.2 answers re-judged by the public benchmarks' own judges) was withdrawn by the maintainer on 2026-12-03 before any call, and started by mistake on 2026-12-08 (free allowance only, nothing paid; docs/PROVENANCE.md 2026-12-08). Kept as it stands; not continued, not compared, not in the papers.

LongMemEval-S, official GPT-4o judge over FINAL's Muse 1.2 baseline answers (complete):

| condition | questions | official judge |
|---|---|---|
| plain vector | 100 | 82.0 |
| full context | 100 | 95.0 |
| all evidence sessions | 100 | 98.0 |

LoCoMo, Mem0's J (GPT-4o-mini) over FINAL's Muse 1.2 answers: PARTIAL, 2098 of 10,771 judged when it stopped at the free cap; no score is computed from a partial run.

# Part G — questions readers raised, answered from the saved grades (revision 31; exploratory)

No new model call. Nothing here replaces a pre-registered number.

## synthetic (S1–S7, S9): 1044 questions, 645 families

**G1. Partial credit.** ACC as registered (only 'correct') and counting 'partial' as correct; ICE minus each, 95% interval (families resampled whole).

| system | graded | strict | partial = correct | partials | uncertain | ICE minus, strict | ICE minus, partial = correct |
|---|---|---|---|---|---|---|---|
| ICE | 1041 | 88.9 | 90.7 | 18 | 0 | — | — |
| plain vector | 1041 | 87.6 | 89.6 | 21 | 0 | +1.4 [-0.4 … +3.1] | +1.1 [-0.4 … +2.6] |
| long context | 1035 | 85.2 | 87.2 | 20 | 0 | +3.9 [+1.9 … +5.8] | +3.7 [+2.0 … +5.4] |
| recent only | 1043 | 25.8 | 29.0 | 34 | 0 | +63.3 [+59.8 … +66.7] | +61.7 [+58.2 … +65.2] |
| A-Mem | 1043 | 80.9 | 83.3 | 25 | 0 | +8.1 [+5.8 … +10.4] | +7.4 [+5.4 … +9.5] |
| Mem0 | 1043 | 76.1 | 80.2 | 42 | 0 | +12.8 [+10.2 … +15.4] | +10.5 [+8.1 … +12.9] |
| Graphiti | 1043 | 63.9 | 70.7 | 70 | 0 | +25.0 [+21.8 … +28.3] | +20.1 [+17.1 … +23.1] |

**G2. Families as the unit.** Sign-flip test over whole families.

| ICE minus | families | questions | per question | p | family mean | p |
|---|---|---|---|---|---|---|
| plain vector | 643 | 1038 | 1.4 | 0.1460 | 3.2 | 0.0025 |
| long context | 641 | 1032 | 3.9 | 0.0001 | 5.7 | 0.0000 |

One history left out, ICE minus: plain vector −S1 +1.3 −S2 +1.4 −S3 +1.0 −S4 +2.8 −S5 +0.3 −S6 +2.0 −S7 +1.2 −S9 +0.7; long context −S1 +4.1 −S2 +4.2 −S3 +3.8 −S4 +3.2 −S5 +3.0 −S6 +4.4 −S7 +4.1 −S9 +4.2.

**G3. Which asks are scored.** ACC.

| asks | questions | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|---|
| every ask | 1044 | 88.9 | 87.6 | 85.2 | 25.8 | 80.9 | 76.1 | 63.9 |
| first ask | 645 | 87.2 | 83.4 | 82.1 | 26.8 | 79.7 | 74.2 | 62.9 |
| last ask | 645 | 87.1 | 84.3 | 80.4 | 20.5 | 78.3 | 72.4 | 58.9 |

**G4. Never said.** Declined, of the questions.

| group | questions | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|---|
| never in the conversation | 88 | 51 | 50 | 44 | 51 | 53 | 51 | 50 |
| asked before it was said | 23 | 14 | 14 | 13 | 20 | 13 | 13 | 14 |

**G5. Asked after a change:** 168 of 1044. ACC: ICE 88.0, plain vector 91.1, long context 91.6, recent only 29.3, A-Mem 78.0, Mem0 76.8, Graphiti 66.1.

## private (A, SW, LAP, ICE2, B): 346 questions, 233 families

**G1. Partial credit.** ACC as registered (only 'correct') and counting 'partial' as correct; ICE minus each, 95% interval (families resampled whole).

| system | graded | strict | partial = correct | partials | uncertain | ICE minus, strict | ICE minus, partial = correct |
|---|---|---|---|---|---|---|---|
| ICE | 343 | 63.0 | 83.4 | 70 | 0 | — | — |
| plain vector | 345 | 51.9 | 71.9 | 69 | 0 | +11.1 [+5.3 … +16.9] | +11.7 [+6.0 … +17.3] |
| long context | 345 | 57.1 | 78.0 | 72 | 0 | +5.9 [+0.3 … +11.6] | +5.6 [+1.2 … +9.9] |
| recent only | 346 | 7.5 | 16.2 | 30 | 0 | +55.4 [+48.5 … +62.0] | +67.1 [+60.4 … +73.3] |
| A-Mem | 346 | 41.3 | 60.1 | 65 | 0 | +21.6 [+14.9 … +28.3] | +23.3 [+16.6 … +29.9] |
| Mem0 | 346 | 19.7 | 51.7 | 111 | 0 | +43.1 [+36.3 … +49.9] | +31.5 [+24.6 … +38.2] |
| Graphiti | 345 | 12.8 | 34.5 | 75 | 0 | +50.3 [+43.4 … +57.0] | +49.1 [+41.6 … +56.5] |

**G2. Families as the unit.** Sign-flip test over whole families.

| ICE minus | families | questions | per question | p | family mean | p |
|---|---|---|---|---|---|---|
| plain vector | 231 | 342 | 11.1 | 0.0004 | 8.4 | 0.0044 |
| long context | 230 | 342 | 5.9 | 0.0603 | 2.7 | 0.3827 |

One history left out, ICE minus: plain vector −A +10.2 −SW +12.1 −LAP +10.3 −ICE2 +10.0 −B +13.0; long context −A +10.6 −SW +6.8 −LAP +5.2 −ICE2 +2.1 −B +4.0.

**G3. Which asks are scored.** ACC.

| asks | questions | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|---|
| every ask | 346 | 63.0 | 51.9 | 57.1 | 7.5 | 41.3 | 19.7 | 12.8 |
| first ask | 233 | 60.9 | 52.4 | 60.3 | 10.3 | 42.1 | 21.5 | 15.5 |
| last ask | 233 | 60.2 | 50.0 | 53.9 | 10.3 | 42.1 | 22.3 | 14.6 |

**G4. Never said.** Declined, of the questions.

| group | questions | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|---|
| never in the conversation | 24 | 7 | 11 | 8 | 14 | 12 | 11 | 15 |
| asked before it was said | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| private, without those the conversation answers | 20 | 7 | 11 | 8 | 13 | 12 | 11 | 14 |

**G5. Asked after a change:** 31 of 346. ACC: ICE 51.6, plain vector 58.1, long context 67.7, recent only 3.2, A-Mem 54.8, Mem0 22.6, Graphiti 9.7.

## G6b. The second human grader

Maintainer against the judge, advice questions out: {'n': 133, 'agree': 114, 'share': 0.8571, 'advice_items': 25}.
Second person, 50 answers: against the maintainer {'n': 48, 'agree': 48}, against the judge {'n': 50, 'agree': 48}; claims the check called invented, stated in the conversation by the second person: 27 of 33 decided.

## G6. The blind human sample by suite

| suite | system | answers | judge correct | human correct |
|---|---|---|---|
| private|all | 37 | 17 | 31 |
| private|bare_vector | 11 | 6 | 8 |
| private|full_default | 15 | 7 | 13 |
| private|long_context | 11 | 4 | 10 |
| synthetic|all | 121 | 95 | 98 |
| synthetic|bare_vector | 43 | 32 | 33 |
| synthetic|full_default | 36 | 29 | 31 |
| synthetic|long_context | 42 | 34 | 34 |

What the human gave the judge's grades: correct → correct 111, partial 1; incorrect → correct 6, incorrect 3, partial 25; partial → correct 12.

## G7. The classifier's training data and the private histories (revision 32; `classifier_overlap.py`)

The head was trained on 23,756 prompts (sharegpt 4,981, lmsys 4,866, personal 6,777, wildchat 5,009, icedev 1,194, synthetic 726, authored 203). Of 1,906 private test-history user turns long enough to compare, 1,527 are among them word for word (A 244/279, SW 3/115, LAP 89/99, ICE2 244/329, B 947/1084); of 615 evaluation questions, 0. Labels are topic, intent and context tags.

Retrained without every row of the 6 test conversations (2,789 rows), two seeds, against the shipped head; the same recipe on every row, two seeds, is the retraining noise. FINAL's saved tags reproduced on 344 of 346 questions. The rule said retrieve on 346.

| changed decisions | n | topic tags | intent tags | creative flag | fetch decision |
|---|---|---|---|---|---|
| questions, without the test conversations | 346 | 41 | 165 | 20 | 5 |
| questions, without the test conversations | 346 | 42 | 152 | 13 | 3 |
| questions, retraining noise | 346 | 7 | 63 | 1 | 0 |
| questions, retraining noise | 346 | 10 | 75 | 4 | 0 |
| turns, without the test conversations | 1969 | 234 | 1044 | 78 | — |
| turns, without the test conversations | 1969 | 224 | 1043 | 62 | — |
| turns, retraining noise | 1969 | 93 | 489 | 22 | — |
| turns, retraining noise | 1969 | 96 | 560 | 20 | — |

## G8. The baselines with dates (revision 33; exploratory)

Same retrieved pieces, ICE's own stamp in front of each, counted in the same budget. First minus second.

**synthetic (S1–S7, S9)**

| comparison | questions | first | second | difference [95%] | p (families) | view |
|---|---|---|---|---|---|---|
| ICE vs vector, dated | 1038 | 88.9 | 90.3 | -1.4 [-2.8 … +0.1] | 0.0823 | all |
| ICE vs long context, dated | 1034 | 89.0 | 88.9 | +0.1 [-1.6 … +1.8] | 1.0000 | all |
| ICE vs vector at 2K, dated | 1041 | 85.6 | 84.3 | +1.2 [-1.0 … +3.4] | 0.3147 | all |
| ICE vs vector | 1038 | 88.9 | 87.6 | +1.4 [-0.4 … +3.1] | 0.1460 | all |
| ICE vs long context | 1032 | 89.0 | 85.2 | +3.9 [+1.9 … +5.8] | 0.0001 | all |
| ICE vs vector at 2K | 1040 | 85.6 | 82.2 | +3.4 [+1.1 … +5.6] | 0.0044 | all |
| what dates add, vector | 1038 | 90.3 | 87.6 | +2.7 [+1.1 … +4.3] | 0.0008 | all |
| what dates add, long context | 1028 | 88.9 | 85.2 | +3.7 [+2.2 … +5.3] | 0.0000 | all |
| what dates add, vector at 2K | 1042 | 84.3 | 82.2 | +2.1 [+0.4 … +3.9] | 0.0247 | all |
| ICE vs vector, dated | 63 | 79.4 | 81.0 | -1.6 [-7.9 … +3.2] | 1.0000 | time |
| ICE vs long context, dated | 63 | 79.4 | 76.2 | +3.2 [-4.8 … +12.7] | 0.7233 | time |
| ICE vs vector at 2K, dated | 63 | 77.8 | 77.8 | +0.0 [-6.3 … +6.3] | 1.0000 | time |
| ICE vs vector | 63 | 79.4 | 39.7 | +39.7 [+27.0 … +52.4] | 0.0000 | time |
| ICE vs long context | 62 | 79.0 | 37.1 | +41.9 [+29.0 … +54.8] | 0.0000 | time |
| ICE vs vector at 2K | 63 | 77.8 | 36.5 | +41.3 [+28.6 … +54.0] | 0.0000 | time |
| what dates add, vector | 63 | 81.0 | 39.7 | +41.3 [+28.6 … +54.0] | 0.0000 | time |
| what dates add, long context | 62 | 75.8 | 37.1 | +38.7 [+25.8 … +51.6] | 0.0000 | time |
| what dates add, vector at 2K | 63 | 77.8 | 36.5 | +41.3 [+28.6 … +54.0] | 0.0000 | time |
| ICE vs vector, dated | 975 | 89.5 | 90.9 | -1.3 [-2.8 … +0.1] | 0.1009 | without time |
| ICE vs long context, dated | 971 | 89.6 | 89.7 | -0.1 [-1.9 … +1.6] | 1.0000 | without time |
| ICE vs vector at 2K, dated | 978 | 86.1 | 84.8 | +1.3 [-1.0 … +3.6] | 0.3084 | without time |
| ICE vs vector | 975 | 89.5 | 90.7 | -1.1 [-2.6 … +0.3] | 0.1751 | without time |
| ICE vs long context | 970 | 89.7 | 88.2 | +1.4 [-0.3 … +3.2] | 0.1334 | without time |
| ICE vs vector at 2K | 977 | 86.1 | 85.2 | +0.9 [-1.2 … +3.1] | 0.4714 | without time |
| what dates add, vector | 975 | 90.9 | 90.7 | +0.2 [-1.1 … +1.5] | 0.8715 | without time |
| what dates add, long context | 966 | 89.8 | 88.3 | +1.5 [+0.2 … +2.8] | 0.0391 | without time |
| what dates add, vector at 2K | 979 | 84.7 | 85.1 | -0.4 [-2.0 … +1.1] | 0.7042 | without time |

**private (A, SW, LAP, ICE2, B)**

| comparison | questions | first | second | difference [95%] | p (families) | view |
|---|---|---|---|---|---|---|
| ICE vs vector, dated | 343 | 63.0 | 50.7 | +12.2 [+6.2 … +18.3] | 0.0003 | all |
| ICE vs long context, dated | 340 | 62.6 | 57.1 | +5.6 [+0.3 … +10.9] | 0.0582 | all |
| ICE vs vector at 2K, dated | 346 | 50.6 | 30.3 | +20.2 [+12.8 … +27.6] | 0.0000 | all |
| ICE vs vector | 342 | 63.2 | 52.0 | +11.1 [+5.3 … +16.9] | 0.0004 | all |
| ICE vs long context | 342 | 62.9 | 57.0 | +5.9 [+0.3 … +11.6] | 0.0603 | all |
| ICE vs vector at 2K | 346 | 50.6 | 33.5 | +17.1 [+9.2 … +24.5] | 0.0001 | all |
| what dates add, vector | 344 | 50.9 | 52.0 | -1.2 [-4.8 … +2.4] | 0.6346 | all |
| what dates add, long context | 342 | 57.0 | 57.3 | -0.3 [-3.9 … +3.4] | 1.0000 | all |
| what dates add, vector at 2K | 346 | 30.3 | 33.5 | -3.2 [-6.4 … -0.3] | 0.0682 | all |
| ICE vs vector, dated | 61 | 55.7 | 44.3 | +11.5 [-3.3 … +27.0] | 0.2327 | time |
| ICE vs long context, dated | 60 | 55.0 | 55.0 | +0.0 [-15.6 … +16.1] | 1.0000 | time |
| ICE vs vector at 2K, dated | 61 | 31.1 | 31.1 | +0.0 [-15.2 … +14.8] | 1.0000 | time |
| ICE vs vector | 60 | 56.7 | 53.3 | +3.3 [-9.4 … +16.4] | 0.8089 | time |
| ICE vs long context | 61 | 55.7 | 52.5 | +3.3 [-13.3 … +20.3] | 0.8590 | time |
| ICE vs vector at 2K | 61 | 31.1 | 34.4 | -3.3 [-17.5 … +10.7] | 0.8248 | time |
| what dates add, vector | 60 | 45.0 | 53.3 | -8.3 [-19.1 … +1.8] | 0.2272 | time |
| what dates add, long context | 60 | 55.0 | 53.3 | +1.7 [-3.5 … +7.6] | 1.0000 | time |
| what dates add, vector at 2K | 61 | 31.1 | 34.4 | -3.3 [-11.7 … +4.6] | 0.6923 | time |
| ICE vs vector, dated | 282 | 64.5 | 52.1 | +12.4 [+5.9 … +19.1] | 0.0004 | without time |
| ICE vs long context, dated | 280 | 64.3 | 57.5 | +6.8 [+1.4 … +12.2] | 0.0254 | without time |
| ICE vs vector at 2K, dated | 285 | 54.7 | 30.2 | +24.6 [+16.2 … +32.9] | 0.0000 | without time |
| ICE vs vector | 282 | 64.5 | 51.8 | +12.8 [+6.3 … +19.4] | 0.0003 | without time |
| ICE vs long context | 281 | 64.4 | 58.0 | +6.4 [+0.4 … +12.3] | 0.0484 | without time |
| ICE vs vector at 2K | 285 | 54.7 | 33.3 | +21.4 [+12.6 … +30.4] | 0.0000 | without time |
| what dates add, vector | 284 | 52.1 | 51.8 | +0.4 [-3.5 … +4.1] | 1.0000 | without time |
| what dates add, long context | 282 | 57.5 | 58.2 | -0.7 [-4.9 … +3.6] | 0.8726 | without time |
| what dates add, vector at 2K | 285 | 30.2 | 33.3 | -3.2 [-6.7 … +0.0] | 0.1039 | without time |

## G9. Everyday questions (revision 34; exploratory)

47 questions, 31 with a fact a good reply must respect.

| system | replies | answers | consistent | fits | with a key fact | fits, of those |
|---|---|---|---|---|---|---|
| A-Mem | 47 | 93.6 | 72.3 | 61.7 | 31 | 48.4 |
| plain vector, 2K budget | 47 | 87.2 | 55.3 | 46.8 | 31 | 25.8 |
| plain vector | 47 | 91.5 | 85.1 | 74.5 | 31 | 67.7 |
| ICE, 2K budget | 47 | 91.5 | 66.0 | 55.3 | 31 | 35.5 |
| ICE | 47 | 95.7 | 74.5 | 59.6 | 31 | 45.2 |
| Graphiti | 47 | 91.5 | 72.3 | 53.2 | 31 | 35.5 |
| long context | 47 | 93.6 | 78.7 | 70.2 | 31 | 61.3 |
| Mem0 | 47 | 91.5 | 63.8 | 53.2 | 31 | 29.0 |
| recent only | 47 | 93.6 | 87.2 | 68.1 | 31 | 51.6 |

## G10. Exact prompt tokens through each history (provider's count)

**synthetic (S1–S7, S9)** — mean prompt tokens by quarter of the history's turns

| quarter | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|
| Q1 | 18306 | 20005 | 29592 | 5094 | 10027 | 5646 | 5421 |
| Q2 | 24591 | 27378 | 76652 | 4414 | 9472 | 4970 | 4789 |
| Q3 | 27598 | 30820 | 133296 | 4254 | 9666 | 4821 | 4656 |
| Q4 | 27755 | 31418 | 156075 | 4368 | 10080 | 4922 | 4739 |

ICE minus plain vector search, paired: first and last quarter

| history | quarter | pairs | ICE minus vector [95%] | ICE cheaper | ICE minus long context [95%] | ICE cheaper |
|---|---|---|---|---|---|---|
| S1 | first | 22 | -252 [[-1665, 723]] | 18.2 | -252 | 18.2 |
| S1 | last | 38 | -2,967 [[-3250, -2730]] | 100.0 | -50,072 | 100.0 |
| S2 | first | 9 | -1,902 [[-2199, -1585]] | 100.0 | -16,983 | 100.0 |
| S2 | last | 41 | -1,197 [[-1326, -1074]] | 100.0 | -147,735 | 100.0 |
| S3 | first | 8 | -2,359 [[-2870, -1861]] | 100.0 | -10,681 | 100.0 |
| S3 | last | 28 | -1,838 [[-2247, -1512]] | 100.0 | -69,350 | 100.0 |
| S4 | first | 35 | -2,909 [[-3130, -2699]] | 100.0 | -27,187 | 100.0 |
| S4 | last | 43 | -2,183 [[-3703, -1337]] | 100.0 | -212,679 | 100.0 |
| S5 | first | 24 | +267 [[-372, 813]] | 25.0 | +267 | 25.0 |
| S5 | last | 35 | -3,369 [[-3881, -2945]] | 100.0 | -55,698 | 100.0 |
| S6 | first | 17 | -98 [[-1120, 660]] | 23.5 | -210 | 27.8 |
| S6 | last | 27 | -10,772 [[-14257, -7449]] | 100.0 | -21,287 | 100.0 |
| S7 | first | 29 | -2,151 [[-2709, -1581]] | 75.9 | -4,726 | 75.9 |
| S7 | last | 20 | -2,382 [[-2571, -2194]] | 100.0 | -128,925 | 100.0 |
| S9 | first | 31 | -2,680 [[-3193, -2177]] | 87.1 | -21,179 | 87.1 |
| S9 | last | 70 | -4,828 [[-6653, -3338]] | 100.0 | -210,113 | 100.0 |

**private (A, SW, LAP, ICE2, B)** — mean prompt tokens by quarter of the history's turns

| quarter | ICE | plain vector | long context | recent only | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|---|---|
| Q1 | 23095 | 23848 | 144275 | 5987 | 69030 | 6549 | 6348 |
| Q2 | 26412 | 27101 | 174958 | 5199 | 34934 | 5767 | 5625 |
| Q3 | 28139 | 28631 | 205950 | 4723 | 31906 | 5286 | 5093 |
| Q4 | 28817 | 29116 | 225695 | 4294 | 28918 | 4841 | 4664 |

ICE minus plain vector search, paired: first and last quarter

| history | quarter | pairs | ICE minus vector [95%] | ICE cheaper | ICE minus long context [95%] | ICE cheaper |
|---|---|---|---|---|---|---|
| A | first | 3 | -1,252 [[-1689, -977]] | 100.0 | -29,563 | 100.0 |
| A | last | 42 | -673 [[-810, -551]] | 100.0 | -215,667 | 100.0 |
| SW | first | 0 | — | — | — | — |
| SW | last | 12 | -955 [[-1171, -735]] | 100.0 | -57,465 | 100.0 |
| LAP | first | 0 | — | — | — | — |
| LAP | last | 5 | -1,713 [[-2182, -1193]] | 100.0 | -74,348 | 100.0 |
| ICE2 | first | 14 | -235 [[-436, -31]] | 71.4 | -202,899 | 100.0 |
| ICE2 | last | 47 | +625 [[299, 964]] | 36.2 | -209,150 | 100.0 |
| B | first | 18 | -1,073 [[-1348, -817]] | 94.4 | -72,889 | 94.4 |
| B | last | 42 | -462 [[-634, -278]] | 78.6 | -217,376 | 100.0 |

**Tokens per fully correct answer**

synthetic (S1–S7, S9)

| system | tokens | ACC | tokens per correct |
|---|---|---|---|
| ICE | 25229 | 88.9 | 28363 |
| plain vector | 28214 | 87.6 | 32205 |
| long context | 106415 | 85.2 | 124874 |
| recent only | 4474 | 25.8 | 17346 |
| A-Mem | 9793 | 80.9 | 12102 |
| Mem0 | 5031 | 76.1 | 6609 |
| Graphiti | 4846 | 63.9 | 7578 |
| ICE, 2K budget | 6018 | 85.6 | 7030 |
| plain vector, 2K budget | 6393 | 82.2 | 7782 |

private (A, SW, LAP, ICE2, B)

| system | tokens | ACC | tokens per correct |
|---|---|---|---|
| ICE | 27607 | 63.0 | 43839 |
| plain vector | 28077 | 51.9 | 54116 |
| long context | 202676 | 57.1 | 354940 |
| recent only | 4750 | 7.5 | 63216 |
| A-Mem | 34908 | 41.3 | 84464 |
| Mem0 | 5307 | 19.7 | 27005 |
| Graphiti | 5128 | 12.8 | 40211 |
| ICE, 2K budget | 6659 | 50.6 | 13166 |
| plain vector, 2K budget | 6710 | 33.5 | 20013 |

## G11. Intervals readers missed (2026-12-03; exploratory)

BEAM: conversations resampled whole. Distance: question families resampled whole. 95%.

**BEAM 100K**

| condition | questions | conversations | score | 95% |
|---|---|---|---|---|
| plain vector | 399 | 20 | 0.776 | 0.759 … 0.792 |
| ICE | 399 | 20 | 0.744 | 0.725 … 0.763 |
| long context | 400 | 20 | 0.770 | 0.752 … 0.787 |

| ICE minus | questions | difference | 95% |
|---|---|---|---|
| plain vector | 399 | -0.032 | -0.048 … -0.015 |
| long context | 399 | -0.025 | -0.046 … -0.002 |

**BEAM 500K**

| condition | questions | conversations | score | 95% |
|---|---|---|---|---|
| plain vector | 99 | 5 | 0.744 | 0.699 … 0.795 |
| ICE | 100 | 5 | 0.726 | 0.701 … 0.752 |
| long context | 99 | 5 | 0.480 | 0.405 … 0.559 |

| ICE minus | questions | difference | 95% |
|---|---|---|---|
| plain vector | 99 | -0.020 | -0.050 … +0.012 |
| long context | 99 | +0.250 | +0.153 … +0.328 |

**ACC by distance — synthetic (S1–S7, S9)**

| evidence | questions (families) | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|
| <32K | 601 (462) | 93.7 [91.5 … 95.6] | 89.7 [87.1 … 92.0] | 89.8 [87.3 … 92.1] | +4.0 [1.8 … 6.3], p 0.0009 | +3.9 [1.5 … 6.3], p 0.0032 |
| 32K-128K | 373 (341) | 93.8 [91.3 … 96.2] | 94.3 [92.0 … 96.5] | 93.8 [91.1 … 96.2] | -0.5 [-2.9 … 1.9], p 0.8167 | +0.3 [-2.2 … 2.9], p 1.0 |
| 128K-512K | 75 (69) | 85.3 [76.0 … 93.3] | 91.9 [84.2 … 98.6] | 71.2 [61.0 … 81.4] | -6.8 [-13.9 … 0.0], p 0.1258 | +15.1 [4.3 … 25.3], p 0.0131 |
| >512K | 0 (0) | — | — | — | — | — |

**ACC by distance — private (A, SW, LAP, ICE2, B)**

| evidence | questions (families) | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|
| <32K | 12 (10) | 83.3 [63.6 … 100.0] | 100.0 [100.0 … 100.0] | 91.7 [76.9 … 100.0] | -16.7 [-36.4 … 0.0], p 0.5026 | -8.3 [-27.3 … 0.0], p 1.0 |
| 32K-128K | 149 (140) | 67.3 [59.5 … 75.0] | 60.4 [52.4 … 68.2] | 68.9 [61.2 … 76.3] | +6.8 [-1.4 … 15.3], p 0.1526 | -1.4 [-9.0 … 6.9], p 0.8655 |
| 128K-512K | 121 (103) | 66.1 [57.0 … 75.0] | 43.3 [34.2 … 52.5] | 60.3 [51.3 … 69.2] | +23.3 [14.5 … 32.5], p 0.0001 | +5.8 [-2.5 … 14.4], p 0.2673 |
| >512K | 40 (33) | 51.3 [33.3 … 69.2] | 35.0 [18.4 … 52.8] | 7.5 [0.0 … 16.2] | +15.4 [-2.6 … 34.2], p 0.1833 | +43.6 [23.7 … 63.4], p 0.0002 |

# Part H — deferred runs, Qwen4 reader and GLM judge (added 2026-12-20; its own set-up)

## H1. DEFERRED_QWEN_GLM (deferred_results.py)

### Deferred runs: Qwen4 reader, GLM judge (Z4, 20 Dec 2026)

**Its own set-up, never mixed with FINAL's Muse numbers.** Reader Qwen4 35B A3B, low thinking; judge GLM 5.3 Flash, low thinking (92.1% agreement with the human verdicts, round 4: MINI_JUDGE_GLM.json); right/wrong only, no claim checks. Six people (public) and synthetic S9. Per answer, ungraded left out and counted; 95% intervals resample question families whole; paired differences on the same asks, exact McNemar p. Generated by `deferred_results.py`.

#### 1. Six people, five systems (all asks, all points)

| system | answers | % correct | 95% CI | % correct or partial | 95% CI | prompt tokens | ungraded |
|---|---|---|---|---|---|---|---|
| ICE | 1388 | 60.1 | [55.9, 64.2] | 79.7 | [76.4, 82.9] | 31548 | 2 (0.1%) |
| vector search | 1389 | 47.4 | [42.9, 51.9] | 65.8 | [61.6, 69.9] | 32504 | 1 (0.1%) |
| A-Mem | 1390 | 42.4 | [37.8, 47.0] | 60.7 | [56.5, 65.1] | 17735 | 0 (0.0%) |
| Mem0 | 1389 | 30.7 | [26.6, 34.9] | 54.5 | [50.0, 59.0] | 3460 | 1 (0.1%) |
| Graphiti | 1389 | 16.1 | [13.1, 19.3] | 29.7 | [25.9, 33.7] | 3263 | 1 (0.1%) |

Per person, % correct:

| person | ICE | vector search | A-Mem | Mem0 | Graphiti |
|---|---|---|---|---|---|
| STORY | 59.8 | 32.2 | 39.3 | 22.9 | 13.1 |
| NOVEL | 67.4 | 61.0 | 55.3 | 38.6 | 24.2 |
| VIDEO | 58.8 | 43.8 | 38.2 | 28.1 | 18.2 |
| CIRCUIT | 56.9 | 55.3 | 43.5 | 40.1 | 14.1 |
| STUDENT | 66.5 | 50.0 | 38.9 | 31.1 | 14.4 |
| DEMAND | 51.2 | 40.8 | 35.7 | 21.1 | 11.7 |

Paired, % correct, same asks:

| difference | asks | points | 95% CI | McNemar p | only a right / only b right | lowest person | highest person |
|---|---|---|---|---|---|---|---|
| ICE − vector search | 1387 | +12.7 | [+8.8, +16.7] | 2.8e-20 | 275/99 | 1.5 | 27.4 |
| ICE − A-Mem | 1388 | +17.6 | [+13.7, +21.7] | 1.6e-35 | 328/83 | 12.1 | 27.4 |
| ICE − Mem0 | 1387 | +29.4 | [+24.9, +34.1] | 4.1e-77 | 474/66 | 16.8 | 36.8 |
| ICE − Graphiti | 1387 | +44.0 | [+39.3, +48.6] | 3.5e-139 | 656/46 | 39.4 | 52.0 |
| A-Mem − vector search | 1389 | -5.0 | [-9.1, -0.9] | 0.00019 | 132/201 | -11.8 | 7.1 |
| vector search − Mem0 | 1388 | +16.7 | [+12.5, +21.1] | 3.2e-31 | 325/93 | 9.4 | 22.4 |

ICE − vector search by whose words the evidence is (Qwen set-up, the Muse split in BREAKDOWNS):

| evidence said by | asks | points | 95% CI | McNemar p |
|---|---|---|---|---|
| the user | 330 | +3.6 | [-4.0, +11.5] | 0.22 |
| the assistant | 734 | +20.4 | [+14.7, +26.5] | 1.2e-23 |
| both | 169 | +13.6 | [+5.3, +22.9] | 0.00029 |

#### 2. Same asks, FINAL's set-up (Muse reader, Muse judge) against this one

|  | asks | Muse / Muse | Qwen4 / GLM | same verdict % / per person |
|---|---|---|---|---|
| ICE | 1385 | 61.2 [56.9, 65.3] | 60.1 [56.0, 64.3] | 81.4 |
| vector search | 1387 | 50.7 [46.0, 55.4] | 47.4 [42.9, 51.9] | 85.2 |
| ICE − vector, Muse / Muse | 1382 | +10.3 [+6.1, +14.4] | p 1.3e-13 | STORY +21.6 NOVEL +4.9 VIDEO +9.9 CIRCUIT -0.4 STUDENT +14.6 DEMAND +12.7 |
| ICE − vector, Qwen4 / GLM | 1382 | +12.5 [+8.6, +16.5] | p 8.9e-20 | STORY +27.3 NOVEL +6.5 VIDEO +14.8 CIRCUIT +1.5 STUDENT +15.7 DEMAND +10.3 |

#### 3. Four points of the history (the re-asks at 25/50/75/100%)

Only the asks re-asked at the four points; the six people's original asks carry no point.

|  | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE, Muse / Muse | 67.1 [56.6, 77.6] (n 76) | 66.7 [59.3, 74.0] (n 150) | 60.1 [54.5, 66.0] (n 288) | 55.9 [51.1, 60.7] (n 417) |
| vector search, Muse / Muse | 60.0 [48.0, 70.7] (n 75) | 54.0 [46.0, 62.0] (n 150) | 47.9 [42.4, 53.8] (n 290) | 47.7 [42.9, 52.5] (n 417) |
| ICE, Qwen4 / GLM | 64.5 [53.9, 75.0] (n 76) | 63.3 [55.3, 70.7] (n 150) | 58.3 [52.4, 64.1] (n 290) | 55.9 [51.1, 60.7] (n 417) |
| vector search, Qwen4 / GLM | 57.9 [46.1, 68.4] (n 76) | 52.7 [44.7, 60.7] (n 150) | 45.7 [40.1, 51.6] (n 289) | 43.2 [38.4, 48.0] (n 417) |
| A-Mem, Qwen4 / GLM | 55.3 [43.4, 65.8] (n 76) | 47.3 [39.3, 55.3] (n 150) | 43.1 [37.2, 49.0] (n 290) | 40.3 [35.5, 44.8] (n 417) |
| Mem0, Qwen4 / GLM | 30.3 [19.7, 40.8] (n 76) | 39.3 [31.3, 47.3] (n 150) | 29.3 [24.1, 34.5] (n 290) | 29.5 [25.2, 33.8] (n 417) |
| Graphiti, Qwen4 / GLM | 9.2 [4.0, 15.8] (n 76) | 16.7 [10.7, 22.7] (n 150) | 18.0 [13.8, 22.5] (n 289) | 19.4 [15.8, 23.3] (n 417) |
| ICE − vector, Muse / Muse | +6.7 [-4.0, +18.7] | +12.7 [+5.3, +20.7] | +11.8 [+5.9, +17.7] | +8.2 [+3.1, +13.0] |
| ICE − vector, Qwen4 / GLM | +6.6 [-4.0, +17.1] | +10.7 [+3.3, +18.0] | +12.8 [+6.9, +18.7] | +12.7 [+7.9, +17.5] |

#### 4b. What is stored x whether it is reranked, at 2K (six people, last-point asks)

| version | % correct | answers | prompt tokens | ungraded |
|---|---|---|---|---|
| messages, not reranked | 20.9 [17.0, 25.2] | 377 | 4645 | 0 |
| messages, reranked | 33.2 [28.4, 37.9] | 380 | 4664 | 0 |
| exchanges, not reranked | 14.0 [10.5, 17.6] | 380 | 4461 | 0 |
| exchanges, reranked | 34.6 [29.8, 39.3] | 379 | 4458 | 1 |

| step | asks | points | 95% CI | McNemar p |
|---|---|---|---|---|
| the reranker, on messages | 377 | +12.5 | [+8.2, +16.7] | 2.3e-08 |
| the reranker, on exchanges | 379 | +20.6 | [+15.8, +25.3] | 3.1e-15 |
| exchanges against messages, not reranked | 377 | -6.9 | [-11.4, -2.6] | 0.0038 |
| exchanges against messages, reranked | 379 | +1.3 | [-3.7, +6.3] | 0.68 |
| small version against messages, reranked | 379 | +5.0 | [+0.0, +10.3] | 0.07 |
| ICE as shipped against messages, reranked | 380 | +6.0 | [+1.1, +11.1] | 0.027 |

#### 4. ICE's parts at a real 2,000-token budget (six people, last-point questions)

| version | answers | % correct | 95% CI | % correct or partial | prompt tokens | ungraded | prompt identical to small |
|---|---|---|---|---|---|---|---|
| ICE as shipped | 380 | 39.2 | [34.5, 44.2] | 62.9 | 4489 | 0 | 0/379 |
| meaning search, reranked | 379 | 34.6 | [29.8, 39.3] | 57.0 | 4458 | 1 | 216/379 |
| meaning search, not reranked | 380 | 14.0 | [10.5, 17.6] | 25.0 | 4461 | 0 | 0/379 |
| meaning + keywords, not reranked | 380 | 19.2 | [15.3, 23.2] | 32.1 | 4460 | 0 | 0/379 |
| small version (meaning + keywords + reranker) | 379 | 38.3 | [33.5, 43.3] | 60.4 | 4451 | 1 | — |
| small + facts (codex) | 379 | 39.6 | [34.6, 44.6] | 66.8 | 4417 | 1 | 0/378 |
| small + fetch decision | 379 | 38.3 | [33.5, 43.3] | 60.4 | 4451 | 1 | 379/379 |
| small + time search | 379 | 38.3 | [33.5, 43.3] | 60.4 | 4451 | 1 | 377/379 |
| small + standing notes and merges | 380 | 38.2 | [33.4, 43.2] | 62.4 | 4519 | 0 | 0/379 |
| small + everything | 380 | 41.8 | [36.8, 46.8] | 67.6 | 4486 | 0 | 0/379 |

Smallest difference a step could detect (80% power, 2.8 standard errors from its own interval): median 5.7 points, 4.0 to 7.3 over 9 steps.

Each part's step, paired, % correct:

| what it measures | difference | asks | points | 95% CI | McNemar p | only first right / only second | same prompt |
|---|---|---|---|---|---|---|---|
| the reranker, on meaning search alone | meaning search, reranked − meaning search, not reranked | 379 | +20.6 | [+15.8, +25.3] | 3.1e-15 | 92/14 | 1 |
| keywords, without the reranker | meaning + keywords, not reranked − meaning search, not reranked | 380 | +5.3 | [+1.8, +8.7] | 0.0055 | 34/14 | 71 |
| the reranker, on meaning + keywords | small version (meaning + keywords + reranker) − meaning + keywords, not reranked | 379 | +19.0 | [+14.0, +24.3] | 5.3e-12 | 93/21 | 0 |
| keywords, with the reranker | small version (meaning + keywords + reranker) − meaning search, reranked | 379 | +3.7 | [+1.1, +6.6] | 0.02 | 23/9 | 216 |
| facts (codex) added | small + facts (codex) − small version (meaning + keywords + reranker) | 378 | +1.3 | [-2.6, +5.3] | 0.6 | 32/27 | 0 |
| fetch decision added | small + fetch decision − small version (meaning + keywords + reranker) | 379 | +0.0 | [+0.0, +0.0] | 1 | 0/0 | 379 |
| time search added | small + time search − small version (meaning + keywords + reranker) | 379 | +0.0 | [+0.0, +0.0] | 1 | 0/0 | 377 |
| standing notes and merges added | small + standing notes and merges − small version (meaning + keywords + reranker) | 379 | +0.0 | [-3.2, +2.9] | 1 | 17/17 | 0 |
| everything added | small + everything − small version (meaning + keywords + reranker) | 379 | +3.7 | [-0.5, +7.9] | 0.098 | 38/24 | 0 |
| ICE as shipped against small + everything (should be ~0) | ICE as shipped − small + everything | 380 | -2.6 | [-5.8, +0.5] | 0.14 | 14/24 | 124 |
| everything ICE ships, beyond the small version | ICE as shipped − small version (meaning + keywords + reranker) | 379 | +1.1 | [-3.4, +5.5] | 0.72 | 38/34 | 0 |
| what 2K costs ICE | ICE at 2K − ICE as shipped (full budget, section 1) | 380 | -15.0 | [-20.0, -10.0] | 1.5e-08 | 23/80 | 1 |
| ICE at 2K against vector at full budget | ICE at 2K − vector search (section 1) | 380 | -0.5 | [-6.0, +4.7] | 0.92 | 54/56 | 0 |
| ICE at 2K against A-Mem (~17,735 prompt tokens) | ICE at 2K − A-Mem (section 1) | 380 | +4.5 | [-0.5, +9.5] | 0.1 | 57/40 | 0 |
| ICE at 2K against Mem0 (~3,460 prompt tokens) | ICE at 2K − Mem0 (section 1) | 380 | +16.8 | [+11.6, +22.1] | 1.3e-09 | 89/25 | 0 |
| ICE at 2K against Graphiti (~3,263 prompt tokens) | ICE at 2K − Graphiti (section 1) | 380 | +31.1 | [+25.8, +36.3] | 3.1e-27 | 128/10 | 0 |

#### 5. S9: ICE without its reranker, the lost rescue put back (memory always fetched)

Whole ICE 82.7% [77.6, 87.5], fixed row 82.6% [77.5, 87.4]; ungraded {'loo_rerank_fetch': 1}.

|  | asks | fixed − whole | 95% CI | McNemar p |
|---|---|---|---|---|
| all asks | 270 | +0.0 | [-4.0, +3.9] | 1 |
| the 27 asks read again | 27 | +0.0 | [-11.1, +11.1] | 1 |
| the rest (reranker off, same read as before) | 243 | +0.0 | [-4.2, +4.3] | 1 |
| FINAL, Muse: reranker off WITH the lost rescue, all | 270 | -8.2 | [-12.5, -4.4] | 0.0003 |
| FINAL, Muse: the asks that still got memory | 249 | -2.0 | [-5.3, +0.8] | 0.2998 |

#### 6. Six people: the same 2K budget on every ask, and the no-memory floor

Every system on the six people's asks, with ICE and vector search also at a 2,000-token memory budget (ICE rebuilt at 2K by ice_2k.py, vector search's saved ranking cut at 2K), and no memory at all (the recent turns only).

| system | answers | % correct | 95% CI | % correct or partial | prompt tokens | ungraded |
|---|---|---|---|---|---|---|
| ICE, full budget | 1388 | 60.1 | [55.9, 64.2] | 79.7 | 31,548 | 2 |
| vector search, full budget | 1389 | 47.4 | [42.9, 51.9] | 65.8 | 32,504 | 1 |
| ICE at 2K | 1373 | 49.5 | [45.2, 53.8] | 69.6 | 4,537 | 17 |
| vector search at 2K | 1378 | 31.8 | [27.6, 36.1] | 45.6 | 4,870 | 12 |
| A-Mem | 1390 | 42.4 | [37.8, 47.0] | 60.7 | 17,735 | 0 |
| Mem0 | 1389 | 30.7 | [26.6, 34.9] | 54.5 | 3,460 | 1 |
| Graphiti | 1389 | 16.1 | [13.1, 19.3] | 29.7 | 3,263 | 1 |
| no memory (recent turns only) | 1370 | 11.2 | [8.6, 13.9] | 14.0 | 2,840 | 20 |

Paired, % correct, same asks:

| difference | asks | points | 95% CI | McNemar p | only first right / only second | lowest person | highest person |
|---|---|---|---|---|---|---|---|
| ICE at 2K − vector search at 2K | 1366 | +17.4 | [+13.5, +21.4] | 2.9e-35 | 315/77 | 12.2 | 23.9 |
| ICE, full budget − vector search, full budget | 1387 | +12.7 | [+8.8, +16.7] | 2.8e-20 | 275/99 | 1.5 | 27.4 |
| ICE at 2K − ICE, full budget | 1371 | -10.8 | [-14.4, -7.4] | 9.1e-17 | 88/236 | -17.2 | -1.1 |
| vector search at 2K − vector search, full budget | 1377 | -15.6 | [-19.3, -12.1] | 3e-36 | 51/266 | -22.7 | -2.6 |
| ICE at 2K − A-Mem | 1373 | +7.0 | [+2.9, +11.1] | 6.4e-07 | 232/136 | 1.0 | 15.0 |
| ICE at 2K − Mem0 | 1372 | +18.7 | [+14.4, +23.0] | 1.2e-36 | 345/89 | 10.0 | 27.7 |
| ICE at 2K − Graphiti | 1372 | +33.4 | [+28.8, +38.0] | 1.3e-94 | 512/54 | 23.3 | 42.0 |
| vector search at 2K − A-Mem | 1378 | -10.7 | [-14.6, -6.9] | 2.4e-18 | 74/222 | -13.2 | -4.5 |
| vector search at 2K − Mem0 | 1377 | +1.1 | [-3.0, +5.2] | 0.44 | 169/154 | -6.9 | 6.7 |
| vector search at 2K − Graphiti | 1377 | +15.7 | [+11.5, +20.0] | 1.6e-31 | 289/73 | 6.9 | 20.2 |
| ICE, full budget − no memory (recent turns only) | 1368 | +49.0 | [+44.3, +53.7] | 6.2e-162 | 708/37 | 43.0 | 55.8 |
| vector search, full budget − no memory (recent turns only) | 1369 | +35.9 | [+31.2, +40.7] | 1.8e-115 | 523/32 | 20.5 | 48.8 |
| ICE at 2K − no memory (recent turns only) | 1355 | +38.1 | [+33.4, +42.9] | 9e-119 | 555/38 | 28.4 | 54.3 |
| vector search at 2K − no memory (recent turns only) | 1361 | +20.5 | [+16.4, +24.7] | 4.8e-59 | 310/31 | 15.3 | 30.2 |
| A-Mem − no memory (recent turns only) | 1370 | +31.0 | [+26.3, +35.8] | 5.1e-98 | 456/31 | 25.8 | 43.4 |
| Mem0 − no memory (recent turns only) | 1369 | +19.4 | [+15.4, +23.5] | 7.7e-57 | 293/28 | 11.0 | 27.5 |
| Graphiti − no memory (recent turns only) | 1369 | +4.5 | [+2.4, +6.8] | 4.9e-08 | 96/34 | 1.1 | 11.6 |

At the four points (section 3's asks), % correct:

|  | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE at 2K | 65.8 [55.3, 76.3] (n 76) | 56.2 [47.9, 64.4] (n 146) | 49.5 [43.9, 55.4] (n 285) | 42.9 [38.1, 47.7] (n 415) |
| vector search at 2K | 48.0 [36.0, 58.7] (n 75) | 37.8 [30.4, 46.0] (n 148) | 31.7 [26.6, 37.2] (n 290) | 28.0 [23.7, 32.4] (n 414) |
| no memory (recent turns only) | 8.1 [2.7, 14.9] (n 74) | 12.7 [7.3, 18.0] (n 150) | 12.6 [9.1, 16.5] (n 285) | 13.1 [10.0, 16.5] (n 412) |
| ICE at 2K − vector search at 2K | +17.3 [+5.3, +29.3] | +17.2 [+9.0, +25.5] | +17.2 [+11.2, +23.5] | +15.0 [+10.2, +19.7] |

#### 7. Made-up claims (STORY and NOVEL only)

See CLAIMS_SIDE.md: the claim check over-flags (ALL_RESULTS D2: 94 of 105 decidable 'invented' flags were stated in the conversation), so it is a side table, not a result.

#### 8. Prompts that need no memory (controls, six people)

Each memory's reply to a small-talk or general-knowledge prompt against the reply with recent turns only (no memory), judged blind in both orders by the same GLM judge (`grade.py --controls-only`); a verdict counts only when both orders agree. ICE gave memory to 152 of 199 of these prompts (its fetch decision; the same at 2K). Net: better minus worse, per prompt.

| memory | prompts | % better with memory | 95% CI | % worse with memory | 95% CI | % tie or split | same reply | net (95% CI) |
|---|---|---|---|---|---|---|---|---|
| ICE | 195 | 36.9 | [30.3, 43.6] | 26.7 | [20.5, 32.8] | 34.4 | 4 | +10.3 [-1.0, +21.0] |
| vector search | 196 | 31.6 | [25.0, 38.3] | 30.1 | [24.0, 36.7] | 38.3 | 0 | +1.5 [-9.7, +12.2] |
| A-Mem | 197 | 36.0 | [29.4, 42.6] | 27.4 | [21.3, 34.0] | 36.5 | 0 | +8.6 [-2.5, +19.3] |
| Mem0 | 197 | 26.9 | [20.8, 33.0] | 32.0 | [25.4, 38.6] | 41.1 | 0 | -5.1 [-16.2, +5.6] |
| Graphiti | 196 | 20.4 | [14.8, 26.0] | 42.9 | [36.2, 50.0] | 36.2 | 1 | -22.4 [-33.2, -11.7] |
| ICE at 2K | 196 | 29.1 | [23.0, 35.7] | 34.2 | [27.6, 40.8] | 36.7 | 0 | -5.1 [-15.8, +6.1] |
| vector search at 2K | 194 | 24.2 | [18.6, 30.4] | 32.0 | [25.8, 38.7] | 43.8 | 0 | -7.7 [-18.6, +2.6] |

Paired on the same prompts (points):

|  | prompts | worse-with-memory difference | net difference |
|---|---|---|---|
| ICE − vector search | 193 | -3.6 [-11.4, +4.2] | +9.3 [-3.1, +21.8] |
| ICE − A-Mem | 194 | -1.0 [-9.3, +7.2] | +2.6 [-10.8, +16.0] |
| ICE − Mem0 | 194 | -5.1 [-12.9, +2.6] | +15.5 [+3.1, +27.8] |
| ICE − Graphiti | 194 | -16.5 [-24.7, -8.2] | +33.5 [+20.6, +46.4] |
| ICE at 2K − vector search at 2K | 193 | +2.1 [-6.7, +10.9] | +3.1 [-10.4, +16.6] |


## H2. CLAIMS_SIDE (claims_side.py)

### Made-up claims, side table (STORY and NOVEL)

Written by `experiments/final/claims_side.py`; do not edit by hand. Reader Qwen4 35B A3B, claim check GLM 5.3 Flash; per answer.

| system | answers | % with an 'invented' flag | % after the mechanical recheck | % with a real invention (human-calibrated) |
|---|---|---|---|---|
| ICE | 529 | 49.1 | 40.8 | 7.8 |
| vector | 531 | 61.6 | 52.7 | 11.3 |
| A-Mem | 531 | 56.3 | 51.8 | 10.7 |
| Mem0 | 529 | 59.0 | 54.3 | 11.2 |
| Graphiti | 531 | 74.8 | 70.4 | 15.3 |

# Part I — every other result file, as its own script wrote it (added 2026-12-20)

Copied from `experiments/final/results/` each time this file is generated; each file's own script owns it (re-run that script to change it, never here). Set-ups differ between files: each file says its own.

## I1. BREAKDOWNS (breakdowns.py, what_is_asked.py)

### Breakdowns of full LSREP

Written by `experiments/final/breakdowns.py`; do not edit by hand. Exploratory: every score was known.

#### six people, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| 32K to 64K | 15 | 15 | 80.0 | 66.7 | 80.0 | +13.3 [-6.7, +40.0] | +0.0 [+0.0, +0.0] | 92.9 | 100.0 |
| 64K to 128K | 59 | 41 | 72.9 | 58.6 | 71.2 | +13.8 [+0.0, +28.8] | +1.7 [-12.1, +15.8] | 96.9 | 89.3 |
| 128K to 256K | 132 | 108 | 72.0 | 66.7 | 74.2 | +5.3 [-3.2, +14.2] | -2.3 [-9.7, +4.7] | 96.4 | 87.9 |
| 256K to 512K | 497 | 265 | 65.1 | 54.5 | 51.6 | +10.5 [+4.9, +15.9] | +13.3 [+6.9, +19.3] | 91.9 | 75.2 |
| over 512K | 683 | 352 | 54.5 | 43.7 | 31.1 | +10.6 [+5.6, +15.6] | +23.2 [+18.1, +27.9] | 85.0 | 61.6 |

#### private, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| 32K to 64K | 17 | 17 | 75.0 | 70.6 | 70.6 | +6.2 [-12.5, +25.0] | +6.2 [-12.5, +25.0] | 100.0 | 96.9 |
| 64K to 128K | 83 | 61 | 83.1 | 71.1 | 77.1 | +12.0 [+3.8, +20.7] | +6.0 [-2.5, +14.5] | 96.8 | 86.4 |
| 128K to 256K | 135 | 71 | 64.2 | 46.6 | 68.7 | +17.4 [+5.4, +29.8] | -4.5 [-14.0, +4.7] | 95.6 | 80.0 |
| 256K to 512K | 167 | 129 | 62.9 | 53.3 | 62.1 | +9.6 [+1.1, +18.0] | +0.6 [-7.9, +9.2] | 91.5 | 79.9 |
| over 512K | 346 | 134 | 54.1 | 42.6 | 27.9 | +11.3 [+4.1, +19.2] | +26.0 [+18.9, +33.0] | 83.2 | 57.5 |

#### real people, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| 32K to 64K | 32 | 32 | 77.4 | 68.8 | 75.0 | +9.7 [-6.5, +25.8] | +3.2 [-6.5, +12.9] | 96.7 | 98.3 |
| 64K to 128K | 142 | 102 | 78.9 | 66.0 | 74.7 | +12.8 [+5.2, +20.8] | +4.2 [-3.4, +11.8] | 96.8 | 87.6 |
| 128K to 256K | 267 | 179 | 68.0 | 56.6 | 71.4 | +11.4 [+3.9, +18.7] | -3.4 [-9.6, +2.3] | 96.0 | 83.9 |
| 256K to 512K | 664 | 394 | 64.6 | 54.2 | 54.2 | +10.3 [+5.6, +14.9] | +10.1 [+4.8, +15.2] | 91.8 | 76.4 |
| over 512K | 1029 | 486 | 54.3 | 43.3 | 30.0 | +10.8 [+6.7, +14.8] | +24.2 [+20.1, +28.3] | 84.3 | 60.2 |

#### synthetic, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| under 32K | 221 | 129 | 95.9 | 97.3 | 97.7 | -1.4 [-3.9, +0.9] | -1.9 [-4.3, +0.0] | 88.7 | 97.7 |
| 32K to 64K | 414 | 243 | 91.8 | 93.7 | 93.4 | -1.9 [-3.9, +0.0] | -1.2 [-3.3, +1.0] | 94.7 | 98.5 |
| 64K to 128K | 599 | 377 | 92.8 | 93.3 | 94.0 | -0.5 [-2.2, +1.2] | -1.2 [-3.0, +0.5] | 96.7 | 98.1 |
| 128K to 256K | 738 | 369 | 89.8 | 91.1 | 91.4 | -1.2 [-2.9, +0.5] | -1.7 [-3.7, +0.4] | 97.1 | 98.5 |
| 256K to 512K | 425 | 289 | 82.1 | 86.8 | 51.9 | -4.7 [-8.3, -1.1] | +30.1 [+23.9, +36.2] | 90.8 | 95.3 |

#### all 19 histories, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| under 32K | 229 | 137 | 95.6 | 96.9 | 97.3 | -1.3 [-3.8, +0.9] | -1.8 [-4.1, +0.0] | 89.1 | 97.7 |
| 32K to 64K | 446 | 275 | 90.8 | 91.9 | 92.1 | -1.1 [-3.3, +0.9] | -0.9 [-3.0, +1.2] | 94.8 | 98.5 |
| 64K to 128K | 741 | 479 | 90.1 | 88.1 | 90.3 | +2.0 [+0.0, +4.1] | -0.1 [-2.2, +1.9] | 96.8 | 96.1 |
| 128K to 256K | 1005 | 548 | 84.0 | 82.0 | 86.1 | +2.1 [-0.3, +4.7] | -2.1 [-4.4, +0.0] | 96.8 | 94.7 |
| 256K to 512K | 1089 | 683 | 71.4 | 66.9 | 53.3 | +4.4 [+1.1, +7.8] | +17.9 [+13.6, +22.1] | 91.4 | 84.0 |
| over 512K | 1029 | 486 | 54.3 | 43.3 | 30.0 | +10.8 [+6.7, +14.8] | +24.2 [+20.1, +28.3] | 84.3 | 60.2 |

#### six people, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 330 | 94 | 69.0 | 67.0 | 47.9 | +1.8 [-6.3, +9.6] | +21.0 [+12.9, +28.7] | 86.1 | 76.7 |
| the assistant | 736 | 231 | 60.9 | 43.5 | 44.3 | +17.2 [+11.4, +23.3] | +16.5 [+11.7, +21.2] | 90.7 | 67.3 |
| both | 170 | 62 | 52.3 | 43.5 | 32.5 | +8.8 [-3.6, +20.9] | +19.5 [+9.6, +28.6] | 88.7 | 74.9 |

#### private, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 173 | 53 | 70.5 | 69.9 | 47.7 | +0.6 [-11.4, +13.7] | +22.7 [+11.5, +32.5] | 94.5 | 79.0 |
| the assistant | 394 | 117 | 70.0 | 49.2 | 56.5 | +21.0 [+13.6, +28.9] | +13.6 [+6.8, +20.3] | 88.8 | 68.9 |
| both | 121 | 42 | 37.3 | 26.7 | 33.9 | +10.2 [+0.8, +20.9] | +3.4 [-6.6, +15.2] | 83.4 | 65.4 |

#### real people, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 503 | 147 | 69.5 | 68.0 | 47.8 | +1.4 [-5.4, +8.6] | +21.6 [+15.5, +27.7] | 89.0 | 77.5 |
| the assistant | 1130 | 348 | 64.1 | 45.5 | 48.5 | +18.5 [+13.6, +23.2] | +15.5 [+11.4, +19.2] | 90.0 | 67.8 |
| both | 291 | 104 | 46.2 | 36.5 | 33.1 | +9.4 [+1.5, +17.6] | +12.9 [+4.9, +20.6] | 86.5 | 70.9 |

#### synthetic, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 2130 | 514 | 91.1 | 93.2 | 86.5 | -2.1 [-3.3, -0.9] | +4.7 [+3.0, +6.4] | 94.4 | 97.7 |
| the assistant | 156 | 42 | 98.7 | 99.4 | 99.4 | -0.6 [-3.9, +1.8] | -0.6 [-4.0, +1.7] | 98.7 | 98.7 |

#### all 19 histories, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 2633 | 661 | 87.0 | 88.4 | 79.0 | -1.4 [-3.0, +0.3] | +7.9 [+6.0, +9.9] | 93.4 | 93.8 |
| the assistant | 1286 | 390 | 68.3 | 52.0 | 54.7 | +16.2 [+11.9, +20.7] | +13.5 [+9.8, +16.9] | 91.1 | 71.6 |
| both | 291 | 104 | 46.2 | 36.5 | 33.1 | +9.4 [+1.5, +17.6] | +12.9 [+4.9, +20.6] | 86.5 | 70.9 |

#### The key's exact words in the prompt

| suite | asks | ICE | vector |
|---|---|---|---|
| six people | 1236 | 81.0 | 54.5 |
| private | 688 | 80.8 | 55.8 |
| real people | 1924 | 80.9 | 55.0 |

#### What a piece is

| system | pieces seen | median tokens | mean tokens | from one turn | mean turns |
|---|---|---|---|---|---|
| ICE | 314931 | 238 | 340 | 96.8 | 1.07 |
| vector | 640897 | 99 | 178 | 100.0 | 1 |
| ICE 2K | 49257 | 63 | 154 | 94.2 | 1.11 |
| vector 2K | 71460 | 75.0 | 116 | 100.0 | 1 |
| Mem0 | 42100 | 53.0 | 54 | 100.0 | 1 |
| A-Mem | 67026 | 466.0 | 819 | 100.0 | 1 |
| Graphiti | 40439 | 29 | 32 | 91.5 | 1.15 |

#### The same questions at all four points

| suite | questions | system | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|
| six people | 65 of 77 | ICE | 69.2 | 76.9 | 72.3 | 66.1 |
| six people | 65 of 77 | vector | 61.5 | 60.0 | 58.5 | 58.5 |
| six people | 65 of 77 | long context | 70.8 | 50.8 | 23.1 | 21.5 |
| private | 31 of 34 | ICE | 74.2 | 64.5 | 61.3 | 58.1 |
| private | 31 of 34 | vector | 64.5 | 61.3 | 58.1 | 58.1 |
| private | 31 of 34 | long context | 71.0 | 29.0 | 32.3 | 22.6 |
| private | 31 of 34 | Mem0 | 25.8 | 29.0 | 29.0 | 38.7 |
| real people | 96 of 111 | ICE | 70.8 | 72.9 | 68.8 | 63.5 |
| real people | 96 of 111 | vector | 62.5 | 60.4 | 58.3 | 58.3 |
| real people | 96 of 111 | long context | 70.8 | 43.8 | 26.0 | 21.9 |
| synthetic | 155 of 166 | ICE | 94.2 | 87.7 | 91.6 | 94.8 |
| synthetic | 155 of 166 | vector | 94.8 | 93.5 | 93.5 | 94.2 |
| synthetic | 155 of 166 | long context | 95.5 | 94.8 | 76.8 | 69.0 |
| all 19 histories | 251 of 277 | ICE | 85.3 | 82.1 | 82.9 | 82.9 |
| all 19 histories | 251 of 277 | vector | 82.5 | 80.9 | 80.1 | 80.5 |
| all 19 histories | 251 of 277 | long context | 86.1 | 75.3 | 57.4 | 51.0 |

#### Right answers lost, wrong ones regained

| suite | system | lost, same key | lost, key changed | regained, same key | regained, key changed |
|---|---|---|---|---|---|
| six people | ICE | 43 of 311 | 4 of 5 | 32 of 167 | 9 of 12 |
| six people | vector | 21 of 252 | 3 of 6 | 18 of 226 | 6 of 12 |
| six people | long context | 119 of 229 | 3 of 4 | 13 of 248 | 9 of 14 |
| private | ICE | 19 of 177 | 5 of 8 | 14 of 91 | 6 of 12 |
| private | vector | 17 of 139 | 5 of 9 | 12 of 128 | 3 of 10 |
| private | long context | 55 of 138 | 3 of 8 | 13 of 131 | 5 of 12 |
| real people | ICE | 62 of 488 | 9 of 13 | 46 of 258 | 15 of 24 |
| real people | vector | 38 of 391 | 8 of 15 | 30 of 354 | 9 of 22 |
| real people | long context | 174 of 367 | 6 of 12 | 26 of 379 | 14 of 26 |
| synthetic | ICE | 35 of 815 | 10 of 84 | 26 of 74 | 6 of 6 |
| synthetic | vector | 22 of 838 | 6 of 85 | 15 of 54 | 4 of 4 |
| synthetic | long context | 95 of 778 | 7 of 83 | 19 of 99 | 5 of 5 |
| all 19 histories | ICE | 97 of 1303 | 19 of 97 | 72 of 332 | 21 of 30 |
| all 19 histories | vector | 60 of 1229 | 14 of 100 | 45 of 408 | 13 of 26 |
| all 19 histories | long context | 269 of 1145 | 13 of 95 | 45 of 478 | 19 of 31 |

#### The replaced value given as current

| suite | asks | n | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| six people | every ask after a change | 122 | 37.7 | 27.9 | 22.9 | +9.8 [+1.7, +18.3] | +14.8 [+7.7, +22.8] |
| six people | first ask after a change | 54 | 31.5 | 27.8 | 22.2 | +3.7 [-9.3, +16.7] | +9.3 [+1.8, +18.5] |
| private | every ask after a change | 90 | 16.7 | 13.3 | 13.3 | +3.3 [-4.6, +12.3] | +3.3 [-5.3, +13.5] |
| private | first ask after a change | 36 | 25.0 | 16.7 | 8.3 | +8.3 [-5.6, +22.2] | +16.7 [+5.6, +30.6] |
| real people | every ask after a change | 212 | 28.8 | 21.7 | 18.9 | +7.1 [+0.9, +13.5] | +9.9 [+3.9, +16.3] |
| real people | first ask after a change | 90 | 28.9 | 23.3 | 16.7 | +5.6 [-3.3, +15.6] | +12.2 [+5.6, +18.9] |
| synthetic | every ask after a change | 417 | 3.6 | 2.4 | 1.7 | +1.2 [-0.8, +3.5] | +1.7 [-0.3, +4.2] |
| synthetic | first ask after a change | 116 | 2.6 | 2.6 | 2.6 | +0.0 [-3.5, +3.5] | +0.0 [-4.4, +4.4] |
| all 19 histories | every ask after a change | 629 | 12.1 | 8.9 | 7.5 | +3.2 [+0.6, +5.8] | +4.5 [+2.0, +7.1] |
| all 19 histories | first ask after a change | 206 | 14.1 | 11.7 | 8.8 | +2.5 [-2.5, +6.9] | +5.4 [+1.5, +9.3] |

#### Registered questions, two weightings

| suite | ICE minus | asks | questions | per ask | per question |
|---|---|---|---|---|---|
| synthetic | vector, no dates | 1038 | 643 | +1.4 [-0.3, +3.1] | +3.2 [+1.1, +5.3] |
| synthetic | vector, dates | 1038 | 643 | -1.4 [-2.8, +0.1] | -0.5 [-2.1, +1.0] |
| synthetic | long context, no dates | 1032 | 641 | +3.9 [+2.0, +5.8] | +5.7 [+3.5, +8.0] |
| synthetic | long context, dates | 1034 | 643 | +0.1 [-1.6, +1.9] | +0.4 [-1.6, +2.2] |
| private | vector, no dates | 342 | 231 | +11.1 [+5.3, +16.9] | +8.4 [+3.0, +14.2] |
| private | vector, dates | 343 | 231 | +12.2 [+5.9, +18.4] | +9.2 [+2.9, +15.4] |
| private | long context, no dates | 342 | 230 | +5.9 [+0.0, +11.4] | +2.7 [-2.8, +8.1] |
| private | long context, dates | 340 | 230 | +5.6 [+0.3, +10.8] | +2.0 [-3.2, +7.1] |

Vector search's pieces that are the user's own messages: real 87.3, synthetic 59.8.

#### How the real histories' questions were made

| history | ledger entries | both writers agree | questions kept by the code checks | rejected by them | dropped in review |
|---|---|---|---|---|---|
| STORY | 7895 | 5538 | 88 | 11 | 11 |
| NOVEL | 3029 | 2113 | 91 | 6 | 12 |
| VIDEO | 3543 | 2671 | 86 | 15 | 10 |
| CIRCUIT | 3823 | 2754 | 89 | 17 | 10 |
| STUDENT | 5398 | 4653 | 85 | 17 | 21 |
| DEMAND | 1122 | 893 | 87 | 17 | 16 |
| A | 3275 | 2192 | 76 | 17 | 10 |
| SW | 635 | 414 | 30 | 6 | 9 |
| LAP | 979 | 720 | 24 | 6 | 10 |
| ICE2 | 4400 | 3251 | 92 | 20 | 16 |
| B | 8513 | 6927 | 181 | 47 | 18 |

Registered questions whose evidence lies beyond the window: synthetic 21, private 60.

#### The history as the unit, ICE minus vector

| suite | histories | mean of the histories' differences |
|---|---|---|
| six people | 6 | +10.4 [+2.4, +18.5] |
| private | 5 | +11.2 [+0.7, +21.8] |
| synthetic | 8 | -1.6 [-3.2, +0.1] |

#### Same verdict, ICE and vector

| history | asks | same verdict | both wrong |
|---|---|---|---|
| STORY | 265 | 174 | 110 |
| NOVEL | 263 | 216 | 57 |
| VIDEO | 203 | 136 | 52 |
| CIRCUIT | 262 | 211 | 84 |
| STUDENT | 179 | 133 | 45 |
| DEMAND | 213 | 142 | 76 |
| A | 199 | 146 | 64 |
| SW | 44 | 39 | 4 |
| LAP | 25 | 20 | 4 |
| ICE2 | 241 | 171 | 96 |
| B | 237 | 171 | 62 |
| S1 | 271 | 258 | 7 |
| S2 | 218 | 212 | 13 |
| S3 | 143 | 136 | 7 |
| S4 | 379 | 330 | 30 |
| S5 | 253 | 240 | 6 |
| S6 | 150 | 144 | 13 |
| S7 | 310 | 310 | 7 |
| S9 | 660 | 615 | 63 |

## I2. CLASSIFIER_REREAD (classifier_reread.py)

### The author's histories read again with retrained classifier heads (classifier_reread.py)

Evidence only; FINAL's saved stores; ICE as tested. *without*: head retrained without the test conversations; *same*: the same recipe on every row (retraining noise). Differences: retrained minus shipped, points, paired per question, 95% interval over question families.

| head | asks read (probability moved) | fetch decision changed (on to off / off to on) | selection identical | evidence changed | found | in ten | in first 2K |
|---|---|---|---|---|---|---|---|
| without | 408 (408) | 4 (2 / 2) | 247 | 1 of 322 | -0.3 [-1.0, +0.0] | -0.3 [-1.0, +0.0] | +0.0 [+0.0, +0.0] |
| same | 408 (408) | 0 (0 / 0) | 350 | 0 of 322 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |

## I3. DEV_EVIDENCE (dev_evidence.py)

### What ICE's development showed about its parts

Written by `experiments/final/dev_evidence.py`; do not edit by hand. Development evidence: the two development histories (WORLD = B, and C), which ICE was tuned on. Intervals as FINAL's (per question, whole families resampled).

#### B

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

#### C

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

#### One development store (67 reviewed questions)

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

## I4. EVIDENCE_FOUND (evidence_found.py)

### Evidence found on full LSREP, every retrieving system

Written by `experiments/final/evidence_found.py`; do not edit by hand. Share of the turns a question's answer key cites that reached the
answering model's prompt. No answering model and no judge. Not accuracy: finding a turn is not holding the value asked for. Exploratory.

#### six people

1236 questions, 380 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 89.2 | 86.8 … 91.3 | 59.9 | 82.1 | 61 | — | — |
| vector | 70.8 | 66.6 … 75.0 | 35.9 | 62.9 | 80 | +18.4 [+14.2, +22.7] | +24.0 [+19.3, +28.8] |
| ICE 2K | 63.5 | 59.3 … 67.7 | 60.0 | 52.8 | 12 | +25.7 [+22.2, +29.5] | -0.1 [-3.3, +3.0] |
| vector 2K | 38.1 | 33.2 … 43.1 | 31.2 | 31.6 | 18 | +51.1 [+46.3, +56.2] | +28.7 [+24.0, +33.4] |
| Mem0 | 50.5 | 45.8 … 55.1 | 50.5 | 41.9 | 10 | +38.7 [+34.3, +43.5] | +9.4 [+4.6, +14.3] |
| A-Mem | 49.9 | 45.2 … 54.7 | 44.4 | 40.2 | 15 | +39.4 [+35.0, +43.8] | +15.5 [+10.7, +20.1] |
| Graphiti | 29.0 | 24.8 … 33.5 | 29.0 | 22.5 | 10 | +60.2 [+55.5, +64.8] | +30.9 [+25.4, +36.2] |

#### private

688 questions, 209 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 89.3 | 86.1 … 92.2 | 72.5 | 82.3 | 48 | — | — |
| vector | 70.8 | 65.5 … 76.4 | 38.4 | 64.1 | 63 | +18.4 [+12.7, +24.1] | +34.1 [+26.9, +41.0] |
| ICE 2K | 72.5 | 67.4 … 77.7 | 70.4 | 61.1 | 11 | +16.7 [+12.5, +21.1] | +2.1 [-1.5, +5.7] |
| vector 2K | 40.4 | 34.4 … 46.8 | 33.1 | 32.9 | 14 | +48.9 [+42.4, +55.3] | +39.4 [+32.1, +46.7] |
| Mem0 | 51.9 | 45.6 … 58.3 | 51.9 | 40.3 | 10 | +37.4 [+31.2, +44.0] | +20.6 [+13.8, +27.8] |
| A-Mem | 48.8 | 42.8 … 55.1 | 39.7 | 39.1 | 19 | +40.5 [+34.4, +46.6] | +32.8 [+25.9, +39.8] |
| Graphiti | 38.5 | 33.3 … 43.5 | 38.5 | 30.2 | 10 | +50.7 [+45.0, +56.6] | +34.0 [+26.7, +41.0] |

#### synthetic

2286 questions, 556 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 94.7 | 93.2 … 96.1 | 83.2 | 93.7 | 94 | — | — |
| vector | 97.8 | 96.8 … 98.6 | 76.7 | 97.2 | 191 | -3.0 [-4.4, -1.8] | +6.5 [+3.8, +9.2] |
| ICE 2K | 83.8 | 81.1 … 86.4 | 82.3 | 80.5 | 10 | +10.9 [+8.9, +12.9] | +0.9 [-0.3, +2.1] |
| vector 2K | 80.0 | 77.2 … 82.9 | 74.8 | 76.5 | 14 | +14.8 [+11.8, +17.5] | +8.5 [+5.8, +11.2] |
| Mem0 | 65.9 | 62.5 … 69.2 | 65.9 | 61.8 | 10 | +28.8 [+25.7, +32.0] | +17.4 [+14.5, +20.3] |
| A-Mem | 73.6 | 70.4 … 76.8 | 69.1 | 69.5 | 14 | +21.1 [+18.1, +24.1] | +14.2 [+11.1, +17.1] |
| Graphiti | 60.7 | 57.3 … 64.1 | 60.7 | 56.2 | 10 | +34.0 [+30.7, +37.1] | +22.5 [+19.2, +25.8] |

#### real people (six + private)

1924 questions, 589 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 89.2 | 87.3 … 91.0 | 64.4 | 82.2 | 56 | — | — |
| vector | 70.8 | 67.5 … 74.2 | 36.8 | 63.4 | 75 | +18.4 [+14.8, +21.8] | +27.6 [+23.8, +31.5] |
| ICE 2K | 66.7 | 63.5 … 70.0 | 63.7 | 55.8 | 11 | +22.5 [+19.7, +25.2] | +0.7 [-1.8, +3.2] |
| vector 2K | 39.0 | 34.8 … 42.9 | 31.9 | 32.1 | 16 | +50.3 [+46.5, +54.2] | +32.5 [+28.6, +36.5] |
| Mem0 | 51.0 | 47.2 … 55.0 | 51.0 | 41.3 | 10 | +38.2 [+34.4, +41.9] | +13.4 [+9.6, +17.6] |
| A-Mem | 49.5 | 45.6 … 53.1 | 42.7 | 39.8 | 16 | +39.8 [+36.0, +43.4] | +21.7 [+17.8, +25.7] |
| Graphiti | 32.4 | 28.9 … 35.8 | 32.4 | 25.3 | 10 | +56.8 [+53.1, +60.6] | +32.0 [+27.8, +36.2] |

#### real people, evidence inside 256K

1089 questions, 517 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 90.9 | 88.9 … 92.7 | 69.7 | 86.8 | 58 | — | — |
| vector | 77.6 | 74.1 … 81.1 | 40.4 | 72.3 | 75 | +13.2 [+9.8, +16.6] | +29.3 [+24.7, +33.8] |
| ICE 2K | 70.4 | 66.9 … 73.9 | 68.0 | 62.1 | 11 | +20.5 [+17.5, +23.7] | +1.6 [-1.1, +4.2] |
| vector 2K | 41.9 | 37.9 … 46.3 | 34.9 | 36.1 | 17 | +48.9 [+44.7, +53.0] | +34.8 [+30.1, +39.4] |
| Mem0 | 54.7 | 50.6 … 58.8 | 54.7 | 47.1 | 10 | +36.1 [+32.2, +40.0] | +14.9 [+10.5, +19.1] |
| A-Mem | 50.6 | 46.5 … 54.7 | 43.6 | 42.9 | 16 | +40.3 [+36.3, +44.4] | +26.0 [+21.6, +30.5] |
| Graphiti | 36.8 | 32.9 … 40.7 | 36.8 | 31.0 | 10 | +54.0 [+50.1, +58.1] | +32.8 [+27.9, +37.5] |

#### real people, evidence beyond 256K

835 questions, 378 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 87.1 | 84.3 … 89.6 | 57.6 | 76.2 | 54 | — | — |
| vector | 61.9 | 57.6 … 66.4 | 32.1 | 51.7 | 74 | +25.1 [+20.2, +30.0] | +25.4 [+20.6, +30.1] |
| ICE 2K | 62.0 | 57.5 … 66.1 | 58.1 | 47.5 | 12 | +25.1 [+21.7, +28.9] | -0.5 [-3.6, +2.7] |
| vector 2K | 35.0 | 30.7 … 39.7 | 28.0 | 26.8 | 15 | +52.0 [+47.1, +56.8] | +29.5 [+24.9, +34.3] |
| Mem0 | 46.2 | 41.5 … 50.9 | 46.2 | 33.8 | 10 | +40.9 [+36.0, +45.6] | +11.4 [+6.3, +16.9] |
| A-Mem | 48.0 | 43.4 … 52.8 | 41.5 | 35.8 | 16 | +39.1 [+34.4, +43.5] | +16.0 [+10.9, +21.0] |
| Graphiti | 26.6 | 22.9 … 30.3 | 26.6 | 17.7 | 10 | +60.5 [+56.2, +64.8] | +31.0 [+25.7, +35.9] |

#### synthetic, evidence beyond 256K

194 questions, 119 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 85.6 | 78.8 … 91.3 | 82.5 | 85.6 | 105 | — | — |
| vector | 95.4 | 90.9 … 98.9 | 74.7 | 95.4 | 200 | -9.8 [-16.3, -4.0] | +7.7 [+0.5, +15.5] |
| ICE 2K | 83.5 | 76.5 … 89.6 | 82.0 | 83.5 | 13 | +2.1 [+0.5, +4.3] | +0.5 [-1.1, +2.2] |
| vector 2K | 75.3 | 67.0 … 82.9 | 73.2 | 75.3 | 13 | +10.3 [+2.1, +18.7] | +9.3 [+1.6, +17.5] |
| Mem0 | 66.5 | 57.9 … 74.8 | 66.5 | 66.5 | 10 | +19.1 [+9.8, +28.4] | +16.0 [+7.0, +25.4] |
| A-Mem | 73.7 | 65.4 … 81.6 | 68.6 | 73.7 | 15 | +11.9 [+2.2, +20.7] | +13.9 [+4.5, +23.2] |
| Graphiti | 49.0 | 39.8 … 58.7 | 49.0 | 49.0 | 10 | +36.6 [+27.5, +45.9] | +33.5 [+24.5, +42.6] |

#### all 19 histories

4210 questions, 1145 families, every system on each.

| system | found | 95% (families) | in the top 10 pieces | all of it found | pieces (median) | ICE minus, found | ICE minus, top 10 |
|---|---|---|---|---|---|---|---|
| ICE | 92.2 | 91.0 … 93.3 | 74.6 | 88.4 | 74 | — | — |
| vector | 85.5 | 83.6 … 87.1 | 58.5 | 81.7 | 160 | +6.8 [+5.0, +8.6] | +16.2 [+13.8, +18.5] |
| ICE 2K | 76.0 | 73.9 … 78.0 | 73.8 | 69.2 | 10 | +16.2 [+14.6, +17.9] | +0.8 [-0.4, +2.1] |
| vector 2K | 61.2 | 58.6 … 63.6 | 55.2 | 56.2 | 15 | +31.0 [+28.6, +33.6] | +19.5 [+17.1, +22.0] |
| Mem0 | 59.1 | 56.5 … 61.5 | 59.1 | 52.4 | 10 | +33.1 [+30.8, +35.6] | +15.6 [+13.2, +18.0] |
| A-Mem | 62.6 | 60.1 … 65.1 | 57.0 | 56.0 | 15 | +29.6 [+27.2, +32.0] | +17.6 [+15.1, +20.1] |
| Graphiti | 47.8 | 45.1 … 50.3 | 47.8 | 42.0 | 10 | +44.4 [+41.9, +47.0] | +26.9 [+24.2, +29.5] |

#### Evidence found at the four points

**six people.** Every question introduced by then (69 / 133 / 254 / 357), then the first point's questions followed (60).

| system | 25% | 50% | 75% | 100% | same questions: 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|---|---|
| ICE | 92.8 | 94.9 | 87.8 | 85.1 | 93.3 | 96.4 | 90.3 | 88.9 |
| vector | 85.6 | 82.1 | 67.4 | 64.2 | 83.5 | 81.8 | 79.3 | 76.0 |
| ICE 2K | 76.7 | 71.6 | 64.4 | 55.7 | 74.9 | 72.4 | 72.4 | 66.0 |
| vector 2K | 60.3 | 50.8 | 35.4 | 29.6 | 59.3 | 53.9 | 50.3 | 50.3 |
| Mem0 | 75.2 | 56.9 | 47.7 | 44.4 | 76.5 | 60.1 | 65.4 | 64.3 |
| A-Mem | 66.3 | 58.8 | 49.4 | 43.2 | 66.2 | 59.3 | 60.1 | 57.6 |
| Graphiti | 39.4 | 28.5 | 27.7 | 27.5 | 36.9 | 32.5 | 29.4 | 26.1 |

**private.** Every question introduced by then (29 / 85 / 153 / 206), then the first point's questions followed (29).

| system | 25% | 50% | 75% | 100% | same questions: 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|---|---|
| ICE | 94.8 | 90.4 | 88.4 | 86.8 | 94.8 | 89.7 | 86.2 | 89.7 |
| vector | 82.2 | 73.4 | 70.4 | 63.9 | 82.2 | 80.5 | 66.7 | 59.8 |
| ICE 2K | 81.0 | 71.7 | 70.7 | 70.3 | 81.0 | 75.9 | 59.8 | 63.2 |
| vector 2K | 42.5 | 41.0 | 41.0 | 40.8 | 42.5 | 40.8 | 40.8 | 40.8 |
| Mem0 | 54.0 | 53.8 | 54.8 | 51.6 | 54.0 | 47.1 | 47.1 | 43.7 |
| A-Mem | 60.3 | 56.2 | 48.6 | 44.1 | 60.3 | 56.9 | 50.6 | 50.6 |
| Graphiti | 26.4 | 40.6 | 39.0 | 33.8 | 26.4 | 24.7 | 27.0 | 30.5 |

**real people (six + private).** Every question introduced by then (98 / 218 / 407 / 563), then the first point's questions followed (89).

| system | 25% | 50% | 75% | 100% | same questions: 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|---|---|
| ICE | 93.4 | 93.1 | 88.0 | 85.7 | 93.8 | 94.2 | 88.9 | 89.1 |
| vector | 84.6 | 78.7 | 68.5 | 64.1 | 83.0 | 81.4 | 75.2 | 70.7 |
| ICE 2K | 78.0 | 71.6 | 66.8 | 61.1 | 76.9 | 73.5 | 68.3 | 65.1 |
| vector 2K | 55.0 | 47.0 | 37.5 | 33.7 | 53.8 | 49.6 | 47.2 | 47.2 |
| Mem0 | 69.0 | 55.7 | 50.3 | 47.0 | 69.2 | 55.9 | 59.5 | 57.6 |
| A-Mem | 64.5 | 57.8 | 49.1 | 43.5 | 64.3 | 58.5 | 57.0 | 55.3 |
| Graphiti | 35.5 | 33.2 | 32.0 | 29.8 | 33.5 | 30.0 | 28.6 | 27.5 |

**synthetic.** Every question introduced by then (164 / 348 / 468 / 556), then the first point's questions followed (164).

| system | 25% | 50% | 75% | 100% | same questions: 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|---|---|
| ICE | 93.6 | 95.0 | 94.9 | 93.5 | 93.6 | 92.4 | 94.5 | 90.3 |
| vector | 97.9 | 97.9 | 98.0 | 96.9 | 97.9 | 97.9 | 99.4 | 99.1 |
| ICE 2K | 83.2 | 86.1 | 84.0 | 82.3 | 83.2 | 80.6 | 80.8 | 76.3 |
| vector 2K | 88.7 | 81.3 | 77.8 | 75.1 | 88.7 | 80.0 | 77.6 | 75.9 |
| Mem0 | 74.7 | 66.9 | 64.6 | 63.4 | 74.7 | 64.9 | 61.7 | 55.2 |
| A-Mem | 83.5 | 75.4 | 72.8 | 70.9 | 83.5 | 76.7 | 71.5 | 67.9 |
| Graphiti | 67.7 | 60.9 | 61.2 | 59.3 | 67.7 | 57.4 | 55.5 | 54.0 |

**all 19 histories.** Every question introduced by then (262 / 566 / 875 / 1119), then the first point's questions followed (253).

| system | 25% | 50% | 75% | 100% | same questions: 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|---|---|
| ICE | 93.5 | 94.3 | 91.7 | 89.6 | 93.7 | 93.0 | 92.6 | 89.9 |
| vector | 92.9 | 90.5 | 84.3 | 80.4 | 92.7 | 92.1 | 90.9 | 89.1 |
| ICE 2K | 81.3 | 80.5 | 76.0 | 71.6 | 81.0 | 78.1 | 76.4 | 72.4 |
| vector 2K | 76.1 | 68.1 | 59.1 | 54.2 | 76.4 | 69.3 | 66.9 | 65.8 |
| Mem0 | 72.5 | 62.6 | 58.0 | 55.1 | 72.8 | 61.8 | 60.9 | 56.0 |
| A-Mem | 76.4 | 68.6 | 61.8 | 57.1 | 76.8 | 70.3 | 66.4 | 63.5 |
| Graphiti | 55.7 | 50.2 | 47.6 | 44.5 | 55.7 | 47.8 | 46.1 | 44.7 |

#### Right answers by how much of the evidence was found

Every graded answer of each system (so the memory systems only where they were graded). The measure means something because answers
are right far more often when the evidence was found; it is not accuracy, because a found turn can still have lost the detail.

| suite | system | all found: answers, right | part found | none found |
|---|---|---|---|---|
| six people | ICE | 1013, 68.5 | 146, 32.9 | 74, 28.4 |
| six people | vector | 777, 63.1 | 184, 30.4 | 273, 24.9 |
| private | ICE | 564, 76.1 | 85, 10.6 | 35, 8.6 |
| private | vector | 440, 69.5 | 93, 12.9 | 152, 18.4 |
| private | Mem0 | 277, 28.2 | 162, 4.3 | 249, 15.3 |
| private | A-Mem | 128, 79.7 | 66, 18.2 | 128, 13.3 |
| private | Graphiti | 111, 12.6 | 58, 6.9 | 152, 7.2 |
| synthetic | ICE | 2137, 93.8 | 42, 85.7 | 99, 46.5 |
| synthetic | vector | 2216, 94.5 | 27, 96.3 | 38, 36.8 |
| synthetic | Mem0 | 599, 87.6 | 70, 74.3 | 263, 58.2 |
| synthetic | A-Mem | 671, 95.5 | 64, 68.8 | 197, 47.2 |
| synthetic | Graphiti | 546, 79.3 | 73, 63.0 | 313, 39.6 |

#### Per history, evidence found

| history | questions | ICE | vector | ICE 2K | vector 2K | Mem0 | A-Mem | Graphiti |
|---|---|---|---|---|---|---|---|---|
| STORY | 236 | 94.1 | 59.7 | 64.9 | 36.6 | 52.9 | 54.8 | 34.9 |
| NOVEL | 233 | 97.7 | 77.4 | 71.0 | 44.2 | 76.4 | 58.7 | 54.1 |
| VIDEO | 183 | 83.4 | 67.4 | 55.1 | 28.3 | 40.9 | 43.9 | 26.1 |
| CIRCUIT | 232 | 85.2 | 75.9 | 68.2 | 40.1 | 48.1 | 48.6 | 19.6 |
| STUDENT | 158 | 83.5 | 74.6 | 57.2 | 40.4 | 28.4 | 35.2 | 13.0 |
| DEMAND | 194 | 88.0 | 70.5 | 60.1 | 37.9 | 46.5 | 52.3 | 18.4 |
| A | 181 | 92.3 | 76.1 | 73.7 | 39.4 | 56.5 | 35.1 | 47.1 |
| SW | 43 | 96.5 | 91.9 | 83.7 | 63.6 | 75.6 | 76.7 | 46.1 |
| LAP | 23 | 97.8 | 87.0 | 97.8 | 71.7 | 93.5 | 67.4 | 50.0 |
| ICE2 | 217 | 83.7 | 48.1 | 72.7 | 24.9 | 43.6 | 51.0 | 29.7 |
| B | 224 | 89.9 | 82.8 | 66.6 | 48.6 | 47.3 | 50.4 | 37.5 |
| S1 | 257 | 93.3 | 97.7 | 79.3 | 80.7 | 55.8 | 66.6 | 61.2 |
| S2 | 208 | 99.3 | 99.5 | 84.1 | 69.7 | 76.9 | 74.5 | 59.1 |
| S3 | 130 | 98.1 | 95.8 | 85.8 | 66.1 | 76.5 | 74.2 | 75.4 |
| S4 | 370 | 89.9 | 95.4 | 84.5 | 80.3 | 73.2 | 78.2 | 49.0 |
| S5 | 240 | 96.0 | 98.2 | 89.5 | 85.6 | 62.8 | 75.6 | 66.8 |
| S6 | 144 | 79.5 | 97.9 | 55.6 | 81.2 | 44.1 | 56.2 | 27.4 |
| S7 | 296 | 99.3 | 99.7 | 82.0 | 83.8 | 56.1 | 75.1 | 67.4 |
| S9 | 641 | 96.7 | 97.9 | 89.8 | 81.4 | 70.5 | 75.7 | 67.0 |

## I5. KEY_DATES (key_dates.py)

### Synthetic questions about a past month whose key had moved on

Written by `experiments/final/key_dates.py`; do not edit by hand.

34 asks of 2397 on the synthetic suite, 16 questions, all in S9. Main scores keep them.

| every ask: 2397 asks, 34 affected | as run | without them | ICE minus it, as run | without them |
|---|---|---|---|---|
| ICE | 90.1 | 90.7 |  |  |
| vector | 91.9 | 92.4 | -1.8 [-2.9, -0.7] p 0.0014 | -1.7 [-2.8, -0.6] p 0.0027 |
| long context | 86.0 | 86.4 | +4.1 [+2.5, +5.7] p 0.0001 | +4.3 [+2.7, +5.9] p 0.0001 |
| Mem0 | 76.1 | 76.5 | +12.8 [+10.1, +15.5] p 0.0001 | +12.9 [+10.3, +15.6] p 0.0001 |
| A-Mem | 80.9 | 81.3 | +8.1 [+5.9, +10.3] p 0.0001 | +8.3 [+6.1, +10.5] p 0.0001 |
| Graphiti | 63.9 | 64.2 | +25.0 [+21.7, +28.3] p 0.0001 | +25.3 [+22.1, +28.7] p 0.0001 |

| changed facts: 451 asks, 34 affected | as run | without them | ICE minus it, as run | without them |
|---|---|---|---|---|
| ICE | 89.8 | 93.2 |  |  |
| vector | 94.0 | 96.9 | -4.2 [-7.4, -1.4] p 0.0088 | -3.6 [-6.7, -0.9] p 0.0203 |
| long context | 93.7 | 96.9 | -3.8 [-7.0, -0.8] p 0.0235 | -3.4 [-6.3, -0.9] p 0.0223 |

| the registered run: 1044 asks, 11 affected | as run | without them | ICE minus it, as run | without them |
|---|---|---|---|---|
| ICE | 88.9 | 89.5 |  |  |
| vector, no dates | 87.6 | 88.1 | +1.4 [-0.3, +3.1] p 0.1459 | +1.5 [-0.3, +3.1] p 0.1108 |
| long context, no dates | 85.2 | 85.6 | +3.9 [+2.0, +5.8] p 0.0001 | +4.0 [+2.0, +6.0] p 0.0001 |

| ask | valid in the month asked about | the key requires |
|---|---|---|
| S9|S9:F169@1000#100 | monthly tooling budget is 180 GBP | monthly tooling budget is 210 GBP |
| S9|S9:F169@775#4 | monthly tooling budget is 180 GBP | monthly tooling budget is 210 GBP |
| S9|S9:F170@1000#100 | the freight test environment runs on 4 nodes | the freight test environment runs on 3 nodes |
| S9|S9:F171@1000#100 | my 5k goal is 28:00 | my 5k goal is 25:10 |
| S9|S9:F171@525#2 | my 5k goal is 28:00 | my 5k goal is 26:30 |
| S9|S9:F171@750#75 | my 5k goal is 28:00 | my 5k goal is 26:30 |
| S9|S9:F172@1000#100 | the mug price is 22 GBP | the mug price is 26 GBP |
| S9|S9:F172@750#75 | the mug price is 22 GBP | the mug price is 24 GBP |
| S9|S9:F173@1000#100 | the shop revenue target is 3,000 GBP a month | the shop revenue target is 4,500 GBP a month |
| S9|S9:F173@675#2 | the shop revenue target is 3,000 GBP a month | the shop revenue target is 4,500 GBP a month |
| S9|S9:F173@750#75 | the shop revenue target is 3,000 GBP a month | the shop revenue target is 4,500 GBP a month |
| S9|S9:F174@1000#100 | physio is three sessions a week | physio is two sessions a week |
| S9|S9:F174@750#75 | physio is three sessions a week | physio is two sessions a week |
| S9|S9:F175@1000#100 | the ETA p95 latency target is 400 ms | the ETA p95 latency target is 350 ms |
| S9|S9:F177@1000#100 | studio rent is 950 GBP a month | studio rent is 1,050 GBP a month |
| S9|S9:F177@750#2 | studio rent is 950 GBP a month | studio rent is 1,050 GBP a month |
| S9|S9:F178@1000#100 | my sleep target is 7 hours | my sleep target is 7.5 hours |
| S9|S9:F178@725#3 | my sleep target is 7 hours | my sleep target is 7.5 hours |
| S9|S9:F178@750#75 | my sleep target is 7 hours | my sleep target is 7.5 hours |
| S9|S9:F179@1000#100 | the ETA team has 5 engineers | the ETA team has 4 engineers |
| S9|S9:F180@1000#100 | the photo walk attendance target is 6 people | the photo walk attendance target is 9 people |
| S9|S9:F180@925#3 | the photo walk attendance target is 6 people | the photo walk attendance target is 9 people |
| S9|S9:F182@1000#100 | my coffee limit is 3 cups a day | my coffee limit is 2 cups a day |
| S9|S9:F182@600#3 | my coffee limit is 3 cups a day | my coffee limit is 2 cups a day |
| S9|S9:F182@750#75 | my coffee limit is 3 cups a day | my coffee limit is 2 cups a day |
| S9|S9:F185@1000#100 | the invoice late-fee threshold is 30 days | the invoice late-fee threshold is 45 days |
| S9|S9:F187@1000#100 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F187@675#2 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F187@750#75 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F187@825#3 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F188@1000#100 | I buy clay in 12.5 kg bags | I buy clay in 25 kg bags |
| S9|S9:F188@950#3 | I buy clay in 12.5 kg bags | I buy clay in 25 kg bags |
| S9|S9:F189@1000#100 | the Harrogate stand costs 320 GBP | the Harrogate stand costs 380 GBP |
| S9|S9:F189@825#3 | the Harrogate stand costs 320 GBP | the Harrogate stand costs 380 GBP |

## I6. MEANING_KEPT (meaning_kept.py)

### Meaning kept: the audit's words kept, with a paraphrase credited (Z4, exploratory, local NLI)

Verifier MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli@b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7, threshold 0.95. Controls on 300 quotes: kept word for word entailed 41.0%; another question's quote entailed 11.0% (false credit).

#### six people

| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |
|---|---|---|---|---|---|---|
| ICE | 1236 | 70.6 | 73.3 | 9.1 | 73.9 | 28.9 |
| vector | 1236 | 46.3 | 48.0 | 3.2 | 80.6 | 21.2 |
| A-Mem | 1236 | 36.7 | 40.0 | 5.1 | — | — |
| Mem0 | 1236 | 0.8 | 5.3 | 4.6 | — | — |
| Graphiti | 1236 | 0.2 | 0.6 | 0.3 | — | — |

#### the author's

| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |
|---|---|---|---|---|---|---|
| ICE | 688 | 71.1 | 72.8 | 6.0 | 82.0 | 17.3 |
| vector | 688 | 49.0 | 50.3 | 2.6 | 84.1 | 16.5 |
| A-Mem | 688 | 35.2 | 37.1 | 2.9 | 83.9 | 15.7 |
| Mem0 | 688 | 0.4 | 3.9 | 3.5 | 74.1 | 15.6 |
| Graphiti | 688 | 0.0 | 0.7 | 0.7 | 50.0 | 8.8 |

#### synthetic

| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |
|---|---|---|---|---|---|---|
| ICE | 0 | — | — | — | — | — |
| vector | 0 | — | — | — | — | — |
| A-Mem | 0 | — | — | — | — | — |
| Mem0 | 0 | — | — | — | — | — |
| Graphiti | 0 | — | — | — | — | — |

## I7. PARTS (deferred_results.py, parts.py)

### ICE's parts on S9, and 2,000 tokens against 2,000 tokens

Written by `experiments/final/parts.py`; do not edit by hand.

S9: 260 asks; 11 with a wrong-month key left out.

| version | n | ACC | tokens | evidence found | in ten pieces | ACC minus the whole system | found minus the whole | ten pieces minus the whole |
|---|---|---|---|---|---|---|---|---|
| full | 259 | 90.3 | 30603 | 99.2 | 89.1 | — | — | — |
| loo_rerank | 259 | 81.5 | 28542 | 90.4 | 73.6 | -8.9 [-13.0, -5.3] p 0.0001 | -8.8 [-12.4, -5.6] p 0.0001 | -15.5 [-21.4, -9.6] p 0.0001 |
| loo_bm25 | 258 | 88.8 | 30306 | 98.7 | 88.7 | -1.6 [-4.2, +0.8] p 0.3383 | -0.4 [-1.3, +0.0] p 1.0 | -0.4 [-1.3, +0.0] p 1.0 |
| loo_codex | 259 | 89.6 | 33064 | 98.7 | 90.4 | -0.8 [-3.0, +1.2] p 0.7325 | -0.4 [-1.3, +0.0] p 1.0 | +1.3 [-0.4, +3.3] p 0.371 |
| loo_gate | 259 | 90.7 | 31151 | 99.2 | 89.1 | +0.4 [+0.0, +1.2] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| loo_temporal | 259 | 90.7 | 30603 | 99.6 | 89.1 | +0.4 [+0.0, +1.2] p 1.0 | +0.4 [+0.0, +1.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| loo_maintenance | 259 | 90.7 | 30521 | 99.2 | 89.1 | +0.4 [-2.3, +3.4] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| addback_summaries | 260 | 90.8 | 30751 | 99.2 | 88.3 | +0.4 [-2.1, +3.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | -0.8 [-2.1, +0.0] p 0.5 |
| instr_relevance | 259 | 90.7 | 30664 | 99.2 | 89.1 | +0.4 [-2.7, +3.6] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| full_default | 259 | 90.7 | 30676 | 99.2 | 89.1 | +0.4 [-2.4, +3.1] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| warm_vector | 259 | 88.8 | 31376 | 98.3 | 90.8 | -1.6 [-4.5, +1.2] p 0.4181 | -0.8 [-2.1, +0.0] p 0.4987 | +1.7 [+0.0, +3.8] p 0.2146 |
| add_1_bm25 | 260 | 89.6 | 33665 | 99.2 | 81.6 | -0.8 [-4.0, +2.4] p 0.817 | +0.0 [-1.2, +1.2] p 1.0 | -7.5 [-12.6, -2.6] p 0.0047 |
| add_2_rerank | 259 | 91.5 | 33617 | 99.6 | 90.8 | +1.2 [-1.5, +4.0] p 0.5777 | +0.4 [+0.0, +1.3] p 1.0 | +1.7 [+0.4, +3.4] p 0.1257 |
| add_3_codex | 259 | 91.5 | 31069 | 99.6 | 89.1 | +1.2 [-1.5, +4.0] p 0.5813 | +0.4 [+0.0, +1.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| add_7_gate | 259 | 91.1 | 30521 | 99.6 | 89.1 | +0.8 [-2.0, +3.8] p 0.792 | +0.4 [+0.0, +1.3] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| add_9_temporal | 259 | 90.7 | 30521 | 99.2 | 89.1 | +0.4 [-2.3, +3.4] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 | +0.0 [+0.0, +0.0] p 1.0 |
| bare_vector | 259 | 86.9 | 34002 | — | — | -3.5 [-6.8, -0.8] p 0.0367 | — | — |
| long_context | 258 | 87.2 | 167128 | — | — | -3.5 [-6.5, -0.8] p 0.0344 | — | — |
| recent_only | 260 | 10.4 | 4133 | — | — | -79.9 [-85.2, -74.3] p 0.0001 | — | — |

Built up one part at a time, each against the version before it: add_1_bm25 +0.8 [-1.2, +3.0] p 0.7225; add_2_rerank +1.9 [-0.8, +4.4] p 0.2252; add_3_codex +0.0 [-2.6, +2.7] p 1.0; add_7_gate -0.4 [-1.2, +0.0] p 1.0; add_9_temporal -0.4 [-1.2, +0.0] p 1.0.

**synthetic, 2,000 tokens of memory** (1042 graded, 63 about time)

- ICE 2K minus vector 2K, dates: 85.6 against 84.3, +1.2 [-0.8, +3.5] p 0.3113 (1041 asks)
- ICE 2K minus vector 2K, dates, without time: 86.1 against 84.8, +1.3 [-0.9, +3.7] p 0.2973 (978 asks)
- ICE 2K minus vector 2K, no dates: 85.6 against 82.2, +3.4 [+1.1, +5.6] p 0.0052 (1040 asks)
- ICE 2K minus vector 2K, no dates, without time: 86.1 against 85.2, +0.9 [-1.3, +3.2] p 0.4629 (977 asks)

**private, 2,000 tokens of memory** (346 graded, 61 about time)

- ICE 2K minus vector 2K, dates: 50.6 against 30.3, +20.2 [+13.0, +27.7] p 0.0001 (346 asks)
- ICE 2K minus vector 2K, dates, without time: 54.7 against 30.2, +24.6 [+16.2, +32.8] p 0.0001 (285 asks)
- ICE 2K minus vector 2K, no dates: 50.6 against 33.5, +17.1 [+9.2, +24.9] p 0.0003 (346 asks)
- ICE 2K minus vector 2K, no dates, without time: 54.7 against 33.3, +21.4 [+12.7, +29.8] p 0.0001 (285 asks)

## I8. PARTS_BUDGET (parts_budget.py)

### Evidence found at a real memory budget, re-packed by ICE's own code (Z4, exploratory, no model)

Written by `experiments/final/parts_budget.py`; do not edit by hand. TRAPS 186. Each read passes ice_2k's own-budget check first.

#### six people (380 questions)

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

#### LoCoMo (1530 questions)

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

## I9. PARTS_LME (parts_lme.py)

### ICE's parts on LongMemEval-S: evidence found

Written by `experiments/final/parts_lme.py --report`; do not edit by hand. Evidence found only: nothing answered. FINAL's 100-question slice, the questions with evidence.

#### 95 questions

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

## I10. PARTS_LOCOMO (parts_locomo.py)

### ICE's parts on LoCoMo: evidence found

Written by `experiments/final/parts_locomo.py --report`; do not edit by hand. Evidence found only: nothing answered. Every LoCoMo question with evidence, once.

Memory always fetched, where ICE fetched it anyway: 30 of 30 reads identical to ICE without its reranker.

#### ten conversations (1532 questions)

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

#### multi_hop questions (282 questions)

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

#### open_domain questions (89 questions)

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

#### single_hop questions (841 questions)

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

#### temporal questions (320 questions)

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

## I11. PARTS_REAL (parts_real.py)

### ICE's parts on the six people: evidence found

Written by `experiments/final/parts_real.py --report`; do not edit by hand. Each question once, at its last point.

Memory always fetched, where ICE fetched it anyway: 18 of 18 reads identical to ICE without its reranker.

#### six people (380 questions)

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

#### about the user's words (93 questions)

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

#### about the assistant's words (226 questions)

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

#### NOVEL (66 questions)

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

#### STUDENT (54 questions)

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

#### DEMAND (62 questions)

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

#### STORY (65 questions)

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

#### CIRCUIT (68 questions)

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

#### VIDEO (65 questions)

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

## I12. PAYLOAD (payload.py)

### What ICE's prompts are made of

Written by `experiments/final/payload.py`; do not edit by hand. The shipped configuration, every answered question. Means over questions.

#### six people

1390 questions, 30,938 tokens a prompt; memory fetched on 98.7%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 68.8 | 0.2 |
| recent_turns | 2,165.7 | 7.0 |
| evidence | 28,410.5 | 91.8 |
| user_message | 23.4 | 0.1 |

All legs together reach 89.2% of the cited turns (1236 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 8.3 | 10,147.9 | 35.8 | 32.8 | 19.1 | 16.2 |
| bm25+vector | 8.37 | 9,556.1 | 33.7 | 30.9 | 37.9 | 35.9 |
| cold | 0.01 | 6.8 | 0.0 | 0.0 | 0.1 | 0.1 |
| facts | 27.08 | 1,491.3 | 5.3 | 4.8 | 28.8 | 6.6 |
| vector | 17.01 | 7,173.2 | 25.3 | 23.2 | 26.1 | 8.2 |

#### private

752 questions, 28,728 tokens a prompt; memory fetched on 99.9%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 54.1 | 0.2 |
| recent_turns | 4,300.3 | 15.0 |
| evidence | 24,077.4 | 83.8 |
| user_message | 26.1 | 0.1 |

All legs together reach 89.3% of the cited turns (688 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 5.4 | 6,139.4 | 25.5 | 21.4 | 16.7 | 9.6 |
| bm25+vector | 8.45 | 9,790.3 | 40.7 | 34.1 | 31.7 | 31.0 |
| facts | 20.87 | 1,164.4 | 4.8 | 4.0 | 34.7 | 3.0 |
| vector | 14.95 | 6,949.2 | 28.9 | 24.2 | 39.4 | 13.9 |

#### synthetic

2397 questions, 28,709 tokens a prompt; memory fetched on 97.9%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 75.5 | 0.3 |
| recent_turns | 4,190.3 | 14.6 |
| evidence | 24,153.2 | 84.1 |
| user_message | 19.8 | 0.1 |

All legs together reach 94.7% of the cited turns (2286 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 21.47 | 7,534.3 | 31.2 | 26.2 | 15.7 | 15.6 |
| bm25+vector | 24.66 | 8,578.6 | 35.6 | 29.9 | 66.1 | 65.0 |
| cold | 0.53 | 77.6 | 0.3 | 0.3 | 1.3 | 1.3 |
| facts | 17.62 | 988.4 | 4.1 | 3.4 | 8.4 | 3.2 |
| vector | 25.08 | 6,938.8 | 28.8 | 24.2 | 8.4 | 4.4 |

#### all 19 histories

4539 questions, 29,395 tokens a prompt; memory fetched on 98.5%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 69.9 | 0.2 |
| recent_turns | 3,588.5 | 12.2 |
| evidence | 25,444.4 | 86.6 |
| user_message | 21.9 | 0.1 |

All legs together reach 92.2% of the cited turns (4210 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 14.78 | 8,103.6 | 31.9 | 27.6 | 16.9 | 14.8 |
| bm25+vector | 16.98 | 9,078.7 | 35.7 | 30.9 | 52.2 | 50.9 |
| cold | 0.29 | 43.1 | 0.2 | 0.1 | 0.8 | 0.8 |
| facts | 21.06 | 1,171.6 | 4.6 | 4.0 | 18.7 | 4.2 |
| vector | 20.93 | 7,012.3 | 27.6 | 23.9 | 18.7 | 7.1 |

#### real people (six + private)

2142 questions, 30,162 tokens a prompt; memory fetched on 99.1%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 63.7 | 0.2 |
| recent_turns | 2,915.1 | 9.7 |
| evidence | 26,889.3 | 89.1 |
| user_message | 24.3 | 0.1 |

All legs together reach 89.2% of the cited turns (1924 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 7.28 | 8,740.6 | 32.6 | 29.0 | 18.2 | 13.8 |
| bm25+vector | 8.4 | 9,638.3 | 35.9 | 31.9 | 35.7 | 34.1 |
| cold | 0.01 | 4.4 | 0.0 | 0.0 | 0.1 | 0.1 |
| facts | 24.9 | 1,376.5 | 5.1 | 4.6 | 30.9 | 5.3 |
| vector | 16.29 | 7,094.6 | 26.4 | 23.5 | 30.9 | 10.3 |

#### real people, evidence only in the user's words

503 questions, 29,066 tokens a prompt; memory fetched on 99.2%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 67.4 | 0.2 |
| recent_turns | 2,837.7 | 9.8 |
| evidence | 25,864.8 | 89.0 |
| user_message | 25.7 | 0.1 |

All legs together reach 89.0% of the cited turns (503 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 6.65 | 7,765.0 | 30.1 | 26.7 | 16.3 | 12.3 |
| bm25+vector | 9.65 | 10,344.4 | 40.1 | 35.6 | 45.6 | 44.5 |
| cold | 0.01 | 4.8 | 0.0 | 0.0 | 0.0 | 0.0 |
| facts | 22.99 | 1,290.8 | 5.0 | 4.4 | 21.5 | 4.0 |
| vector | 15.7 | 6,424.6 | 24.9 | 22.1 | 23.3 | 10.7 |

#### real people, evidence only in the assistant's words

1130 questions, 30,705 tokens a prompt; memory fetched on 99.4%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 63.7 | 0.2 |
| recent_turns | 2,992.1 | 9.7 |
| evidence | 27,358.6 | 89.1 |
| user_message | 21.2 | 0.1 |

All legs together reach 90.0% of the cited turns (1130 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 7.66 | 9,185.6 | 33.6 | 29.9 | 19.4 | 15.2 |
| bm25+vector | 7.85 | 9,131.7 | 33.4 | 29.7 | 30.0 | 28.9 |
| cold | 0.01 | 5.8 | 0.0 | 0.0 | 0.1 | 0.1 |
| facts | 26.54 | 1,445.6 | 5.3 | 4.7 | 35.8 | 6.3 |
| vector | 16.8 | 7,555.2 | 27.7 | 24.6 | 35.2 | 10.1 |

#### real people, 2,000 tokens

2142 questions, 5,204 tokens a prompt; memory fetched on 99.1%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 5.2 |
| slots | 63.7 | 1.2 |
| recent_turns | 2,915.1 | 56.0 |
| evidence | 1,930.9 | 37.1 |
| user_message | 24.3 | 0.5 |

All legs together reach 66.7% of the cited turns (1924 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 0.34 | 240.0 | 12.6 | 4.6 | 5.9 | 4.4 |
| bm25+vector | 0.74 | 471.0 | 24.8 | 9.0 | 18.7 | 18.2 |
| cold | 0.0 | 0.8 | 0.0 | 0.0 | 0.1 | 0.1 |
| facts | 9.35 | 520.7 | 27.4 | 10.0 | 36.1 | 21.1 |
| vector | 2.25 | 666.2 | 35.1 | 12.8 | 21.2 | 8.0 |

#### synthetic, 2,000 tokens

2397 questions, 6,287 tokens a prompt; memory fetched on 97.9%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 4.3 |
| slots | 75.5 | 1.2 |
| recent_turns | 4,190.3 | 66.6 |
| evidence | 1,731.5 | 27.5 |
| user_message | 19.8 | 0.3 |

All legs together reach 83.8% of the cited turns (2286 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 0.79 | 235.2 | 13.8 | 3.7 | 12.4 | 12.1 |
| bm25+vector | 2.93 | 912.5 | 53.7 | 14.5 | 54.4 | 52.5 |
| cold | 0.05 | 9.6 | 0.6 | 0.1 | 1.3 | 1.3 |
| facts | 6.67 | 390.1 | 22.9 | 6.2 | 15.9 | 10.6 |
| vector | 0.55 | 152.5 | 9.0 | 2.4 | 5.1 | 2.0 |

#### LoCoMo

1540 questions, 18,477 tokens a prompt; memory fetched on 98.4%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 1.5 |
| slots | 42.2 | 0.2 |
| recent_turns | 1,172.5 | 6.3 |
| evidence | 16,975.8 | 91.9 |
| user_message | 16.2 | 0.1 |

All legs together reach 92.9% of the cited turns (1532 questions with evidence).

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 46.38 | 5,794.7 | 34.2 | 31.4 | 9.5 | 9.5 |
| bm25+vector | 47.88 | 5,893.8 | 34.8 | 31.9 | 76.7 | 76.6 |
| facts | 13.45 | 656.7 | 3.9 | 3.5 | 0.9 | 0.8 |
| fallback | 0.08 | 8.2 | 0.1 | 0.0 | 0.1 | 0.1 |
| vector | 44.92 | 4,589.8 | 27.1 | 24.8 | 5.8 | 5.8 |

#### LongMemEval-S

100 questions, 6,704 tokens a prompt; memory fetched on 92.0%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 4.0 |
| slots | 0.0 | 0.0 |
| recent_turns | 0.0 | 0.0 |
| evidence | 6,412.4 | 95.7 |
| user_message | 21.2 | 0.3 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 0.68 | 370.3 | 5.8 | 5.5 | — | — |
| bm25+vector | 7.77 | 3,957.8 | 62.0 | 59.0 | — | — |
| facts | 18.97 | 891.8 | 14.0 | 13.3 | — | — |
| vector | 4.8 | 1,162.4 | 18.2 | 17.3 | — | — |

#### BEAM 100K

400 questions, 24,275 tokens a prompt; memory fetched on 99.5%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 1.1 |
| slots | 53.9 | 0.2 |
| recent_turns | 4,288.6 | 17.7 |
| evidence | 19,638.0 | 80.9 |
| user_message | 24.8 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 1.91 | 1,753.9 | 8.9 | 7.2 | — | — |
| bm25+vector | 14.72 | 13,915.2 | 71.0 | 57.3 | — | — |
| facts | 25.89 | 1,334.6 | 6.8 | 5.5 | — | — |
| vector | 13.22 | 2,599.5 | 13.3 | 10.7 | — | — |

#### BEAM 500K

100 questions, 34,280 tokens a prompt; memory fetched on 100.0%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.8 |
| slots | 60.6 | 0.2 |
| recent_turns | 2,196.3 | 6.4 |
| evidence | 31,727.2 | 92.5 |
| user_message | 25.7 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 8.25 | 8,173.5 | 25.8 | 23.8 | — | — |
| bm25+vector | 15.1 | 14,470.9 | 45.7 | 42.2 | — | — |
| facts | 25.34 | 1,326.5 | 4.2 | 3.9 | — | — |
| vector | 21.87 | 7,720.0 | 24.4 | 22.5 | — | — |

## I13. SCA_UNION (sca_union.py)

### SCA on full LSREP, the claim flags judged mechanically

Written by `experiments/final/sca_union.py`; do not edit by hand. SCA = right, current and nothing invented. The claim check calls stated
claims invented, so SCA is shown from its floor (every flag real) to its ceiling (no flag real), with an estimate between them.

Estimate: a flag the safe rule clears is real with P = 0.042, one it keeps with P = 0.148 (105 flags labelled by a person, none from the six people).

#### private

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 748 | 22.1 | 31.7 | 33.8 | 61.8 | 54.2 |
| vector | 749 | 13.8 | 21.6 | 23.5 | 49.8 | 42.2 |
| long context | 748 | 11.2 | 18.3 | 20.2 | 49.6 | 40.0 |
| Mem0 | 752 | 6.4 | 8.5 | 10.9 | 20.7 | 17.9 |
| A-Mem | 346 | 11.6 | 16.5 | 21.7 | 41.3 | 33.9 |
| Graphiti | 345 | 3.8 | 4.6 | 5.5 | 12.8 | 10.6 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +8.2 [+3.9, +12.6] | +10.1 [+5.3, +14.8] | +12.0 [+7.2, +16.9] | +11.9 [+6.7, +17.5] |
| long context | +10.9 [+7.1, +14.6] | +13.4 [+9.1, +17.6] | +14.2 [+9.7, +18.5] | +12.1 [+7.0, +17.1] |
| Mem0 | +15.6 [+10.7, +20.2] | +23.1 [+17.9, +28.0] | +36.2 [+30.1, +42.4] | +40.9 [+34.0, +47.8] |
| A-Mem | +11.4 [+5.7, +17.2] | +15.7 [+9.6, +22.0] | +21.4 [+15.4, +27.6] | +21.6 [+14.8, +28.4] |
| Graphiti | +19.0 [+13.8, +24.4] | +27.5 [+21.7, +33.2] | +44.8 [+38.7, +50.6] | +50.3 [+43.4, +56.8] |

#### synthetic

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 2389 | 34.4 | 50.1 | 49.6 | 90.1 | 80.2 |
| vector | 2391 | 37.0 | 52.8 | 53.2 | 91.9 | 82.2 |
| long context | 2375 | 26.0 | 42.9 | 45.1 | 86.0 | 74.8 |
| Mem0 | 1043 | 31.8 | 44.2 | 39.4 | 76.1 | 68.6 |
| A-Mem | 1043 | 35.0 | 46.7 | 47.6 | 80.9 | 72.7 |
| Graphiti | 1043 | 20.7 | 28.2 | 26.3 | 63.9 | 54.2 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | -2.5 [-4.9, +0.0] | -2.7 [-5.2, -0.2] | -2.1 [-3.2, -0.9] | -1.8 [-2.9, -0.7] |
| long context | +8.5 [+5.9, +11.0] | +7.3 [+4.5, +10.1] | +5.4 [+4.0, +7.0] | +4.1 [+2.6, +5.8] |
| Mem0 | +3.2 [-0.7, +6.9] | +5.6 [+1.4, +9.5] | +10.8 [+8.2, +13.3] | +12.8 [+10.1, +15.5] |
| A-Mem | +0.1 [-3.5, +3.7] | +3.2 [-0.5, +6.8] | +6.7 [+4.7, +8.9] | +8.1 [+5.9, +10.3] |
| Graphiti | +14.2 [+10.7, +17.9] | +21.5 [+17.6, +25.8] | +25.1 [+22.1, +28.1] | +25.0 [+21.7, +28.3] |

#### six people

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 1387 | 18.8 | 25.8 | 26.2 | 61.1 | 51.6 |
| vector | 1388 | 14.9 | 21.2 | 21.4 | 50.7 | 42.5 |
| long context | 1388 | 10.2 | 14.2 | 14.8 | 44.9 | 35.5 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +3.9 [+0.9, +6.9] | +4.6 [+1.0, +8.2] | +9.0 [+5.1, +12.8] | +10.2 [+6.0, +14.4] |
| long context | +8.5 [+6.0, +11.0] | +11.5 [+8.4, +14.4] | +15.9 [+12.9, +18.9] | +16.0 [+12.5, +19.5] |

#### S8 (S1's style twin)

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 271 | 35.8 | 56.8 | 44.3 | 94.5 | 85.0 |
| vector | 271 | 38.0 | 57.6 | 53.5 | 95.2 | 86.3 |
| long context | 265 | 29.1 | 48.3 | 41.5 | 94.3 | 82.6 |
| Mem0 | 130 | 40.0 | 56.1 | 47.7 | 81.5 | 75.1 |
| A-Mem | 130 | 46.2 | 56.1 | 52.3 | 88.5 | 81.0 |
| Graphiti | 130 | 20.8 | 27.7 | 29.2 | 83.1 | 69.1 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | -2.2 [-9.2, +4.7] | -0.7 [-6.9, +5.2] | -1.3 [-4.5, +1.3] | -0.7 [-4.3, +1.9] |
| long context | +6.0 [-1.2, +13.2] | +7.9 [+0.7, +15.2] | +2.4 [-0.2, +5.3] | +0.4 [-1.7, +2.8] |
| Mem0 | -4.6 [-14.3, +5.0] | +1.5 [-9.5, +12.4] | +10.4 [+4.1, +17.0] | +13.1 [+6.7, +20.3] |
| A-Mem | -10.8 [-20.6, -0.8] | +1.5 [-8.8, +11.9] | +4.4 [-0.6, +9.5] | +6.2 [+0.9, +11.3] |
| Graphiti | +14.6 [+5.2, +24.4] | +30.0 [+18.8, +41.3] | +16.4 [+10.2, +23.2] | +11.5 [+4.9, +18.9] |

#### real people (six + private)

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 2135 | 20.0 | 27.9 | 28.8 | 61.3 | 52.5 |
| vector | 2137 | 14.5 | 21.3 | 22.1 | 50.4 | 42.4 |
| long context | 2136 | 10.5 | 15.6 | 16.7 | 46.5 | 37.1 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +5.4 [+3.0, +7.9] | +6.5 [+3.8, +9.3] | +10.0 [+6.9, +13.1] | +10.8 [+7.3, +14.2] |
| long context | +9.3 [+7.3, +11.4] | +12.2 [+9.8, +14.6] | +15.3 [+12.8, +17.8] | +14.6 [+11.6, +17.6] |

#### all 19 histories

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 4524 | 27.6 | 39.6 | 39.8 | 76.5 | 67.1 |
| vector | 4528 | 26.4 | 38.0 | 38.5 | 72.3 | 63.4 |
| long context | 4511 | 18.7 | 30.0 | 31.6 | 67.3 | 56.9 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +1.2 [-0.6, +2.9] | +1.7 [-0.2, +3.6] | +3.6 [+2.1, +5.2] | +4.1 [+2.4, +5.9] |
| long context | +8.9 [+7.2, +10.5] | +9.6 [+7.8, +11.4] | +10.1 [+8.6, +11.6] | +9.1 [+7.5, +10.8] |

#### six people, the estimate with their own labels

Each grader's decided labels on the six people's flags; cant_tell is left out. The graders saw the closest passages, not the whole chat, so
not_stated can also mean not shown.

| labels | flags decided | P real, cleared | P real, kept | ICE | vector | long context | ICE minus vector | ICE minus long |
|---|---|---|---|---|---|---|---|---|
| grader-1 | 56 | 0.525 | 0.6447 | 28.1 | 22.7 | 16.0 | +5.3 [+2.1, +8.5] | +11.9 [+9.4, +14.4] |
| grader-2 | 28 | 0.2333 | 0.3667 | 39.2 | 31.9 | 24.4 | +7.1 [+3.6, +10.5] | +14.6 [+12.0, +17.2] |

## I14. SCORE_MOVES (score_moves.py)

### How far a score moves when the memory does not

Written by `experiments/final/score_moves.py`; do not edit by hand.

#### One thing changed

| what changed | questions | before | after | change | McNemar p |
|---|---|---|---|---|---|
| prompt: LoCoMo F1, Mem0's plain-retrieval prompt to its memory-system prompt | 1536 | 44.0 | 59.6 | +15.6 [+13.0, +18.7] | — |
| answering model: LoCoMo F1, GPT-4o-mini to Muse Spark 1.2 | 1538 | 51.2 | 59.6 | +8.5 [+6.5, +10.4] | — |
| answering model: LoCoMo J, GPT-4o-mini to Muse Spark 1.2 | 1538 | 77.3 | 86.0 | +8.6 [+6.6, +10.5] | 7.680988007460029e-19 |
| judge: LongMemEval, Muse Spark 1.3 to the official GPT-4o, the same answers | 100 | 88.0 | 91.0 | +3.0 [+0.0, +7.0] | 0.25 |
| dates: LongMemEval, vector search | 100 | 76.0 | 90.0 | +14.0 [+7.0, +22.0] | 0.000518798828125 |
| dates: LongMemEval, vector search at 2,000 tokens | 99 | 78.8 | 87.9 | +9.1 [+1.0, +17.2] | 0.049041748046875 |
| dates: LoCoMo J, vector search at 2,000 tokens | 1540 | 64.3 | 71.9 | +7.6 [+5.4, +10.5] | 8.09009737088242e-13 |

#### The three memory systems against each other (first, then second)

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

#### Real conversations: long context, then vector search

| what changed | questions | before | after | change | McNemar p |
|---|---|---|---|---|---|
| at 25% | 96 | 70.8 | 62.5 | -8.3 [-16.7, +0.0] | 0.09625244140625 |
| at 100% | 96 | 21.9 | 58.3 | +36.5 [+26.0, +46.9] | 1.0479197953827679e-08 |
| evidence inside 256K | 1079 | 70.5 | 54.3 | -16.2 [-20.4, -12.0] | 1.932315747181162e-23 |
| evidence beyond 256K | 829 | 14.1 | 44.9 | +30.8 [+25.6, +36.1] | 1.5245848766922308e-51 |

#### What the papers print for LoCoMo (GPT-4o-mini)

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

## I15. SEARCH_UNIT (search_unit.py)

### What plain vector search finds with another piece or a reranker

Written by `experiments/final/search_unit.py --report`; do not edit by hand. Evidence only: no model answers or judges.

#### six people, every question with evidence (1236)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.2 | — | 81.0 | 82.1 | 61 | 28,402 | — |
| exchange, cosine, own | 53.8 | 54.0 | 60.1 | 44.0 | 23 | 29,385 | +20.9 [+15.7, +25.8] |
| exchange, reranked, own | 72.1 | 72.2 | 77.3 | 63.3 | 22 | 29,079 | +3.7 [+0.3, +7.2] |
| message, cosine, own | 71.7 | 47.7 | 55.5 | 63.7 | 81 | 29,415 | +25.5 [+20.5, +30.4] |
| message, reranked, own | 69.5 | 49.9 | 55.7 | 61.0 | 73 | 23,351 | +25.2 [+20.4, +30.0] |
| saved baseline | 70.8 | — | — | 62.9 | — | — | — |
| window, cosine, own | 80.3 | 61.0 | 55.3 | 72.0 | 115 | 29,416 | +25.7 [+20.9, +30.5] |
| ICE 2K | 63.5 | — | 44.4 | 52.8 | 12 | 1,903 | — |
| exchange, cosine, 2K | 24.2 | 24.3 | 26.9 | 20.1 | 4 | 1,957 | +17.5 [+13.2, +22.2] |
| exchange, reranked, 2K | 33.3 | 33.4 | 37.6 | 26.2 | 4 | 1,934 | +6.8 [+3.0, +10.5] |
| message, cosine, 2K | 38.0 | 21.5 | 25.2 | 31.2 | 18 | 1,987 | +19.2 [+14.3, +24.7] |
| message, reranked, 2K | 45.6 | 33.4 | 39.0 | 36.7 | 9 | 1,986 | +5.4 [+0.9, +10.2] |
| window, cosine, 2K | 39.5 | 25.1 | 26.6 | 32.2 | 16 | 1,987 | +17.8 [+13.1, +23.0] |

#### six people, the user's words (330)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 86.1 | — | 79.4 | 79.4 | 54 | 26,406 | — |
| exchange, cosine, own | 60.3 | 60.3 | 63.9 | 50.0 | 24 | 27,528 | +15.4 [+6.0, +25.1] |
| exchange, reranked, own | 76.7 | 76.7 | 79.8 | 69.1 | 23 | 27,031 | -0.4 [-6.2, +5.7] |
| message, cosine, own | 76.4 | 74.1 | 77.2 | 70.3 | 84 | 27,566 | +2.1 [-6.0, +10.2] |
| message, reranked, own | 74.7 | 73.7 | 77.9 | 66.7 | 76 | 21,328 | +1.5 [-6.3, +9.2] |
| saved baseline | 76.7 | — | — | 70.6 | — | — | — |
| window, cosine, own | 77.7 | 76.5 | 74.3 | 71.8 | 94 | 27,566 | +5.1 [-2.5, +13.0] |
| ICE 2K | 65.7 | — | 45.4 | 53.0 | 12 | 1,883 | — |
| exchange, cosine, 2K | 29.4 | 29.4 | 30.5 | 23.0 | 4 | 1,950 | +14.9 [+5.9, +23.8] |
| exchange, reranked, 2K | 38.7 | 38.7 | 40.1 | 29.4 | 4 | 1,933 | +5.3 [-0.1, +11.0] |
| message, cosine, 2K | 49.4 | 46.8 | 49.4 | 38.5 | 18 | 1,988 | -4.0 [-14.1, +6.1] |
| message, reranked, 2K | 58.9 | 55.9 | 60.6 | 45.1 | 10 | 1,987 | -15.2 [-24.3, -7.1] |
| window, cosine, 2K | 51.1 | 49.9 | 49.2 | 39.4 | 15 | 1,986 | -3.9 [-14.0, +6.1] |

#### six people, the assistant's words (736)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 90.7 | — | 81.5 | 85.7 | 63 | 29,165 | — |
| exchange, cosine, own | 51.0 | 51.0 | 58.4 | 43.9 | 23 | 30,142 | +23.1 [+16.5, +29.9] |
| exchange, reranked, own | 69.3 | 69.3 | 75.6 | 62.5 | 22 | 29,884 | +5.9 [+0.8, +11.0] |
| message, cosine, own | 68.5 | 32.8 | 43.4 | 62.6 | 78 | 30,170 | +38.1 [+31.4, +44.8] |
| message, reranked, own | 66.3 | 37.3 | 44.0 | 60.5 | 71 | 24,256 | +37.5 [+31.2, +43.7] |
| saved baseline | 67.3 | — | — | 61.7 | — | — | — |
| window, cosine, own | 80.9 | 52.4 | 44.1 | 74.5 | 126 | 30,171 | +37.3 [+30.9, +43.7] |
| ICE 2K | 63.9 | — | 44.9 | 56.7 | 12 | 1,909 | — |
| exchange, cosine, 2K | 21.6 | 21.6 | 25.2 | 19.7 | 4 | 1,957 | +19.7 [+13.7, +25.8] |
| exchange, reranked, 2K | 30.6 | 30.6 | 36.5 | 26.8 | 4 | 1,934 | +8.4 [+3.3, +13.5] |
| message, cosine, 2K | 33.6 | 9.2 | 13.5 | 30.4 | 20 | 1,986 | +31.4 [+25.4, +37.3] |
| message, reranked, 2K | 38.9 | 22.6 | 28.8 | 34.5 | 9 | 1,986 | +16.1 [+10.5, +21.7] |
| window, cosine, 2K | 35.0 | 13.4 | 16.0 | 31.7 | 16 | 1,987 | +28.9 [+23.1, +34.9] |

#### private, every question with evidence (688)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.3 | — | 80.8 | 82.3 | 48 | 24,099 | — |
| exchange, cosine, own | 56.6 | 56.8 | 58.6 | 48.4 | 23 | 24,713 | +22.2 [+15.4, +28.8] |
| exchange, reranked, own | 71.2 | 71.3 | 73.4 | 63.5 | 23 | 24,662 | +7.4 [+2.4, +12.4] |
| message, cosine, own | 70.9 | 54.6 | 56.2 | 64.1 | 63 | 24,756 | +24.6 [+18.1, +31.2] |
| message, reranked, own | 74.2 | 63.8 | 66.1 | 66.3 | 48 | 19,286 | +14.6 [+8.1, +21.2] |
| saved baseline | 70.8 | — | — | 64.1 | — | — | — |
| window, cosine, own | 82.9 | 71.8 | 65.5 | 75.7 | 80 | 24,754 | +15.2 [+9.2, +21.3] |
| ICE 2K | 72.5 | — | 53.3 | 61.1 | 11 | 1,906 | — |
| exchange, cosine, 2K | 20.3 | 20.3 | 21.1 | 14.1 | 3 | 1,948 | +32.2 [+26.1, +38.6] |
| exchange, reranked, 2K | 35.5 | 35.6 | 36.9 | 28.1 | 3 | 1,934 | +16.5 [+10.2, +23.2] |
| message, cosine, 2K | 40.4 | 29.2 | 29.9 | 32.9 | 14 | 1,985 | +23.4 [+15.3, +31.3] |
| message, reranked, 2K | 47.8 | 38.8 | 40.5 | 39.2 | 7 | 1,983 | +12.8 [+5.3, +20.6] |
| window, cosine, 2K | 49.0 | 40.2 | 39.6 | 41.3 | 12 | 1,985 | +13.7 [+6.3, +21.0] |

#### private, the user's words (173)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 94.5 | — | 88.0 | 89.0 | 51 | 24,730 | — |
| exchange, cosine, own | 63.8 | 63.8 | 65.6 | 53.8 | 33 | 25,469 | +22.4 [+9.7, +35.2] |
| exchange, reranked, own | 70.2 | 70.2 | 74.1 | 60.7 | 28 | 25,365 | +13.9 [+6.2, +21.9] |
| message, cosine, own | 79.3 | 77.8 | 80.0 | 75.7 | 107 | 25,512 | +8.0 [-2.7, +20.2] |
| message, reranked, own | 87.5 | 82.2 | 83.7 | 81.5 | 100 | 17,264 | +4.2 [-5.2, +14.9] |
| saved baseline | 79.0 | — | — | 75.7 | — | — | — |
| window, cosine, own | 92.8 | 88.7 | 91.0 | 89.6 | 125 | 25,498 | -3.0 [-9.4, +4.5] |
| ICE 2K | 73.7 | — | 48.5 | 59.0 | 10 | 1,867 | — |
| exchange, cosine, 2K | 31.2 | 31.2 | 31.7 | 22.0 | 4 | 1,952 | +16.8 [+4.8, +29.1] |
| exchange, reranked, 2K | 43.7 | 43.7 | 45.8 | 34.7 | 4 | 1,933 | +2.7 [-7.8, +14.6] |
| message, cosine, 2K | 66.9 | 66.9 | 67.5 | 61.3 | 17 | 1,986 | -19.0 [-33.9, -2.5] |
| message, reranked, 2K | 66.6 | 61.3 | 62.6 | 58.4 | 10 | 1,982 | -14.1 [-29.0, +1.4] |
| window, cosine, 2K | 66.5 | 65.0 | 72.5 | 58.4 | 16 | 1,986 | -24.0 [-33.9, -13.9] |

#### private, the assistant's words (394)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 88.8 | — | 79.2 | 85.8 | 50 | 23,885 | — |
| exchange, cosine, own | 52.9 | 52.9 | 53.5 | 49.8 | 23 | 24,474 | +25.7 [+16.3, +34.9] |
| exchange, reranked, own | 71.0 | 71.0 | 71.2 | 67.8 | 23 | 24,439 | +7.9 [+1.2, +15.0] |
| message, cosine, own | 68.9 | 43.9 | 44.3 | 66.0 | 66 | 24,515 | +34.8 [+25.9, +43.7] |
| message, reranked, own | 69.2 | 55.2 | 57.1 | 65.0 | 46 | 18,898 | +22.1 [+13.1, +31.4] |
| saved baseline | 68.9 | — | — | 66.0 | — | — | — |
| window, cosine, own | 81.3 | 65.9 | 56.0 | 78.2 | 80 | 24,517 | +23.2 [+14.0, +32.1] |
| ICE 2K | 74.8 | — | 57.3 | 70.6 | 11 | 1,923 | — |
| exchange, cosine, 2K | 14.8 | 14.8 | 15.1 | 13.7 | 4 | 1,946 | +42.2 [+33.9, +50.6] |
| exchange, reranked, 2K | 33.5 | 33.5 | 33.5 | 30.2 | 3 | 1,937 | +23.8 [+14.4, +32.9] |
| message, cosine, 2K | 27.5 | 11.5 | 11.5 | 25.6 | 15 | 1,984 | +45.8 [+37.4, +54.5] |
| message, reranked, 2K | 39.5 | 29.3 | 30.2 | 35.5 | 7 | 1,985 | +27.1 [+17.8, +36.5] |
| window, cosine, 2K | 40.9 | 28.5 | 24.7 | 37.3 | 13 | 1,984 | +32.6 [+23.7, +41.8] |

#### real, every question with evidence (1924)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.2 | — | 80.9 | 82.2 | 56 | 26,863 | — |
| exchange, cosine, own | 54.8 | 55.0 | 59.6 | 45.6 | 23 | 27,715 | +21.3 [+17.5, +25.2] |
| exchange, reranked, own | 71.8 | 71.9 | 75.9 | 63.4 | 22 | 27,499 | +5.0 [+2.3, +7.9] |
| message, cosine, own | 71.4 | 50.2 | 55.8 | 63.8 | 76 | 27,749 | +25.1 [+21.3, +29.0] |
| message, reranked, own | 71.2 | 54.9 | 59.5 | 62.9 | 68 | 21,897 | +21.5 [+17.6, +25.2] |
| saved baseline | 70.8 | — | — | 63.4 | — | — | — |
| window, cosine, own | 81.2 | 64.9 | 59.0 | 73.3 | 102 | 27,749 | +22.0 [+18.3, +25.8] |
| ICE 2K | 66.7 | — | 47.6 | 55.8 | 11 | 1,904 | — |
| exchange, cosine, 2K | 22.8 | 22.9 | 24.8 | 17.9 | 4 | 1,953 | +22.8 [+19.2, +26.7] |
| exchange, reranked, 2K | 34.1 | 34.2 | 37.3 | 26.9 | 3 | 1,934 | +10.3 [+7.1, +13.6] |
| message, cosine, 2K | 38.9 | 24.3 | 26.9 | 31.8 | 16 | 1,986 | +20.7 [+16.6, +25.1] |
| message, reranked, 2K | 46.4 | 35.3 | 39.5 | 37.6 | 8 | 1,985 | +8.1 [+4.2, +11.9] |
| window, cosine, 2K | 42.9 | 30.5 | 31.2 | 35.4 | 14 | 1,986 | +16.4 [+12.1, +20.5] |

#### real, the user's words (503)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.0 | — | 82.3 | 82.7 | 54 | 25,830 | — |
| exchange, cosine, own | 61.5 | 61.5 | 64.5 | 51.3 | 25 | 26,820 | +17.8 [+10.5, +25.5] |
| exchange, reranked, own | 74.5 | 74.5 | 77.8 | 66.2 | 24 | 26,458 | +4.5 [-0.5, +9.4] |
| message, cosine, own | 77.4 | 75.4 | 78.2 | 72.2 | 88 | 26,860 | +4.2 [-2.2, +11.0] |
| message, reranked, own | 79.1 | 76.6 | 79.9 | 71.8 | 82 | 19,930 | +2.4 [-3.3, +8.7] |
| saved baseline | 77.5 | — | — | 72.4 | — | — | — |
| window, cosine, own | 82.9 | 80.7 | 80.0 | 77.9 | 102 | 26,855 | +2.3 [-2.9, +8.0] |
| ICE 2K | 68.4 | — | 46.4 | 55.1 | 11 | 1,877 | — |
| exchange, cosine, 2K | 30.0 | 30.0 | 30.9 | 22.7 | 4 | 1,950 | +15.5 [+8.4, +22.4] |
| exchange, reranked, 2K | 40.5 | 40.5 | 42.0 | 31.2 | 4 | 1,933 | +4.4 [-1.0, +9.8] |
| message, cosine, 2K | 55.4 | 53.7 | 55.6 | 46.3 | 17 | 1,987 | -9.2 [-18.1, -0.9] |
| message, reranked, 2K | 61.5 | 57.7 | 61.3 | 49.7 | 10 | 1,986 | -14.8 [-22.8, -7.0] |
| window, cosine, 2K | 56.4 | 55.1 | 57.2 | 45.9 | 16 | 1,986 | -10.8 [-18.6, -3.5] |

#### real, the assistant's words (1130)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 90.0 | — | 80.7 | 85.8 | 58 | 27,324 | — |
| exchange, cosine, own | 51.7 | 51.7 | 56.7 | 45.9 | 23 | 28,166 | +24.0 [+18.8, +29.5] |
| exchange, reranked, own | 69.9 | 69.9 | 74.1 | 64.3 | 22 | 27,985 | +6.6 [+2.7, +10.8] |
| message, cosine, own | 68.6 | 36.7 | 43.7 | 63.8 | 74 | 28,198 | +37.0 [+31.8, +42.3] |
| message, reranked, own | 67.3 | 43.5 | 48.6 | 62.0 | 68 | 22,388 | +32.1 [+27.0, +37.4] |
| saved baseline | 67.8 | — | — | 63.2 | — | — | — |
| window, cosine, own | 81.1 | 57.1 | 48.3 | 75.8 | 112 | 28,200 | +32.4 [+27.2, +37.8] |
| ICE 2K | 67.7 | — | 49.2 | 61.5 | 12 | 1,914 | — |
| exchange, cosine, 2K | 19.2 | 19.2 | 21.6 | 17.6 | 4 | 1,953 | +27.6 [+22.1, +32.5] |
| exchange, reranked, 2K | 31.6 | 31.6 | 35.4 | 28.0 | 3 | 1,935 | +13.8 [+8.9, +18.7] |
| message, cosine, 2K | 31.5 | 10.0 | 12.8 | 28.8 | 17 | 1,985 | +36.4 [+31.5, +41.1] |
| message, reranked, 2K | 39.1 | 24.9 | 29.3 | 34.9 | 8 | 1,985 | +19.9 [+14.8, +24.7] |
| window, cosine, 2K | 37.0 | 18.6 | 19.0 | 33.6 | 15 | 1,986 | +30.2 [+25.2, +35.0] |

#### synthetic, every question with evidence (2286)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 94.7 | — | — | 93.7 | 94 | 24,246 | — |
| exchange, cosine, own | 95.7 | 95.7 | — | 94.8 | 103 | 26,800 | — |
| message, cosine, own | 97.8 | 97.2 | — | 97.2 | 190 | 26,911 | — |
| saved baseline | 97.8 | — | — | 97.2 | — | — | — |
| window, cosine, own | 97.8 | 97.3 | — | 97.2 | 190 | 26,909 | — |
| ICE 2K | 83.8 | — | — | 80.5 | 10 | 1,708 | — |
| exchange, cosine, 2K | 70.1 | 70.1 | — | 65.8 | 8 | 1,968 | — |
| message, cosine, 2K | 79.9 | 77.1 | — | 76.4 | 14 | 1,986 | — |
| window, cosine, 2K | 80.0 | 77.4 | — | 76.5 | 14 | 1,985 | — |

#### synthetic, the user's words (2130)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 94.4 | — | — | 93.3 | 96 | 24,403 | — |
| exchange, cosine, own | 96.1 | 96.1 | — | 95.2 | 103 | 27,014 | — |
| message, cosine, own | 97.7 | 97.2 | — | 97.0 | 194 | 27,124 | — |
| saved baseline | 97.7 | — | — | 97.0 | — | — | — |
| window, cosine, own | 97.7 | 97.2 | — | 97.0 | 193 | 27,122 | — |
| ICE 2K | 83.2 | — | — | 79.7 | 10 | 1,701 | — |
| exchange, cosine, 2K | 71.2 | 71.2 | — | 66.6 | 8 | 1,971 | — |
| message, cosine, 2K | 81.0 | 79.3 | — | 77.3 | 14 | 1,986 | — |
| window, cosine, 2K | 81.0 | 79.6 | — | 77.2 | 14 | 1,985 | — |

#### synthetic, the assistant's words (156)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 98.7 | — | — | 98.7 | 61 | 22,100 | — |
| exchange, cosine, own | 90.4 | 90.4 | — | 90.4 | 40 | 23,882 | — |
| message, cosine, own | 98.7 | 97.4 | — | 98.7 | 76 | 24,002 | — |
| saved baseline | 98.7 | — | — | 98.7 | — | — | — |
| window, cosine, own | 99.4 | 98.7 | — | 99.4 | 90 | 24,000 | — |
| ICE 2K | 91.7 | — | — | 91.7 | 9 | 1,794 | — |
| exchange, cosine, 2K | 55.8 | 55.8 | — | 55.8 | 4 | 1,937 | — |
| message, cosine, 2K | 64.1 | 46.8 | — | 64.1 | 8 | 1,985 | — |
| window, cosine, 2K | 66.0 | 47.4 | — | 66.0 | 9 | 1,983 | — |

## I16. SECOND_MODEL (second_model.py)

### ICE against vector search, two answering models (judge for all: gpt56terra)

ACC (%); differences in points with a 95% interval over families. Vector search has no dates, except Muse's on the six people.

#### Qwen3.6 alone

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

#### Both models, the same questions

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

#### Muse's answers, two judges (Muse's own judge in the registered run, and this run's)

| histories | questions | agree on ICE's | agree on vector's | own judge: ICE | vector | difference | this judge: ICE | vector | difference | change |
|---|---|---|---|---|---|---|---|---|---|---|
| Synthetic (8) | 1038 | 94.6 | 95.4 | 88.9 | 87.6 | +1.3 [-0.3, +3.0] | 85.3 | 83.9 | +1.3 [-0.5, +3.2] | +0.0 [-1.9, +1.8] |
| The author's (5) | 341 | 89.7 | 87.1 | 63.0 | 51.9 | +11.1 [+5.4, +17.0] | 58.1 | 44.9 | +13.2 [+6.7, +19.7] | +2.1 [-2.6, +6.7] |
| Six people (6) | 1381 | 89.7 | 92.0 | 61.0 | 50.8 | +10.1 [+6.1, +14.3] | 55.6 | 44.8 | +10.8 [+6.9, +14.8] | +0.7 [-1.6, +3.0] |

## I17. SYSTEMS_AUDIT (systems_audit.py)

### Where each memory loses what an answer needs (Added, exploratory)

Written by `experiments/final/systems_audit.py`; do not edit by hand. Same questions for all five systems within a suite; % of questions with every cited turn (written, returned) or every quote (kept), 95% interval over families. ICE and plain vector keep every exchange as said, so 'written' is by design. Exact words are strict for a memory that rewrites: read 'kept' beside 'right'.

#### six people (1236 questions)

| system | written | returned | in the first ten pieces | words kept | words kept when written | right |
|---|---|---|---|---|---|---|
| ICE | every exchange, by design | 82.1 [78.5, 85.5] | 48.7 [43.5, 53.8] | 70.6 [66.3, 74.9] | by design | 61.9 [57.3, 66.2] |
| vector | every exchange, by design | 62.9 [58.0, 67.8] | 29.2 [24.3, 34.2] | 46.3 [41.0, 51.7] | by design | 49.8 [44.9, 54.8] |
| A-Mem | 100.0 [100.0, 100.0] | 40.2 [35.0, 45.4] | 35.0 [29.8, 40.2] | 36.7 [31.5, 41.9] | 100.0 [100.0, 100.0] | not graded |
| Mem0 | 94.1 [91.6, 96.4] | 41.9 [36.8, 47.1] | 41.9 [36.8, 47.1] | 0.8 [0.0, 1.8] | 0.7 [0.0, 1.6] | not graded |
| Graphiti | 63.3 [57.9, 68.7] | 22.5 [18.3, 27.2] | 22.5 [18.3, 27.2] | 0.2 [0.0, 0.8] | 0.0 [0.0, 0.0] | not graded |

Where a question stops (% of questions), and right answers there:

| system | not written | written, not returned | returned, words not kept | words kept | returned, the key has no quotes |
|---|---|---|---|---|---|
| ICE | — | 17.9 (right 31.4 [23.1, 40.5]) | 13.3 (right 32.9 [22.7, 43.8]) | 68.8 (right 75.4 [70.5, 79.6]) | — |
| vector | — | 37.1 (right 27.1 [20.5, 34.4]) | 21.6 (right 28.2 [19.1, 38.2]) | 41.3 (right 81.2 [75.4, 86.8]) | — |
| A-Mem | — | 59.8 | 6.7 | 33.5 | — |
| Mem0 | 5.9 | 52.2 | 41.3 | 0.7 | — |
| Graphiti | 36.6 | 40.9 | 22.4 | 0.1 | — |

#### the author's (688 questions)

| system | written | returned | in the first ten pieces | words kept | words kept when written | right |
|---|---|---|---|---|---|---|
| ICE | every exchange, by design | 82.3 [77.3, 86.8] | 61.3 [54.5, 67.8] | 71.1 [64.8, 76.8] | by design | 64.5 [58.4, 70.3] |
| vector | every exchange, by design | 64.1 [58.1, 70.6] | 31.2 [25.3, 37.7] | 49.0 [42.3, 56.1] | by design | 50.5 [44.4, 57.2] |
| A-Mem | 100.0 [100.0, 100.0] | 39.1 [32.9, 45.7] | 32.1 [25.9, 38.9] | 35.2 [28.8, 41.8] | 100.0 [100.0, 100.0] | 40.7 [34.2, 47.4] |
| Mem0 | 92.9 [88.6, 96.6] | 40.3 [33.4, 47.4] | 40.3 [33.4, 47.4] | 0.4 [0.0, 1.4] | 0.0 [0.0, 0.0] | 17.9 [13.0, 23.0] |
| Graphiti | 88.4 [83.1, 93.0] | 30.2 [25.0, 35.7] | 30.2 [25.0, 35.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 9.0 [5.6, 12.7] |

Where a question stops (% of questions), and right answers there:

| system | not written | written, not returned | returned, words not kept | words kept | returned, the key has no quotes |
|---|---|---|---|---|---|
| ICE | — | 17.7 (right 10.0 [4.3, 16.5]) | 11.3 (right 37.2 [20.2, 54.9]) | 70.9 (right 82.3 [77.0, 87.2]) | — |
| vector | — | 35.9 (right 16.3 [10.2, 23.4]) | 15.3 (right 22.9 [10.7, 36.3]) | 48.8 (right 84.2 [77.5, 90.3]) | — |
| A-Mem | — | 60.9 (right 14.9 [9.3, 21.0]) | 5.1 (right 36.8 [15.8, 58.8]) | 34.0 (right 87.2 [80.0, 93.0]) | — |
| Mem0 | 7.1 (right 0.0 [0.0, 0.0]) | 52.6 (right 12.4 [6.8, 18.7]) | 40.1 (right 27.9 [19.3, 37.2]) | 0.1 (right 100.0) | — |
| Graphiti | 11.6 (right 0.0 [0.0, 0.0]) | 58.7 (right 8.5 [4.4, 13.2]) | 29.6 (right 13.1 [5.8, 21.2]) | — | — |

#### synthetic (2286 questions)

| system | written | returned | in the first ten pieces | words kept | words kept when written | right |
|---|---|---|---|---|---|---|
| ICE | every exchange, by design | 94.4 [92.8, 95.8] | 82.5 [79.9, 85.3] | — | by design | 91.6 [89.8, 93.3] |
| vector | every exchange, by design | 97.3 [96.4, 98.2] | 76.0 [73.0, 79.1] | — | by design | 93.6 [91.8, 95.2] |
| A-Mem | 100.0 [100.0, 100.0] | 73.0 [69.7, 76.2] | 68.6 [65.1, 72.0] | — | — | 83.5 [80.8, 86.0] |
| Mem0 | 99.1 [98.2, 99.7] | 65.6 [62.2, 69.0] | 65.6 [62.2, 69.0] | — | — | 78.3 [75.1, 81.3] |
| Graphiti | 88.8 [86.1, 91.4] | 60.7 [57.2, 64.1] | 60.7 [57.2, 64.1] | — | — | 64.7 [61.2, 68.2] |

Where a question stops (% of questions), and right answers there:

| system | not written | written, not returned | returned, words not kept | words kept | returned, the key has no quotes |
|---|---|---|---|---|---|
| ICE | — | 5.6 (right 55.5 [44.6, 66.7]) | — | — | 94.4 (right 93.8 [92.1, 95.4]) |
| vector | — | 2.7 (right 60.7 [43.9, 80.4]) | — | — | 97.3 (right 94.5 [92.9, 96.0]) |
| A-Mem | — | 27.0 (right 47.4 [39.6, 54.9]) | — | — | 73.0 (right 95.4 [93.7, 97.0]) |
| Mem0 | 0.9 (right 70.0 [36.4, 100.0]) | 33.5 (right 57.5 [50.3, 63.9]) | — | — | 65.6 (right 87.8 [84.8, 90.3]) |
| Graphiti | 11.2 (right 66.7 [55.8, 77.7]) | 29.8 (right 35.9 [29.4, 42.5]) | — | — | 59.0 (right 79.2 [75.5, 82.6]) |

#### LoCoMo (1492 questions; others' conversations and evidence marks; Muse answering and judging)

| system | evidence session returned | by chance | evidence turn returned | answer words there | by chance | right | right if session returned | right if not |
|---|---|---|---|---|---|---|---|---|
| ICE | 95.6 [94.4, 96.6] | 95.3 [94.2, 96.4] | 90.2 [88.7, 91.7] | 69.2 [66.8, 71.5] | 51.2 [48.7, 53.9] | 91.3 [89.8, 92.6] | 92.4 [91.0, 93.7] | 68.2 [57.6, 78.8] |
| ICE 2K | 89.5 [87.9, 91.0] | 34.2 [31.7, 36.7] | 81.6 [79.6, 83.6] | 59.8 [57.2, 62.2] | 9.5 [8.0, 11.0] | 88.5 [86.9, 90.0] | 92.0 [90.4, 93.3] | 58.6 [51.0, 66.2] |
| vector | 97.0 [96.2, 97.9] | 97.0 [96.1, 97.9] | 96.9 [96.0, 97.7] | 69.5 [67.2, 71.8] | 70.5 [68.1, 72.8] | 80.0 [78.0, 82.1] | 79.6 [77.5, 81.6] | 95.5 [88.6, 100.0] |
| A-Mem | 82.4 [80.6, 84.3] | 37.5 [35.0, 40.0] | 61.1 [58.8, 63.6] | 44.7 [42.2, 47.2] | 10.3 [8.8, 11.9] | 69.0 [66.7, 71.3] | 77.1 [74.6, 79.4] | 31.3 [25.6, 37.0] |
| Mem0 | 77.1 [74.9, 79.2] | 24.7 [22.5, 26.9] | not traceable | 45.9 [43.5, 48.4] | 6.0 [4.8, 7.3] | 74.0 [71.9, 76.1] | 85.6 [83.5, 87.6] | 35.1 [30.1, 40.4] |
| Graphiti | 71.0 [68.8, 73.5] | 23.1 [21.0, 25.1] | not traceable | 31.2 [28.9, 33.5] | 4.8 [3.7, 5.8] | 55.8 [53.3, 58.3] | 67.1 [64.1, 69.9] | 28.2 [24.1, 32.4] |

##### Where the evidence session sits: every evidence session within the first k pieces returned

| system | first 1 | first 3 | first 5 | first 10 |
|---|---|---|---|---|
| ICE | 63.2 [60.9, 65.6] | 78.3 [76.1, 80.4] | 82.5 [80.5, 84.4] | 87.1 [85.4, 88.8] |
| ICE 2K | 62.3 [60.1, 64.9] | 78.0 [75.9, 80.1] | 82.4 [80.4, 84.2] | 86.8 [85.1, 88.5] |
| vector | 47.2 [44.7, 49.6] | 65.1 [62.7, 67.5] | 69.8 [67.5, 72.0] | 78.8 [76.5, 80.9] |
| A-Mem | 40.6 [38.1, 43.0] | 51.8 [49.4, 54.4] | 57.3 [54.8, 59.9] | 68.4 [66.0, 70.6] |
| Mem0 | 41.0 [38.5, 43.7] | 56.6 [54.1, 59.1] | 62.9 [60.5, 65.3] | 69.6 [67.4, 71.9] |
| Graphiti | 40.1 [37.7, 42.6] | 58.1 [55.8, 60.6] | 63.7 [61.3, 66.2] | 71.0 [68.8, 73.5] |

Pieces in each system's own order (ICE and vector: as selected; Mem0, Graphiti: their search's; A-Mem: its notes, the ten found and then their links).

##### Every evidence session returned, by LoCoMo's question type (as the export names its categories)

| system | multi_hop (263) | open_domain (82) | single_hop (833) | temporal (314) |
|---|---|---|---|---|
| ICE | 95.1 [92.4, 97.7] | 85.4 [78.0, 92.7] | 97.2 [96.0, 98.3] | 94.3 [91.7, 96.8] |
| ICE 2K | 68.8 [63.5, 74.1] | 63.4 [53.7, 74.4] | 97.0 [95.8, 98.1] | 93.6 [90.8, 96.2] |
| vector | 97.3 [95.4, 99.2] | 96.3 [91.5, 100.0] | 97.2 [96.0, 98.3] | 96.5 [94.3, 98.4] |
| A-Mem | 57.4 [51.3, 63.5] | 62.2 [51.2, 73.2] | 89.7 [87.5, 91.6] | 89.5 [86.0, 92.7] |
| Mem0 | 46.8 [40.7, 52.8] | 53.7 [42.7, 64.6] | 85.6 [83.2, 87.9] | 86.0 [82.2, 89.8] |
| Graphiti | 36.9 [30.8, 43.0] | 53.7 [43.9, 64.6] | 79.6 [76.7, 82.3] | 81.5 [77.4, 85.7] |

## I18. UNION (breakdowns.py, sca_union.py, union.py)

### Full LSREP — every observation counted (revision 38)

Written by `experiments/final/union.py`; do not edit by hand. The combined findings are still to be written (ROADMAP, combined-findings).

#### private

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 748 | 233 | 61.8 | 55.6 … 67.6 | 22.1 | 28728 | — |
| vector | 749 | 233 | 49.8 | 43.4 … 56.2 | 13.8 | 29001 | +11.9 (746 pairs) |
| long context | 748 | 233 | 49.6 | 44.3 … 54.7 | 11.2 | 219576 | +12.1 (744 pairs) |
| Mem0 | 752 | 233 | 20.7 | 15.6 … 25.9 | 6.4 | 5203 | +40.9 (748 pairs) |
| A-Mem | 346 | 233 | 41.3 | 35.1 … 47.4 | 11.6 | 36184 | +21.6 (343 pairs) |
| Graphiti | 345 | 233 | 12.8 | 8.9 … 16.5 | 3.8 | 5255 | +50.3 (342 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 752 | 233 | 61.8 | 49.8 | 49.6 | +11.9 [+6.2, +17.5] p 0.0002 | +12.1 [+6.8, +17.2] p 0.0001 |
| all, strict (SCA) | 752 | 233 | 22.1 | 13.8 | 11.2 | +8.2 [+3.7, +12.4] p 0.0007 | +10.9 [+7.2, +14.6] p 0.0001 |
| evidence inside 256K | 446 | 185 | 70.0 | 56.8 | 71.6 | +13.4 [+6.6, +20.0] p 0.0004 | -1.6 [-7.3, +3.7] p 0.6310 |
| evidence inside 256K, strict (SCA) | 446 | 185 | 27.9 | 15.8 | 16.9 | +12.0 [+6.5, +17.6] p 0.0001 | +11.1 [+5.6, +16.2] p 0.0001 |
| evidence beyond 256K | 242 | 109 | 54.2 | 39.0 | 10.8 | +15.0 [+5.2, +26.1] p 0.0043 | +43.3 [+34.7, +52.8] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 242 | 109 | 14.6 | 11.2 | 1.7 | +3.3 [-2.9, +9.9] p 0.3935 | +13.0 [+8.0, +18.7] p 0.0001 |
| changed facts | 90 | 36 | 52.2 | 54.4 | 52.2 | -2.2 [-14.0, +8.6] p 0.8519 | +0.0 [-19.3, +17.4] p 1.0000 |
| never said | 64 | 24 | 32.8 | 42.2 | 42.2 | -9.4 [-22.5, +1.4] p 0.2598 | -9.4 [-21.4, +1.4] p 0.2475 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| A | 201 | 64 | 63.0 | 46.0 | 67.5 | +16.6 [+6.5, +26.8] p 0.0046 | -4.5 [-14.3, +5.4] p 0.4322 |
| SW | 44 | 20 | 84.1 | 86.4 | 84.1 | -2.3 [-13.2, +5.9] p 1.0000 | +0.0 [-12.1, +10.9] p 1.0000 |
| LAP | 26 | 14 | 84.0 | 65.4 | 73.1 | +20.0 [+0.0, +45.8] p 0.2593 | +12.0 [+0.0, +25.9] p 0.2602 |
| ICE2 | 241 | 72 | 51.4 | 39.8 | 31.8 | +11.6 [+1.4, +22.8] p 0.0427 | +19.7 [+11.6, +28.0] p 0.0001 |
| B | 240 | 63 | 64.7 | 54.6 | 43.5 | +10.1 [-0.4, +20.9] p 0.0823 | +20.7 [+11.9, +29.7] p 0.0001 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| aggregation | 20 | 7 | 20.0 | 15.0 | 15.0 | +5.0 [+0.0, +18.8] p 1.0000 | +5.0 [+0.0, +16.7] p 1.0000 |
| cumulative | 36 | 15 | 14.7 | 2.9 | 8.6 | +11.8 [+0.0, +27.8] p 0.4937 | +6.1 [-13.3, +30.3] p 0.7481 |
| fact_recall | 131 | 41 | 94.6 | 67.9 | 73.3 | +26.9 [+13.8, +40.6] p 0.0001 | +21.5 [+13.5, +29.3] p 0.0001 |
| messy_variant | 105 | 31 | 69.2 | 51.4 | 51.4 | +17.3 [+1.2, +33.9] p 0.0828 | +18.3 [+2.5, +34.3] p 0.0613 |
| multi_hop | 30 | 8 | 63.3 | 53.3 | 46.7 | +10.0 [+2.6, +23.1] p 0.2476 | +16.7 [-6.7, +41.4] p 0.5023 |
| negative | 64 | 24 | 32.8 | 42.2 | 42.2 | -9.4 [-22.5, +1.4] p 0.2598 | -9.4 [-21.4, +1.4] p 0.2475 |
| preference | 25 | 7 | 88.0 | 100.0 | 64.0 | -12.0 [-36.4, +0.0] p 0.4957 | +24.0 [-13.6, +44.4] p 0.3108 |
| procedure_advice | 117 | 33 | 66.7 | 41.4 | 51.3 | +25.0 [+6.6, +43.0] p 0.0130 | +14.8 [+1.0, +27.2] p 0.0538 |
| temporal | 124 | 38 | 53.2 | 42.7 | 40.6 | +10.5 [-1.7, +23.8] p 0.1691 | +12.2 [-0.9, +24.4] p 0.0969 |
| update | 100 | 29 | 52.0 | 57.6 | 49.0 | -5.1 [-17.6, +6.9] p 0.5441 | +3.0 [-13.5, +17.9] p 0.8050 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 67.1 | 16.7 | 46512 |
| vector | 78.1 | 13.3 | 58236 |
| long context | 82.8 | 13.3 | 442703 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 70.6 (34) | 61.7 (94) | 63.4 (164) | 59.3 (226) |
| ICE, only the families introduced by 25% | 70.6 | 63.6 | 60.6 | 57.6 |
| vector | 66.7 (33) | 48.4 (95) | 51.5 (163) | 47.6 (227) |
| vector, only the families introduced by 25% | 66.7 | 59.4 | 58.1 | 56.2 |
| long context | 64.7 (34) | 46.3 (95) | 48.8 (164) | 39.8 (226) |
| long context, only the families introduced by 25% | 64.7 | 27.3 | 33.3 | 21.2 |
| Mem0 | 26.5 (34) | 18.9 (95) | 21.3 (164) | 22.9 (227) |
| Mem0, only the families introduced by 25% | 26.5 | 27.3 | 27.3 | 36.4 |

#### synthetic

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 2389 | 644 | 90.1 | 88.4 … 91.8 | 34.4 | 28719 | — |
| vector | 2391 | 644 | 91.9 | 90.2 … 93.5 | 37.0 | 31434 | -1.8 (2384 pairs) |
| long context | 2375 | 645 | 86.0 | 83.9 … 87.9 | 26.0 | 148034 | +4.1 (2367 pairs) |
| Mem0 | 1043 | 645 | 76.1 | 73.1 … 78.9 | 31.8 | 5341 | +12.8 (1040 pairs) |
| A-Mem | 1043 | 645 | 80.9 | 78.2 … 83.4 | 35.0 | 10309 | +8.1 (1040 pairs) |
| Graphiti | 1043 | 645 | 63.9 | 60.5 … 67.2 | 20.7 | 5157 | +25.0 (1040 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 2397 | 645 | 90.1 | 91.9 | 86.0 | -1.8 [-2.9, -0.7] p 0.0014 | +4.1 [+2.5, +5.7] p 0.0001 |
| all, strict (SCA) | 2397 | 645 | 34.4 | 37.0 | 26.0 | -2.5 [-4.9, +0.0] p 0.0517 | +8.5 [+5.9, +11.1] p 0.0001 |
| evidence inside 256K | 2092 | 554 | 92.8 | 94.3 | 94.5 | -1.5 [-2.5, -0.6] p 0.0026 | -1.7 [-2.9, -0.6] p 0.0050 |
| evidence inside 256K, strict (SCA) | 2092 | 554 | 34.3 | 36.7 | 28.5 | -2.4 [-5.0, +0.2] p 0.0901 | +5.9 [+3.2, +8.6] p 0.0002 |
| evidence beyond 256K | 194 | 119 | 78.9 | 85.6 | 9.4 | -6.7 [-13.4, -0.5] p 0.0694 | +69.3 [+61.0, +76.5] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 194 | 119 | 41.8 | 45.4 | 2.1 | -3.6 [-12.2, +4.9] p 0.4667 | +39.1 [+31.2, +47.0] p 0.0001 |
| changed facts | 451 | 129 | 89.8 | 94.0 | 93.7 | -4.2 [-7.4, -1.4] p 0.0088 | -3.8 [-7.0, -0.8] p 0.0235 |
| never said | 111 | 111 | 58.6 | 56.4 | 57.8 | +1.8 [-3.6, +7.3] p 0.7504 | +0.9 [-5.5, +6.4] p 1.0000 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| S1 | 271 | 57 | 94.1 | 95.9 | 96.3 | -1.8 [-4.2, +0.4] p 0.2253 | -2.2 [-5.2, +0.4] p 0.2200 |
| S2 | 221 | 68 | 92.7 | 92.8 | 93.6 | +0.0 [-2.6, +2.5] p 1.0000 | -0.9 [-4.2, +1.9] p 0.7770 |
| S3 | 143 | 51 | 93.0 | 92.3 | 92.3 | +0.7 [-3.1, +4.1] p 1.0000 | +0.7 [-1.6, +3.1] p 1.0000 |
| S4 | 381 | 91 | 82.9 | 88.4 | 58.5 | -5.5 [-10.1, -1.0] p 0.0259 | +24.4 [+18.8, +29.7] p 0.0001 |
| S5 | 253 | 70 | 94.1 | 96.0 | 94.9 | -2.0 [-5.7, +1.5] p 0.4193 | -0.8 [-3.6, +1.8] p 0.7842 |
| S6 | 156 | 39 | 88.3 | 90.8 | 91.2 | -2.7 [-6.7, +0.7] p 0.3202 | -2.7 [-7.4, +1.2] p 0.3784 |
| S7 | 310 | 71 | 97.7 | 97.7 | 98.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [-0.9, +1.0] p 1.0000 |
| S9 | 662 | 198 | 86.4 | 87.8 | 83.5 | -1.4 [-3.2, +0.5] p 0.2065 | +2.9 [+0.0, +5.8] p 0.0664 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| attribution | 158 | 42 | 98.1 | 98.7 | 98.7 | -0.6 [-3.9, +1.8] p 1.0000 | -0.6 [-4.0, +1.7] p 1.0000 |
| fact_recall | 1072 | 275 | 91.8 | 93.0 | 81.9 | -1.2 [-2.8, +0.3] p 0.1600 | +9.9 [+7.3, +12.6] p 0.0001 |
| hypothetical | 66 | 18 | 98.5 | 98.5 | 95.5 | +0.0 [-4.3, +4.5] p 1.0000 | +3.0 [-3.1, +11.1] p 0.7506 |
| negative | 88 | 88 | 58.0 | 57.5 | 56.8 | +0.0 [-6.9, +5.8] p 1.0000 | +1.1 [-5.7, +8.0] p 1.0000 |
| preference | 226 | 46 | 91.1 | 96.4 | 91.7 | -5.5 [-9.5, -1.8] p 0.0161 | -0.5 [-5.4, +4.4] p 1.0000 |
| temporal | 194 | 63 | 79.9 | 80.4 | 76.2 | -0.5 [-4.3, +3.2] p 1.0000 | +3.6 [-1.1, +8.7] p 0.2430 |
| update | 593 | 113 | 91.7 | 94.4 | 94.2 | -2.7 [-5.1, -0.5] p 0.0305 | -2.6 [-4.9, -0.3] p 0.0453 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 62.3 | 7.3 | 31882 |
| vector | 60.4 | 5.1 | 34210 |
| long context | 71.3 | 4.7 | 172174 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 94.6 (166) | 92.8 (346) | 90.2 (471) | 86.6 (642) |
| ICE, only the families introduced by 25% | 94.6 | 88.4 | 92.2 | 94.6 |
| vector | 95.2 (166) | 94.0 (348) | 93.8 (469) | 87.6 (643) |
| vector, only the families introduced by 25% | 95.2 | 94.0 | 93.9 | 94.6 |
| long context | 95.7 (163) | 94.5 (345) | 82.9 (468) | 74.6 (638) |
| long context, only the families introduced by 25% | 95.7 | 95.0 | 76.5 | 69.4 |

#### six people

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 1387 | 442 | 61.1 | 56.8 … 65.4 | 18.8 | 30931 | — |
| vector | 1388 | 442 | 50.7 | 46.1 … 55.3 | 14.9 | 32060 | +10.2 (1385 pairs) |
| long context | 1388 | 442 | 44.9 | 41.4 … 48.6 | 10.2 | 239516 | +16.0 (1385 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 1390 | 442 | 61.1 | 50.7 | 44.9 | +10.2 [+5.9, +14.2] p 0.0001 | +16.0 [+12.5, +19.7] p 0.0001 |
| all, strict (SCA) | 1390 | 442 | 18.8 | 14.9 | 10.2 | +3.9 [+1.1, +6.8] p 0.0136 | +8.5 [+5.9, +11.1] p 0.0001 |
| evidence inside 256K | 643 | 332 | 65.1 | 52.4 | 69.8 | +12.5 [+7.1, +17.6] p 0.0001 | -4.8 [-9.1, -0.6] p 0.0315 |
| evidence inside 256K, strict (SCA) | 643 | 332 | 22.3 | 15.9 | 18.9 | +6.4 [+2.4, +10.4] p 0.0021 | +3.3 [-0.8, +7.4] p 0.1367 |
| evidence beyond 256K | 593 | 269 | 58.4 | 46.9 | 15.3 | +11.3 [+5.6, +17.1] p 0.0004 | +43.0 [+37.3, +49.0] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 593 | 269 | 17.3 | 14.0 | 2.0 | +3.2 [-1.1, +7.3] p 0.1823 | +15.2 [+11.6, +19.1] p 0.0001 |
| changed facts | 122 | 54 | 41.8 | 36.1 | 38.5 | +5.7 [-4.1, +16.5] p 0.3800 | +3.3 [-5.6, +11.6] p 0.5994 |
| never said | 154 | 62 | 54.5 | 58.4 | 54.9 | -3.9 [-9.6, +1.3] p 0.2392 | -0.7 [-8.1, +6.4] p 1.0000 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| STORY | 267 | 77 | 52.3 | 30.4 | 30.0 | +21.5 [+11.2, +32.1] p 0.0004 | +22.2 [+14.6, +29.6] p 0.0001 |
| NOVEL | 264 | 77 | 71.9 | 66.7 | 60.2 | +4.9 [-1.2, +11.6] p 0.1871 | +11.4 [+2.9, +19.1] p 0.0112 |
| VIDEO | 204 | 76 | 62.6 | 52.9 | 37.8 | +9.4 [-1.5, +21.6] p 0.1541 | +24.6 [+16.5, +32.6] p 0.0001 |
| CIRCUIT | 262 | 78 | 58.0 | 58.4 | 46.7 | -0.4 [-8.6, +7.3] p 1.0000 | +11.1 [+2.0, +19.3] p 0.0225 |
| STUDENT | 180 | 64 | 69.4 | 54.8 | 57.8 | +14.5 [+4.0, +25.7] p 0.0190 | +11.7 [+4.2, +18.7] p 0.0086 |
| DEMAND | 213 | 70 | 54.0 | 41.3 | 38.2 | +12.7 [+0.5, +24.6] p 0.0594 | +15.6 [+4.4, +26.7] p 0.0178 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| aggregation | 58 | 21 | 29.3 | 20.7 | 22.8 | +8.6 [-15.5, +32.7] p 0.6067 | +5.3 [-7.3, +18.9] p 0.6185 |
| cumulative | 84 | 36 | 27.7 | 15.5 | 14.3 | +12.0 [+0.0, +25.0] p 0.1123 | +13.2 [+1.3, +26.4] p 0.0836 |
| fact_recall | 267 | 76 | 80.2 | 64.0 | 55.1 | +16.1 [+6.8, +25.7] p 0.0015 | +25.1 [+17.1, +32.6] p 0.0001 |
| messy_variant | 124 | 40 | 61.8 | 59.7 | 50.8 | +1.6 [-12.8, +15.9] p 0.9181 | +10.6 [-1.7, +22.3] p 0.1427 |
| multi_hop | 121 | 35 | 66.1 | 59.5 | 49.6 | +6.6 [-5.2, +19.7] p 0.3877 | +16.5 [+1.6, +30.2] p 0.0528 |
| negative | 154 | 62 | 54.5 | 58.4 | 54.9 | -3.9 [-9.6, +1.3] p 0.2392 | -0.7 [-8.1, +6.4] p 1.0000 |
| preference | 80 | 19 | 84.8 | 87.5 | 60.0 | -3.8 [-13.9, +6.9] p 0.6479 | +24.1 [+9.0, +36.4] p 0.0134 |
| procedure_advice | 166 | 44 | 75.3 | 49.4 | 54.8 | +25.6 [+10.9, +41.7] p 0.0032 | +20.5 [+11.1, +30.2] p 0.0004 |
| temporal | 197 | 60 | 52.8 | 36.5 | 25.9 | +16.2 [+4.0, +29.7] p 0.0219 | +26.9 [+16.0, +37.0] p 0.0001 |
| update | 139 | 49 | 41.0 | 35.2 | 38.9 | +5.8 [-5.2, +16.7] p 0.3796 | +2.2 [-7.6, +10.6] p 0.7540 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 68.9 | 37.7 | 50650 |
| vector | 74.4 | 27.9 | 63209 |
| long context | 81.6 | 22.9 | 533625 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 67.1 (76) | 66.7 (150) | 60.1 (288) | 55.9 (417) |
| ICE, only the families introduced by 25% | 67.1 | 74.3 | 72.5 | 67.2 |
| vector | 60.0 (75) | 54.0 (150) | 47.9 (290) | 47.7 (417) |
| vector, only the families introduced by 25% | 60.0 | 58.0 | 57.4 | 59.1 |
| long context | 69.7 (76) | 53.0 (149) | 37.4 (289) | 32.1 (417) |
| long context, only the families introduced by 25% | 69.7 | 48.6 | 21.7 | 20.9 |

#### S8 (S1's style twin)

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | ICE − system |
|---|---|---|---|---|---|---|---|
| ICE | 271 | 57 | 94.5 | 89.8 … 98.0 | 35.8 | 25556 | — |
| vector | 271 | 57 | 95.2 | 91.7 … 98.3 | 38.0 | 28077 | -0.7 (271 pairs) |
| long context | 265 | 57 | 94.3 | 90.3 … 97.8 | 29.1 | 128453 | +0.4 (265 pairs) |
| Mem0 | 130 | 57 | 81.5 | 73.6 … 88.3 | 40.0 | 4852 | +13.1 (130 pairs) |
| A-Mem | 130 | 57 | 88.5 | 82.8 … 93.7 | 46.2 | 12389 | +6.2 (130 pairs) |
| Graphiti | 130 | 57 | 83.1 | 75.2 … 90.0 | 20.8 | 4690 | +11.5 (130 pairs) |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 271 | 57 | 94.5 | 95.2 | 94.3 | -0.7 [-4.3, +1.9] p 0.8341 | +0.4 [-1.7, +2.8] p 1.0000 |
| all, strict (SCA) | 271 | 57 | 35.8 | 38.0 | 29.1 | -2.2 [-9.2, +4.7] p 0.6038 | +6.0 [-1.2, +13.2] p 0.1420 |
| evidence inside 256K | 257 | 47 | 95.7 | 96.1 | 95.6 | -0.4 [-3.6, +2.2] p 1.0000 | +0.4 [-1.2, +2.6] p 1.0000 |
| evidence inside 256K, strict (SCA) | 257 | 47 | 37.4 | 37.4 | 28.7 | +0.0 [-6.8, +7.3] p 1.0000 | +8.0 [+0.4, +15.5] p 0.0551 |
| changed facts | 145 | 32 | 94.5 | 94.5 | 94.4 | +0.0 [-5.6, +4.1] p 1.0000 | +0.7 [-2.1, +4.2] p 1.0000 |
| never said | 14 | 14 | 71.4 | 78.6 | 71.4 | -7.1 [-21.4, +0.0] p 1.0000 | +0.0 [-21.4, +21.4] p 1.0000 |

| history | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| S8 | 271 | 57 | 94.5 | 95.2 | 94.3 | -0.7 [-4.3, +1.9] p 0.8341 | +0.4 [-1.7, +2.8] p 1.0000 |

| question type | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| attribution | 15 | 3 | 100.0 | 100.0 | 100.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [+0.0, +0.0] p 1.0000 |
| fact_recall | 28 | 6 | 100.0 | 100.0 | 100.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [+0.0, +0.0] p 1.0000 |
| hypothetical | 4 | 1 | 100.0 | 100.0 | 100.0 | — | — |
| negative | 10 | 10 | 70.0 | 70.0 | 70.0 | +0.0 [+0.0, +0.0] p 1.0000 | +0.0 [-30.0, +30.0] p 1.0000 |
| preference | 7 | 1 | 85.7 | 100.0 | 85.7 | — | — |
| temporal | 17 | 6 | 94.1 | 94.1 | 88.2 | +0.0 [-15.8, +18.8] p 1.0000 | +5.9 [+0.0, +21.4] p 1.0000 |
| update | 190 | 30 | 94.7 | 95.3 | 95.1 | -0.5 [-4.8, +2.6] p 1.0000 | +0.0 [-2.4, +2.9] p 1.0000 |

| system | answers with something unsupported (raw flags) | outdated value on changed facts | prompt tokens per right answer |
|---|---|---|---|
| ICE | 62.0 | 2.8 | 27053 |
| vector | 60.2 | 5.5 | 29491 |
| long context | 68.7 | 4.9 | 136160 |

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 100.0 (19) | 89.5 (38) | 93.2 (44) | 93.0 (57) |
| ICE, only the families introduced by 25% | 100.0 | 94.7 | 94.7 | 100.0 |
| vector | 94.7 (19) | 89.5 (38) | 95.5 (44) | 93.0 (57) |
| vector, only the families introduced by 25% | 94.7 | 94.7 | 94.7 | 100.0 |
| long context | 100.0 (19) | 89.5 (38) | 95.3 (43) | 90.9 (55) |
| long context, only the families introduced by 25% | 100.0 | 94.7 | 100.0 | 100.0 |

#### Suites together (S8 left out)

##### all 19 histories

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |
|---|---|---|---|---|---|---|---|
| ICE | 4524 | 1319 | 76.5 | 74.5 … 78.6 | 27.6 | 29398 | 76.0 |
| vector | 4528 | 1319 | 72.3 | 69.9 … 74.7 | 26.4 | 31224 | 70.5 |
| long context | 4511 | 1320 | 67.3 | 65.2 … 69.4 | 18.7 | 188045 | 67.3 |

ICE is ahead of vector in 10 of 19 histories and of long context in 12.

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 84.1 (276) | 81.2 (590) | 76.1 (923) | 71.8 (1285) |
| ICE, only the families introduced by 25% | 84.1 | 81.7 | 83.2 | 83.1 |
| vector | 82.1 (274) | 76.6 (593) | 71.9 (922) | 67.6 (1287) |
| vector, only the families introduced by 25% | 82.1 | 80.5 | 80.2 | 81.1 |
| long context | 84.6 (273) | 76.2 (589) | 62.5 (921) | 54.6 (1281) |
| long context, only the families introduced by 25% | 84.6 | 74.2 | 56.8 | 50.8 |

| first ask after the answer changed, every question | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 203 | 147 | 29 | 27 |
| vector | 203 | 149 | 23 | 31 |
| long context | 203 | 156 | 17 | 30 |

| first ask after the answer changed, asked of every system | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 85 | 68 | 7 | 10 |
| vector | 85 | 74 | 3 | 8 |
| long context | 85 | 73 | 2 | 10 |
| Mem0 | 85 | 49 | 19 | 17 |
| A-Mem | 85 | 61 | 10 | 14 |
| Graphiti | 85 | 43 | 11 | 31 |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 4539 | 1320 | 76.5 | 72.3 | 67.3 | +4.1 [+2.4, +5.8] p 0.0001 | +9.1 [+7.5, +10.7] p 0.0001 |
| all, strict (SCA) | 4539 | 1320 | 27.6 | 26.4 | 18.7 | +1.2 [-0.7, +3.0] p 0.1867 | +8.9 [+7.3, +10.6] p 0.0001 |
| evidence inside 256K | 3181 | 1071 | 84.0 | 80.6 | 86.3 | +3.4 [+1.8, +5.0] p 0.0001 | -2.4 [-3.8, -1.0] p 0.0009 |
| evidence inside 256K, strict (SCA) | 3181 | 1071 | 31.0 | 29.6 | 24.9 | +1.4 [-0.7, +3.6] p 0.1915 | +6.1 [+4.0, +8.2] p 0.0001 |
| evidence beyond 256K | 1029 | 497 | 61.3 | 52.3 | 13.2 | +8.8 [+4.3, +13.1] p 0.0002 | +48.0 [+43.8, +52.0] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 1029 | 497 | 21.3 | 19.3 | 1.9 | +1.9 [-1.4, +5.2] p 0.2777 | +19.2 [+16.2, +22.2] p 0.0001 |
| changed facts | 663 | 219 | 75.8 | 78.0 | 77.8 | -2.1 [-5.6, +1.2] p 0.2392 | -2.0 [-5.6, +1.8] p 0.3311 |
| never said | 329 | 197 | 51.7 | 54.6 | 53.4 | -3.0 [-6.9, +0.9] p 0.1722 | -1.8 [-6.5, +2.9] p 0.5303 |

| evidence this many tokens back | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| <32K | 845 | 476 | 92.1 | 93.5 | 93.8 | -1.3 [-2.9, +0.3] p 0.1365 | -1.6 [-3.3, +0.2] p 0.1013 |
| 32K-128K | 1540 | 912 | 83.5 | 80.2 | 86.1 | +3.3 [+1.2, +5.2] p 0.0014 | -2.6 [-4.4, -0.7] p 0.0091 |
| 128K-512K | 1500 | 731 | 71.5 | 62.9 | 48.8 | +8.6 [+5.5, +11.6] p 0.0001 | +22.6 [+19.5, +25.8] p 0.0001 |
| >512K | 325 | 190 | 50.9 | 41.4 | 9.6 | +9.3 [+2.2, +16.4] p 0.0184 | +41.2 [+34.4, +48.3] p 0.0001 |

##### real people (six + private)

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |
|---|---|---|---|---|---|---|---|
| ICE | 2135 | 675 | 61.3 | 57.9 … 64.7 | 20.0 | 30159 | 65.0 |
| vector | 2137 | 675 | 50.4 | 46.6 … 54.1 | 14.5 | 30988 | 54.2 |
| long context | 2136 | 675 | 46.5 | 43.6 … 49.5 | 10.5 | 232533 | 51.9 |

ICE is ahead of vector in 9 of 11 histories and of long context in 9.

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 68.2 (110) | 64.8 (244) | 61.3 (452) | 57.1 (643) |
| ICE, only the families introduced by 25% | 68.2 | 70.9 | 68.6 | 64.0 |
| vector | 62.0 (108) | 51.8 (245) | 49.2 (453) | 47.7 (644) |
| vector, only the families introduced by 25% | 62.0 | 58.4 | 57.6 | 58.2 |
| long context | 68.2 (110) | 50.4 (244) | 41.5 (453) | 34.8 (643) |
| long context, only the families introduced by 25% | 68.2 | 41.8 | 25.5 | 21.0 |

| first ask after the answer changed, every question | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 90 | 39 | 26 | 25 |
| vector | 90 | 38 | 21 | 31 |
| long context | 90 | 47 | 15 | 28 |

| first ask after the answer changed, asked of every system | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 27 | 13 | 6 | 8 |
| vector | 27 | 17 | 2 | 8 |
| long context | 27 | 17 | 1 | 9 |
| Mem0 | 27 | 6 | 7 | 14 |
| A-Mem | 27 | 14 | 3 | 10 |
| Graphiti | 27 | 3 | 7 | 17 |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 2142 | 675 | 61.3 | 50.4 | 46.5 | +10.8 [+7.7, +14.1] p 0.0001 | +14.6 [+11.6, +17.6] p 0.0001 |
| all, strict (SCA) | 2142 | 675 | 20.0 | 14.5 | 10.5 | +5.4 [+2.9, +7.9] p 0.0001 | +9.3 [+7.2, +11.5] p 0.0001 |
| evidence inside 256K | 1089 | 517 | 67.1 | 54.2 | 70.5 | +12.8 [+8.8, +16.8] p 0.0001 | -3.5 [-7.0, -0.1] p 0.0510 |
| evidence inside 256K, strict (SCA) | 1089 | 517 | 24.6 | 15.8 | 18.1 | +8.7 [+5.5, +11.9] p 0.0001 | +6.5 [+3.2, +9.7] p 0.0004 |
| evidence beyond 256K | 835 | 378 | 57.2 | 44.6 | 14.1 | +12.4 [+7.4, +17.2] p 0.0001 | +43.1 [+38.3, +48.1] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 835 | 378 | 16.5 | 13.2 | 1.9 | +3.2 [-0.5, +6.8] p 0.0994 | +14.6 [+11.6, +17.7] p 0.0001 |
| changed facts | 212 | 90 | 46.2 | 43.9 | 44.3 | +2.4 [-5.5, +10.3] p 0.6339 | +1.9 [-7.8, +11.1] p 0.7773 |
| never said | 218 | 86 | 48.2 | 53.7 | 51.1 | -5.5 [-10.8, -0.4] p 0.0565 | -3.2 [-9.5, +3.1] p 0.4093 |

| evidence this many tokens back | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| <32K | 56 | 52 | 67.9 | 62.5 | 75.0 | +5.4 [-5.8, +16.7] p 0.5498 | -7.1 [-16.7, +1.9] p 0.2982 |
| 32K-128K | 572 | 415 | 67.0 | 56.4 | 71.6 | +10.6 [+5.9, +15.3] p 0.0001 | -4.6 [-8.9, -0.2] p 0.0525 |
| 128K-512K | 971 | 464 | 64.0 | 48.4 | 41.4 | +15.4 [+11.2, +19.8] p 0.0001 | +22.4 [+18.4, +26.6] p 0.0001 |
| >512K | 325 | 190 | 50.9 | 41.4 | 9.6 | +9.3 [+2.2, +16.4] p 0.0184 | +41.2 [+34.4, +48.3] p 0.0001 |

##### synthetic

| system | observations | families | ACC | 95% (families) | SCA | prompt tokens | each history counted once |
|---|---|---|---|---|---|---|---|
| ICE | 2389 | 644 | 90.1 | 88.4 … 91.8 | 34.4 | 28719 | 91.1 |
| vector | 2391 | 644 | 91.9 | 90.2 … 93.5 | 37.0 | 31434 | 92.7 |
| long context | 2375 | 645 | 86.0 | 83.9 … 87.9 | 26.0 | 148034 | 88.5 |

ICE is ahead of vector in 1 of 8 histories and of long context in 3.

| ACC at each point (families introduced by then) | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE | 94.6 (166) | 92.8 (346) | 90.2 (471) | 86.6 (642) |
| ICE, only the families introduced by 25% | 94.6 | 88.4 | 92.2 | 94.6 |
| vector | 95.2 (166) | 94.0 (348) | 93.8 (469) | 87.6 (643) |
| vector, only the families introduced by 25% | 95.2 | 94.0 | 93.9 | 94.6 |
| long context | 95.7 (163) | 94.5 (345) | 82.9 (468) | 74.6 (638) |
| long context, only the families introduced by 25% | 95.7 | 95.0 | 76.5 | 69.4 |

| first ask after the answer changed, every question | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 113 | 108 | 3 | 2 |
| vector | 113 | 111 | 2 | 0 |
| long context | 113 | 109 | 2 | 2 |

| first ask after the answer changed, asked of every system | n | current value | old value | neither |
|---|---|---|---|---|
| ICE | 58 | 55 | 1 | 2 |
| vector | 58 | 57 | 1 | 0 |
| long context | 58 | 56 | 1 | 1 |
| Mem0 | 58 | 43 | 12 | 3 |
| A-Mem | 58 | 47 | 7 | 4 |
| Graphiti | 58 | 40 | 4 | 14 |

| questions | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| all | 2397 | 645 | 90.1 | 91.9 | 86.0 | -1.8 [-2.9, -0.7] p 0.0014 | +4.1 [+2.5, +5.7] p 0.0001 |
| all, strict (SCA) | 2397 | 645 | 34.4 | 37.0 | 26.0 | -2.5 [-4.9, +0.0] p 0.0517 | +8.5 [+5.9, +11.1] p 0.0001 |
| evidence inside 256K | 2092 | 554 | 92.8 | 94.3 | 94.5 | -1.5 [-2.5, -0.6] p 0.0026 | -1.7 [-2.9, -0.6] p 0.0050 |
| evidence inside 256K, strict (SCA) | 2092 | 554 | 34.3 | 36.7 | 28.5 | -2.4 [-5.0, +0.2] p 0.0901 | +5.9 [+3.2, +8.6] p 0.0002 |
| evidence beyond 256K | 194 | 119 | 78.9 | 85.6 | 9.4 | -6.7 [-13.4, -0.5] p 0.0694 | +69.3 [+61.0, +76.5] p 0.0001 |
| evidence beyond 256K, strict (SCA) | 194 | 119 | 41.8 | 45.4 | 2.1 | -3.6 [-12.2, +4.9] p 0.4667 | +39.1 [+31.2, +47.0] p 0.0001 |
| changed facts | 451 | 129 | 89.8 | 94.0 | 93.7 | -4.2 [-7.4, -1.4] p 0.0088 | -3.8 [-7.0, -0.8] p 0.0235 |
| never said | 111 | 111 | 58.6 | 56.4 | 57.8 | +1.8 [-3.6, +7.3] p 0.7504 | +0.9 [-5.5, +6.4] p 1.0000 |

| evidence this many tokens back | observations | families | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| <32K | 789 | 424 | 93.9 | 95.7 | 95.1 | -1.8 [-3.2, -0.5] p 0.0237 | -1.2 [-2.8, +0.5] p 0.2417 |
| 32K-128K | 968 | 497 | 93.2 | 94.2 | 94.6 | -1.0 [-2.3, +0.2] p 0.1540 | -1.5 [-2.9, +0.0] p 0.0713 |
| 128K-512K | 529 | 267 | 85.4 | 89.4 | 62.4 | -4.0 [-7.2, -0.7] p 0.0273 | +22.9 [+18.3, +27.4] p 0.0001 |

Not graded yet (left out above):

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
- logs/z4-run-main/grade-z44p-mem0-S1 (graded, not used: the suite is incomplete)
- logs/z4-run-main/grade-z44p-mem0-S2
- logs/z4-run-main/grade-z44p-mem0-S3
- logs/z4-run-main/grade-z44p-mem0-S4
- logs/z4-run-main/grade-z44p-mem0-S5
- logs/z4-run-main/grade-z44p-mem0-S6
- logs/z4-run-main/grade-z44p-mem0-S7
- logs/z4-run-main/grade-z44p-mem0-S8
- logs/z4-run-main/grade-z44p-mem0-S9

## I19. WHY_WRONG (why_wrong.py)

### Why answers are wrong

Written by `experiments/final/why_wrong.py`; do not edit by hand. Was the turn holding the right value in the prompt?

#### real people

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 713 | 454 | 174 | 85 | 61 of 212 | 57 | 4 | 60 | 14 | 39 | 93.9, 78.3 |
| vector | 959 | 421 | 209 | 329 | 46 of 212 | 28 | 18 | 36 | 9 | 20 | 86.3, 64.1 |
| long context | 1036 | 320 | 121 | 595 | 40 of 212 | 27 | 13 | 171 | 145 | 10 | 89.2, 7.3 |
| Mem0 | 265 | 91 | 76 | 98 | 8 of 31 | 4 | 4 | 0 | 0 | 0 | — |
| A-Mem | 191 | 26 | 54 | 111 | 3 of 31 | 1 | 2 | 0 | 0 | 0 | — |
| Graphiti | 292 | 97 | 54 | 141 | 7 of 31 | 3 | 4 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 177, 53; neither 10, 0; new only 18, 4; old only 7, 4
- vector: both 131, 26; neither 31, 7; new only 25, 2; old only 25, 11
- Mem0: both 9, 3; neither 11, 3; new only 10, 1; old only 1, 1
- A-Mem: both 10, 0; neither 10, 0; new only 7, 1; old only 4, 2
- Graphiti: both 6, 3; neither 12, 1; new only 10, 1; old only 3, 2
- long context: both 117, 21; neither 61, 13; new only 33, 6; old only 1, 0

#### six people

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 470 | 319 | 98 | 53 | 46 of 122 | 44 | 2 | 42 | 10 | 26 | 92.5, 76.2 |
| vector | 620 | 287 | 128 | 205 | 34 of 122 | 23 | 11 | 19 | 2 | 14 | 88.6, 78.1 |
| long context | 696 | 194 | 87 | 415 | 28 of 122 | 21 | 7 | 117 | 103 | 4 | 90.7, 4.7 |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 100, 42; neither 7, 0; new only 12, 2; old only 3, 2
- vector: both 77, 21; neither 18, 4; new only 10, 2; old only 17, 7
- long context: both 65, 19; neither 42, 7; new only 14, 2; old only 1, 0

#### private

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 243 | 135 | 76 | 32 | 15 of 90 | 13 | 2 | 18 | 4 | 13 | 97.2, 83.3 |
| vector | 339 | 134 | 81 | 124 | 12 of 90 | 5 | 7 | 17 | 7 | 6 | 83.8, 48.5 |
| long context | 340 | 126 | 34 | 180 | 12 of 90 | 6 | 6 | 54 | 42 | 6 | 86.1, 13.0 |
| Mem0 | 565 | 199 | 155 | 211 | 21 of 90 | 8 | 13 | 3 | 0 | 2 | 77.8, 77.8 |
| A-Mem | 191 | 26 | 54 | 111 | 3 of 31 | 1 | 2 | 0 | 0 | 0 | — |
| Graphiti | 292 | 97 | 54 | 141 | 7 of 31 | 3 | 4 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 77, 11; neither 3, 0; new only 6, 2; old only 4, 2
- vector: both 54, 5; neither 13, 3; new only 15, 0; old only 8, 4
- Mem0: both 32, 7; neither 30, 8; new only 24, 3; old only 4, 3
- A-Mem: both 10, 0; neither 10, 0; new only 7, 1; old only 4, 2
- Graphiti: both 6, 3; neither 12, 1; new only 10, 1; old only 3, 2
- long context: both 52, 2; neither 19, 6; new only 19, 4

#### synthetic

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 191 | 134 | 0 | 57 | 15 of 415 | 12 | 3 | 35 | 11 | 20 | 88.6, 57.1 |
| vector | 146 | 122 | 0 | 24 | 10 of 416 | 10 | 0 | 22 | 2 | 20 | 100.0, 90.9 |
| long context | 287 | 113 | 0 | 174 | 7 of 413 | 7 | 0 | 95 | 82 | 12 | 99.0, 12.6 |
| Mem0 | 202 | 78 | 0 | 124 | 22 of 157 | 3 | 19 | 0 | 0 | 0 | — |
| A-Mem | 154 | 32 | 0 | 122 | 19 of 157 | 1 | 18 | 0 | 0 | 0 | — |
| Graphiti | 329 | 121 | 0 | 208 | 11 of 157 | 3 | 8 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 372, 12; neither 6, 1; new only 9, 0; old only 28, 2
- vector: both 390, 9; neither 1, 0; new only 3, 1; old only 22, 0
- Mem0: both 55, 2; neither 39, 8; new only 33, 1; old only 30, 11
- A-Mem: both 70, 1; neither 29, 6; new only 24, 0; old only 34, 12
- Graphiti: both 61, 2; neither 32, 2; new only 27, 1; old only 37, 6
- long context: both 398, 7; new only 15, 0

## I20. CLASSIFIER_SIX_OVERLAP (JSON only; classifier_overlap_six.py)

```json
{
 "labelled_rows": 33197,
 "turns": {
  "STORY": {
   "turns": 858,
   "in_labelled": 0
  },
  "NOVEL": {
   "turns": 759,
   "in_labelled": 0
  },
  "VIDEO": {
   "turns": 544,
   "in_labelled": 0
  },
  "CIRCUIT": {
   "turns": 656,
   "in_labelled": 0
  },
  "STUDENT": {
   "turns": 752,
   "in_labelled": 0
  },
  "DEMAND": {
   "turns": 434,
   "in_labelled": 0
  }
 },
 "turns_total": 4003,
 "turns_in_labelled": 0,
 "questions": 663,
 "questions_in_labelled": 2,
 "question_matches": [
  {
   "words": 6,
   "sources": [
    "synthetic"
   ]
  },
  {
   "words": 8,
   "sources": [
    "lmsys"
   ]
  }
 ]
}
```

## I21. FOUND_KEPT_READ (JSON only; found_kept_read.py)

```json
{
 "private": {
  "questions": 339,
  "with_evidence": 315,
  "ICE": {
   "found": 0.9062,
   "all_found": 0.8349,
   "wrong": 109,
   "wrong_all_found": 63,
   "right_all_found": {
    "n": 263,
    "share": 0.7605,
    "ci95": [
     0.6972,
     0.8224
    ]
   },
   "right_none_found": {
    "n": 11,
    "share": 0.0,
    "ci95": [
     0.0,
     0.0
    ]
   },
   "right": {
    "n": 315,
    "share": 0.654,
    "ci95": [
     0.5864,
     0.7152
    ]
   },
   "changed": 31,
   "old_given": 6,
   "old_given_both": 5,
   "old_given_new_only": 1,
   "old_given_old_only": 0,
   "old_given_neither": 0
  },
  "vector": {
   "found": 0.7553,
   "all_found": 0.6825,
   "wrong": 152,
   "wrong_all_found": 70,
   "right_all_found": {
    "n": 215,
    "share": 0.6744,
    "ci95": [
     0.5973,
     0.75
    ]
   },
   "right_none_found": {
    "n": 53,
    "share": 0.2075,
    "ci95": [
     0.102,
     0.3333
    ]
   },
   "right": {
    "n": 315,
    "share": 0.5175,
    "ci95": [
     0.4489,
     0.5864
    ]
   },
   "changed": 31,
   "old_given": 3,
   "old_given_both": 1,
   "old_given_new_only": 0,
   "old_given_old_only": 1,
   "old_given_neither": 1
  },
  "Mem0": {
   "found": 0.5231,
   "all_found": 0.4,
   "wrong": 258,
   "wrong_all_found": 89,
   "right_all_found": {
    "n": 126,
    "share": 0.2937,
    "ci95": [
     0.2047,
     0.3937
    ]
   },
   "right_none_found": {
    "n": 111,
    "share": 0.1441,
    "ci95": [
     0.0642,
     0.2321
    ]
   },
   "right": {
    "n": 315,
    "share": 0.181,
    "ci95": [
     0.132,
     0.2344
    ]
   },
   "changed": 31,
   "old_given": 8,
   "old_given_both": 3,
   "old_given_new_only": 1,
   "old_given_old_only": 1,
   "old_given_neither": 3
  },
  "A-Mem": {
   "found": 0.5006,
   "all_found": 0.4032,
   "wrong": 186,
   "wrong_all_found": 26,
   "right_all_found": {
    "n": 127,
    "share": 0.7953,
    "ci95": [
     0.7188,
     0.8672
    ]
   },
   "right_none_found": {
    "n": 126,
    "share": 0.1349,
    "ci95": [
     0.0741,
     0.2069
    ]
   },
   "right": {
    "n": 315,
    "share": 0.4095,
    "ci95": [
     0.3395,
     0.4738
    ]
   },
   "changed": 31,
   "old_given": 3,
   "old_given_both": 0,
   "old_given_new_only": 1,
   "old_given_old_only": 2,
   "old_given_neither": 0
  },
  "Graphiti": {
   "found": 0.4336,
   "all_found": 0.3524,
   "wrong": 286,
   "wrong_all_found": 97,
   "right_all_found": {
    "n": 111,
    "share": 0.1261,
    "ci95": [
     0.0561,
     0.2114
    ]
   },
   "right_none_found": {
    "n": 149,
    "share": 0.0738,
    "ci95": [
     0.0342,
     0.1241
    ]
   },
   "right": {
    "n": 315,
    "share": 0.0921,
    "ci95": [
     0.0575,
     0.1293
    ]
   },
   "changed": 31,
   "old_given": 7,
   "old_given_both": 3,
   "old_given_new_only": 1,
   "old_given_old_only": 2,
   "old_given_neither": 1
  },
  "long context": {
   "found": 0.8447,
   "all_found": 0.8063,
   "wrong": 130,
   "wrong_all_found": 76,
   "right_all_found": {
    "n": 254,
    "share": 0.7008,
    "ci95": [
     0.6333,
     0.7656
    ]
   },
   "right_none_found": {
    "n": 36,
    "share": 0.1389,
    "ci95": [
     0.0526,
     0.25
    ]
   },
   "right": {
    "n": 315,
    "share": 0.5873,
    "ci95": [
     0.525,
     0.652
    ]
   },
   "changed": 31,
   "old_given": 1,
   "old_given_both": 0,
   "old_given_new_only": 1,
   "old_given_old_only": 0,
   "old_given_neither": 0
  },
  "pairs": {
   "A-Mem vs ICE": {
    "n": 125,
    "first": 0.808,
    "second": 0.776,
    "diff": 0.032,
    "ci95": [
     -0.0496,
     0.1167
    ]
   },
   "Mem0 vs ICE": {
    "n": 125,
    "first": 0.296,
    "second": 0.784,
    "diff": -0.488,
    "ci95": [
     -0.5896,
     -0.375
    ]
   },
   "Graphiti vs ICE": {
    "n": 105,
    "first": 0.1333,
    "second": 0.8286,
    "diff": -0.6952,
    "ci95": [
     -0.8037,
     -0.5784
    ]
   },
   "vector vs ICE": {
    "n": 199,
    "first": 0.7085,
    "second": 0.7789,
    "diff": -0.0704,
    "ci95": [
     -0.1451,
     0.0
    ]
   },
   "Mem0 vs A-Mem": {
    "n": 80,
    "first": 0.2625,
    "second": 0.7875,
    "diff": -0.525,
    "ci95": [
     -0.6533,
     -0.3924
    ]
   },
   "Graphiti vs A-Mem": {
    "n": 56,
    "first": 0.1071,
    "second": 0.7679,
    "diff": -0.6607,
    "ci95": [
     -0.8065,
     -0.5082
    ]
   }
  }
 },
 "synthetic": {
  "questions": 1031,
  "with_evidence": 923,
  "ICE": {
   "found": 0.9599,
   "all_found": 0.9599,
   "wrong": 69,
   "wrong_all_found": 53,
   "right_all_found": {
    "n": 886,
    "share": 0.9402,
    "ci95": [
     0.9219,
     0.9576
    ]
   },
   "right_none_found": {
    "n": 37,
    "share": 0.5676,
    "ci95": [
     0.3947,
     0.7297
    ]
   },
   "right": {
    "n": 923,
    "share": 0.9252,
    "ci95": [
     0.9059,
     0.9432
    ]
   },
   "changed": 155,
   "old_given": 5,
   "old_given_both": 3,
   "old_given_new_only": 0,
   "old_given_old_only": 1,
   "old_given_neither": 1
  },
  "vector": {
   "found": 0.9827,
   "all_found": 0.9827,
   "wrong": 53,
   "wrong_all_found": 46,
   "right_all_found": {
    "n": 907,
    "share": 0.9493,
    "ci95": [
     0.9337,
     0.9651
    ]
   },
   "right_none_found": {
    "n": 16,
    "share": 0.5625,
    "ci95": [
     0.2857,
     0.8125
    ]
   },
   "right": {
    "n": 923,
    "share": 0.9426,
    "ci95": [
     0.9263,
     0.9585
    ]
   },
   "changed": 155,
   "old_given": 3,
   "old_given_both": 2,
   "old_given_new_only": 1,
   "old_given_old_only": 0,
   "old_given_neither": 0
  },
  "Mem0": {
   "found": 0.6847,
   "all_found": 0.6847,
   "wrong": 201,
   "wrong_all_found": 78,
   "right_all_found": {
    "n": 632,
    "share": 0.8766,
    "ci95": [
     0.8476,
     0.9035
    ]
   },
   "right_none_found": {
    "n": 291,
    "share": 0.5773,
    "ci95": [
     0.5069,
     0.6392
    ]
   },
   "right": {
    "n": 923,
    "share": 0.7822,
    "ci95": [
     0.7517,
     0.8118
    ]
   },
   "changed": 155,
   "old_given": 22,
   "old_given_both": 2,
   "old_given_new_only": 1,
   "old_given_old_only": 11,
   "old_given_neither": 8
  },
  "A-Mem": {
   "found": 0.7519,
   "all_found": 0.7519,
   "wrong": 154,
   "wrong_all_found": 32,
   "right_all_found": {
    "n": 694,
    "share": 0.9539,
    "ci95": [
     0.9368,
     0.9688
    ]
   },
   "right_none_found": {
    "n": 229,
    "share": 0.4672,
    "ci95": [
     0.3896,
     0.5435
    ]
   },
   "right": {
    "n": 923,
    "share": 0.8332,
    "ci95": [
     0.8059,
     0.859
    ]
   },
   "changed": 155,
   "old_given": 19,
   "old_given_both": 1,
   "old_given_new_only": 0,
   "old_given_old_only": 12,
   "old_given_neither": 6
  },
  "Graphiti": {
   "found": 0.6262,
   "all_found": 0.6262,
   "wrong": 327,
   "wrong_all_found": 121,
   "right_all_found": {
    "n": 578,
    "share": 0.7907,
    "ci95": [
     0.7522,
     0.8278
    ]
   },
   "right_none_found": {
    "n": 345,
    "share": 0.4029,
    "ci95": [
     0.3433,
     0.4654
    ]
   },
   "right": {
    "n": 923,
    "share": 0.6457,
    "ci95": [
     0.6078,
     0.6819
    ]
   },
   "changed": 155,
   "old_given": 11,
   "old_given_both": 2,
   "old_given_new_only": 1,
   "old_given_old_only": 6,
   "old_given_neither": 2
  },
  "long context": {
   "found": 0.9772,
   "all_found": 0.9772,
   "wrong": 69,
   "wrong_all_found": 48,
   "right_all_found": {
    "n": 902,
    "share": 0.9468,
    "ci95": [
     0.9284,
     0.9625
    ]
   },
   "right_none_found": {
    "n": 21,
    "share": 0.0,
    "ci95": [
     0.0,
     0.0
    ]
   },
   "right": {
    "n": 923,
    "share": 0.9252,
    "ci95": [
     0.9039,
     0.9434
    ]
   },
   "changed": 155,
   "old_given": 3,
   "old_given_both": 3,
   "old_given_new_only": 0,
   "old_given_old_only": 0,
   "old_given_neither": 0
  },
  "pairs": {
   "A-Mem vs ICE": {
    "n": 684,
    "first": 0.9532,
    "second": 0.9444,
    "diff": 0.0088,
    "ci95": [
     -0.0059,
     0.0241
    ]
   },
   "Mem0 vs ICE": {
    "n": 619,
    "first": 0.8772,
    "second": 0.9467,
    "diff": -0.0695,
    "ci95": [
     -0.0942,
     -0.0468
    ]
   },
   "Graphiti vs ICE": {
    "n": 572,
    "first": 0.7902,
    "second": 0.9441,
    "diff": -0.1538,
    "ci95": [
     -0.1907,
     -0.1185
    ]
   },
   "vector vs ICE": {
    "n": 881,
    "first": 0.9535,
    "second": 0.9421,
    "diff": 0.0114,
    "ci95": [
     -0.0011,
     0.0239
    ]
   },
   "Mem0 vs A-Mem": {
    "n": 533,
    "first": 0.8724,
    "second": 0.9493,
    "diff": -0.0769,
    "ci95": [
     -0.1052,
     -0.0496
    ]
   },
   "Graphiti vs A-Mem": {
    "n": 492,
    "first": 0.7947,
    "second": 0.9573,
    "diff": -0.1626,
    "ci95": [
     -0.2017,
     -0.1235
    ]
   }
  }
 },
 "old_rate": {
  "real": {
   "ICE": {
    "both": [
     53,
     177
    ],
    "otherwise": [
     8,
     35
    ],
    "both_share": 0.2994,
    "otherwise_share": 0.2286,
    "diff": 0.0709,
    "ci95": [
     -0.1253,
     0.2589
    ]
   },
   "vector": {
    "both": [
     26,
     131
    ],
    "otherwise": [
     20,
     81
    ],
    "both_share": 0.1985,
    "otherwise_share": 0.2469,
    "diff": -0.0484,
    "ci95": [
     -0.202,
     0.1003
    ]
   },
   "long context": {
    "both": [
     21,
     117
    ],
    "otherwise": [
     19,
     95
    ],
    "both_share": 0.1795,
    "otherwise_share": 0.2,
    "diff": -0.0205,
    "ci95": [
     -0.1286,
     0.0938
    ]
   },
   "three": {
    "both": [
     100,
     425
    ],
    "otherwise": [
     47,
     211
    ],
    "both_share": 0.2353,
    "otherwise_share": 0.2227,
    "diff": 0.0125,
    "ci95": [
     -0.086,
     0.1087
    ]
   }
  },
  "six people": {
   "ICE": {
    "both": [
     42,
     100
    ],
    "otherwise": [
     4,
     22
    ],
    "both_share": 0.42,
    "otherwise_share": 0.1818,
    "diff": 0.2382,
    "ci95": [
     0.0246,
     0.4585
    ]
   },
   "vector": {
    "both": [
     21,
     77
    ],
    "otherwise": [
     13,
     45
    ],
    "both_share": 0.2727,
    "otherwise_share": 0.2889,
    "diff": -0.0162,
    "ci95": [
     -0.2336,
     0.2155
    ]
   },
   "long context": {
    "both": [
     19,
     65
    ],
    "otherwise": [
     9,
     57
    ],
    "both_share": 0.2923,
    "otherwise_share": 0.1579,
    "diff": 0.1344,
    "ci95": [
     -0.0154,
     0.2834
    ]
   },
   "three": {
    "both": [
     82,
     242
    ],
    "otherwise": [
     26,
     124
    ],
    "both_share": 0.3388,
    "otherwise_share": 0.2097,
    "diff": 0.1292,
    "ci95": [
     0.0098,
     0.2504
    ]
   }
  },
  "synthetic": {
   "ICE": {
    "both": [
     12,
     372
    ],
    "otherwise": [
     3,
     43
    ],
    "both_share": 0.0323,
    "otherwise_share": 0.0698,
    "diff": -0.0375,
    "ci95": [
     -0.146,
     0.0426
    ]
   },
   "vector": {
    "both": [
     9,
     390
    ],
    "otherwise": [
     1,
     26
    ],
    "both_share": 0.0231,
    "otherwise_share": 0.0385,
    "diff": -0.0154,
    "ci95": [
     -0.0895,
     0.04
    ]
   },
   "long context": {
    "both": [
     7,
     398
    ],
    "otherwise": [
     0,
     15
    ],
    "both_share": 0.0176,
    "otherwise_share": 0.0,
    "diff": 0.0176,
    "ci95": [
     0.007,
     0.0323
    ]
   },
   "three": {
    "both": [
     28,
     1160
    ],
    "otherwise": [
     4,
     84
    ],
    "both_share": 0.0241,
    "otherwise_share": 0.0476,
    "diff": -0.0235,
    "ci95": [
     -0.0978,
     0.0312
    ]
   }
  }
 }
}
```

## I22. HUMAN_ALL (JSON only; human_sample.py)

```json
{
 "all": {
  "answers": 220,
  "verdicts": 437,
  "agree": 394,
  "agreement": 0.9016,
  "agreement_ci95": [
   0.865,
   0.9339
  ],
  "kappa": 0.763,
  "kappa_ci95": [
   0.6776,
   0.839
  ],
  "judge_withheld": 35,
  "judge_gave": 8
 },
 "by_suite": {
  "synthetic": {
   "answers": 123,
   "verdicts": 244,
   "agree": 234,
   "agreement": 0.959,
   "agreement_ci95": [
    0.9221,
    0.9878
   ],
   "kappa": 0.8743,
   "kappa_ci95": [
    0.7582,
    0.9636
   ],
   "judge_withheld": 7,
   "judge_gave": 3
  },
  "private": {
   "answers": 37,
   "verdicts": 74,
   "agree": 51,
   "agreement": 0.6892,
   "agreement_ci95": [
    0.5541,
    0.8108
   ],
   "kappa": 0.402,
   "kappa_ci95": [
    0.2049,
    0.6088
   ],
   "judge_withheld": 22,
   "judge_gave": 1
  },
  "six people": {
   "answers": 60,
   "verdicts": 119,
   "agree": 109,
   "agreement": 0.916,
   "agreement_ci95": [
    0.8644,
    0.9664
   ],
   "kappa": 0.8255,
   "kappa_ci95": [
    0.7101,
    0.9272
   ],
   "judge_withheld": 6,
   "judge_gave": 4
  }
 },
 "by_system": {
  "full_default": {
   "answers": 72,
   "verdicts": 142,
   "agree": 128,
   "agreement": 0.9014,
   "agreement_ci95": [
    0.8322,
    0.958
   ],
   "kappa": 0.7428,
   "kappa_ci95": [
    0.5714,
    0.8865
   ],
   "judge_withheld": 14,
   "judge_gave": 0
  },
  "long": {
   "answers": 74,
   "verdicts": 147,
   "agree": 133,
   "agreement": 0.9048,
   "agreement_ci95": [
    0.8446,
    0.9527
   ],
   "kappa": 0.7712,
   "kappa_ci95": [
    0.6304,
    0.8891
   ],
   "judge_withheld": 12,
   "judge_gave": 2
  },
  "vector": {
   "answers": 74,
   "verdicts": 148,
   "agree": 133,
   "agreement": 0.8986,
   "agreement_ci95": [
    0.8311,
    0.9527
   ],
   "kappa": 0.7701,
   "kappa_ci95": [
    0.6149,
    0.8969
   ],
   "judge_withheld": 9,
   "judge_gave": 6
  }
 },
 "between_people": {
  "n": 217,
  "agreement": 0.9217,
  "agreement_ci95": [
   0.8848,
   0.9539
  ],
  "kappa": 0.7967,
  "kappa_ci95": [
   0.6975,
   0.8836
  ]
 },
 "private_by_person": {
  "author": {
   "answers": 37,
   "agree": 23,
   "judge_withheld": 14,
   "judge_gave": 0
  },
  "second": {
   "answers": 37,
   "agree": 28,
   "judge_withheld": 8,
   "judge_gave": 1
  }
 }
}
```

## I23. HUMAN_SIX (JSON only; human_sample.py)

```json
{
 "grader_1": {
  "graded": 60,
  "left": 0,
  "vs_judge": {
   "n": 60,
   "agreement": 0.9167,
   "agreement_ci95": [
    0.85,
    0.9833
   ],
   "kappa": 0.8295,
   "kappa_ci95": [
    0.6747,
    0.9655
   ]
  },
  "judge_by_person": {
   "correct": {
    "correct": 32,
    "partial": 2,
    "incorrect": 1
   },
   "partial": {
    "correct": 0,
    "partial": 8,
    "incorrect": 0
   },
   "incorrect": {
    "correct": 2,
    "partial": 1,
    "incorrect": 14
   }
  },
  "claims_called_invented": {
   "stated": 22,
   "not_stated": 34,
   "cant_tell": 0
  },
  "claims_accepted": {
   "stated": 96,
   "not_stated": 23,
   "cant_tell": 0
  }
 },
 "grader_2": {
  "graded": 59,
  "left": 1,
  "vs_judge": {
   "n": 59,
   "agreement": 0.9153,
   "agreement_ci95": [
    0.8475,
    0.9831
   ],
   "kappa": 0.8209,
   "kappa_ci95": [
    0.6563,
    0.9626
   ]
  },
  "judge_by_person": {
   "correct": {
    "correct": 34,
    "partial": 0,
    "incorrect": 1
   },
   "partial": {
    "correct": 4,
    "partial": 4,
    "incorrect": 0
   },
   "incorrect": {
    "correct": 0,
    "partial": 11,
    "incorrect": 5
   }
  },
  "claims_called_invented": {
   "stated": 20,
   "not_stated": 8,
   "cant_tell": 28
  },
  "claims_accepted": {
   "stated": 88,
   "not_stated": 6,
   "cant_tell": 25
  }
 },
 "graders_agree": {
  "n": 59,
  "agreement": 0.8644,
  "agreement_ci95": [
   0.7627,
   0.9492
  ],
  "kappa": 0.7163,
  "kappa_ci95": [
   0.5179,
   0.8854
  ]
 },
 "correct_by_system": {
  "full_default": {
   "n": 20,
   "judge": 13,
   "grader_1": 13,
   "grader_2": 14
  },
  "bare_dated": {
   "n": 20,
   "judge": 11,
   "grader_1": 10,
   "grader_2": 11
  },
  "long_dated": {
   "n": 20,
   "judge": 11,
   "grader_1": 11,
   "grader_2": 13
  }
 },
 "never_said": {
  "n": 21,
  "grader_1_with_judge": 19,
  "grader_2_with_judge": 21
 },
 "flags": {
  "n": 56,
  "stated_by_both": 16,
  "stated_by_any": 26,
  "not_stated_by_both": 6
 }
}
```

## I24. ICE_READ (JSON only; ice_read.py)

```json
{
 "legs_seen": [
  "bm25",
  "codex_facts",
  "cold",
  "vector"
 ],
 "gate": {
  "six": {
   "question": {
    "n": 1395,
    "fetch": 1096,
    "no, let in by the check": 281,
    "no": 18
   },
   "control": {
    "n": 199,
    "fetch": 90,
    "no, let in by the check": 62,
    "no": 47
   }
  },
  "priv": {
   "question": {
    "n": 752,
    "fetch": 750,
    "no, let in by the check": 1,
    "no": 1
   },
   "control": {
    "n": 62,
    "fetch": 58,
    "no, let in by the check": 0,
    "no": 4
   }
  },
  "real": {
   "question": {
    "n": 2147,
    "fetch": 1846,
    "no, let in by the check": 282,
    "no": 19
   },
   "control": {
    "n": 261,
    "fetch": 148,
    "no, let in by the check": 62,
    "no": 51
   }
  },
  "syn": {
   "question": {
    "n": 2397,
    "fetch": 2200,
    "no, let in by the check": 146,
    "no": 51
   },
   "control": {
    "n": 103,
    "fetch": 84,
    "no, let in by the check": 5,
    "no": 14
   }
  },
  "all": {
   "question": {
    "n": 4544,
    "fetch": 4046,
    "no, let in by the check": 428,
    "no": 70
   },
   "control": {
    "n": 364,
    "fetch": 232,
    "no, let in by the check": 67,
    "no": 65
   }
  }
 },
 "seconds": {
  "six": {
   "n": 1395,
   "median": 45.8,
   "p90": 95.2,
   "lowest_history": 15.9,
   "highest_history": 80.8
  },
  "priv": {
   "n": 346,
   "median": 18.9,
   "p90": 71.1,
   "lowest_history": 10.5,
   "highest_history": 67.4
  },
  "real": {
   "n": 1741,
   "median": 39.3,
   "p90": 89.1,
   "lowest_history": 10.5,
   "highest_history": 80.8
  },
  "syn": {
   "n": 1044,
   "median": 6.6,
   "p90": 10.9,
   "lowest_history": 3.5,
   "highest_history": 12.1
  },
  "all": {
   "n": 2785,
   "median": 17.1,
   "p90": 78.0,
   "lowest_history": 3.5,
   "highest_history": 80.8
  }
 },
 "wider_search": {
  "six": {
   "n": 1619,
   "only_vector": 1
  },
  "priv": {
   "n": 814,
   "only_vector": 0
  },
  "real": {
   "n": 2433,
   "only_vector": 1
  },
  "syn": {
   "n": 2500,
   "only_vector": 0
  },
  "all": {
   "n": 4933,
   "only_vector": 1
  }
 },
 "lead": {
  "n": 2131,
  "points": 0.1079,
  "by": {
   "user": {
    "n": 502,
    "net": 7
   },
   "assistant": {
    "n": 1123,
    "net": 208
   },
   "both": {
    "n": 288,
    "net": 27
   },
   "no evidence": {
    "n": 218,
    "net": -12
   }
  },
  "replies_share": 0.9043,
  "replies_share_ci95": [
   0.7519,
   1.1081
  ]
 },
 "kinds": {
  "fact_recall": {
   "observations": 397,
   "families": 117,
   "ICE": 0.8489,
   "vector": 0.6524,
   "long context": 0.6096,
   "vs_vector": {
    "pairs": 397,
    "families": 117,
    "diff": 0.1965,
    "ci95": [
     0.122,
     0.2793
    ],
    "p": 0.0001
   },
   "vs_long": {
    "pairs": 397,
    "families": 117,
    "diff": 0.2393,
    "ci95": [
     0.1816,
     0.2964
    ],
    "p": 0.0001
   }
  },
  "temporal": {
   "observations": 321,
   "families": 98,
   "ICE": 0.5296,
   "vector": 0.3894,
   "long context": 0.3156,
   "vs_vector": {
    "pairs": 321,
    "families": 98,
    "diff": 0.1402,
    "ci95": [
     0.0487,
     0.2335
    ],
    "p": 0.0058
   },
   "vs_long": {
    "pairs": 320,
    "families": 98,
    "diff": 0.2125,
    "ci95": [
     0.1347,
     0.2932
    ],
    "p": 0.0001
   }
  },
  "procedure_advice": {
   "observations": 280,
   "families": 77,
   "ICE": 0.7143,
   "vector": 0.4607,
   "long context": 0.5288,
   "vs_vector": {
    "pairs": 280,
    "families": 77,
    "diff": 0.2536,
    "ci95": [
     0.1304,
     0.3633
    ],
    "p": 0.0003
   },
   "vs_long": {
    "pairs": 278,
    "families": 77,
    "diff": 0.1835,
    "ci95": [
     0.1041,
     0.2609
    ],
    "p": 0.0001
   }
  },
  "update": {
   "observations": 238,
   "families": 78,
   "ICE": 0.458,
   "vector": 0.4454,
   "long context": 0.4328,
   "vs_vector": {
    "pairs": 238,
    "families": 78,
    "diff": 0.0126,
    "ci95": [
     -0.0661,
     0.0909
    ],
    "p": 0.8464
   },
   "vs_long": {
    "pairs": 238,
    "families": 78,
    "diff": 0.0252,
    "ci95": [
     -0.0612,
     0.1028
    ],
    "p": 0.6315
   }
  },
  "messy_variant": {
   "observations": 227,
   "families": 71,
   "ICE": 0.652,
   "vector": 0.5639,
   "long context": 0.511,
   "vs_vector": {
    "pairs": 227,
    "families": 71,
    "diff": 0.0881,
    "ci95": [
     -0.0177,
     0.2023
    ],
    "p": 0.1597
   },
   "vs_long": {
    "pairs": 227,
    "families": 71,
    "diff": 0.141,
    "ci95": [
     0.0405,
     0.2389
    ],
    "p": 0.0119
   }
  },
  "negative": {
   "observations": 218,
   "families": 86,
   "ICE": 0.4817,
   "vector": 0.5367,
   "long context": 0.5115,
   "vs_vector": {
    "pairs": 218,
    "families": 86,
    "diff": -0.055,
    "ci95": [
     -0.1101,
     -0.0048
    ],
    "p": 0.056
   },
   "vs_long": {
    "pairs": 217,
    "families": 86,
    "diff": -0.0323,
    "ci95": [
     -0.0959,
     0.0286
    ],
    "p": 0.3989
   }
  },
  "multi_hop": {
   "observations": 151,
   "families": 43,
   "ICE": 0.6556,
   "vector": 0.5828,
   "long context": 0.4901,
   "vs_vector": {
    "pairs": 151,
    "families": 43,
    "diff": 0.0728,
    "ci95": [
     -0.0325,
     0.1831
    ],
    "p": 0.2283
   },
   "vs_long": {
    "pairs": 151,
    "families": 43,
    "diff": 0.1656,
    "ci95": [
     0.035,
     0.2877
    ],
    "p": 0.0251
   }
  },
  "cumulative": {
   "observations": 117,
   "families": 51,
   "ICE": 0.2393,
   "vector": 0.1197,
   "long context": 0.1293,
   "vs_vector": {
    "pairs": 117,
    "families": 51,
    "diff": 0.1197,
    "ci95": [
     0.0234,
     0.2281
    ],
    "p": 0.0347
   },
   "vs_long": {
    "pairs": 116,
    "families": 51,
    "diff": 0.1121,
    "ci95": [
     0.0,
     0.2222
    ],
    "p": 0.0799
   }
  },
  "preference": {
   "observations": 104,
   "families": 26,
   "ICE": 0.8558,
   "vector": 0.9135,
   "long context": 0.6154,
   "vs_vector": {
    "pairs": 104,
    "families": 26,
    "diff": -0.0577,
    "ci95": [
     -0.1402,
     0.0316
    ],
    "p": 0.3012
   },
   "vs_long": {
    "pairs": 104,
    "families": 26,
    "diff": 0.2404,
    "ci95": [
     0.102,
     0.3451
    ],
    "p": 0.0057
   }
  },
  "aggregation": {
   "observations": 78,
   "families": 28,
   "ICE": 0.2692,
   "vector": 0.1923,
   "long context": 0.2078,
   "vs_vector": {
    "pairs": 78,
    "families": 28,
    "diff": 0.0769,
    "ci95": [
     -0.1071,
     0.2468
    ],
    "p": 0.5207
   },
   "vs_long": {
    "pairs": 77,
    "families": 28,
    "diff": 0.0519,
    "ci95": [
     -0.0494,
     0.1519
    ],
    "p": 0.458
   }
  }
 }
}
```

## I25. LOCAL_SECOND (JSON only; local_second.py)

```json
{
 "model": "Qwen3.6 35B-A3B (UD-IQ4_XS), thinking off, temperature 0",
 "prompts": 6348,
 "complete": 6287,
 "totals": {
  "ice-complete": 3171,
  "vector-complete": 3116,
  "vector-too_long": 52,
  "ice-incomplete": 3,
  "vector-incomplete": 6
 },
 "histories": {
  "S1": {
   "ice-complete": 141,
   "vector-complete": 141
  },
  "S2": {
   "ice-complete": 113,
   "vector-complete": 113
  },
  "S3": {
   "ice-complete": 74,
   "vector-complete": 74
  },
  "S4": {
   "ice-complete": 200,
   "vector-complete": 199,
   "vector-too_long": 1
  },
  "S5": {
   "ice-complete": 124,
   "vector-complete": 124
  },
  "S6": {
   "ice-complete": 83,
   "vector-complete": 83
  },
  "S7": {
   "ice-complete": 141,
   "vector-complete": 141
  },
  "S9": {
   "ice-complete": 271,
   "vector-complete": 258,
   "vector-too_long": 13
  },
  "A": {
   "ice-complete": 98,
   "vector-complete": 98
  },
  "SW": {
   "ice-complete": 26,
   "vector-complete": 26
  },
  "LAP": {
   "ice-complete": 18,
   "vector-complete": 18
  },
  "ICE2": {
   "ice-complete": 111,
   "ice-incomplete": 1,
   "vector-complete": 110,
   "vector-incomplete": 2
  },
  "B": {
   "ice-complete": 154,
   "vector-complete": 153,
   "vector-incomplete": 1
  },
  "STORY": {
   "ice-complete": 293,
   "vector-complete": 286,
   "vector-incomplete": 3,
   "vector-too_long": 4
  },
  "NOVEL": {
   "ice-complete": 298,
   "vector-complete": 297,
   "vector-too_long": 1
  },
  "VIDEO": {
   "ice-complete": 235,
   "vector-complete": 235
  },
  "CIRCUIT": {
   "ice-complete": 301,
   "vector-complete": 295,
   "vector-too_long": 6
  },
  "STUDENT": {
   "ice-complete": 245,
   "vector-complete": 218,
   "vector-too_long": 27
  },
  "DEMAND": {
   "ice-complete": 245,
   "ice-incomplete": 2,
   "vector-complete": 247
  }
 }
}
```

## I26. LOCOMO_MEMORY (JSON only; locomo_memory.py)

```json
{
 "questions": 1540,
 "answer_words": 3.0,
 "answer_words_at_most_five": 0.7,
 "evidence_tokens": {
  "median": 46,
  "p95": 159
 },
 "ICE": {
  "questions": 1532,
  "found": 0.9288,
  "all_found": 0.8988,
  "none_found": 0.0529,
  "first_in_top": {
   "1": 0.6064,
   "5": 0.8544,
   "10": 0.891
  },
  "j_all": {
   "n": 1377,
   "j": 0.8206
  },
  "j_part": {
   "n": 74,
   "j": 0.527
  },
  "j_none": {
   "n": 81,
   "j": 0.2099
  },
  "j_by_first_rank": {
   "1": {
    "n": 929,
    "j": 0.8579
   },
   "2-5": {
    "n": 380,
    "j": 0.7605
   },
   "6-10": {
    "n": 56,
    "j": 0.6786
   },
   "11+": {
    "n": 86,
    "j": 0.5233
   }
  }
 },
 "ICE, 2K": {
  "questions": 1532,
  "found": 0.8642,
  "all_found": 0.8107,
  "none_found": 0.0901,
  "first_in_top": {
   "1": 0.5992,
   "5": 0.8479,
   "10": 0.891
  },
  "j_all": {
   "n": 1242,
   "j": 0.8543
  },
  "j_part": {
   "n": 152,
   "j": 0.625
  },
  "j_none": {
   "n": 138,
   "j": 0.2681
  },
  "j_by_first_rank": {
   "1": {
    "n": 918,
    "j": 0.866
   },
   "2-5": {
    "n": 381,
    "j": 0.7822
   },
   "6-10": {
    "n": 66,
    "j": 0.697
   },
   "11+": {
    "n": 29,
    "j": 0.5862
   }
  }
 }
}
```

## I27. LONG_WINDOW (JSON only; evidence_found.py, long_window.py, union.py, why_wrong.py)

4,536 rows, one per ask; values counted:

```
{
 "[1, \"in\"]": 2109,
 "[55, \"in\"]": 139,
 "[316, \"in\"]": 126,
 "[1, null]": 116,
 "[531, \"out\"]": 69,
 "[316, \"out\"]": 55,
 "[229, \"out\"]": 54,
 "[227, \"out\"]": 52,
 "[631, \"out\"]": 48,
 "[889, \"out\"]": 46,
 "[492, \"out\"]": 46,
 "[386, \"out\"]": 44,
 "[483, \"out\"]": 41,
 "[26, \"in\"]": 38,
 "[356, \"out\"]": 38,
 "[164, \"out\"]": 37,
 "[486, \"out\"]": 37,
 "[752, \"out\"]": 36,
 "[234, \"out\"]": 35,
 "[202, \"out\"]": 28
}
```

## I28. MINI_JUDGE (JSON only; mini_judge.py, second_model.py)

```json
{
 "sample": 220,
 "margin_points": 5.0,
 "rounds": {
  "1": {
   "near": [],
   "level": [
    "gpt4omini-json",
    "gpt41mini-json"
   ],
   "judges": {
    "gpt4omini-json": {
     "all": {
      "answers": 219,
      "verdicts": 326,
      "agreement": 0.8067,
      "muse_agreement": 0.9049,
      "minus_muse": -0.0982,
      "minus_muse_ci95": [
       -0.1619,
       -0.037
      ],
      "kappa": 0.4309,
      "judge_stricter": 26,
      "judge_looser": 37,
      "with_muse": 0.7306
     },
     "synthetic": {
      "answers": 122,
      "verdicts": 170,
      "agreement": 0.8706,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0882,
      "minus_muse_ci95": [
       -0.1576,
       -0.0233
      ],
      "kappa": 0.5724,
      "judge_stricter": 19,
      "judge_looser": 3,
      "with_muse": 0.8443
     },
     "author": {
      "answers": 37,
      "verdicts": 37,
      "agreement": 0.8108,
      "muse_agreement": 0.6216,
      "minus_muse": 0.1892,
      "minus_muse_ci95": [
       -0.0541,
       0.4324
      ],
      "kappa": 0.1279,
      "judge_stricter": 2,
      "judge_looser": 5,
      "with_muse": 0.4324
     },
     "six": {
      "answers": 60,
      "verdicts": 119,
      "agreement": 0.7143,
      "muse_agreement": 0.916,
      "minus_muse": -0.2017,
      "minus_muse_ci95": [
       -0.3193,
       -0.0855
      ],
      "kappa": 0.344,
      "judge_stricter": 5,
      "judge_looser": 29,
      "with_muse": 0.6833
     },
     "by_system": {
      "ice": {
       "answers": 72,
       "verdicts": 107,
       "agreement": 0.7944,
       "muse_agreement": 0.9159,
       "minus_muse": -0.1215,
       "minus_muse_ci95": [
        -0.2381,
        -0.0093
       ],
       "kappa": 0.324,
       "judge_stricter": 12,
       "judge_looser": 10,
       "with_muse": 0.6806
      },
      "vector": {
       "answers": 73,
       "verdicts": 111,
       "agreement": 0.7748,
       "muse_agreement": 0.8919,
       "minus_muse": -0.1171,
       "minus_muse_ci95": [
        -0.2321,
        -0.0082
       ],
       "kappa": 0.401,
       "judge_stricter": 8,
       "judge_looser": 17,
       "with_muse": 0.726
      },
      "long": {
       "answers": 74,
       "verdicts": 108,
       "agreement": 0.8519,
       "muse_agreement": 0.9074,
       "minus_muse": -0.0556,
       "minus_muse_ci95": [
        -0.1504,
        0.0354
       ],
       "kappa": 0.559,
       "judge_stricter": 6,
       "judge_looser": 10,
       "with_muse": 0.7838
      }
     },
     "tilt": {
      "ice": -2.1,
      "vector": 7.5,
      "ice_minus_vector": -9.6,
      "ci95": [
       -24.1,
       4.2
      ]
     }
    },
    "gpt41mini-json": {
     "all": {
      "answers": 220,
      "verdicts": 327,
      "agreement": 0.7829,
      "muse_agreement": 0.9052,
      "minus_muse": -0.1223,
      "minus_muse_ci95": [
       -0.1815,
       -0.0635
      ],
      "kappa": 0.1692,
      "judge_stricter": 5,
      "judge_looser": 66,
      "with_muse": 0.7
     },
     "synthetic": {
      "answers": 123,
      "verdicts": 171,
      "agreement": 0.8421,
      "muse_agreement": 0.9591,
      "minus_muse": -0.117,
      "minus_muse_ci95": [
       -0.1761,
       -0.0618
      ],
      "kappa": 0.0216,
      "judge_stricter": 4,
      "judge_looser": 23,
      "with_muse": 0.7886
     },
     "author": {
      "answers": 37,
      "verdicts": 37,
      "agreement": 0.8378,
      "muse_agreement": 0.6216,
      "minus_muse": 0.2162,
      "minus_muse_ci95": [
       0.0,
       0.4324
      ],
      "kappa": 0.1838,
      "judge_stricter": 1,
      "judge_looser": 5,
      "with_muse": 0.5135
     },
     "six": {
      "answers": 60,
      "verdicts": 119,
      "agreement": 0.6807,
      "muse_agreement": 0.916,
      "minus_muse": -0.2353,
      "minus_muse_ci95": [
       -0.3529,
       -0.1176
      ],
      "kappa": 0.2228,
      "judge_stricter": 0,
      "judge_looser": 38,
      "with_muse": 0.6333
     },
     "by_system": {
      "ice": {
       "answers": 72,
       "verdicts": 107,
       "agreement": 0.8224,
       "muse_agreement": 0.9159,
       "minus_muse": -0.0935,
       "minus_muse_ci95": [
        -0.2018,
        0.0095
       ],
       "kappa": 0.1195,
       "judge_stricter": 2,
       "judge_looser": 17,
       "with_muse": 0.7222
      },
      "vector": {
       "answers": 74,
       "verdicts": 112,
       "agreement": 0.75,
       "muse_agreement": 0.8929,
       "minus_muse": -0.1429,
       "minus_muse_ci95": [
        -0.25,
        -0.0446
       ],
       "kappa": 0.237,
       "judge_stricter": 2,
       "judge_looser": 26,
       "with_muse": 0.7027
      },
      "long": {
       "answers": 74,
       "verdicts": 108,
       "agreement": 0.7778,
       "muse_agreement": 0.9074,
       "minus_muse": -0.1296,
       "minus_muse_ci95": [
        -0.2364,
        -0.0268
       ],
       "kappa": 0.0981,
       "judge_stricter": 1,
       "judge_looser": 23,
       "with_muse": 0.6757
      }
     },
     "tilt": {
      "ice": 13.2,
      "vector": 23.6,
      "ice_minus_vector": -10.5,
      "ci95": [
       -24.1,
       3.3
      ]
     }
    }
   },
   "pending": 0
  },
  "2": {
   "near": [
    "gpt56luna",
    "gpt56terra"
   ],
   "level": [
    "gpt54mini",
    "gpt56luna",
    "gpt56terra"
   ],
   "judges": {
    "gpt54mini": {
     "all": {
      "answers": 216,
      "verdicts": 321,
      "agreement": 0.8411,
      "muse_agreement": 0.9034,
      "minus_muse": -0.0623,
      "minus_muse_ci95": [
       -0.1128,
       -0.012
      ],
      "kappa": 0.5273,
      "judge_stricter": 21,
      "judge_looser": 30,
      "with_muse": 0.8009
     },
     "synthetic": {
      "answers": 120,
      "verdicts": 167,
      "agreement": 0.8922,
      "muse_agreement": 0.9581,
      "minus_muse": -0.0659,
      "minus_muse_ci95": [
       -0.1227,
       -0.0117
      ],
      "kappa": 0.4895,
      "judge_stricter": 7,
      "judge_looser": 11,
      "with_muse": 0.85
     },
     "author": {
      "answers": 37,
      "verdicts": 37,
      "agreement": 0.7568,
      "muse_agreement": 0.6216,
      "minus_muse": 0.1351,
      "minus_muse_ci95": [
       -0.0541,
       0.3243
      ],
      "kappa": 0.33,
      "judge_stricter": 7,
      "judge_looser": 2,
      "with_muse": 0.6486
     },
     "six": {
      "answers": 59,
      "verdicts": 117,
      "agreement": 0.7949,
      "muse_agreement": 0.9145,
      "minus_muse": -0.1197,
      "minus_muse_ci95": [
       -0.2203,
       -0.0339
      ],
      "kappa": 0.5478,
      "judge_stricter": 7,
      "judge_looser": 17,
      "with_muse": 0.7966
     },
     "by_system": {
      "ice": {
       "answers": 71,
       "verdicts": 105,
       "agreement": 0.8571,
       "muse_agreement": 0.9143,
       "minus_muse": -0.0571,
       "minus_muse_ci95": [
        -0.1495,
        0.03
       ],
       "kappa": 0.4332,
       "judge_stricter": 6,
       "judge_looser": 9,
       "with_muse": 0.7887
      },
      "vector": {
       "answers": 71,
       "verdicts": 108,
       "agreement": 0.8519,
       "muse_agreement": 0.8889,
       "minus_muse": -0.037,
       "minus_muse_ci95": [
        -0.1226,
        0.0476
       ],
       "kappa": 0.6309,
       "judge_stricter": 7,
       "judge_looser": 9,
       "with_muse": 0.8451
      },
      "long": {
       "answers": 74,
       "verdicts": 108,
       "agreement": 0.8148,
       "muse_agreement": 0.9074,
       "minus_muse": -0.0926,
       "minus_muse_ci95": [
        -0.1776,
        -0.0096
       ],
       "kappa": 0.4487,
       "judge_stricter": 8,
       "judge_looser": 12,
       "with_muse": 0.7703
      }
     },
     "tilt": {
      "ice": 3.5,
      "vector": 0.7,
      "ice_minus_vector": 2.8,
      "ci95": [
       -9.9,
       15.5
      ]
     }
    },
    "gpt56luna": {
     "all": {
      "answers": 219,
      "verdicts": 325,
      "agreement": 0.8892,
      "muse_agreement": 0.9046,
      "minus_muse": -0.0154,
      "minus_muse_ci95": [
       -0.0452,
       0.0124
      ],
      "kappa": 0.7211,
      "judge_stricter": 29,
      "judge_looser": 7,
      "with_muse": 0.9498
     },
     "synthetic": {
      "answers": 122,
      "verdicts": 169,
      "agreement": 0.9349,
      "muse_agreement": 0.9586,
      "minus_muse": -0.0237,
      "minus_muse_ci95": [
       -0.0592,
       0.0059
      ],
      "kappa": 0.7543,
      "judge_stricter": 8,
      "judge_looser": 3,
      "with_muse": 0.959
     },
     "author": {
      "answers": 37,
      "verdicts": 37,
      "agreement": 0.6486,
      "muse_agreement": 0.6216,
      "minus_muse": 0.027,
      "minus_muse_ci95": [
       -0.0541,
       0.1351
      ],
      "kappa": 0.3099,
      "judge_stricter": 13,
      "judge_looser": 0,
      "with_muse": 0.9189
     },
     "six": {
      "answers": 60,
      "verdicts": 119,
      "agreement": 0.8992,
      "muse_agreement": 0.916,
      "minus_muse": -0.0168,
      "minus_muse_ci95": [
       -0.0833,
       0.0339
      ],
      "kappa": 0.7921,
      "judge_stricter": 8,
      "judge_looser": 4,
      "with_muse": 0.95
     },
     "by_system": {
      "ice": {
       "answers": 72,
       "verdicts": 107,
       "agreement": 0.9065,
       "muse_agreement": 0.9159,
       "minus_muse": -0.0093,
       "minus_muse_ci95": [
        -0.0636,
        0.0357
       ],
       "kappa": 0.7348,
       "judge_stricter": 10,
       "judge_looser": 0,
       "with_muse": 0.9444
      },
      "vector": {
       "answers": 73,
       "verdicts": 110,
       "agreement": 0.8727,
       "muse_agreement": 0.8909,
       "minus_muse": -0.0182,
       "minus_muse_ci95": [
        -0.0762,
        0.0377
       ],
       "kappa": 0.7021,
       "judge_stricter": 8,
       "judge_looser": 6,
       "with_muse": 0.9452
      },
      "long": {
       "answers": 74,
       "verdicts": 108,
       "agreement": 0.8889,
       "muse_agreement": 0.9074,
       "minus_muse": -0.0185,
       "minus_muse_ci95": [
        -0.066,
        0.0192
       ],
       "kappa": 0.726,
       "judge_stricter": 11,
       "judge_looser": 1,
       "with_muse": 0.9595
      }
     },
     "tilt": {
      "ice": -11.8,
      "vector": -3.4,
      "ice_minus_vector": -8.4,
      "ci95": [
       -18.8,
       2.0
      ]
     }
    },
    "gpt56terra": {
     "all": {
      "answers": 220,
      "verdicts": 327,
      "agreement": 0.9083,
      "muse_agreement": 0.9052,
      "minus_muse": 0.0031,
      "minus_muse_ci95": [
       -0.0183,
       0.0246
      ],
      "kappa": 0.77,
      "judge_stricter": 27,
      "judge_looser": 3,
      "with_muse": 0.9636
     },
     "synthetic": {
      "answers": 123,
      "verdicts": 171,
      "agreement": 0.9766,
      "muse_agreement": 0.9591,
      "minus_muse": 0.0175,
      "minus_muse_ci95": [
       -0.0062,
       0.0517
      ],
      "kappa": 0.9094,
      "judge_stricter": 4,
      "judge_looser": 0,
      "with_muse": 0.9675
     },
     "author": {
      "answers": 37,
      "verdicts": 37,
      "agreement": 0.6216,
      "muse_agreement": 0.6216,
      "minus_muse": 0.0,
      "minus_muse_ci95": [
       -0.0811,
       0.0811
      ],
      "kappa": 0.2825,
      "judge_stricter": 14,
      "judge_looser": 0,
      "with_muse": 0.9459
     },
     "six": {
      "answers": 60,
      "verdicts": 119,
      "agreement": 0.8992,
      "muse_agreement": 0.916,
      "minus_muse": -0.0168,
      "minus_muse_ci95": [
       -0.0508,
       0.0
      ],
      "kappa": 0.7936,
      "judge_stricter": 9,
      "judge_looser": 3,
      "with_muse": 0.9667
     },
     "by_system": {
      "ice": {
       "answers": 72,
       "verdicts": 107,
       "agreement": 0.9252,
       "muse_agreement": 0.9159,
       "minus_muse": 0.0093,
       "minus_muse_ci95": [
        0.0,
        0.0294
       ],
       "kappa": 0.7803,
       "judge_stricter": 8,
       "judge_looser": 0,
       "with_muse": 0.9861
      },
      "vector": {
       "answers": 74,
       "verdicts": 112,
       "agreement": 0.9107,
       "muse_agreement": 0.8929,
       "minus_muse": 0.0179,
       "minus_muse_ci95": [
        -0.0183,
        0.0672
       ],
       "kappa": 0.7925,
       "judge_stricter": 7,
       "judge_looser": 3,
       "with_muse": 0.9595
      },
      "long": {
       "answers": 74,
       "verdicts": 108,
       "agreement": 0.8889,
       "muse_agreement": 0.9074,
       "minus_muse": -0.0185,
       "minus_muse_ci95": [
        -0.066,
        0.0192
       ],
       "kappa": 0.7326,
       "judge_stricter": 12,
       "judge_looser": 0,
       "with_muse": 0.9459
      }
     },
     "tilt": {
      "ice": -10.4,
      "vector": -4.7,
      "ice_minus_vector": -5.7,
      "ci95": [
       -14.8,
       3.9
      ]
     }
    }
   },
   "pending": 0
  }
 },
 "chosen": "gpt56terra",
 "muse": {
  "all": {
   "answers": 220,
   "verdicts": 327,
   "agreement": 0.9052,
   "muse_agreement": 0.9052,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.7574,
   "judge_stricter": 25,
   "judge_looser": 6,
   "with_muse": 1.0
  },
  "synthetic": {
   "answers": 123,
   "verdicts": 171,
   "agreement": 0.9591,
   "muse_agreement": 0.9591,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8388,
   "judge_stricter": 5,
   "judge_looser": 2,
   "with_muse": 1.0
  },
  "author": {
   "answers": 37,
   "verdicts": 37,
   "agreement": 0.6216,
   "muse_agreement": 0.6216,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.2825,
   "judge_stricter": 14,
   "judge_looser": 0,
   "with_muse": 1.0
  },
  "six": {
   "answers": 60,
   "verdicts": 119,
   "agreement": 0.916,
   "muse_agreement": 0.916,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8255,
   "judge_stricter": 6,
   "judge_looser": 4,
   "with_muse": 1.0
  },
  "by_system": {
   "ice": {
    "answers": 72,
    "verdicts": 107,
    "agreement": 0.9159,
    "muse_agreement": 0.9159,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.7571,
    "judge_stricter": 9,
    "judge_looser": 0,
    "with_muse": 1.0
   },
   "vector": {
    "answers": 74,
    "verdicts": 112,
    "agreement": 0.8929,
    "muse_agreement": 0.8929,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.7467,
    "judge_stricter": 7,
    "judge_looser": 5,
    "with_muse": 1.0
   },
   "long": {
    "answers": 74,
    "verdicts": 108,
    "agreement": 0.9074,
    "muse_agreement": 0.9074,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.7659,
    "judge_stricter": 9,
    "judge_looser": 1,
    "with_muse": 1.0
   }
  },
  "tilt": {
   "ice": -11.8,
   "vector": -3.4,
   "ice_minus_vector": -8.4,
   "ci95": [
    -18.7,
    1.2
   ]
  }
 }
}
```

## I29. MINI_JUDGE_CHEAP (JSON only; mini_judge.py)

```json
{
 "sample": 183,
 "note": "synthetic + six people only (the author's left out)",
 "margin_points": 5.0,
 "round": {
  "near": [
   "or-hy4flash",
   "or-qwen4a3b",
   "or-glm53flash",
   "gpt56terra"
  ],
  "level": [
   "or-qwen37flash",
   "or-hy4flash",
   "or-qwen4a3b",
   "or-glm53flash",
   "gpt56terra"
  ],
  "judges": {
   "or-qwen37flash": {
    "all": {
     "answers": 182,
     "verdicts": 288,
     "agreement": 0.8299,
     "muse_agreement": 0.9444,
     "minus_muse": -0.1146,
     "minus_muse_ci95": [
      -0.1643,
      -0.0704
     ],
     "kappa": 0.4558,
     "judge_stricter": 9,
     "judge_looser": 40,
     "with_muse": 0.8297
    },
    "synthetic": {
     "answers": 123,
     "verdicts": 171,
     "agreement": 0.8596,
     "muse_agreement": 0.9591,
     "minus_muse": -0.0994,
     "minus_muse_ci95": [
      -0.1538,
      -0.0508
     ],
     "kappa": 0.1934,
     "judge_stricter": 4,
     "judge_looser": 20,
     "with_muse": 0.8293
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 59,
     "verdicts": 117,
     "agreement": 0.7863,
     "muse_agreement": 0.9231,
     "minus_muse": -0.1368,
     "minus_muse_ci95": [
      -0.2373,
      -0.0513
     ],
     "kappa": 0.5249,
     "judge_stricter": 5,
     "judge_looser": 20,
     "with_muse": 0.8305
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.8152,
      "muse_agreement": 0.9674,
      "minus_muse": -0.1522,
      "minus_muse_ci95": [
       -0.2604,
       -0.0549
      ],
      "kappa": 0.182,
      "judge_stricter": 3,
      "judge_looser": 14,
      "with_muse": 0.807
     },
     "vector": {
      "answers": 62,
      "verdicts": 99,
      "agreement": 0.8081,
      "muse_agreement": 0.9091,
      "minus_muse": -0.101,
      "minus_muse_ci95": [
       -0.1798,
       -0.0309
      ],
      "kappa": 0.4667,
      "judge_stricter": 3,
      "judge_looser": 16,
      "with_muse": 0.8226
     },
     "long": {
      "answers": 63,
      "verdicts": 97,
      "agreement": 0.866,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0928,
      "minus_muse_ci95": [
       -0.17,
       -0.0303
      ],
      "kappa": 0.6011,
      "judge_stricter": 3,
      "judge_looser": 10,
      "with_muse": 0.8571
     }
    },
    "tilt": {
     "ice": 11.4,
     "vector": 17.7,
     "ice_minus_vector": -6.3,
     "ci95": [
      -22.0,
      8.7
     ]
    }
   },
   "or-hy4flash": {
    "all": {
     "answers": 132,
     "verdicts": 205,
     "agreement": 0.9317,
     "muse_agreement": 0.9366,
     "minus_muse": -0.0049,
     "minus_muse_ci95": [
      -0.0345,
      0.0243
     ],
     "kappa": 0.8386,
     "judge_stricter": 12,
     "judge_looser": 2,
     "with_muse": 0.9697
    },
    "synthetic": {
     "answers": 95,
     "verdicts": 132,
     "agreement": 0.9394,
     "muse_agreement": 0.947,
     "minus_muse": -0.0076,
     "minus_muse_ci95": [
      -0.0238,
      0.0
     ],
     "kappa": 0.7966,
     "judge_stricter": 6,
     "judge_looser": 2,
     "with_muse": 0.9895
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 37,
     "verdicts": 73,
     "agreement": 0.9178,
     "muse_agreement": 0.9178,
     "minus_muse": 0.0,
     "minus_muse_ci95": [
      -0.0811,
      0.0822
     ],
     "kappa": 0.8364,
     "judge_stricter": 6,
     "judge_looser": 0,
     "with_muse": 0.9189
    },
    "by_system": {
     "ice": {
      "answers": 39,
      "verdicts": 61,
      "agreement": 0.9508,
      "muse_agreement": 0.9508,
      "minus_muse": 0.0,
      "minus_muse_ci95": [
       0.0,
       0.0
      ],
      "kappa": 0.8802,
      "judge_stricter": 3,
      "judge_looser": 0,
      "with_muse": 1.0
     },
     "vector": {
      "answers": 44,
      "verdicts": 71,
      "agreement": 0.9155,
      "muse_agreement": 0.8873,
      "minus_muse": 0.0282,
      "minus_muse_ci95": [
       0.0,
       0.0882
      ],
      "kappa": 0.8026,
      "judge_stricter": 4,
      "judge_looser": 2,
      "with_muse": 0.9773
     },
     "long": {
      "answers": 49,
      "verdicts": 73,
      "agreement": 0.9315,
      "muse_agreement": 0.9726,
      "minus_muse": -0.0411,
      "minus_muse_ci95": [
       -0.1111,
       0.0
      ],
      "kappa": 0.8403,
      "judge_stricter": 5,
      "judge_looser": 0,
      "with_muse": 0.9388
     }
    },
    "tilt": {
     "ice": -6.4,
     "vector": -3.4,
     "ice_minus_vector": -3.0,
     "ci95": [
      -13.8,
      7.5
     ]
    }
   },
   "or-qwen4a3b": {
    "all": {
     "answers": 183,
     "verdicts": 290,
     "agreement": 0.9241,
     "muse_agreement": 0.9414,
     "minus_muse": -0.0172,
     "minus_muse_ci95": [
      -0.0486,
      0.0104
     ],
     "kappa": 0.8059,
     "judge_stricter": 17,
     "judge_looser": 5,
     "with_muse": 0.9617
    },
    "synthetic": {
     "answers": 123,
     "verdicts": 171,
     "agreement": 0.9415,
     "muse_agreement": 0.9591,
     "minus_muse": -0.0175,
     "minus_muse_ci95": [
      -0.0511,
      0.0062
     ],
     "kappa": 0.7734,
     "judge_stricter": 7,
     "judge_looser": 3,
     "with_muse": 0.9675
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 60,
     "verdicts": 119,
     "agreement": 0.8992,
     "muse_agreement": 0.916,
     "minus_muse": -0.0168,
     "minus_muse_ci95": [
      -0.0833,
      0.0339
     ],
     "kappa": 0.7951,
     "judge_stricter": 10,
     "judge_looser": 2,
     "with_muse": 0.95
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.9239,
      "muse_agreement": 0.9674,
      "minus_muse": -0.0435,
      "minus_muse_ci95": [
       -0.1158,
       0.0115
      ],
      "kappa": 0.7732,
      "judge_stricter": 6,
      "judge_looser": 1,
      "with_muse": 0.9298
     },
     "vector": {
      "answers": 63,
      "verdicts": 101,
      "agreement": 0.9208,
      "muse_agreement": 0.901,
      "minus_muse": 0.0198,
      "minus_muse_ci95": [
       0.0,
       0.0619
      ],
      "kappa": 0.8139,
      "judge_stricter": 5,
      "judge_looser": 3,
      "with_muse": 0.9841
     },
     "long": {
      "answers": 63,
      "verdicts": 97,
      "agreement": 0.9278,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0309,
      "minus_muse_ci95": [
       -0.0833,
       0.0
      ],
      "kappa": 0.8189,
      "judge_stricter": 6,
      "judge_looser": 1,
      "with_muse": 0.9683
     }
    },
    "tilt": {
     "ice": -4.4,
     "vector": -2.4,
     "ice_minus_vector": -2.0,
     "ci95": [
      -11.4,
      7.1
     ]
    }
   },
   "or-glm53flash": {
    "all": {
     "answers": 181,
     "verdicts": 288,
     "agreement": 0.9444,
     "muse_agreement": 0.941,
     "minus_muse": 0.0035,
     "minus_muse_ci95": [
      -0.0175,
      0.0246
     ],
     "kappa": 0.8546,
     "judge_stricter": 11,
     "judge_looser": 5,
     "with_muse": 0.9779
    },
    "synthetic": {
     "answers": 121,
     "verdicts": 169,
     "agreement": 0.9645,
     "muse_agreement": 0.9586,
     "minus_muse": 0.0059,
     "minus_muse_ci95": [
      0.0,
      0.0188
     ],
     "kappa": 0.8592,
     "judge_stricter": 4,
     "judge_looser": 2,
     "with_muse": 0.9917
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 60,
     "verdicts": 119,
     "agreement": 0.916,
     "muse_agreement": 0.916,
     "minus_muse": 0.0,
     "minus_muse_ci95": [
      -0.05,
      0.0504
     ],
     "kappa": 0.8267,
     "judge_stricter": 7,
     "judge_looser": 3,
     "with_muse": 0.95
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.9783,
      "muse_agreement": 0.9674,
      "minus_muse": 0.0109,
      "minus_muse_ci95": [
       0.0,
       0.0349
      ],
      "kappa": 0.9278,
      "judge_stricter": 1,
      "judge_looser": 1,
      "with_muse": 0.9649
     },
     "vector": {
      "answers": 63,
      "verdicts": 101,
      "agreement": 0.9208,
      "muse_agreement": 0.901,
      "minus_muse": 0.0198,
      "minus_muse_ci95": [
       0.0,
       0.0619
      ],
      "kappa": 0.8139,
      "judge_stricter": 5,
      "judge_looser": 3,
      "with_muse": 0.9841
     },
     "long": {
      "answers": 61,
      "verdicts": 95,
      "agreement": 0.9368,
      "muse_agreement": 0.9579,
      "minus_muse": -0.0211,
      "minus_muse_ci95": [
       -0.0667,
       0.0
      ],
      "kappa": 0.8415,
      "judge_stricter": 5,
      "judge_looser": 1,
      "with_muse": 0.9836
     }
    },
    "tilt": {
     "ice": -0.9,
     "vector": -2.4,
     "ice_minus_vector": 1.5,
     "ci95": [
      -5.8,
      8.2
     ]
    }
   },
   "gpt56terra": {
    "all": {
     "answers": 183,
     "verdicts": 290,
     "agreement": 0.9448,
     "muse_agreement": 0.9414,
     "minus_muse": 0.0034,
     "minus_muse_ci95": [
      -0.0201,
      0.0257
     ],
     "kappa": 0.8576,
     "judge_stricter": 13,
     "judge_looser": 3,
     "with_muse": 0.9672
    },
    "synthetic": {
     "answers": 123,
     "verdicts": 171,
     "agreement": 0.9766,
     "muse_agreement": 0.9591,
     "minus_muse": 0.0175,
     "minus_muse_ci95": [
      -0.0062,
      0.0517
     ],
     "kappa": 0.9094,
     "judge_stricter": 4,
     "judge_looser": 0,
     "with_muse": 0.9675
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 60,
     "verdicts": 119,
     "agreement": 0.8992,
     "muse_agreement": 0.916,
     "minus_muse": -0.0168,
     "minus_muse_ci95": [
      -0.0508,
      0.0
     ],
     "kappa": 0.7936,
     "judge_stricter": 9,
     "judge_looser": 3,
     "with_muse": 0.9667
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.9783,
      "muse_agreement": 0.9674,
      "minus_muse": 0.0109,
      "minus_muse_ci95": [
       0.0,
       0.0349
      ],
      "kappa": 0.931,
      "judge_stricter": 2,
      "judge_looser": 0,
      "with_muse": 0.9825
     },
     "vector": {
      "answers": 63,
      "verdicts": 101,
      "agreement": 0.9307,
      "muse_agreement": 0.901,
      "minus_muse": 0.0297,
      "minus_muse_ci95": [
       0.0,
       0.08
      ],
      "kappa": 0.8356,
      "judge_stricter": 4,
      "judge_looser": 3,
      "with_muse": 0.9683
     },
     "long": {
      "answers": 63,
      "verdicts": 97,
      "agreement": 0.9278,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0309,
      "minus_muse_ci95": [
       -0.0833,
       0.0
      ],
      "kappa": 0.8235,
      "judge_stricter": 7,
      "judge_looser": 0,
      "with_muse": 0.9524
     }
    },
    "tilt": {
     "ice": -2.6,
     "vector": -0.8,
     "ice_minus_vector": -1.8,
     "ci95": [
      -8.7,
      4.6
     ]
    }
   }
  },
  "pending": 54,
  "unfinished": {
   "or-qwen37flash": 1,
   "or-hy4flash": 51,
   "or-qwen4a3b": 0,
   "or-glm53flash": 2,
   "gpt56terra": 0
  }
 },
 "muse": {
  "all": {
   "answers": 183,
   "verdicts": 290,
   "agreement": 0.9414,
   "muse_agreement": 0.9414,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8452,
   "judge_stricter": 11,
   "judge_looser": 6,
   "with_muse": 1.0
  },
  "synthetic": {
   "answers": 123,
   "verdicts": 171,
   "agreement": 0.9591,
   "muse_agreement": 0.9591,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8388,
   "judge_stricter": 5,
   "judge_looser": 2,
   "with_muse": 1.0
  },
  "author": {
   "answers": 0
  },
  "six": {
   "answers": 60,
   "verdicts": 119,
   "agreement": 0.916,
   "muse_agreement": 0.916,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8255,
   "judge_stricter": 6,
   "judge_looser": 4,
   "with_muse": 1.0
  },
  "by_system": {
   "ice": {
    "answers": 57,
    "verdicts": 92,
    "agreement": 0.9674,
    "muse_agreement": 0.9674,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.8987,
    "judge_stricter": 3,
    "judge_looser": 0,
    "with_muse": 1.0
   },
   "vector": {
    "answers": 63,
    "verdicts": 101,
    "agreement": 0.901,
    "muse_agreement": 0.901,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.7629,
    "judge_stricter": 5,
    "judge_looser": 5,
    "with_muse": 1.0
   },
   "long": {
    "answers": 63,
    "verdicts": 97,
    "agreement": 0.9588,
    "muse_agreement": 0.9588,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.8923,
    "judge_stricter": 3,
    "judge_looser": 1,
    "with_muse": 1.0
   }
  },
  "tilt": {
   "ice": -4.4,
   "vector": -0.8,
   "ice_minus_vector": -3.6,
   "ci95": [
    -12.5,
    4.5
   ]
  }
 }
}
```

## I30. MINI_JUDGE_GLM (JSON only; deferred_results.py, mini_judge.py)

```json
{
 "sample": 183,
 "note": "synthetic + six people only (the author's left out)",
 "margin_points": 5.0,
 "round": {
  "near": [
   "or-glm53flash-low",
   "or-glm53flash",
   "gpt56terra"
  ],
  "level": [
   "or-glm53flash-low",
   "or-glm53flash",
   "gpt56terra"
  ],
  "judges": {
   "or-glm53flash-low": {
    "all": {
     "answers": 183,
     "verdicts": 290,
     "agreement": 0.9207,
     "muse_agreement": 0.9414,
     "minus_muse": -0.0207,
     "minus_muse_ci95": [
      -0.0521,
      0.007
     ],
     "kappa": 0.7885,
     "judge_stricter": 13,
     "judge_looser": 10,
     "with_muse": 0.9399
    },
    "synthetic": {
     "answers": 123,
     "verdicts": 171,
     "agreement": 0.9357,
     "muse_agreement": 0.9591,
     "minus_muse": -0.0234,
     "minus_muse_ci95": [
      -0.0592,
      0.0058
     ],
     "kappa": 0.738,
     "judge_stricter": 6,
     "judge_looser": 5,
     "with_muse": 0.9593
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 60,
     "verdicts": 119,
     "agreement": 0.8992,
     "muse_agreement": 0.916,
     "minus_muse": -0.0168,
     "minus_muse_ci95": [
      -0.0684,
      0.0339
     ],
     "kappa": 0.7906,
     "judge_stricter": 7,
     "judge_looser": 5,
     "with_muse": 0.9
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.9457,
      "muse_agreement": 0.9674,
      "minus_muse": -0.0217,
      "minus_muse_ci95": [
       -0.0787,
       0.0225
      ],
      "kappa": 0.8236,
      "judge_stricter": 3,
      "judge_looser": 2,
      "with_muse": 0.9298
     },
     "vector": {
      "answers": 63,
      "verdicts": 101,
      "agreement": 0.901,
      "muse_agreement": 0.901,
      "minus_muse": 0.0,
      "minus_muse_ci95": [
       -0.0426,
       0.0515
      ],
      "kappa": 0.7583,
      "judge_stricter": 4,
      "judge_looser": 6,
      "with_muse": 0.9365
     },
     "long": {
      "answers": 63,
      "verdicts": 97,
      "agreement": 0.9175,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0412,
      "minus_muse_ci95": [
       -0.1042,
       0.0
      ],
      "kappa": 0.7903,
      "judge_stricter": 6,
      "judge_looser": 2,
      "with_muse": 0.9524
     }
    },
    "tilt": {
     "ice": -0.9,
     "vector": 2.4,
     "ice_minus_vector": -3.3,
     "ci95": [
      -12.8,
      6.1
     ]
    }
   },
   "or-glm53flash": {
    "all": {
     "answers": 183,
     "verdicts": 290,
     "agreement": 0.9414,
     "muse_agreement": 0.9414,
     "minus_muse": 0.0,
     "minus_muse_ci95": [
      -0.021,
      0.0208
     ],
     "kappa": 0.8466,
     "judge_stricter": 12,
     "judge_looser": 5,
     "with_muse": 0.9727
    },
    "synthetic": {
     "answers": 123,
     "verdicts": 171,
     "agreement": 0.9591,
     "muse_agreement": 0.9591,
     "minus_muse": 0.0,
     "minus_muse_ci95": [
      -0.0174,
      0.0175
     ],
     "kappa": 0.8388,
     "judge_stricter": 5,
     "judge_looser": 2,
     "with_muse": 0.9837
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 60,
     "verdicts": 119,
     "agreement": 0.916,
     "muse_agreement": 0.916,
     "minus_muse": 0.0,
     "minus_muse_ci95": [
      -0.05,
      0.0504
     ],
     "kappa": 0.8267,
     "judge_stricter": 7,
     "judge_looser": 3,
     "with_muse": 0.95
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.9783,
      "muse_agreement": 0.9674,
      "minus_muse": 0.0109,
      "minus_muse_ci95": [
       0.0,
       0.0349
      ],
      "kappa": 0.9278,
      "judge_stricter": 1,
      "judge_looser": 1,
      "with_muse": 0.9649
     },
     "vector": {
      "answers": 63,
      "verdicts": 101,
      "agreement": 0.9208,
      "muse_agreement": 0.901,
      "minus_muse": 0.0198,
      "minus_muse_ci95": [
       0.0,
       0.0619
      ],
      "kappa": 0.8139,
      "judge_stricter": 5,
      "judge_looser": 3,
      "with_muse": 0.9841
     },
     "long": {
      "answers": 63,
      "verdicts": 97,
      "agreement": 0.9278,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0309,
      "minus_muse_ci95": [
       -0.0833,
       0.0
      ],
      "kappa": 0.8189,
      "judge_stricter": 6,
      "judge_looser": 1,
      "with_muse": 0.9683
     }
    },
    "tilt": {
     "ice": -0.9,
     "vector": -2.4,
     "ice_minus_vector": 1.5,
     "ci95": [
      -5.8,
      8.2
     ]
    }
   },
   "gpt56terra": {
    "all": {
     "answers": 183,
     "verdicts": 290,
     "agreement": 0.9448,
     "muse_agreement": 0.9414,
     "minus_muse": 0.0034,
     "minus_muse_ci95": [
      -0.0201,
      0.0257
     ],
     "kappa": 0.8576,
     "judge_stricter": 13,
     "judge_looser": 3,
     "with_muse": 0.9672
    },
    "synthetic": {
     "answers": 123,
     "verdicts": 171,
     "agreement": 0.9766,
     "muse_agreement": 0.9591,
     "minus_muse": 0.0175,
     "minus_muse_ci95": [
      -0.0062,
      0.0517
     ],
     "kappa": 0.9094,
     "judge_stricter": 4,
     "judge_looser": 0,
     "with_muse": 0.9675
    },
    "author": {
     "answers": 0
    },
    "six": {
     "answers": 60,
     "verdicts": 119,
     "agreement": 0.8992,
     "muse_agreement": 0.916,
     "minus_muse": -0.0168,
     "minus_muse_ci95": [
      -0.0508,
      0.0
     ],
     "kappa": 0.7936,
     "judge_stricter": 9,
     "judge_looser": 3,
     "with_muse": 0.9667
    },
    "by_system": {
     "ice": {
      "answers": 57,
      "verdicts": 92,
      "agreement": 0.9783,
      "muse_agreement": 0.9674,
      "minus_muse": 0.0109,
      "minus_muse_ci95": [
       0.0,
       0.0349
      ],
      "kappa": 0.931,
      "judge_stricter": 2,
      "judge_looser": 0,
      "with_muse": 0.9825
     },
     "vector": {
      "answers": 63,
      "verdicts": 101,
      "agreement": 0.9307,
      "muse_agreement": 0.901,
      "minus_muse": 0.0297,
      "minus_muse_ci95": [
       0.0,
       0.08
      ],
      "kappa": 0.8356,
      "judge_stricter": 4,
      "judge_looser": 3,
      "with_muse": 0.9683
     },
     "long": {
      "answers": 63,
      "verdicts": 97,
      "agreement": 0.9278,
      "muse_agreement": 0.9588,
      "minus_muse": -0.0309,
      "minus_muse_ci95": [
       -0.0833,
       0.0
      ],
      "kappa": 0.8235,
      "judge_stricter": 7,
      "judge_looser": 0,
      "with_muse": 0.9524
     }
    },
    "tilt": {
     "ice": -2.6,
     "vector": -0.8,
     "ice_minus_vector": -1.8,
     "ci95": [
      -8.7,
      4.6
     ]
    }
   }
  },
  "pending": 0,
  "unfinished": {
   "or-glm53flash-low": 0,
   "or-glm53flash": 0,
   "gpt56terra": 0
  }
 },
 "muse": {
  "all": {
   "answers": 183,
   "verdicts": 290,
   "agreement": 0.9414,
   "muse_agreement": 0.9414,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8452,
   "judge_stricter": 11,
   "judge_looser": 6,
   "with_muse": 1.0
  },
  "synthetic": {
   "answers": 123,
   "verdicts": 171,
   "agreement": 0.9591,
   "muse_agreement": 0.9591,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8388,
   "judge_stricter": 5,
   "judge_looser": 2,
   "with_muse": 1.0
  },
  "author": {
   "answers": 0
  },
  "six": {
   "answers": 60,
   "verdicts": 119,
   "agreement": 0.916,
   "muse_agreement": 0.916,
   "minus_muse": 0.0,
   "minus_muse_ci95": [
    0.0,
    0.0
   ],
   "kappa": 0.8255,
   "judge_stricter": 6,
   "judge_looser": 4,
   "with_muse": 1.0
  },
  "by_system": {
   "ice": {
    "answers": 57,
    "verdicts": 92,
    "agreement": 0.9674,
    "muse_agreement": 0.9674,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.8987,
    "judge_stricter": 3,
    "judge_looser": 0,
    "with_muse": 1.0
   },
   "vector": {
    "answers": 63,
    "verdicts": 101,
    "agreement": 0.901,
    "muse_agreement": 0.901,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.7629,
    "judge_stricter": 5,
    "judge_looser": 5,
    "with_muse": 1.0
   },
   "long": {
    "answers": 63,
    "verdicts": 97,
    "agreement": 0.9588,
    "muse_agreement": 0.9588,
    "minus_muse": 0.0,
    "minus_muse_ci95": [
     0.0,
     0.0
    ],
    "kappa": 0.8923,
    "judge_stricter": 3,
    "judge_looser": 1,
    "with_muse": 1.0
   }
  },
  "tilt": {
   "ice": -4.4,
   "vector": -0.8,
   "ice_minus_vector": -3.6,
   "ci95": [
    -12.5,
    4.5
   ]
  }
 }
}
```

## I31. QUESTION_MIX (JSON only; question_mix.py)

```json
{
 "questions": {
  "user": 502,
  "assistant": 1123
 },
 "synthetic_share_assistant": 0.0686,
 "as_asked": {
  "diff": 0.13230769230769232,
  "ci95": [
   0.09230769230769231,
   0.17297297297297298
  ]
 },
 "synthetic_mix": {
  "diff": 0.02569388671053948,
  "ci95": [
   -0.03797116300896907,
   0.09148284876423608
  ]
 },
 "between": {
  "diff": 0.17127394252021302,
  "ci95": [
   0.08677149047451019,
   0.25684245267450906
  ]
 },
 "followed": {
  "n": 96,
  "first vector minus long context": {
   "diff": -0.08333333333333333,
   "ci95": [
    -0.16666666666666666,
    0.0
   ]
  },
  "first ICE minus long context": {
   "diff": 0.0,
   "ci95": [
    -0.08333333333333333,
    0.08333333333333333
   ]
  },
  "last vector minus long context": {
   "diff": 0.3645833333333333,
   "ci95": [
    0.2604166666666667,
    0.4791666666666667
   ]
  },
  "last ICE minus long context": {
   "diff": 0.4166666666666667,
   "ci95": [
    0.3020833333333333,
    0.53125
   ]
  }
 },
 "cited_reply_words": {
  "real": 620,
  "synthetic": 202
 },
 "longmemeval_dated": {
  "own": {
   "n": 100,
   "diff": -0.06,
   "ci95": [
    -0.13,
    0.01
   ]
  },
  "undated": {
   "n": 100,
   "diff": 0.08,
   "ci95": [
    -0.01,
    0.17
   ]
  },
  "2k": {
   "n": 99,
   "diff": -0.1111111111111111,
   "ci95": [
    -0.21212121212121213,
    -0.020202020202020204
   ]
  }
 },
 "threads_and_counting": {
  "n": 193,
  "ICE": {
   "share": 0.2487,
   "ci95": [
    0.1561,
    0.3434
   ]
  },
  "vector": {
   "share": 0.1503,
   "ci95": [
    0.0714,
    0.2402
   ]
  },
  "long context": {
   "share": 0.1606,
   "ci95": [
    0.0942,
    0.2299
   ]
  }
 },
 "agreement": {
  "cells": {
   "private, invented": {
    "agree": 15,
    "verdicts": 26,
    "answers": 1541
   },
   "private, never_said": {
    "agree": 19,
    "verdicts": 22,
    "answers": 192
   },
   "private, none": {
    "agree": 17,
    "verdicts": 26,
    "answers": 512
   },
   "six people, invented": {
    "agree": 35,
    "verdicts": 41,
    "answers": 2743
   },
   "six people, never_said": {
    "agree": 40,
    "verdicts": 42,
    "answers": 461
   },
   "six people, none": {
    "agree": 34,
    "verdicts": 36,
    "answers": 959
   },
   "synthetic, invented": {
    "agree": 65,
    "verdicts": 72,
    "answers": 4412
   },
   "synthetic, never_said": {
    "agree": 98,
    "verdicts": 98,
    "answers": 330
   },
   "synthetic, none": {
    "agree": 71,
    "verdicts": 74,
    "answers": 2413
   }
  },
  "weighted": 0.8629515824287107,
  "covered": 1.0,
  "verdicts_by_the_author": 218,
  "verdicts": 437,
  "six_people_graders_agree": [
   51,
   59
  ]
 },
 "vector_found_by_length": {
  "real": {
   "0": {
    "questions": 28,
    "turn": 1.0,
    "message": 0.6786
   },
   "150": {
    "questions": 116,
    "turn": 0.9617,
    "message": 0.6772
   },
   "400": {
    "questions": 636,
    "turn": 0.666,
    "message": 0.3058
   },
   "800": {
    "questions": 350,
    "turn": 0.581,
    "message": 0.3071
   }
  },
  "synthetic": {
   "0": {
    "questions": 25,
    "turn": 1.0,
    "message": 1.0
   },
   "150": {
    "questions": 117,
    "turn": 0.9915,
    "message": 0.9744
   },
   "400": {
    "questions": 14,
    "turn": 0.9286,
    "message": 0.9286
   }
  }
 },
 "words_found": {
  "real": {
   "user": {
    "questions": 503,
    "ICE": {
     "share": 0.8233,
     "n": 503
    },
    "vector": {
     "share": 0.7829,
     "n": 503
    },
    "Mem0": {
     "share": 0.0323,
     "n": 503
    },
    "A-Mem": {
     "share": 0.5754,
     "n": 503
    },
    "Graphiti": {
     "share": 0.0119,
     "n": 503
    }
   },
   "assistant": {
    "questions": 1130,
    "ICE": {
     "share": 0.8067,
     "n": 1130
    },
    "vector": {
     "share": 0.4242,
     "n": 1130
    },
    "Mem0": {
     "share": 0.0149,
     "n": 1130
    },
    "A-Mem": {
     "share": 0.4268,
     "n": 1130
    },
    "Graphiti": {
     "share": 0.0094,
     "n": 1130
    }
   },
   "both": {
    "questions": 291,
    "ICE": {
     "share": 0.7938,
     "n": 291
    },
    "vector": {
     "share": 0.6351,
     "n": 291
    },
    "Mem0": {
     "share": 0.008,
     "n": 291
    },
    "A-Mem": {
     "share": 0.4245,
     "n": 291
    },
    "Graphiti": {
     "share": 0.011,
     "n": 291
    }
   }
  },
  "synthetic": {}
 },
 "vector_found": {
  "real": {
   "user": {
    "questions": 503,
    "turn": 0.7746,
    "message": 0.7544
   },
   "assistant": {
    "questions": 1130,
    "turn": 0.6783,
    "message": 0.3536
   },
   "both": {
    "questions": 291,
    "turn": 0.7094,
    "message": 0.5856
   }
  },
  "synthetic": {
   "user": {
    "questions": 2130,
    "turn": 0.9769,
    "message": 0.972
   },
   "assistant": {
    "questions": 156,
    "turn": 0.9872,
    "message": 0.9744
   }
  }
 }
}
```

## I32. S9_GATE (JSON only; deferred_results.py, s9_gate.py)

```json
{
 "asked": 270,
 "newly_empty": 21,
 "newly_empty_right_whole": 20,
 "newly_empty_right_off": 3,
 "empty_off": 27,
 "empty_whole": 6,
 "all": {
  "asks": 270,
  "questions": 197,
  "diff": -0.0815,
  "ci95": [
   -0.125,
   -0.0438
  ],
  "p": 0.0003
 },
 "with_memory": {
  "asks": 249,
  "questions": 187,
  "diff": -0.0201,
  "ci95": [
   -0.0526,
   0.0082
  ],
  "p": 0.2998
 }
}
```

## I33. SUBSET_CHECK (JSON only; subset_check.py)

```json
{
 "histories": [
  "S5",
  "S9",
  "B"
 ],
 "questions": 63,
 "families": 60,
 "cells": {
  "muse-muse": {
   "ice": 56,
   "vector": 51,
   "long": 48,
   "ice_vector": {
    "diff": 0.07936507936507936,
    "ci95": [
     0.01639344262295082,
     0.15151515151515152
    ],
    "only_ice": 5,
    "only_other": 0
   },
   "ice_long": {
    "diff": 0.12698412698412698,
    "ci95": [
     0.031746031746031744,
     0.23076923076923078
    ],
    "only_ice": 9,
    "only_other": 1
   }
  },
  "muse-haiku": {
   "ice": 54,
   "vector": 51,
   "long": 46,
   "ice_vector": {
    "diff": 0.047619047619047616,
    "ci95": [
     -0.03225806451612903,
     0.12903225806451613
    ],
    "only_ice": 5,
    "only_other": 2
   },
   "ice_long": {
    "diff": 0.12698412698412698,
    "ci95": [
     0.01639344262295082,
     0.23529411764705882
    ],
    "only_ice": 10,
    "only_other": 2
   }
  },
  "luna-muse": {
   "ice": 42,
   "vector": 41,
   "long": 35,
   "ice_vector": {
    "diff": 0.015873015873015872,
    "ci95": [
     -0.05,
     0.08333333333333333
    ],
    "only_ice": 3,
    "only_other": 2
   },
   "ice_long": {
    "diff": 0.1111111111111111,
    "ci95": [
     0.04411764705882353,
     0.1935483870967742
    ],
    "only_ice": 7,
    "only_other": 0
   }
  },
  "luna-haiku": {
   "ice": 39,
   "vector": 40,
   "long": 36,
   "ice_vector": {
    "diff": -0.015873015873015872,
    "ci95": [
     -0.1111111111111111,
     0.07936507936507936
    ],
    "only_ice": 4,
    "only_other": 5
   },
   "ice_long": {
    "diff": 0.047619047619047616,
    "ci95": [
     -0.046875,
     0.14285714285714285
    ],
    "only_ice": 6,
    "only_other": 3
   }
  }
 }
}
```

## I34. TRACE_EXAMPLE (JSON only; trace_example.py)

```json
{
 "question": "Which poet do I admire most?",
 "asked_at": 1175,
 "classifier_p": 0.047271355986595154,
 "rule_p": 0.6216539668306104,
 "history_tokens": 378847,
 "legs": {
  "facts": {
   "returned": 64,
   "rank": 1
  },
  "keywords": {
   "returned": 7,
   "rank": 6
  },
  "meaning": {
   "returned": 102,
   "rank": null
  },
  "archive": {
   "returned": 5,
   "rank": null
  }
 },
 "reranked": 171,
 "rank_after": 1,
 "top_leg": "bm25",
 "top_score": 3.421875,
 "selected": 120,
 "memory_budget": 32531,
 "memory_tokens": 31906,
 "recent_tokens": 3659,
 "prompt_tokens": 35929
}
```

## I35. WHAT_IS_ASKED (JSON only; what_is_asked.py)

```json
{
 "six people": {
  "asked": 1390,
  "questions": 442,
  "never": 154,
  "words": 14.0,
  "items_mean": 1.6998,
  "turns_mean": 1.7686,
  "several_turns": 0.3786,
  "most_turns": 10,
  "replaced": 0.0987,
  "replaced_n": 122,
  "times_mean": 3.1448,
  "times_most": 6
 },
 "private": {
  "asked": 752,
  "questions": 233,
  "never": 64,
  "words": 16.0,
  "items_mean": 1.766,
  "turns_mean": 1.6206,
  "several_turns": 0.3721,
  "most_turns": 18,
  "replaced": 0.1308,
  "replaced_n": 90,
  "times_mean": 3.2275,
  "times_most": 6
 },
 "synthetic": {
  "asked": 2397,
  "questions": 645,
  "never": 111,
  "words": 11,
  "items_mean": 1,
  "turns_mean": 1.2209,
  "several_turns": 0.1973,
  "most_turns": 5,
  "replaced": 0.1973,
  "replaced_n": 451,
  "times_mean": 3.7163,
  "times_most": 9
 },
 "all": {
  "asked": 4539,
  "questions": 1320,
  "never": 329,
  "words": 13,
  "items_mean": 1.3306,
  "turns_mean": 1.447,
  "several_turns": 0.2791,
  "most_turns": 18,
  "replaced": 0.1575,
  "replaced_n": 663,
  "times_mean": 3.4386,
  "times_most": 9
 }
}
```

## I36. WHO_IS_ASKED (JSON only; who_is_asked.py)

```json
{
 "longmemeval": {
  "questions": 500,
  "marked": 479,
  "held": {
   "user": 425,
   "none marked": 21,
   "assistant": 51,
   "assistant+user": 3
  },
  "assistant_only": 0.1065,
  "user_only": 0.8873,
  "types": {
   "temporal-reasoning": 133,
   "multi-session": 133,
   "knowledge-update": 78,
   "single-session-preference": 30,
   "single-session-assistant": 56,
   "single-session-user": 70
  }
 },
 "words": {
  "real": {
   "turns": 6288,
   "user": {
    "median_words": 34.0
   },
   "assistant": {
    "median_words": 426.0
   }
  },
  "six people": {
   "turns": 4319,
   "user": {
    "median_words": 31
   },
   "assistant": {
    "median_words": 400
   }
  },
  "synthetic": {
   "turns": 4500,
   "user": {
    "median_words": 127.0
   },
   "assistant": {
    "median_words": 76.0
   }
  },
  "LongMemEval, the sessions that hold the answers": {
   "user": {
    "messages": 5479,
    "median_words": 42
   },
   "assistant": {
    "messages": 5481,
    "median_words": 356
   }
  },
  "LongMemEval, the marked messages": {
   "user": {
    "messages": 842,
    "median_words": 53.0
   },
   "assistant": {
    "messages": 54,
    "median_words": 196.5
   }
  },
  "LoCoMo, either speaker": {
   "median_words": 20.0
  }
 },
 "by_reply_length": {
  "real": {
   "400-800": {
    "questions": 632,
    "diff": 0.1709,
    "ci95": [
     0.105,
     0.2365
    ],
    "ICE": {
     "found": 0.8764,
     "acc": 0.5665
    },
    "vector": {
     "found": 0.6682,
     "acc": 0.3956
    }
   },
   "800+": {
    "questions": 347,
    "diff": 0.2219,
    "ci95": [
     0.1391,
     0.3067
    ],
    "ICE": {
     "found": 0.9107,
     "acc": 0.7089
    },
    "vector": {
     "found": 0.5788,
     "acc": 0.487
    }
   },
   "150-400": {
    "questions": 116,
    "diff": 0.1293,
    "ci95": [
     0.0,
     0.2772
    ],
    "ICE": {
     "found": 0.9875,
     "acc": 0.7672
    },
    "vector": {
     "found": 0.9617,
     "acc": 0.6379
    }
   },
   "0-150": {
    "questions": 28,
    "diff": 0.2857,
    "ci95": [
     0.0,
     0.6667
    ],
    "ICE": {
     "found": 0.9821,
     "acc": 0.9286
    },
    "vector": {
     "found": 1.0,
     "acc": 0.6429
    }
   }
  },
  "six people": {
   "400-800": {
    "questions": 485,
    "diff": 0.1443,
    "ci95": [
     0.0738,
     0.2175
    ],
    "ICE": {
     "found": 0.8935,
     "acc": 0.5485
    },
    "vector": {
     "found": 0.648,
     "acc": 0.4041
    }
   },
   "800+": {
    "questions": 123,
    "diff": 0.2764,
    "ci95": [
     0.1429,
     0.4146
    ],
    "ICE": {
     "found": 0.8887,
     "acc": 0.6748
    },
    "vector": {
     "found": 0.4871,
     "acc": 0.3984
    }
   },
   "150-400": {
    "questions": 100,
    "diff": 0.14,
    "ci95": [
     -0.0204,
     0.3036
    ],
    "ICE": {
     "found": 0.9856,
     "acc": 0.74
    },
    "vector": {
     "found": 0.9556,
     "acc": 0.6
    }
   },
   "0-150": {
    "questions": 24,
    "diff": 0.3333,
    "ci95": [
     0.0,
     0.7273
    ],
    "ICE": {
     "found": 0.9792,
     "acc": 0.9167
    },
    "vector": {
     "found": 1.0,
     "acc": 0.5833
    }
   }
  },
  "synthetic": {
   "150-400": {
    "questions": 117,
    "diff": -0.0085,
    "ci95": [
     -0.0517,
     0.0261
    ],
    "ICE": {
     "found": 0.9829,
     "acc": 0.9829
    },
    "vector": {
     "found": 0.9915,
     "acc": 0.9915
    }
   },
   "0-150": {
    "questions": 25,
    "diff": 0.0,
    "ci95": [
     0.0,
     0.0
    ],
    "ICE": {
     "found": 1.0,
     "acc": 1.0
    },
    "vector": {
     "found": 1.0,
     "acc": 1.0
    }
   },
   "400-800": {
    "questions": 14,
    "diff": 0.0,
    "ci95": [
     0.0,
     0.0
    ],
    "ICE": {
     "found": 1.0,
     "acc": 1.0
    },
    "vector": {
     "found": 0.9286,
     "acc": 1.0
    }
   }
  }
 }
}
```

## I37. WITHOUT_WORLD (JSON only; without_world.py)

```json
{
 "histories": [
  "A",
  "SW",
  "LAP",
  "ICE2"
 ],
 "questions": 512,
 "own_budget": {
  "ice": 0.6039,
  "vector": 0.4755,
  "long": 0.5246,
  "vector_gap": {
   "pairs": 509,
   "families": 170,
   "diff": 0.1277,
   "ci95": [
    0.065,
    0.1955
   ],
   "p": 0.0002
  },
  "long_gap": {
   "pairs": 507,
   "families": 170,
   "diff": 0.0809,
   "ci95": [
    0.0154,
    0.1389
   ],
   "p": 0.0114
  }
 },
 "two_k": {
  "asks": 226,
  "questions": 170,
  "diff": 0.2566,
  "ci95": [
   0.1777,
   0.341
  ],
  "p": 0.0001,
  "ice": 0.5133,
  "vector": 0.2566
 }
}
```

