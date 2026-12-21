# Paper 3 (LSREP, examined) — content map: everything LSREP is, measures and checks, with sources

> **Superseded 2026-12-19:** papers 2 and 3 became one paper, *Rashomon Recall* (`experiments/paper_single/`).
> Kept as the map of where each LSREP measure and check is computed; the single paper's appendix follows it.

**Role (maintainer, 2026-12-01):** paper 3 is the COMPLETE reference for LSREP — the protocol, every
measure, every check of the instrument — so paper 2 (ICE v3) cites it instead of re-explaining. Nothing
about how LSREP works or what a measure means is defined only in paper 2. Every number comes through
`\R{key}` (experiments/paper_shared/generated/numbers.md). v3 / FINAL + Z4 only.

Sources (read before writing a section; code wins over docs):
- **PRE** = docs/specs/FINAL_PREREGISTRATION.md (§1 data/conditions · §2 claim + named measures · §3
  primary tests · §4 comparisons · §5 handling rules · §6 left open · revisions 3–22 at the top)
- **Z2** = docs/specs/Z2_EVALUATION.md (D1–D13: histories D2, clock D3, question machinery D4, controls
  D4b, clean split D5, model roles D6*, output cap D7, replay D8, background audit D9, read passes D10,
  scoring D11*, LME oracle D12, FINAL handoff D13)
- **Z4** = docs/specs/Z4_LSREP_MEMORY_SYSTEMS.md (§3 checkpoint rule, §4 each system its own way, §5
  failures are results, §6 FINAL's path)
- **P1** = experiments/paper/arxiv/body.tex (paper 1: §LSREP requirements/algorithm/evolving ground truth/
  validity; glossary) — paper 3 recaps and cites it, never contradicts it silently
- **SYN** = experiments/synth/ (plans.py, generate.py, derive.py, keys.py, phrase.py; plans/*.json)
- **CODE** = experiments/z2/{grade.py, scoring.py, questions.py, read_passes.py, answers.py},
  experiments/final/*, experiments/final/baselines/
- **RES** = experiments/final/results/ALL_RESULTS.md (Parts A–E) · **PROV** = docs/PROVENANCE.md

## §1 Introduction
- Thesis: an evaluation whose answers change over time, on long real + synthetic histories, sees what
  static benchmarks miss. Opening figure: the same systems on LoCoMo vs LSREP (Mem0 \R{locomo-j-mem0} →
  private \R{acc-priv-mem0}; A-Mem, Graphiti likewise) — RES A1 LoCoMo, A2.
- Contributions: the protocol as run at scale; the synthetic suite (released); the measures; the
  instrument examined (human check, two judges, grading faults found and fixed or bounded).

## §2 Related work
- LoCoMo, LongMemEval, BEAM (ICLR 2026), MemoryAgentBench, STATE-Bench; memory systems' own evaluation
  practice (Mem0/Zep dispute; self-reported leaderboards); LLM-as-judge validation literature.
- Position (P1 writing rule): argue from provenance (organic vs planted), never from absence.

## §3 LSREP — the protocol, complete
| sub | content | source |
|---|---|---|
| 3.1 | evaluation object + requirements (recap) | P1 §LSREP, cite paper 1 |
| 3.2 | replay: recorded responses through the full system's pre/post-flight; checkpoints; probes never write memory; answer at checkpoint | Z2 D8, D10; PRE §1; Z4 §3 |
| 3.3 | clock and timestamps (synthetic imports, compressed sessions; LME layout, revision 14 same-day question) | Z2 D3; PRE rev 14; oracle.layout |
| 3.4 | histories: private A, SW, LAP, ICE2, B (roles; B's Z2 use disclosed; sizes; never released: B; reviewers on request); synthetic S1–S9 (plans → generation → derive → keys → phrase; S8 = S1's style twin; S9 = the parts-test history with per-component questions; quiet turns); public benchmarks each run their own way | PRE §1, §3, rev 4; SYN; Z2 D2 |
| 3.5 | question machinery: fact ledger (two writer families, cross-model verification, changes/supersession), families, occurrences at checkpoints, repeats (≥150 turns later, 30% a third time), question types, never-said construction (synthetic: from the plan; private: writer + checker on top-8 passages), maintainer review, sealed B families, no-memory controls (kinds) | Z2 D4, D4b, D5; SYN keys.py/phrase.py; questions.py |
| 3.6 | the evolving answer key: REQUIRED, SUPERSEDED, citations; correct as of the moment asked | Z2 D4/D11; P1 evolving ground truth |
| 3.7 | conditions: full_default, bare_vector (budget-matched), long_context (256K, time order, cached start), recent_only (floor), full (decay neutral), warm_vector, S9 leave-one-out + build-up; memory systems via the checkpoint harness (own write path, raw question, top-10 in bare_vector's slot; failures are results) | PRE §1, §4; Z4 §3–§5 |
| 3.8 | answering: Muse 1.2, temperature 0, output cap, the prompt frame; ungraded = never wrong (>5% flagged) | PRE §1, §5; Z2 D6d, D7 |
| 3.9 | grading: grade-2 rubric (REQUIRED decides; SOURCES with dates; extra details → unsupported claims), judge Muse 1.3; the claim check (ledger → originals; in_ledger / ledger_miss / unconfirmed_source / confirmed_invented; minute-dated claims decided by code); controls judged blind in both orders (NMH); semantic credit | grade.py GRADE_SYSTEM, CLAIMS_SYSTEM; PRE rev 3, 6, 7 |
| 3.10 | **the measures** — ACC, SCA, SCA-BW, SCA@d, UA, TUR, SPF, SFR, ER, MDM, MDF, NMH, POS, ICR · NSR · OVR · AER, MFA: one definition each, what it misses, implementation | PRE §2 table; scoring.py |
| 3.11 | statistics: suites pooled (families within history); McNemar exact + family bootstrap (10,000, seed 0); Holm across a suite's primary tests; detectable difference table; hallucination non-inferiority (2 points); no per-conversation verdicts; wording ("no detectable difference", never "tie") | PRE §3 |
| 3.12 | pre-registration and its 20 revisions (3–22): one line each, before/after results flagged; the deviations (16 kept as run, 18 baseline re-run, 21 SOURCES re-grade, 22 claim re-check closed) | PRE top |

## §4 What LSREP sees that static benchmarks miss
- Scale/rank changes LoCoMo → LSREP for the memory systems (RES A1/A2/C4); retrieval at k (B2b).
- Beyond the window: P1 not testable (too few out-of-window pairs — `\R{pt-syn-p1-long-n}` etc.); BEAM
  500K full history vs long context vs ICE (A1).
- Updates: UA, outdated-value rate (A1/A2).
- Never-said: NSR; the advice-question finding (D4) — a lesson for builders.
- The memory decision: MDM/MDF/NMH, POS (A1, B8).
- Repeated asks (C1), style invariance S1 vs S8 vs noise floor (C2), retention S4 / decay (B6).

## §5 Examining the instrument
- Run-to-run (S1 twice); cross-family judge (Haiku; on Muse and on Luna answers); second answerer (Luna)
  — RES A1.
- The blind human check: design (rev 12), agreement (D1), Haiku vs the maintainer, ChatGPT as a third
  model grader (corroborates D4/D5, not a human).
- Grading faults found: empty SOURCES (rev 21, re-graded; 4.6% labels changed); claim-check recall
  (rev 22: 94/105 flags stated; LLM re-check with the answerer's view failed validation 18/94 — a
  finding about LLM claim verification; mechanical band D2/D3/D3b with the calibrated estimate).
- Question-writing faults: advice-type never-said (D4, second sort by a local model), wrong references
  (D5), private never-said answered by the conversation (D5b); LoCoMo's ~6% answer-key errors.

## §6 Recommendations for memory evaluation (from §4–§5)
## §7 Limitations (one human grader; one judge family of record; synthetic text model-written; private
   not public; single runs, noise measured on S1; repeated asks confounded with position)
## §8 Release: synthetic suite (plans, questions, keys, conversations), harness, dataset card,
   Croissant/RAI; private: reviewers on request (originals), anonymised "priv re-run" after paper 3
   (ICE only re-run), B never.

## What paper 2 takes from here (cite, don't redefine)
Paper 2 §4 (evaluation) = a one-paragraph summary + "see [paper 3, §3]" for: replay, histories,
question machinery, evolving key, conditions, grading, measures, statistics, revisions. Paper 2 keeps
only ICE-specific design (S9 parts test, decay, the memory decision as ICE's gate) and ICE's results.

## Step 2 inputs (examples, synthetic/public only — never private text)
motivating example (synthetic update) · LME ICE misses classified (memory missed / model misread) with
counts · a claim-check false positive · a beyond-window case where long context fails (BEAM 500K) ·
a memory-system outdated answer (synthetic) · a gate false alarm on a no-memory control (synthetic) ·
an advice-type never-said question · a wrong-reference case (e.g. item 053's unplanned 58:00 change).

## Step 2 done (2026-12-01) — examples picked by rule (experiments/paper_shared/examples.py → generated/examples.md)
- **Motivating, page 1 (both papers):** S4 · S4:F044@1175#3 "Which poet do I admire most?" — said at turn
  158, far beyond long context's 256K window; ICE answers Adrienne Vos citing the turn; long context says no
  poet was ever named (beyond_window, 13 candidates).
- **A memory system's outdated answer:** S9 · S9:F002@525#4 ORD-58213 — slipped from 2026-03-12 to
  2026-04-09; ICE current with history; Mem0 gives the superseded date as current (21 candidates).
- **Claim-check false positive:** S5 · item-073 "You moved it from 10:45 to 10:30 lights out for 7h30 in
  bed" — flagged invented, stated per the maintainer (72 candidates).
- **Advice-type never-said:** S9 item-020 "how do i make a vegan lasagne for six people?" (D4).
- **Stale reference:** S9 item-053 — the 10k target moved to 58:00 in the conversation; REQUIRED did not (D5).
- **Update (weak, 1 candidate):** S6 quiz team renamed Second Helpings — long context current on the name
  but carries an old detail; use only as an example of a subtle outdated value, not as the motivator.
- **Failure taxonomy:** experiments/paper_shared/failure_taxonomy.py → tables failure_taxonomy_{syn,priv}.
