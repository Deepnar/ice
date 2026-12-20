# ALL RESULTS — FINAL (LSREP, LongMemEval-S, LoCoMo, BEAM) and Z4 (Mem0, A-Mem, Graphiti)

Generated 2026-12-20 at commit `7947131` by `experiments/final/all_results.py` — **do not edit by hand; re-run it.** **Version: v3** (`main` at the FINAL freeze) — not comparable with paper 1's v2 numbers.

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
| ICE | 1388 | 60.1 | [55.9, 64.2] | 79.7 | [76.4, 82.8] | 31548 | 2 (0.1%) |
| vector search | 1389 | 47.4 | [42.8, 51.9] | 65.8 | [61.7, 70.0] | 32504 | 1 (0.1%) |
| A-Mem | 1390 | 42.4 | [37.7, 47.1] | 60.7 | [56.3, 65.0] | 17735 | 0 (0.0%) |
| Mem0 | 1389 | 30.7 | [26.5, 34.9] | 54.5 | [50.0, 59.1] | 3460 | 1 (0.1%) |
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
| ICE − vector search | 1387 | +12.7 | [+8.8, +16.7] | 0.0 | 275/99 | 1.5 | 27.4 |
| ICE − A-Mem | 1388 | +17.6 | [+13.7, +21.7] | 0.0 | 328/83 | 12.1 | 27.4 |
| ICE − Mem0 | 1387 | +29.4 | [+24.9, +34.0] | 0.0 | 474/66 | 16.8 | 36.8 |
| ICE − Graphiti | 1387 | +44.0 | [+39.3, +48.5] | 0.0 | 656/46 | 39.4 | 52.0 |
| A-Mem − vector search | 1389 | -5.0 | [-9.1, -0.9] | 0.0002 | 132/201 | -11.8 | 7.1 |
| vector search − Mem0 | 1388 | +16.7 | [+12.4, +21.1] | 0.0 | 325/93 | 9.4 | 22.4 |

#### 2. Same asks, FINAL's set-up (Muse reader, Muse judge) against this one

|  | asks | Muse / Muse | Qwen4 / GLM | same verdict % / per person |
|---|---|---|---|---|
| ICE | 1385 | 61.2 [56.8, 65.3] | 60.1 [55.9, 64.2] | 81.4 |
| vector search | 1387 | 50.7 [45.9, 55.3] | 47.4 [42.9, 52.0] | 85.2 |
| ICE − vector, Muse / Muse | 1382 | +10.3 [+6.1, +14.4] | p 0.0 | STORY +21.6 NOVEL +4.9 VIDEO +9.9 CIRCUIT -0.4 STUDENT +14.6 DEMAND +12.7 |
| ICE − vector, Qwen4 / GLM | 1382 | +12.5 [+8.7, +16.5] | p 0.0 | STORY +27.3 NOVEL +6.5 VIDEO +14.8 CIRCUIT +1.5 STUDENT +15.7 DEMAND +10.3 |

#### 3. Four points of the history (the re-asks at 25/50/75/100%)

Only the asks re-asked at the four points; the six people's original asks carry no point.

|  | 25% | 50% | 75% | 100% |
|---|---|---|---|---|
| ICE, Muse / Muse | 66.7 [51.3, 82.0] (n 39) | 70.4 [62.0, 78.7] (n 108) | 62.5 [56.0, 69.0] (n 232) | 55.3 [49.5, 61.2] (n 291) |
| vector search, Muse / Muse | 57.9 [42.1, 73.7] (n 38) | 58.3 [49.1, 67.6] (n 108) | 51.3 [44.9, 57.7] (n 234) | 50.2 [44.7, 56.0] (n 291) |
| ICE, Qwen4 / GLM | 61.5 [46.2, 76.9] (n 39) | 67.6 [58.3, 75.9] (n 108) | 60.7 [54.3, 67.1] (n 234) | 53.6 [48.1, 59.5] (n 291) |
| vector search, Qwen4 / GLM | 48.7 [33.3, 64.1] (n 39) | 55.6 [46.3, 64.8] (n 108) | 48.7 [42.3, 55.6] (n 234) | 45.0 [39.5, 50.9] (n 291) |
| A-Mem, Qwen4 / GLM | 48.7 [33.3, 64.1] (n 39) | 50.0 [40.7, 59.3] (n 108) | 45.7 [39.3, 52.1] (n 234) | 42.3 [36.8, 48.1] (n 291) |
| Mem0, Qwen4 / GLM | 23.1 [10.3, 35.9] (n 39) | 43.5 [34.3, 52.8] (n 108) | 32.5 [26.5, 38.5] (n 234) | 30.9 [25.8, 36.4] (n 291) |
| Graphiti, Qwen4 / GLM | 5.1 [0.0, 12.8] (n 39) | 16.7 [10.2, 24.1] (n 108) | 17.6 [12.9, 22.8] (n 233) | 19.6 [15.1, 24.4] (n 291) |
| ICE − vector, Muse / Muse | +7.9 [-7.9, +26.3] | +12.0 [+3.7, +21.3] | +10.8 [+4.7, +17.2] | +5.1 [-0.3, +10.7] |
| ICE − vector, Qwen4 / GLM | +12.8 [+0.0, +25.6] | +12.0 [+3.7, +21.3] | +12.0 [+5.6, +18.4] | +8.6 [+2.8, +14.4] |

#### 4. ICE's parts at a real 2,000-token budget (six people, last-point questions)

| version | answers | % correct | 95% CI | % correct or partial | prompt tokens | ungraded | prompt identical to small |
|---|---|---|---|---|---|---|---|
| ICE as shipped | 380 | 39.2 | [34.2, 44.2] | 62.9 | 4489 | 0 | 0/379 |
| meaning search, reranked | 379 | 34.6 | [29.8, 39.3] | 57.0 | 4458 | 1 | 216/379 |
| meaning search, not reranked | 380 | 14.0 | [10.5, 17.6] | 25.0 | 4461 | 0 | 0/379 |
| meaning + keywords, not reranked | 380 | 19.2 | [15.3, 23.2] | 32.1 | 4460 | 0 | 0/379 |
| small version (meaning + keywords + reranker) | 379 | 38.3 | [33.2, 43.0] | 60.4 | 4451 | 1 | — |
| small + facts (codex) | 379 | 39.6 | [34.8, 44.3] | 66.8 | 4417 | 1 | 0/378 |
| small + fetch decision | 379 | 38.3 | [33.2, 43.0] | 60.4 | 4451 | 1 | 379/379 |
| small + time search | 379 | 38.3 | [33.2, 43.0] | 60.4 | 4451 | 1 | 377/379 |
| small + standing notes and merges | 380 | 38.2 | [33.2, 43.2] | 62.4 | 4519 | 0 | 0/379 |
| small + everything | 380 | 41.8 | [36.8, 46.8] | 67.6 | 4486 | 0 | 0/379 |

Each part's step, paired, % correct:

| what it measures | difference | asks | points | 95% CI | McNemar p | only first right / only second | same prompt |
|---|---|---|---|---|---|---|---|
| the reranker, on meaning search alone | meaning search, reranked − meaning search, not reranked | 379 | +20.6 | [+15.6, +25.6] | 0.0 | 92/14 | 1 |
| keywords, without the reranker | meaning + keywords, not reranked − meaning search, not reranked | 380 | +5.3 | [+1.8, +8.9] | 0.0055 | 34/14 | 71 |
| the reranker, on meaning + keywords | small version (meaning + keywords + reranker) − meaning + keywords, not reranked | 379 | +19.0 | [+14.0, +24.3] | 0.0 | 93/21 | 0 |
| keywords, with the reranker | small version (meaning + keywords + reranker) − meaning search, reranked | 379 | +3.7 | [+0.8, +6.6] | 0.0201 | 23/9 | 216 |
| facts (codex) added | small + facts (codex) − small version (meaning + keywords + reranker) | 378 | +1.3 | [-2.6, +5.3] | 0.6029 | 32/27 | 0 |
| fetch decision added | small + fetch decision − small version (meaning + keywords + reranker) | 379 | +0.0 | [+0.0, +0.0] | 1.0 | 0/0 | 379 |
| time search added | small + time search − small version (meaning + keywords + reranker) | 379 | +0.0 | [+0.0, +0.0] | 1.0 | 0/0 | 377 |
| standing notes and merges added | small + standing notes and merges − small version (meaning + keywords + reranker) | 379 | +0.0 | [-2.9, +3.2] | 1.0 | 17/17 | 0 |
| everything added | small + everything − small version (meaning + keywords + reranker) | 379 | +3.7 | [-0.5, +7.9] | 0.098 | 38/24 | 0 |
| ICE as shipped against small + everything (should be ~0) | ICE as shipped − small + everything | 380 | -2.6 | [-5.8, +0.5] | 0.1433 | 14/24 | 124 |
| everything ICE ships, beyond the small version | ICE as shipped − small version (meaning + keywords + reranker) | 379 | +1.1 | [-3.4, +5.5] | 0.7239 | 38/34 | 0 |
| what 2K costs ICE | ICE at 2K − ICE as shipped (full budget, section 1) | 380 | -15.0 | [-20.0, -10.0] | 0.0 | 23/80 | 1 |
| ICE at 2K against vector at full budget | ICE at 2K − vector search (section 1) | 380 | -0.5 | [-5.8, +5.0] | 0.9241 | 54/56 | 0 |
| ICE at 2K against A-Mem (~17,735 prompt tokens) | ICE at 2K − A-Mem (section 1) | 380 | +4.5 | [-0.5, +9.7] | 0.1038 | 57/40 | 0 |
| ICE at 2K against Mem0 (~3,460 prompt tokens) | ICE at 2K − Mem0 (section 1) | 380 | +16.8 | [+11.6, +22.1] | 0.0 | 89/25 | 0 |
| ICE at 2K against Graphiti (~3,263 prompt tokens) | ICE at 2K − Graphiti (section 1) | 380 | +31.1 | [+26.1, +36.3] | 0.0 | 128/10 | 0 |

#### 5. S9: ICE without its reranker, the lost rescue put back (memory always fetched)

Whole ICE 82.7% [77.5, 87.4], fixed row 82.6% [77.5, 87.3]; ungraded {'loo_rerank_fetch': 1}.

|  | asks | fixed − whole | 95% CI | McNemar p |
|---|---|---|---|---|
| all asks | 270 | +0.0 | [-4.0, +3.9] | 1.0 |
| the 27 asks read again | 27 | +0.0 | [-11.1, +11.1] | 1.0 |
| the rest (reranker off, same read as before) | 243 | +0.0 | [-4.2, +4.3] | 1.0 |
| FINAL, Muse: reranker off WITH the lost rescue, all | 270 | -8.2 | [-12.5, -4.4] | 0.0003 |
| FINAL, Muse: the asks that still got memory | 249 | -2.0 | [-5.3, +0.8] | 0.2998 |

#### 6. Made-up claims (STORY and NOVEL only)

See CLAIMS_SIDE.md: the claim check over-flags (ALL_RESULTS D2: 94 of 105 decidable 'invented' flags were stated in the conversation), so it is a side table, not a result.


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

