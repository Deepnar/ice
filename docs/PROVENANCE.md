## 2026-12-23 — ICE v4 (`ice-server`): a standing list of lasting preferences, not built

- **What:** 90 questions (48 of preference, 42 others) on public and synthetic histories, each answered twice: ICE as it was, and with a list of at most 12 lines of lasting preferences always in the prompt. The background model
  (`gemma4:e4b`) picked lasting statements from the stored facts, the answering model merged them.
- **Models:** answers `hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ4_XS`, thinking off, temperature 0. Judge `nvidia/nemotron-3.5-super-vl:free` (OpenRouter), LSREP's rubric, one pass, blind to which was which. The earlier judge,
  `nvidia/nemotron-3-ultra-550b-a55b:free`, stopped answering; on 25 answers graded by both they agreed on 23.
- **Result:** preference 27 of 48 without, 27 with (4 gained, 4 lost); others 23 and 22 of 42 (0 gained, 1 lost). Outdated values used: 6 and 7. Mean length 121 and 93 words.
- **Does not show:** that such a list never helps. A gain under about 15 points on the preference questions is not visible here. Files: `logs/ice-work-2026-12-22/prof.json`, `qwen-nemotron-3.5-super-vl.json` (local).

## 2026-11-28 — v3 Z4: Mem0 re-run with thinking off

- Maintainer's call (2026-11-28), reversing the 2026-11-26 "Mem0 not re-run": Mem0 goes through Z4
  again with thinking off, so every system's model work — ICE, Graphiti, A-Mem, Mem0 — is decoded
  the same way (temperature 0, no thinking).
- How: `lsrep.Mem0` wraps its Ollama client's `chat` and sends `think=False` (`MEM0_THINK`; each
  `done.json`'s stats carry `think`). Mem0's code and prompts are unchanged. FINAL's LoCoMo Mem0 path
  (`run_baseline.Mem0Memory`) is untouched.
- Check on real prompts (S3 exchanges 1–3, `gemma4-e4b-z4`): with the switch, 3 calls, 0 thinking
  characters (737 / 159 / 349 output tokens, 8–15 s each, GPU shared with Graphiti B); without it,
  the same first call thought for 2,106 characters. Z4 tests 59/59.
- The thinking-on run — all 14 histories' search + wrap stages, their 28 cloud answer and grade
  stages, logs, token records, cut counts, lane state and locks (174 items) — moved unused to
  `logs/z4-superseded/mem0-thinking-on_2026-11-28/`. Mem0's Z4 restarts from exchange 1 in three
  lanes (2,328 / 2,320 / 2,221 exchanges), beside Graphiti's last history (B) on the same tag.
- The owed replay to correct Mem0's thinking-hidden output tokens (2026-11-26) is no longer needed
  for Z4: the re-run has no hidden thinking.

## 2026-11-28 — v3 Z4: Graphiti's hangs end from outside; a step hung twice is skipped

- Graphiti on its embedded Kuzu graph hangs: a query fails with Kuzu's internal error
  `unordered_map::at` (an FTS edge search, `QUERY_FTS_INDEX` on `RelatesToNode_`, its source-node
  list holding one uuid twice), and the next query spins one core at 100% with no model call, for
  hours. Seen on B (9 starts since 27 Nov 14:29; its last snapshot, exchange 575, is from 28 Nov
  01:53, and the two restarts since replayed from it and hung again within 576–601) and ICE2
  (exchange 296 failed 3 times with that error, then hung; snapshot 275 from 28 Nov 03:23). Some failures recover on the in-process retry (B's
  533, 539, …), so it is not every error that hangs. Root cause in Kuzu not chased.
- `lsrep.py search` now runs in a worker process under a supervisor (spec §5 "A hang is a failure
  too"): 20 min with no model reply and no step finished, the worker is killed, the step written to
  `hung.jsonl`, the worker restarted from the last snapshot; a step hung twice is skipped (an
  exchange: `skipped.jsonl`, reason `hung: …`; a search: an empty hit with `failed`). The 20 min:
  every Z4 Graphiti token log's gaps between replies, 99.9% under 2 min, longest healthy ~10 min.
  The heartbeat is touched on every httpx reply in the worker (observes only; checked on Graphiti's
  OpenAI embedder and Mem0's Ollama client).
- Also fixed: on resume, skip records past the restored snapshot are dropped (their exchanges are
  retried), so an exchange is never counted skipped twice or skipped while the store holds it. No
  Z4 history had a skip record when this landed, so no earlier count changes.
- Validated: `tests/smoke/test_z4_lsrep.py` 38/38 (new: a real spinning process killed, recorded and
  restarted; 3 hangs on one step stop; hung exchange/search/save; a skip past the snapshot); the real
  path once — supervisor, worker and Graphiti on S1 exchanges 1–3 (`done.json` hangs 0, heartbeat at
  step 3); a crashing worker still exits non-zero to the runner.
- B and ICE2 resume from their snapshots (575 and 275) under the new harness; Graphiti's lanes are
  otherwise unchanged.

## 2026-11-26 — v3 Z4: Graphiti re-run with thinking off; Mem0 keeps the model's default

- Gemma 4 (`gemma4-e4b-z4`) thinks before answering unless the call turns it off, and decides
  per prompt (trivial prompts skip it, so only real prompts settle it). Checked with each system's
  real prompts and exact call path on S3 exchanges 1–4 (synthetic):
  - ICE's background calls: off (`reasoning_effort "none"`, `src/workers/bg_client_factory.py`).
  - A-Mem (vendor `LiteLLMController`, LiteLLM `ollama/` → `/api/generate`, format = schema,
    temperature 0): no thinking (~100 tokens, ~1.5 s per call).
  - Mem0 (its own Ollama client → `/api/chat`, format json, no think parameter; Mem0 2.2.1's
    `reasoning_effort` option is not sent to Ollama): thinking on, 1,873–3,270 thinking characters
    per extraction call.
  - Graphiti (OpenAI-compatible `/v1`, json_schema): thinking on, ~570 generated tokens per call
    (Ollama-side median, Graphiti-only window) for answers of median ~21 reported tokens.
- Graphiti's thinking-on Z4 outputs (LAP complete; S7, S3, SW, A partial) moved unused to
  `logs/z4-superseded/graphiti-thinking-on_2026-11-26/` (with the four lanes' state files).
  Graphiti re-run from the start with `reasoning_effort "none"` (`lsrep.GRAPHITI_REASONING_EFFORT`;
  each `done.json`'s stats record it). Check: 10 S3 exchanges, median 14 generated tokens per call,
  ~10 s per exchange (thinking on: ~50 s per exchange, 21 Nov slice, GPU alone); 0 output repairs.
  First 5 min of the four relaunched lanes: median 33 generated tokens per call.
- Mem0 was not re-run. It ran through its own Ollama client unchanged, which leaves the model's
  default, thinking on, so Mem0 received more inference per call than ICE, A-Mem and Graphiti.
- ⚠ Token counts: with a JSON format constraint Ollama's reported output count can exclude the
  thinking (a test call reported 43 tokens beside 1,147 thinking characters; via `/v1` json_schema,
  32 beside 1,745), so Mem0's recorded output tokens may leave its thinking out. To be measured by
  a sampled replay before any efficiency figure uses them, and labelled as an estimate.
- Not in Z4: FINAL's LoCoMo Graphiti baseline (`run_baseline.py`, unchanged) also ran with
  Gemma's default thinking on.

## 2026-11-21 — v3 FINAL: production change mid-run for LongMemEval-S blank turns

**What changed, mid-FINAL.** LongMemEval-S question `gpt4_7fce9456` holds two replay turns that
are blank on both sides (session `lme40`, turns 3 and 6: empty prompt, empty reply — the
dataset has back-to-back empty user messages). The fact writer raised `missing_source_windows`
on the first, rolled the turn's post-flight back, and the replay failed the question. It failed
that way on every attempt from 2026-11-16 to 2026-11-21 (eleven resumes, each followed by a
full replay from turn 1, ~1 h of GPU each), logged each time as "cannot resume" though the
checkpoint was never at fault (TRAPS 161). 99 of 100 questions had finished.

**The change.** `source_windows(..., allow_empty=True)` returns no windows instead of raising;
`fact_extractor._claim_record` returns None for a turn with no text and `extract_facts` writes
no facts, keeps the turn's post-flight, and logs `facts_skipped_empty_turn` every time.
`reflection._slot_windows` passes `allow_empty` too (its early return already covered blank
turns; this closes text that tokenizes to nothing). The harness's resume warning in
`experiments/z2/oracle.py` now names both causes, and a failure that recurs from turn 1 is
recorded as "fails from turn 1 too".

**Why no finished result is affected.** The changed path runs only for a turn whose source has
no tokens. Before the change such a turn raised, and the replay tolerates only model and
transport failures (`worker_recovery.call`): any other error fails the question, and this one
depends on the text alone, so it recurs on every replay. A question that reached the path
could therefore never finish — the 99 finished questions did not reach it. No other FINAL log
(`logs/final-run-main/*.log`: S1–S12, BEAM, repeats) contains `missing_source_windows`; only
`local-lmes.log` does. The remaining question replays from turn 1 on the changed code.
Three other finished questions contain blank messages (`gpt4_4edbafa2`, `gpt4_fe651585_abs`,
`affe2881`); each is paired with text on the other side, so their turns have windows.

## 2026-10-26 — v3 Z2 run: S7–S9 complete; S10 answerer moved to local Qwen (D6c)

All v3; private outputs under `logs/z2-run-main/` (gitignored). Runner `run_z2.py`, run
`main`, started 2026-10-19 23:21 by the maintainer, stopped and resumed several times.

- **S7 replay:** B 1,119 / C 325 turns, one checkpoint per session (B 45, C 13), every
  maintenance job complete, no `recent_rows_not_excluded`. Active hours from the runner
  log: B 10.7 h, C 14.4 h. **Known gap: 0 batch-summary rows in both stores** — every
  batch raised `TypeError` (`batch_summarizer._batch_llm` has no `schema` parameter;
  26 failed batches in B, 1 in C, caught and logged). Ablation group 5 therefore
  measures the conversation fold only (B 205, C 154 notes). Fix after Z2: roadmap G79.
- **S8 background audit:** B 1,065 / C 908 judgments; Muse–DeepSeek agreement B 0.823,
  C 0.787. Codex facts faithful 99/100 in both; fact supersession valid B 1/6, C 45/93;
  session summaries faithful B 8/44; turn summaries faithful B 95%, C 85%.
- **S9 read passes:** B 6,847 / C 2,900 contexts (B 12.6 h, C 13.6 h; C ~16 s/context vs
  B ~4 s — longer messages). S9 C once ran out of GPU memory in the bare-vector control
  (whole-message chunks, batch 8: a 3.9 GiB attention buffer); `encode_backing_off`
  halves an out-of-memory batch down to one text (`1179a84`), vectors identical up to
  float rounding. Distinct prompts: B 4,864, C 1,966; largest 37,539 (B) / 19,749 (C)
  Qwen3 tokens — ICE's context budget caps them.
- **S10 with GPT 6 Luna stopped at 1,493 of B's 4,864 prompts** (1,474 complete, 19
  incomplete, 0 errors): the opencode Go plan's limits are spend-based (per-response
  `allowance`); a Z2 answer averaged $0.0137 (median 25k input tokens, ~0 cache reads),
  ~5× the typical request the per-model table assumes. 5-hour window ≈ $12 (973
  answers in 49 min), weekly ≈ $29, monthly ≈ $60 — reached. Those answers are moved to
  `s10-B.luna-answers/` and are not used.
- **Answerer switched (spec D6c):** local `qwen3.8:27b` (Ollama, Q4_K_M, digest
  `22130167…`), thinking on, temperature 0, seed 0, `num_ctx` 49,152, output cap = what
  the window leaves, 8,000–16,000. Measured: the largest prompt at 19.0 GB peak VRAM;
  58 s thinking off, ~100 s on; a real 3-context trial 84 / 59 / 119 s, all complete;
  the recent-only read (2.2k-token prompt) used 6,346 output tokens, identical on a
  rerun (deterministic). vLLM/SGLang ruled out: 4-bit builds of the model are 21–22 GB
  (full-precision 248k-vocab layers), no room for a 41k cache in 23.5 GB.
- **Order changed:** every local stage first (S10 B/C, S12 replay + reads, S12
  answers), every cloud judging stage last (S11 B/C, S12 grading) on one renewed plan
  period. The meter's S10 count no longer re-reads S9's ~7 GB of units per redraw
  (`72cce0c`; a redraw had taken over a minute).

## 2026-10-19 — v3 Z2 question set: S3-S6 complete, FINAL families sealed

All v3; private material under `logs/z2-questions-final/` (gitignored). Ledgers:
`logs/z2-ledger-detail-2026-10-18-r2/{B,C}` (S1 window extraction + S1b detail pass; usable entries B
7,779, C 3,587). Changes (two families + Muse ties): B and C `changes.json` (C 500 confirmed).
Question generation with the question checker told which values were replaced (update questions
had been rejected as "conflicting": 15/20 on C before). Asks per family measured C 1.5, B 1.84;
the set was frozen at that point by the maintainer (no further top-ups).
S5 maintainer review with the forward-walk disagreements (walk vs ledger agreed C 108/123, B 247/269):
families dropped C 9, B 18 — wrong or stale answer keys (contaminated references, keys missing a
later change, cumulative keys missing later material); each verified against the original turns.
S6 split (`experiments/z2/split.py`, 60/40 by base family hash): C 65 Z2 / 42 sealed, sha256
`596f10ea…`; B 98 Z2 / 64 sealed, sha256 `c93dfd5e…`. Z2 asks (occurrences + no-memory controls):
B 208, C 86. Thin types are reported as low-n, not padded.

## 2026-10-19 — v3 Z2 S6b pre-launch flow audit (D7b) on the frozen build

Frozen build = `main` at `a60b9b9` (claim-piece retry `28a2c15`, recent-row exclusion `9df3c94`,
group-4 read switch `52c5eca`). One fresh 30-turn history-B slice through `run_z2.py`
(`logs/z2-run-slice_b5`, scratch database), read from the recorded trace and logs, not the code.
30 turns in 9 min (18 s/turn, cool machine); 30 turns written, 30 clock records, 29 maintenance
records all `complete`, checkpoints at the turn-25 boundary and the final return (turn 30).

Turn 30 hop by hop (a creative-analysis question): classification Creative_&_Media /
Analysis_&_Summarization + Open_Exploration → memory decision B2 p = 0.989, retrieve → source gate
`keep` → legs: facts 64 candidates, BM25 21, vector 46, procedural / notes / cold 0 (nothing to
find at 30 turns) → fusion, rerank, D7 bonus: 64 ranked → budget 46 → 36 shown (the 10 dropped
are facts whose source turns are already in the prompt — CODEX_V4 D8's skip; their tokens are not
refilled, a small known cost) → recent-row exclusion: 0 of the 36 shown re-show a recent-window
turn (it fired on 29 of 30 turns; `recent_rows_not_excluded` never) → prompt: slots 33, fold 411,
recent 2,054, evidence 5,751, question 40 tokens of 61,952 available, nothing evicted → answer:
the recorded reply (semi-LSREP) → post-flight: density lossless (creative continuity, entropy
0.18), claim pass kept its claims (summary coverage 0.43, below 0.7, so the raw turn stays the
representation), 5 facts written reusing the summary claims (12 entity links, 0 reconciles —
no candidates), procedural extraction complete (3 equivalence checks "unknown") → maintenance:
all nine jobs (`seed_v3.MEMORY_JOBS`) ran at the start, the boundary (gap decay at the next
session start) and the final return; 0 claim pieces cut or retried on this slice.
No silent default, dropped field or inert switch found on this path. Earlier S6b measurements
(C claim-piece cuts, gate "unknown", recent-window duplication) are in the entry below; the
first and third are fixed by the commits above.

## 2026-10-19 — v3 Z2 judge-prompt qualification (D6a); pre-launch audit measurements

All v3. Private runs under `logs/` (gitignored).

**D6a qualification** (`experiments/z2/qualify.py`, `logs/z2-qualify-2026-10-19-r1`): planted
controls from the 67 reviewed development questions (dev history ecc64aab; never Z2/FINAL data).
DeepSeek V4.1 Flash wrote correct / wrong (one specific changed) / partial answers, faithful and
unfaithful summaries and a later correction; MiMo V2.6 Flash checked each plant (67/67 kept as
sets; individual plants failing their check are skipped); Muse 1.3 judged every prompt as its stage
runs it. Bars fixed before running. Results: grader rejects planted wrong answers 64/65, accepts
correct 66/66, abstention never graded correct 67/67; ranking puts the correct answer first
130/130 (both orders); S8 judge splits faithful/unfaithful 118/120; claim search 124/128;
controls 10/10; walk verifier 46/50 (4 missed corrections — at least 3 of the plants are requests or
questions that do not change the answer — and 0 false alarms). "Partial" grading 12/28 is
informational: reviewed requirements are 1–2 abstract items, so most partial plants still covered
them. Prompt sha256: grade `308f4eeb…`, rank `145938…`, claim source `95cc5171…`, control `fefcef7f…`,
S8 judge `f6bf79af…`, walk `3df7ae75…`.
Added the same day: the S8 part-wise prompt (sources over the judge's capacity; numbered statements
judged per part, combined) — faithful/unfaithful summaries with their source split in two: 109/113
(bar 90%), prompt `bg_audit.PART_SYSTEM` recorded in qualification.json; 4 plant sets ended with Muse
"incomplete" at 8,000 output tokens (recorded, not counted) — the stage allows 16,000 for these calls.
Two prompt changes made during qualification, both before any B/C use: the grade and ranking
prompts now carry the reference's cited passages (spec D11; without them a planted ~30% → ~50%
passed as correct — reviewed requirements name an item, not its value); the walk verifier counts
new user information that makes the current answer wrong (first run 44/50, 6 missed, 0 false alarms).

**Pre-launch audit measurements (S6b, not yet fixed):**
- C claim pieces cut: of the 4 cut pieces in the C 30-turn slice, 3 complete on replay well under
  their cap (e.g. 1,829 of 8,056 tokens) — one-off runaways; 1 reproduces: a pasted progress bar
  (205 repeated block characters) makes Ollama return `done: false` mid-quote under the JSON schema
  (1 of 71 C pieces).
- Source-proof gate "unknown": a standing property, not a regression — on B turns 1–150 it is
  consulted on ~28–33 questions; thinking on 16 unknown / 12 decided, current setting 21 / 12;
  unknown keeps the B2 decision.
- Retrieved memory duplicating the recent window: S0 r5 B turns 101–150, 66,448 of 479,929 evidence
  tokens (13.8%; median 12.4% per turn) re-show turns already in the recent window (facts have
  CODEX_V4 D8's skip; episodic fragments have none). On a 25-turn store it is 100%.

## 2026-10-18 — v3 Z2 S0 speed profiles and fixes; S1/S2 ledgers for B and C

All v3, local `gemma4:e4b` (Ollama, native door) unless stated; histories from
`logs/v3-offline-input-plan-2026-10-10-r4/final-originals-{B,C}.json`. Private runs
under `logs/` (gitignored).

**S0 write-path profiles** (`experiments/z2/profile_write_path.py`; history B turns
1–150 through `scripts/z1/seed_v3.py` on the D3 declared clock, scratch databases,
`--worker-failure-policy continue`; no questions asked). r2 (`logs/z2-s0-speed-profile-
2026-10-17-r2`, code at `9c455ce`): 76.7 min, 30.7 s/turn (turns 101–150, length-matched
to all of B: 38.8 s). r3 (`…-2026-10-18-r3`, after `243518d` reconcile batching and
`6267a2a` gate thinking off): 57.1 min, 22.9 s/turn (28.3 s). r2 findings: reconcile
calls per new fact 0 → 2.34 by turn 150 (cap ~28); preflight source proof 197 calls /
1,035 s; procedural source review 39 calls / 368 s (thinking on, invisible to the
profiler's transport wrapper); a flat ~0.32 s Ollama load per call, never a reload
(all calls num_ctx 32,768); claim calls cut at their cap 2/476, all with caps 901–1500.
Write-time retrieval: 133/150 stored turns accessed (1,396 accesses), 165 facts with
usage — all from history turns (D8).

**Gate thinking off reverted (`2fb9c9e`).** r2 vs r3 per-turn source decisions: skips
15 → 48 on the current-message judgment (the frame call framed creative requests as
factual); the 24-case G28 panel had shown 24/24 identical. Middle-ground test on B's
150 questions (`logs/z2-s0-gate-middle-2026-10-18-r1/`): thinking-on agrees with
itself 125/150 (r2 vs a fresh run); thinking off + a sharper "new generation ⇒ null
frames" line 128/150 and 131/150, 12 skips, 153 s vs 1,048 s. Not adopted yet.

**Summary guard (`111d232`).** r2 store, 798 coverage-eligible selections: the
every-word guard let a summary stand in on 130; names+numbers 692; wording flips
23/200 vs 2/200 (`logs/z2-summary-guard-2026-10-18-r1/`). Answer effect unmeasured —
Z2 D10 pairs both guards.

**S1/S2 ledgers** (`logs/z2-ledger-2026-10-18-r1/{B,C}/`; writers DeepSeek V4.1 Flash
and MiMo V2.6 Flash on OpenCode Go with `reasoning_effort: none`; tie-breaker Muse
Spark 1.3 Contributor on Go, provider-default reasoning). B: 56 windows, 1,860 raw
entries → 1,028 verified groups (557 both writers), 181 disputed → tie_break 57,
relabeled 59, unconfirmed 65. C: 34 windows, 966 → 485 verified (133 both), 307
disputed → tie_break 138, relabeled 98, unconfirmed 79, 8 unanswered checks. Change
links are scarce (C: 12/800 merged entries) — the D4 forward walk must find the rest.
**As-run prompt:** both ledgers ran under ledger policy `ice-z2-ledger-extract-1`,
whose writer SYSTEM prompt (sha256 `771a56161463b351ab9505d44ef3df37fa303b4946d672e7307a29d1348b2c3e`,
bound into every window's `identity`) used a history-B character's name as the
subject example. The committed code (`ab80fac`, policy `-2`) replaces it with a
neutral example; the exact as-run text is kept with the private run
(`writer-system-prompt-ice-z2-ledger-extract-1.txt`, sha256 verified against the run). C's MiMo pass was
restarted once: its first plan used chars/4 token estimates from a tokenizer
first-load race (`0bb9b64` fixes the race; the driver now loads the counter first),
original kept as `C/ledger-raw-mimo.racy-windows.jsonl.bak`.

**Dev qualification** (development history `ecc64aab` windows 1–3 and the 101-turn
`355a5709` end to end, `logs/z2-s1-ledger-dev-2026-10-17-r4`, `logs/z2-s2-merge-dev-
2026-10-18-r3`, `logs/z2-ledger-dev355-2026-10-18-r1`): planted controls on the
checkers with the observation framing — MiMo 17/18 corruptions rejected, 7/9 true kept;
DeepSeek 16/18, 8/9. Maintainer reviewed 34 disputes: tie-breaker keep/drop agreement
Muse 29/34 (errs strict), LongCat 28/34 (errs lenient) → Muse.

## 2026-10-17 — v3 G78 re-embed padded-token batching; G77 test-suite state

**G78** (scratch copy of `ice_db`, alembic `d5e8a1c3b7f2`; Qwen3-Embedding-0.6B on CUDA; Ollama
holding gemma4:e4b ~4.9 GB): `reembed.run(force=True)` at the default page size 256 with
`reembed_batch_padded_tokens` 16,384 completed — 180 episodic, 665 chunks, 4,380 entities, 2
centroids — in 34 s, peak 3.3 GB allocated. The same copy with the budget at 1e9 (the pre-G78
one-batch-per-page behaviour) OOMed on `episodic_memory` (tried to allocate 4.19 GiB, 118 MiB
free). Shows the bound works on the store that failed; does not show the 16,384 default is
optimal for speed.

**Rails state found while closing G77** (disposable DB): 5 failures in the first full run; 4 were
pre-existing at HEAD `659b119` (stale codex tag and stale job count left by the CODEX_V4 port —
fixed `7fbeac9`), and `test_v3_chronological_maintenance` failed once and passed in 3 later runs
(alone, after the G77 tests, full rails) — an unreproduced flake, recorded not dismissed.
`tests/test_maintenance_agent.py` had crashed at HEAD on detectors deleted in `def7309` (ported).

## 2026-10-17 — v3 G77: reflection's conversation slots, qualification

All v3. Writer local `gemma4:e4b` (native door, temperature 0) through the production
`reflection.slot_claims`; NLI DeBERTa-v3-large-mnli @ b3546ea6. Data: development history
(2 conversations) plus B and C (maintainer, 2026-10-17: B and C may be used here — so Z2's
numbers for these slots are partly on data this prompt was tuned on). Cases = a conversation
cut at turn k ("where does it stand at k"). Units, scripts and grades:
`logs/g77_slot_qualify/` (gitignored). Not scores of record.

**Probe, original G77 prompt** (copy of campaign store 46df67a9, real `run_reflection`):
mechanism correct — 3 conversations, conversation tier only, 0 global writes, all kept lines
entailed ≥ 0.99, second pass skipped; but only ~9/20 lines fit their slot. NLI proves a line
is true to its quote, not that it is a focus or an open item.

**Rounds (26 cases, blind author grading, prompt hidden):** original 43/139 = 31% fit;
v2 24/38 = 63% (re-graded blind in round 2: identical 24/38); v3 (focus quoted only from the
user's own words, by schema; open items must state the unresolved act) 24/33 = 73%. Round 1
also found the 700-token output cap hit (`finish_reason` length) — uncaught, it would have
aborted the whole reflection pass; cap now 1,500 and each conversation is isolated.

**Judge:** Muse Spark 1.3 (`opencode-muse13`, Z2's background-content judge). Rubric 1
agreed 84% with the author's 207 grades, misfits caught 118/118, but it failed lines for
their wording ("The assistant asked whether …"); rubric 2 judges what the line is about:
agreement 188/207 = 91%, misfits caught 108/118 (lenient on focus lines about the user's
question).

**Wide sample (60 cases, Muse rubric 2):** v3 51/69 = 74% [62–83]; v4 (exclusion wording
for closing remarks) 47/68 = 69%, open items 63% — instruction wording plateaued. Open-item
check (`_open_still_pending`: one call, "still pending?" / "closed later?", fail-closed) on the
same graded v3 open items: 31/44 = 70% → 21/23 = 91%; removes 11/13 misfits, loses 10/31
fits.

**Held-out (56 fresh cut points, full path writer → quote/NLI → check, Muse):** 38/41 =
93% [81–97]; open 21/21, focus 17/20. 22/56 cases write nothing. Final real
`run_reflection` on a fresh store copy: 4 conversation slots, 0 global, the two noise
lines of the first probe dropped by the check. Shipped: v3 prompt + open-item check.

**Independent check of the accepted held-out lines (maintainer-requested):** a Claude
Haiku agent graded blind (no Muse verdicts shown) the 38 Muse-accepted lines mixed with 12
planted controls (the 3 Muse-rejected held-out lines + 9 rejected wide-v3 lines). Accepted:
38/38 fit [91–100]; controls: 11/12 rejected (the one passed is a user's story-building
decision, arguably a fit). Two judges of different families agree the held-out precision
is above 80%.

## 2026-10-17 — v3 codex rework (CODEX_V4) step 7: final-code checks

**What ran (v3, main after `def7309`; development history; no answering, no cloud).**

**Retrieval comparison, rerun on the final code.** Same 12 as-of snapshots and 67 reviewed
questions as 2026-10-16, same fact writing (locked-wording dev-history claims, real D6 on
gemma4:e4b, NuNER links); arms facts and no_codex (the legacy arm's code is deleted; its
2026-10-16 numbers stand). Same summariser, which reproduces the 2026-10-16 table exactly.

| | legacy (10-16) | facts (10-16) | facts (final) | no_codex (final) |
|---|---:|---:|---:|---:|
| codex fragments in prompts (questions) | 87 (37) | 52 (28) | 54 (30) | 0 |
| tokens on codex content | 54,767 | 2,904 | 2,981 | 0 |
| gold turns in prompt / 108 | 101 | 101 | 101 | 102 |
| questions with all gold in prompt | 62 | 61 | 61 | 62 |

no_codex is byte-identical to the 2026-10-16 run (722,530 prompt tokens), and the fact store
is identical (1,436 current, 2 replaced at turn 251) — the step-7 fixes (as-of window,
forget/deletion visibility, NER channel isolation) moved 2 fact fragments, not coverage.
Private: `logs/codex-v4-qualification-2026-10-15-r1/retrieval-compare-final/`.

**One recorded turn through the production replay** (`tests/test_z1_replay_path.py`, v4 default):
7 facts, 18 entities, 26 links from one turn; 9 maintenance jobs; read-only probes; snapshot
restore exact on every table. Private: `logs/codex-v4-replay-path-2026-10-16-r1/`.

**Re-embed** on a migrated `ice_db` copy (migrations `c0d4e7f1a2b3` + `d5e8a1c3b7f2`: 6,691
conversation edges deleted, 11 legacy review items archived): `_validate_registry` passes on
13 tables; `reembed.run(force=True)` re-encoded 5,227 rows, 0 empty sources. Batch size 256
and 16 ran out of GPU memory (another job held ~8 GB); 2 completed. The composite-key note
tables have no rows in ice_db; `tests/smoke/test_reembed_registry.py` proves them.

**§5.3 strength bound B** (same snapshots and fact writing; facts arm at B ∈ {0, 0.1, 0.25,
0.5, 1, 2}): median gap between adjacent selected candidates' rerank logits 0.30 (n = 1,039;
p25 0.10, p75 0.83) ⇒ `codex_fact_strength_bonus` = 0.30. Selections changed vs B = 0: 0/67 at
every B; ranked scores moved on 4 questions; gold in prompt 101 at every B. Only 4 of 1,438
facts had a second source. B=0 vs B=0 is identical, so the replay is deterministic. What this
does NOT show: any effect of the bonus — it is inert on this corpus. Private:
`retrieval-strength-b/`.

**Limits.** Retrieval coverage only; answer effect is Z2's. Usage is never recorded in these
replays (read-only probes), so D7's usage third is untested here.

## 2026-10-16 — v3 codex rework (CODEX_V4): qualification runs

All v3, development data, local `gemma4:e4b` (Ollama 0.32.13, native door, temperature 0)
unless stated; NLI DeBERTa-v3-large-mnli @ b3546ea6; embedder Qwen3-Embedding-0.6B. Private
units and scratch harnesses: `logs/codex-v4-qualification-2026-10-15-r1/` (gitignored).
Spec: [CODEX_V4](specs/CODEX_V4.md) §5.1/§5.2 and §1b. Not scores of record.

**Write prompt (§5.1).** 41 pieces (C large/mid/small, B, 8 short dev turns, 2 document
pieces of VISION.md). v3 vs v4 at cap 4,096: supported 354 vs 244 — 6/10 large v4 pieces cut
by the cap (v3 3/10); at cap 8,192 large v4 9/10 parse, 220 supported. Shipped
`summary_output_ratio` 2.0 (v4 max 1.58 on ≥ 2K-token pieces). Document pieces lost 9/9 and
12/12 claims to `speaker_mismatch` until the speaker enum was limited to the piece's roles.
NuExtract3 (production `extract_triplets`, same text): 1,042 triplets, 766 below the 0.5
read floor, median 18.4 s/piece vs 12.3. Maintainer blind sheet (16 turns, model hidden):
relationships gemma 14/16 correct 0 reversed, NuExtract3 9/16 1 reversed. Fact sentences
(sheet 1) 2 right / 2 not self-contained / 6 wrong — all pasted material as "user asserted";
`shared` added; sheet 2 (locked m5 + opening header) 9 / 1 / 2, both misses an unframed
pasted design spec. Controls: 5 real anchors × 6–7 source variants — sentences 33/33 for v3
and v4; label 28/32 → 28/31 → 24/28 → 26/31 across four wordings. m2 vs m4 on 41 pieces at
ratio 2.0: 488 vs 347 supported (C-large 294 → 160, B 62 → 44); m5 + header 368; pasted /
own-words pairs 8/8.

**Production path.** Real `post_flight.evaluate_turn` with `summary_assertion_method=v4`,
5 real turns in a disposable DB: short dev turns 3 and 4 facts (own pass), B845 1 fact and
C131 9 facts (summary claims reused), C176 (19,571 words, classed a document) 363 facts;
second call idempotent; 0 legacy edges.

**Reconciliation (§5.2).** v4 pass over all 251 dev turns: 1,463 facts, 2 piece errors, 17
turns with none; candidates 11,878 pairs, 0 exact-text duplicates, 262 at cosine ≥ 0.80, 490
sharing an entity. Gold by reading: 103 real same-speaker pairs (8 same / 1 replaces / 90
both_true / 4 excluded) + 12 planted. Results: gemma verdict 73/99 (23 false replaces);
qwen3.8:27b verdict 76/99 (18); gemma compatibility framing 88/99 (6 → 2 with the label
rule), planted 10/12; qwen3.8:27b compatibility 90/99 (2), planted 12/12; NLI contradiction
0.97–0.999 on might / question / list pairs.

**Retrieval comparison (maintainer-designed, no answering).** The 12 as-of snapshots of the
2026-10-10 development replay, 67 reviewed questions, today's code: legacy codex (graph +
claims) vs v4 facts (written for turns ≤ cutoff, real D6) vs no codex. Codex content in final
prompts 54,767 tokens / 87 fragments vs 2,904 / 52 (~19× fewer); gold turns in prompt 101 /
101 / 102 of 108; questions with every gold turn 62 / 61 / 62; total prompt tokens 721,558 /
715,734 / 722,530. Facts 388 → 1,436 current across checkpoints, 2 superseded. Answer effect
not measured (Z2). Private: `retrieval-compare/`.

**Question names (§1b).** 67 reviewed dev questions, entities from the v4 dev-history facts
(1,086): reaching a gold turn's facts — micro-NER + match 15, whole-word store-name lookup
25, trigram word-similarity ≥ 0.6 / 0.7 / 0.8 / 0.9: 31 / 26 / 24 / 22 (3.1 / 1.8 / 1.4 /
1.2 entities per question), micro + whole-word 29 (1.5). Trigram for entity merging:
plural 0.885–0.893 vs version suffix 0.882; typos 0.75–0.88.

## 2026-10-15 — v3 non-codex audit fixes and graph read-side measurements

All v3, development history (251 turns, store `ice_v3_campaign_3ff2593d…`) and
the 2026-10-14 read baseline (67 reviewed questions) unless stated. Private
evidence under `logs/audit-*-2026-10-15-r1/` and `logs/z2-s0-*-2026-10-15-r1/`.

**Graph read side (findings; codex rework scheduled, nothing fixed).** Relation
check vs the source paragraph on 188 proposed facts from 14 B turns: 76%
supported, 16% unknown (mostly bad extractions, hypotheticals or wrong facts on
reading), 7% over the 512-token pair bound; sentence-only premise 97/188.
Grounding (`_ground_triplets`, NER token match) marked 3,781/4,266 triplets
(89%) at confidence 0.35 < `codex_direct_trust_floor` 0.5, so they never reach
retrieval; live edges at 0.35: dev 1,160/1,355, largest store 9,240/11,551,
`ice_db` 4,693/6,603. Eyeball samples (16 each): ~7 useful hidden vs ~10 useful
visible, junk in both. Retrieved "Source excerpt" fragments (89): sentence
median 52 chars, rendered whole message median 3,488; 30/89 duplicate a turn
already in the same prompt; 29/89 link to any edge. Events: 1,356 edges added,
2 strengthened, 1 expired; reconciler 630 calls → review 571 / keep_both 58 /
expire 1; 294 same-message multi-value edges; the 24 subject+relation pairs
spanning >1 message are lists or paraphrases, none a real change. NOT shown:
answer impact of any of this; real updates may sit under different names.

**A4 reranker (6255e2a).** Over-length passages scored by best window: a
17,867-token C turn → 11 windows, matching question +3.5, unrelated −3.5,
~1.3 s warm per over-length passage. NOT shown: ranking or answer change on a
question set.

**A10 procedures (cd47c52).** Selected notes in 67 prompts: 37 = 8 paraphrases
of "seeks validation". Prompt qualified on 25 blocks (15 dev, 10 B): old
wording validation ~16, personality 3; negative-rule variant ~12; example
variant copied an example 8/25 (≥1 with non-supporting citations); shipped
example-free variant 0 / 0 / 0 copies, 13/25 the broad "prefers detailed,
comprehensive answers". Trigger topic tags now written from cited turns. NOT
shown: downstream answer effect; equivalence merging still uncalibrated.

**A11 retrieve decision (f200699).** base_retrieve 518/519 on historical prompts
(unbounded length logit). Cap 3 keeps 67/67 reviewed memory questions
retrieving with bumps ignored; cap 2 drops one (p_ltm 0.082). NOT shown: how
many non-memory prompts now skip (needs context-aware classification).

**A12 clustering (22d8f1d).** Largest store's biggest cluster 1,075/1,471, 552
members below 0.6 raw cosine. Dev-store copy re-clustered: floor 0.0/0.45/0.50/
0.55 → largest 247/237/222/110 of 251, clusters 4/12/17/38; gold turns inside
automatic top-10 scope 106/102/101/89 of 108. Floor 0.55 shipped; automatic
scoping off. NOT shown: cluster name quality; answer effect of scoping off
(expected neutral: it was inert).

**G68 (folded into the codex rework).** Production-style extraction (per unit,
source sentences) on C's three largest turns: 0 errors, 909/959/916 facts,
output truncated 1/502 calls, 941/823/736 s per turn; chunk budget 4,096 but
~124–137 chunks per turn (heading-split). An earlier run that joined roles and
passed no sentence list reported 23/30 failures — invalid harness (TRAPS 1).

## 2026-10-15 — v3 pre-Z2: Ollama doors, summary claims v3, design audit

**Ollama 0.32.13 (24 GB card, no `OLLAMA_CONTEXT_LENGTH`).** `/v1` loads
`gemma4:e4b` at 32,768; a ~50K-token prompt returned HTTP 200 / `stop` with
16,387 tokens read and an invented answer about the dropped head. Native
`/api/chat` at `num_ctx` 65,536 also cut a 69K prompt silently (32,771 read).
Context reload ≈ 4 s; VRAM +0.3 GB at 64K, +0.8 GB at 128K (q4_0 KV). At
temperature 0 native repeated 6/6, `/v1` 0/6 against itself. 11/325 C turns
exceed 32,768 in the turn summariser (largest ~70K); B max ~16K. A 70K-token
summary call completes in 21–28 s (prefill 14.6 s). Background calls moved to
native `/api/chat` with sized context and a server-count check (TRAPS 130).

**Summary output and acceptance (C largest turns, v2 prompt).** 900-token cap cut
21/23 ~4K pieces; complete outputs needed 0.32 (median)–0.49 (max) output per
input token. Verifier over 1,074 claims: 64% supported, 8% in 0.80–0.95, 10.5%
over the 512-token pair bound, 10% < 0.5, 4 contradicted; pieces passing
all-or-nothing 2/86. Short B turns: 8/24 summaries unparseable (no schema).

**SUMMARY_CLAIMS_V3 qualification** (31 pieces; spec §3.1): reader-usable pieces
9 → 28, supported claims 163 → 290, contradicted 1 → 1, outputs lost 3 → 2 (cap);
quote drops 65, of a 12-sample 10 Markdown-only (now ignored). Default → v3,
`summary_output_ratio` 1.3. Private: `logs/z2-s0-summary-v3-qualification-2026-10-15-r1/`.

**Design audit, 2026-10-10 dev replay + 2026-10-14 read baseline (pre-fix,
findings only).** Graph relations stored 1,338/4,531 proposed (30%); withheld
variants mostly checker-undecided (3,198) vs unsupported (101). 168 graph
writes refused on pronoun endpoints with no I/you → speaker mapping. Reranker
leaves pairs over 4,096 tokens unscored and ranks them last (111). Full-ICE
prompts (67 questions): 920 episodic fragments selected, 6 as summaries; graph
leg produced 42 candidates in total; batch summaries 0. Full ICE fills ~28% of
its reported memory budget by design (growth cap). Fixes are pending a
maintainer session.

**Z2 frozen configuration changes.** The 2026-10-15 tuning freeze recorded
settings digest `a03cae64…`; today's approved pre-Z2 fixes (background model
default, native background transport, summary v3, pieces/caps, fold fallback)
change it. Z2 records its own settings digest at S0.

## 2026-10-15 — v3 bounded read tuning results and freeze

Muse Spark 1.3 graded 855 answers (Luna, 1,500-token reserve) over the 67
development questions: the four-arm baseline, two repeated baseline answers and
seven pre-registered survivors (recent share x0.75/x1.25, vector candidates 200,
claim candidates 128, rerank shortlist 128, leg profiles vector/codex x1.5).
Baseline full ICE 61/67 correct; repeated identical prompts 58/67 twice (up to 7
questions flip, net ±3): the noise floor. Every survivor is within it (net -3..+1)
and none saves ≥10% tokens at equal quality, so every current value stays
(`experiments/v3_repair/tuning_results.py`; private results
`logs/v3-tuning-results-2026-10-15-r1/results.json`). Controls: no-Codex 63, ICE
vector-only 63, recent-only 41. The set is near ceiling and cannot separate read
settings; graph/extra legs show no answer benefit over vector-only here
(development evidence, not a score of record). Seven + two answers were
unavailable (output-reserve truncation; P9). `export_tuning_ledger.py` refuses
because pending stages lack bound qualification dependencies under the old gate;
the freeze is recorded directly in `experiments/v3_repair/results/tuning-freeze-2026-10-15.md`.
Frozen for Z2: settings digest `a03cae64…` unchanged plus the 4,000-token answer
reserve (Z2_EVALUATION D7).

## 2026-10-14 — v3 bare-vector development tuning and span availability

`experiments/v3_repair/bare_vector.py --tune` on the 251-turn development history,
67 questions, each at the vector-only arm's own evidence budget (about 10.8k
tokens; 725k total, equal across arms within 0.2%). Measure: every reviewed
evidence span (127 spans from the 67 content contracts) present in the input,
recent turns included. Chunk size x k grid: whole messages filling the budget is
best (64/67 questions, 124/127 spans); 100-word chunks at k=10 is worst (32/67).
Frozen development choice for Z2's bare-vector control: whole role-tagged
messages, no k cap.

Same measure on the four-arm current-reader baseline
`logs/v3-read-baseline-2026-10-14-r1`: full ICE 60/67 (117/127), no-Codex 58/67
(112/127), ICE vector-only 52/67 (105/127), recent-only 0/67; with whitespace
normalised: full 61/67 (120/127), no-Codex 60/67 (116/127), vector-only 56/67
(112/127). At matched budget a
plain whole-message vector search delivers required text at least as often as
full ICE on this history. Limits: span availability is not answer quality; ICE
spans are counted by decoded text containment and bare-vector spans by offsets;
one 251-turn history (whole messages fit the budget more easily than on B's
1,119 turns); the baseline's conversation fold was withheld. The answer/grade
comparison in tuning and Z2 decides; this is a warning, not a verdict.

By task type (whitespace-normalised ICE vs bare): lookup 38 vs 42, procedural 33 vs
32, negative 13/13, entity relation 7 vs 9, summary 8/8, temporal 6/6, update 4 vs 5.
At ICE's own capped budgets with bare vector given the identical per-question
memory budget: 8k cap (~3.5k memory tokens) ICE 57 vs bare 58; 16k ICE 62 vs 65;
32k ICE 61 vs 65; 4k leaves ~114 memory tokens and both fail (1 vs 4). Bare
vector with 200-word chunks is far worse (37-38/67): whole messages matter.
Structural bias to state with it: reviewed spans are verbatim original text, so a
system returning whole originals scores them by construction; paraphrased
summaries/graph facts cannot. Bare vector is not yet in the answer/grade runs.

## 2026-10-14 — v3 full-arm tuning coordinates and repeat floor

The four-arm current-reader baseline `logs/v3-read-baseline-2026-10-14-r1`
completed 67/67 (12:15–12:56, about 38 s per question; about 13 s per arm).
Its conversation fold is refused on all 268 reads: it was written under
`summary_support` v1 and the reader requires v2; at turn 251 it holds 225 copied
original parts and 4 compressed parts. Label the baseline "fold withheld".

`run_full_arm_coordinates.py` collects only the full arm for sealed read
coordinates. It leaves the original collector/comparator byte-identical, so the
shared producer/code/profile identity equals the baseline's and adds
`arms=["full"]`. A repeated `baseline` coordinate (13:29–13:44, 67/67) against
the four-arm baseline changes **2/67** full prompts, one with different selected
sources (net -16 tokens), no gate change. The original run logged one
`source_support_uncertain` local proof verdict and the repeat none: the floor is
local-model run-to-run variance. A coordinate changing about this many prompts
cannot be distinguished from no change. Maintainer decisions recorded in spec
§5.2: Muse remains the judge, cloud cost is not a constraint, coordinates are
full-arm only. No cloud answers, grades or promotion.

## 2026-10-14 — v3 current-reader baseline plan over preserved development state

Offline baseline preparation first refused the changed source-content observer,
then the optional editorial-criteria grader. Both are already-qualified research
helpers bound by the original producer, although neither enters its native
writer/reader digest. A complete sealed-file comparison identifies exactly these
two additional changes. The reader adoption registry now binds their exact
original/current hashes alongside the previous fourteen transitions. Unknown
changes, omitted paths and ordinary old-code collection still refuse.

The 32 focused adoption/content checks pass in 0.39 seconds, including a
non-native helper transition that cannot relabel the original writer digest.
Actual profile export and repeated unchanged-parameter baseline planning then
pass over all 67 questions/four arms. All original trace, prefix/dump bindings,
old profile bytes and file modification times remain equal. The new profile
contains sixteen transitions and preserves the old native digest. The earlier
profile still refuses the changed helper contract. Planning makes no model,
provider or DB call and starts no collection, reseeding or parameter search.

Private receipt: `logs/v3-reader-adoption-2026-10-14-r2/qualification.json`;
new baseline plan: `logs/v3-read-baseline-2026-10-14-r1/run.json`. The failed
first export remains recorded separately. The next manual step collects current
reader contexts against the retained writer state; it cannot retrospectively
credit that state with later writer repairs. Answer/context and representative
answered-retention acceptance remain pending before qualified tuning promotion.
No automatic tuning/final launch or production edit occurred.

## 2026-10-14 — v3 independent before/after retention reporting

The new offline `experiments/v3_repair/report_retention.py` bridges the existing
independent absolute grader to the small reviewed recent-to-old comparison.
The older paired grader already reported it, but the independent path retained
labels without computing transitions. The adapter reconstructs the native
report from its sealed plan, unchanged answer bytes and cached grade receipts.
It leaves the rubric, task keys, answers and caches untouched. Only declared,
compatible unchanged-fact families within one history and arm can resolve.
Missing phases, uncertain grades, failed answers and changed question/source
contracts remain unresolved. No pairs yields no retention estimate.

Validation: **152 focused checks pass in 3.76 seconds**, including 23 new
retention controls alongside source contracts, independent scoring, answer
bridging, content measurement, coordinate comparison and legacy repeats. The
actual reviewed-repeat generator and native scorer/report/CLI path are exercised
with controlled completions and explicit HTTP/DB guards. Initial tests caught a
draft three-field occurrence assumption; the native key is four fields, and the
corrected adapter keeps history and cutoff distinct. Interruption/completed
resume and opposing changed-plan/input/report/cache cases pass.

Two offline CLI preparations over the retained 67-occurrence/four-arm source
projections validate 268 controlled absolute records. That producer contains
zero repeated families, correctly producing no retention score. Identical
controlled answers yield 67 unique tasks, not measured model agreement. Native
cache files, original artifacts and completed report bytes/mtimes are unchanged.
Private receipt: `logs/v3-independent-retention-2026-10-14-r1/qualification.json`.
No actual provider/model/DB call, production change or configuration promotion.
Final correction/multiple-lag scoring and independent judge qualification remain
separate; no final experiment result or whole roadmap closure is claimed.

## 2026-10-13 — v3 bounded review of saved original-wording summaries

Four saved representations from two original-wording sources received scoped
source/content dispositions. One summary attaches a following section heading
to a list incorrectly. It was withheld for input-length uncertainty; this is
not evidence that the NLI model detected the semantic mistake. One supported
abstract preserves an attributed recommendation and appears in the recorded
tight-budget selection, while omitting the detailed lists. The other two
representations are not reader options in their saved panels. Source presence,
internal proof status, reader admission and required detail remain separate.

The unblinded review binds original role hashes, saved panel bytes and source
proof offsets. It reuses completed native generation/reader panels, excludes
rejected prompt variants and off-default fault injections, and makes no new
model/DB call. It establishes neither population precision nor answer benefit.
Do not restart the rejected summary-prompt search from this limited sample.
Private record: `logs/v3-existing-summary-content-review-2026-10-13-r1/review.json`.

## 2026-10-13 — v3 editorial criteria reach the independent grader

The existing offline scorer-source adapter now optionally consumes the completed
editorial ledger. It validates the full source roster, producer/packet hashes,
role-bound spans, cutoffs and unchanged gold/metric labels. The grader receives
required meaning and qualifications as separate diagnostic criteria, not original
conversation evidence. Arm identities, source-survival measurements and editorial
output dispositions are excluded. Exact-value alternatives need matching source
proofs. The original reference, answers, prompts and costs remain unchanged.

Validation: **116 focused checks pass in 2.65 seconds**, including native
absolute/both-order criteria consumption, changed-criteria task keys, mismatched
arm refusal, stale sources, interrupted preparation, unchanged-input reuse and
legacy payload preservation. The first new compatibility test incorrectly
compared a Python tuple with serialized JSON's array; it now checks exact payload
bytes. Actual packet integration also caught the strict question's structured
alternative schema; the adapter validates and converts that schema explicitly,
with an opposing invented-value control. Neither issue touched original runs.

Actual complete-producer validation and two CLI preparations cover all 67 source
contracts across four **controlled answer** arms. All 268 original answer/runtime
records retain their fields; 67 unique absolute tasks and 536 controlled preference
payload checks carry the criteria. Identical fixture answers explain the absolute
task count; it is not observed model agreement. Changed evidence has zero old/new
grade-key overlap. Completed outputs resume with identical bytes/mtimes, and all
bound original inputs remain unchanged. Private qualification:
`logs/v3-scorer-context-adapter-2026-10-13-r2/qualification.json`.

No model, provider, DB or production change. Editorial criteria remain unblinded;
judge qualification, actual answer effects and tuning promotion are unresolved.

## 2026-10-13 — v3 complete development content contracts

All 67 frozen development occurrences now have source-backed editorial content
contracts: 66 accept equivalent meaning and one historical code lookup requires
exact identity. The contracts separate required propositions, alternatives,
optional examples, speaker attribution, later qualifications and unsupported
historical assistant claims. They are unblinded editorial work, not independent
answer grades or judge qualification. The held validation history was not used.

The consolidated ledger checks every cited role/body hash, source offset and
cutoff, and preserves all 268 frozen arm/occurrence metric contracts. An earlier
lookup review proposed a source-union cohort change; consolidation correctly
refused to call that proposal the original metric. The ledger retains it as
unpromoted and uses the actual frozen contract. Its source set never becomes an
all-required retrieval target. The strict lookup reuses its existing hash-bound
review through the native exact-content auditor.

The representation-aware screen finds all selected source examples in 60/67
full-system inputs, 59/67 no-Codex inputs and 52/67 warm-vector inputs; none of
these examples occurs verbatim in the 67 recent-only inputs. These are **example
availability counts, not semantic completeness, retrieval recall or accuracy**.
Examples can be alternatives, and public-knowledge answers can succeed without
them. The 30 memory-arm cells lacking at least one example receive scoped
editorial dispositions bound to their exact saved prompts. Seven merely change
whitespace; others preserve paraphrases, alternative citations or shorter useful
passages. Some retain conflicting older advice or incomplete qualifications.
The two known exact-value misses remain the already investigated shortlist case.
No new production repair or configuration promotion follows from these counts.

The remaining 171 memory-arm cells are not automatically semantically approved
because their examples are present. Whole-context precision, answer effects,
current repaired-writer acceptance and independent scoring remain unfinished.
This review describes the saved development prompts, not a new writer replay.

Private artifacts: `logs/v3-semantic-content-review-2026-10-13-r1` through `-r9`,
`logs/v3-content-contract-ledger-2026-10-13-r1/ledger.json`, and
`logs/v3-content-dispositions-2026-10-13-r1/review.json`. Source hashes and mtimes
remain unchanged; no model, provider, database or production-code calls/changes.
The public record contains aggregate findings only. No roadmap owner closes.

## 2026-10-13 — v3 semantic contracts and source-rendering measurement

Seventeen additional development questions receive editorial required-meaning
contracts after reading their complete cited sources. Together with the earlier
five, 22 of 67 occurrences have contracts; 45 remain. Required meaning, optional
elaboration, alternative sources, speaker attribution and unsupported claims are
separate. Paraphrasable tasks do not become exact-string requirements, and the
original retrieval gold and metric cohorts are unchanged.

A thirteen-question span recount initially reports four apparent full/no-Codex
losses after budgeting. All eight affected arm/occurrence cells actually retain
the complete evidence in attributed source notes: JSON escaping changes newline
and tab representation. Raw substring matching gives a false loss indication.
The offline `evidence_content.py` checker now decodes complete native attributed
JSON strings once and searches surrounding raw text separately. It does not
recursively unescape source code, join roles, approve a negation, or treat literal
presence as positive semantic support. The interpretation is explicitly versioned.

Validation: 92 focused checks pass in 2.10 seconds across the content checker,
coordinate comparison, scorer-source preparation, answer bridge and independent
grader. Actual source-bound audits correct the eight cells. All reviewed spans
for these thirteen questions are observed in full/no-Codex/warm-vector final
inputs, and none verbatim in recent-only. That establishes source wording
availability, not semantic completeness or answer quality. Another reviewed
case loses its specifically cited correction before ranking but retains
alternative wording and conflicting older advice; missing the cited span alone
does not justify a total semantic-loss verdict or a runtime repair.

Original artifacts retain their bytes and mtimes. No production source, model,
provider, DB or default changes. Private reviews and superseded raw observations:
`logs/v3-semantic-content-review-2026-10-13-r1` and `-r2`; corrected native recount:
`logs/v3-source-rendering-audit-2026-10-13-r1`. Independent semantic/answer grading,
remaining content review and tuning readiness remain open.

## 2026-10-13 — v3 supplemental judge-source integration

The offline `prepare_scorer_context.py` adapter binds the reviewed supplemental
source packet to completed saved answer arms. It validates the complete frozen
producer, every question/reference/cutoff, original role bodies and hashes, and
unchanged retrieval gold. Answer text, answering messages, model/cost receipts
and task labels are preserved. Only grading evidence and derived provenance
change. Optional context does not become a mandatory retrieval target.

The sealed input/output plan is written before projections; a separate completion
receipt follows the existing independent grader's actual collector. Interrupted
preparation reuses identical completed files and refuses changed inputs, including
an answer arm not yet written. No source, answer or old grade file is overwritten.
Source-dependent absolute and both-order preference tasks use the new evidence.

Validation: 62 focused checks pass in 1.87 seconds across the adapter, existing
answer bridge and independent grader. A separate actual CLI preparation and
repeat run validate all 67 development occurrences across four **controlled
answer** arms: 268 answer/runtime records are preserved, eight occurrences gain
supplemental context, and completed product bytes/mtimes remain unchanged. The
67 unique controlled absolute tasks have no old/new grade-key overlap. This task
count reflects identical authored fixture answers across arms, not real model
agreement. The five original input files retain their exact bytes and mtimes.
The actual complete-replay auditor and native grader collector are used; no DB,
model, provider or answer generation call occurs.

Two integration assumptions were caught before this qualification: direct audit
calls require resolved paths, and canonical source groups use short conversation
prefixes while original rows retain full IDs. Validation now follows the native
input preparer's mapping. Neither failure changed original artifacts. Private
qualification: `logs/v3-scorer-context-adapter-2026-10-13-r1`.
Required-proposition/output review, independent judge qualification and tuning
remain pending; this is grading-input integrity, not a memory-quality result.

## 2026-10-12 — v3 recent-work audit and query-role disposition

A review of the recent overlap repair, exact reader compatibility registration,
relevance-floor planning and private query-role diagnostics finds two invalid
instrument comparisons. The first changes a preamble vector that the shared
reader does not consume. The second changes the delivered vector but bypasses
retrieval/note trace hooks through a separate function namespace. Its empty
trace maps were incorrectly described as lost candidates. That conclusion is
withdrawn; neither attempt qualifies a retrieval-effectiveness result.

Corrected comparisons retain native hooks and verify the delivered vectors,
all seven expected leg traces and ranking. Both the vendor query instruction
and a single memory-task instruction still generate the required source but
lose it at the 64-candidate shortlist. Each changes prompt tokens from 12,975
to 12,931 without recovering the answer value. This is one retained source case,
not a general query-encoding comparison. Production encoding stays unchanged;
no further prompt variants are planned in this repair pass. Private attempts
and valid receipts remain in `logs/v3-query-role-native-2026-10-12-r1` through
`-r4`; the separate exact-vector routing check rules out cluster exclusion on
this case. All original producer hashes/mtimes remain intact, and the native
receipts retain matching fingerprints for all 35 cloned tables.

The audit rechecks all 316 source/research/helper/test bindings and ten artifacts
from the overlap qualification, with no mismatch. It also confirms six original
experiment files retain their recorded bytes and modification times across all
four query diagnostic receipts. The deployed overlap change remains a bounded
407-token saving in two of three cells, not an answer-quality result. The exact
reader registration does not relax identity checks. The relevance-floor change
is a pending research disposition, not a production threshold change.

A fresh isolated run of the four directly affected test files passes 60 checks
in 74.01 seconds with two warnings; the disposable database is removed. It
covers excerpt preservation/packing, exact reader adoption, actual SQL prefix
recovery and tuning-ledger refusal/reuse. This is not a new full-suite run or a
memory benchmark. No models, defaults, production source or experiment state
change during this audit. Recent prose is corrected for readability and invalid
results are labeled explicitly. Private audit evidence:
`logs/v3-recent-work-audit-2026-10-12-r1`.

The subsequent offline review inspects all 67 expected-answer reference scopes.
Five depend on later qualifications missing from their original gold lists;
three more have optional context. A separate scorer-only packet adds those
original messages in eight cases, with exact role hashes and cutoff/input
bindings. Every original gold body matches the saved trace. One qualifying
source is within the recent window. Retrieval gold, runtime questions, old
scores and the held-out validation partition remain unchanged.

The five lookup occurrences have editorial content contracts: four permit
semantic paraphrases and one requires an exact historical code value. All eight
selected original sentences supporting the four semantic questions appear in
the saved full/no-Codex/warm-vector prompts, and none in recent-only. This is
source availability, not answer accuracy. Recomputing the original four-arm
source metrics yields 268 exact matches. A conservative candidate reclassification
of one lookup is retained as a diagnostic proposal only: supplementary context
must not silently become an all-required retrieval target. The remaining 62
required-proposition/output reviews and independent grading are not complete.

Private schema mistakes in the first scorer projection were corrected before
integration. The superseded candidate is labeled; the final packet retains the
original retrieval labels and separates later/optional context. No model or DB
call is needed for this review. Contracts, exact recount and source packet:
`logs/v3-required-unit-contracts-2026-10-12-r1` and
`logs/v3-required-unit-contracts-2026-10-12-r2/scorer-context.json`.

## 2026-10-12 — v3 retained-source admission and required-unit readiness

Offline review of the 67 frozen development occurrences resolves 49 existing
short source excerpts to 51 exact role-bound spans; 18 lack a short excerpt, not
gold sources. Some matched excerpts are optional, paraphrasable or superseded
by the corrected source-reviewed key. Exact offset matching cannot approve
them as necessary answer literals. Current grading/review consumers receive
the full original sources and corrected references, not these short metadata
anchors. The source/required-unit semantic review remains incomplete. One
strict historical code-literal source review traverses the unchanged content
instrument on all four old arms: full/warm-vector generate it but lose it before
ranked/final context; no-Codex retains it and recent-only lacks it. This recount
confirms the previously documented admission failure, not a new current-code
result. Private review/audit: logs/v3-required-unit-readiness-2026-10-12-r1.

Three separately bound actual current-reader preparations restore the exact
128-turn frozen-writer state in a newly owned disposable database, using its
original physical schema and all 35 table fingerprints. Existing 64 candidates
with no floor still lose the required original value; 128 candidates recover
it. Adding a diagnostic -5 floor preserves it while reducing total prompt
tokens 12975/13006/3526 across those three cells. Generated leg candidates,
classification/gates/entities remain identical. The two selected final
excerpts refer to the same original; the shorter complete text and chunk
identities are covered by the larger excerpt. This motivates a bounded exact
overlap packing check, not global cap/floor promotion.

Nine local transport requests, zero cloud/generated answers/writer replay.
All 35 fingerprints and original producer SHA/mtime identities remain unchanged;
the owned clone is removed. Old rolling-note receipts correctly warn as stale;
this is a current reader on frozen old writer evidence. It does not qualify new
writer summaries, general content retention, semantic support, answer accuracy
or a selected configuration. Original failed instrument attempts remain.
Native stage panels/model/code bindings and qualification:
logs/v3-retained-literal-native-2026-10-12-r1/qualification.json.

The exact-overlap candidate first reclaims tokens during admission. Its 49
focused/compatibility checks and three native reads preserve the required value,
but backfilling displaces another unique 75-token selected source. That tradeoff
is unqualified; retain the refused candidate. One evidence-led revision instead
omits only exact covered excerpts after original selection, with no refill or
changed rank/cap/representation choice. Same original/conversation and covered
artifact/source/edge identities are required; disjoint or unknown evidence and
complete-original capability remain. 49 private controls and three native reads
preserve every other selected body, saving 0/407/407 prompt tokens. Private epochs:
logs/v3-same-source-overlap-2026-10-12-r1 through-r3.

Conditional authorization for thoroughly tested core source changes applies the
exact one-file revision. 28 permanent controls plus compatibility pass 51 checks
in 3.95s/two existing warnings. Three actual deployed reads match candidate
generation/ranking/gates/selected context/messages/ledger/artifacts exactly at
12975/12599/3119 prompt tokens. All 35 tables and producer SHA/mtime identities
remain unchanged; owned stores removed. No default/cap/floor/trust change, new
model, cloud answer or tuning promotion. Deployed evidence:
logs/v3-same-source-overlap-applied-2026-10-12-r1.

The existing adoption instrument initially refuses the newly committed
relevance-stage research change. Its old bytes match the frozen historical
producer; register only that exact transition and the deployed orchestrator
target. The new cumulative 14-path profile exports and reuses byte/mtime-stably,
plans 67 diagnostic units without model calls and refuses old/implicit profiles.
Old producer/profile bytes remain unchanged. New profile:
logs/v3-reader-adoption-2026-10-12-r3/profile.json, identity
558dc13df554e24a699f8c51a0dd668771a2715fe7dbe3fc30f1ec552b8be99d.
The first full regression began before actual profile export completed and was
interrupted in its owned test process; its 857 passes/interruption-induced
failure are not a completed pass. The separate final 316-file regression epoch
and actual profile receipt remain bound to the stable final instrument. Private
control errors used nonexistent prompt arguments, compared changed content
hashes as though packing were unchanged, and expected the wrong guarded CLI
exit code. Retain those attempts; no source guard was weakened to pass them.

Final broad regression records 1382 passes and one refused adopted-prefix fixture
in 916.78s/530 existing warnings. The fixture declared native paths only, omitting
the newly registered research dependency; actual 14-path CLI checks had passed.
Correct only that test producer's declared path set, keeping the production
exact-set guard. Add the opposing undeclared-transition case. All 26 adoption/
actual SQL prefix-collection/recovery controls then pass 64.89s/two warnings.
Source/research/helper bytes remain identical to the full run; only those two
test files change afterward. This is a full run plus targeted fixture correction,
not a claimed second clean 1384-case run or independent quality sample.

## 2026-10-12 — v3 chronological window/correction and relevance admission

A new disposable native parent processes 43 authored recorded user/assistant
pairs, including 41 unrelated intervening acknowledgements and an explicit later
correction. Five separately reviewed occurrences ask the same current-value
question first, after the old source leaves the recent window, after correction,
and after two simulated quiet hours; a historical question requires both earlier
selection and correction. Reviewed answers/source keys join only after the native
question-only preparation. No original or probe reply is generated.

All 48 chronological events and 20 four-arm shared-store preparations complete
in 839.73s, with all ten default conversation jobs, ten empty bootstrap calls and
11 scheduled calls. There are zero degraded workers/failed attempts and 231
observed local transport requests. 43 complete originals preserve their exact
role text, dates and verified order. Completed resume preserves trace bytes and
all 35 table fingerprints; the owned test database is removed. No cloud call,
answer grade, independent baseline result or configuration selection is made.
Every saved evaluation cutoff retains its immutable complete store. The original
unexecuted historical-key draft is retained; its reviewed replacement correctly
includes two sources and a temporal task before native execution.

Full prompt access preserves the exact initial source after 41 intervening
originals while the original-history recent control excludes it. Both sources
remain after correction. Recent selection is also token-bounded:36 pairs fit at
the later cutoffs, rather than every pair in the 40-turn maximum. These results
qualify required-content availability on this authored fixture, not answered
retention, representative accuracy or superiority over independent vector.
The two-hour clock is simulated and produces no natural cold transition; the
earlier 67-day cold control remains separate evidence. Native receipts and logs:
logs/v3-window-correction-native-2026-10-12-r1.

A separate read-only disposable clone matches every table fingerprint and leaves
all original producer hashes/mtimes unchanged. Diagnostic unblinded source review
checks 46 exact role-bound claim spans, six attributed graph assertions, three
entity accounts/seven cited assertions, two coherent member-backed cluster
labels, one correction-preserving session summary and two source-consistent
pending proposals. Four procedures truthfully describe acknowledgements; none
answers the port questions. Overlapping descriptions with unknown mutual
entailment remain separate. Turn/rolling/batch summaries are inert here, and
job completion is not semantic coverage of every branch. No population precision,
instruction utility or answer-use claim follows. Private state/semantic receipt:
logs/v3-window-correction-semantic-review-2026-10-12-r1.

This native run exposes context waste despite correct ranking. Existing
`retrieval_rerank_min_score=None` admits scored candidates without rejection;
the field was already implemented and inventoried as held current policy. A
passive historical primary-only audit finds 4288 candidates on 67 occurrences,
447 at a zero floor, with seven occurrences losing some available golden-parent
ID credit. One admitted lookup's negative-score original contains required
historical content. Some other lost parent credits are irrelevant or redundant;
an ID loss alone is not an answer loss. Seven diagnostic source-content
dispositions are retained without changing frozen labels. Alternative scores,
current-reader effects and answer accuracy are unobserved in this passive audit.
Private cards: logs/v3-rerank-floor-applicability-2026-10-12-r1.

Ten actual current full preparations compare only `None` versus a conservative
diagnostic floor of -5 at the five exact as-of states. All normal eligible text
variants are scored. Complete required original user units, including both
historical sources, remain; all gates/table fingerprints and producer bytes/
mtimes are unchanged. Full prompt tokens before/after:481/481 first, 5073/2454
older, 5161/2542 corrected, 5162/2543 historical, 3096/2683 quiet. Three irrelevant
procedures disappear with the floor. 23 local transport requests, zero cloud or
generated answers. Default settings remain unchanged, and logits are not
calibrated probabilities. Recent originals still consume their native allocation.
Private paired native receipt: logs/v3-rerank-floor-native-2026-10-12-r1.

Research ledger revision 3 now marks this existing floor as a pending
`relevance_admission` stage with a required content/noise/rejection-opponent
dependency, no invented range, no writer replay and no qualified promotion.
Missing/empty dependencies refuse export; old sealed plans remain immutable.
53 focused tuning/collector/comparison/answer controls pass 74.21s/two warnings.
Full disposable smoke/background/dynamics regression passes 1356 checks in
992.70s with 530 existing warnings. All 315 bound source/research/helper/test
files stay exact; test stores are removed. The suites overlap and are not
independent memory-quality samples. No whole roadmap owner closes, push occurs,
or tuning/final campaign launches. Representative source/context/answer and
independent scoring gates remain.

Fresh offline input/coordinate/ledger bundles seal and reuse with exact bytes
and mtimes, with no DB/model/API call or trial execution. Selected inputs retain
352 development pairs/73 keys, separate B (1,119 turns) and C (325 turns) originals and 500 official
oracle keys. No new source/correction review is claimed for final legacy
references. The 30 coordinates still cover 13 read-grid settings and the hard
input cap; ledger dispositions are 13 planned/30 conditional/129 held/one retired.
The old seal refuses the new ledger dependency and remains unchanged. New
bundles: logs/v3-offline-input-plan-2026-10-12-r1,
logs/v3-bounded-tuning-plan-2026-10-12-r1,
logs/v3-tuning-ledger-2026-10-12-r1. Final 16-artifact native/planning/regression
qualification receipt: logs/v3-rerank-floor-native-2026-10-12-r1/final-qualification.json.

## 2026-10-12 — v3 applied source-covered graph packing

Human approval covers the exact tested two-file graph coverage/final-packing
patch. Applied source bytes match the final private candidate.18 permanent
native SQL/source/packing controls pass17.29s/154 existing warnings. Three actual
installed-component reads match the private candidate, preserve both complete
originals, and change prompt466/647/747 to466/466/467 tokens. Only existing
unordered edge-lineage arrays are normalized in paired comparisons. All35
saved-table fingerprints and original producer artifact hashes/mtimes remain
exact; disposable clones removed. No cloud answer/judge or new model is used.

The first applied confirmation helper completes its queries but blocks lazy
request-tokenizer metadata, causing a warned regex fallback; its final receipt
then fails on a relative fingerprint path. Retain that failed epoch, not an
installed-NER qualification. The corrected helper resolves the same installed
native tokenizer locally, checks head/tokenizer availability and uses absolute
receipt paths. Actual MicroNER entities and generated/ranked/budgeted/gate
fields now match the qualified candidate. Source NER code/head stays unchanged.

New immutable thirteen-transition reader profile exports/reuses byte-and-mtime
stably; current planning validates67 units without model/DB calls. Ordinary
and previous-profile commands refuse. Writer/proof/dump/trace state remains
frozen, never relabeled new-writer outcomes. Profile identity
`018b86bf25c9f482b52358d7e7a555cce8b54b08c941d556656ab6b37dc8014a`.
Private export/reuse/refusal receipts:logs/v3-reader-adoption-2026-10-12-r1.

Full disposable smoke/background/dynamics regression passes1354 checks in
1032.33s with530 existing warnings;315 bound source/native-helper/research/test
files remain fixed throughout and the store is removed. Checks overlap the
focused controls; they are not independent accuracy samples. Final immutable
application/native/profile/regression receipt:
logs/v3-source-covered-graph-applied-2026-10-12-r2/final-qualification.json.
The failed first applied helper remains under the corresponding r1 directory.

A passive exact frozen-tuning source audit also confirms251 originals,67
reviewed occurrences,12 cutoffs and67 distinct question strings. Every youngest
gold source is at least40 turns old, reaching217. This older-only partition
does not measure the same question's first-answerability→older retention; absent
explicit family IDs alone was insufficient, so a second exact-question audit
checked repetition. Original labels are retained. Private input-only receipts:
logs/v3-retention-readiness-2026-10-12-r1. No reserved validation/final data,
DB/model call, tuning or quality promotion is involved.

Independent answer utility, population precision, meaningful chronological
retention and whole quality-owner acceptance remain open. The newly specified
43-source chronological control is not yet executed at this record. No whole
roadmap owner closes, publication occurs, or existing experiment progress resets.

## 2026-10-12 — v3 actual cold source/query review and private graph packing

Retained actual local-writer fixture: two authored recorded pairs, one correction,
five claims/four edges,67 explicitly simulated quiet days and only three decay
jobs. An independent disposable clone matches all35 table fingerprints from its
original complete dump. Five quotations resolve within exact current role-bound
paragraphs; source review supports four attributed assertions, three assistant
and one user. This is session review, not blinded human/population precision or
external truth. Old/current originals both survive. Reconciliation was not run
in this fixture, so both graph values surviving does not diagnose that detector.
Private original/state/source receipts: logs/v3-quiet-semantic-review-2026-10-11-r2.

Three actual current native preparations at the saved quiet clock use installed
classifier v4/schema2, shared Qwen3 encoder, request NER, Qwen3 reranker and pinned
source proof with existing E4B. Writer digests remain bound; NuExtract is not
called by these reads. Complete native preamble/shared preparation/final packing
runs under the existing probe observation context. Original producer artifacts
and all35 clone tables remain unchanged; stores removed. Generic-current,
named-current and earlier-value questions supply both complete originals at
466/647/747 prompt tokens. Generic NER matches the project node, but its0.35
source tier fails the unchanged0.5 graph admission floor. Named queries also
match high-tier nodes and emit graph evidence. No trust/NER replacement follows.
The relative earlier-value question retains current graph navigation while dated
originals supply both versions; no answer/temporal-accuracy score is inferred.
Private reader packet: logs/v3-quiet-semantic-review-2026-10-12-r5.

The graph repeats source wording already supplied in full originals, adding181
tokens on the named-current question and280 on the earlier-value question.
Prepare a private two-file coverage/packing candidate under the grounded spec:
actual current role units, original IDs, exact body hashes and copied entity names
authorize suppression only when complete covering originals survive final prompt
assembly. Unique notes/types/learned dates/aliases, legacy/unknown metadata and
partial/missing sources retain graph evidence. No stored fact, model, threshold,
ranking or source/trust/scope decision changes; no additional SQL in the authored
paired graph-read control. Metadata stays outside model messages.

Final private r3:18 focused native source/packing/opposing controls pass17.64s/
154 existing warnings;57 existing compatibility controls pass30.11s/27 warnings.
Three installed-component candidate reads retain exactly the same complete
selected originals and gates; generated/ranked/budgeted texts, scores and order
match, with only the pre-existing unordered edge-lineage array order normalized.
Prompts become466/466/467 tokens, saving0/181/280. All35 tables and original
artifacts remain unchanged. Each three-read epoch makes nine local transport
requests: tags/residency/model metadata plus six actual E4B frame/fill calls.
No historical answer generation, cloud answer/judge or independent answer grade.
Model profiles/digests match baseline. Artifact growth/VRAM peaks, population
precision, long-lag retention and better answers per token remain unqualified.

Failed epochs retained: different-database restore refused before reads; lazy
HF metadata blocked by the local-network guard; one private helper omitted native
probe observation and its clone-mutation assertion failed after cold restoration.
The actual campaign already uses that observation context. A first audit expected
sentence-only offsets rather than containing paragraphs. Initial candidate's
ledger-object comparison was corrected to snapshots; an opposing alias control
then exposed information loss and caused the one conservative name-copy guard
revision. The first seal incorrectly compared unordered edge IDs by position;
all candidate ordering/text/scoring remains exact. None is relabeled a clean
production failure rate or omitted from qualification history.

Private final candidate, patch and immutable qualification-receipt.json:
logs/v3-source-covered-graph-2026-10-12-r3. Source bytes still match the saved
before files; apply check passes. Production application requires explicit human
approval, followed by permanent controls, deployed full regression and a new
exact reader profile. It is **not applied** at this record. Original pre-tuning
quality/retention/judge requirements remain; no whole owner closes or push.

## 2026-10-11 — v3 lossless catalog file capture and recount

Research-only change: `catalog_store.py` and native chronological serialization/
offline accounting. Complete canonical catalogs use deterministic gzip files
published durably before trace references. New parent identities bind this
policy and module; committed references validate before resumed work. The counter
keeps a two-catalog decoder cache, preserving separate physical/logical IDs,
payload/state revisions, repeated observations and explicitly unknown denominators.
No production source/model/threshold/capture-query/memory-selection change.

Private evidence: logs/v3-catalog-sidecars-2026-10-11-r1/r2. First integrated
65 checks pass511.56s/2 existing warnings. Final targeted62 checks pass82.20s/
2 warnings, including actual native writer/read/probe capture, interrupted and
completed recovery, and missing committed file refusal with unchanged saved
store/trace/writer calls. Both isolated stores removed. The final targeted run
also contains fifteen primitive storage/opposing controls. Counts overlap;
they are not independent accuracy samples. Final1329 smoke/dynamics checks pass
1107.52s/378 existing warnings, with source/helper/instrument bytes held fixed
and all disposable stores removed. The final-qualification.json receipt binds
the exact code, focused epochs and retained data; sealed2026-10-12.

Actual passive retained check uses no DB/model calls: the7805-row catalog decodes
exactly from845618 gzip bytes to2551283 compact JSON bytes. Sixteen observations
with four distinct catalog states use9299 compressed bytes and recount identically
to the old inline trace. The old actual native report metrics also remain equal;
only current instrument identity changes. Original catalog/trace/report hashes
and mtimes are unchanged. Old producers are never re-encoded in place.

Limits: reduced duplicate storage does not measure SQL-capture/whole-run overhead,
future corpus growth, all-query eligibility, true transaction write events,
answer support/use or better memory per prompt token. Native qualification uses
controlled components; the passive receipt is actual retained data. No cloud
answer/judge call, tuning promotion, whole roadmap closure or push.

## 2026-10-11 — v3 catalog storage and repetition audit

Offline private encoding audit, logs/v3-catalog-storage-audit-2026-10-11-r1:
validates the unchanged actual7805-row catalog and16 observed catalogs from the
retained two-source native parent. No DB/model access or producer edit. One
complete catalog is2551283 compact JSON bytes,845618 deterministic gzip bytes;
decoded bytes equal the original exactly. The small trace has four unique
complete catalogs:131003 inline bytes versus29983 unique raw/9299 gzip bytes.
The15.2MB complete trace also includes3216 job receipts; catalog reuse does not
erase or explain that whole size. A fixed-size1000-catalog illustration is2.55GB
raw, not a forecast of final corpus growth or the whole ablation roster.

Decision recorded before implementation: use research-only immutable compressed
sidecars referenced by exact content hashes, preserve every row/version/unknown
denominator and old inline compatibility, qualify actual capture/recount/resume.
SQL capture cost, transaction write-event coverage and whole-query eligibility
remain separate. No storage optimization or final readiness is claimed yet.
measurement.json binds both original artifact hashes; both remain unchanged.

## 2026-10-11 — v3 default-rate quiet/cold qualification

Private new native parent: logs/v3-natural-retention-native-2026-10-11-r1.
Two authored recorded role pairs, one correction, three read-only probe
occurrences; no generated historical answers, cloud answers or judge calls.
Original-source exposure runs through actual shared preparation once per source.
Writers use installed gemma4:e4b and NuExtract3 Q8_0, digest-bound in the parent;
declared classifier is ice_classifier_v4_schema2, shared Qwen3-Embedding0.6B,
NuNER_Zero, Qwen3-Reranker0.6B and pinned DeBERTa NLI. Installed non-Ollama
weight-byte identity remains explicitly unqualified. No new model or knob.

The final question advances67 explicitly simulated days without altering source
dates/provenance/order. Only the three decay cadences are enabled, not all ten
maintenance jobs. Upfront1072 groups produce3216 native scheduled job calls,
plus three empty-store bootstrap calls, with grouped checkpoints every32 groups.
No worker failures/degraded receipts. Both originals move naturally under the
unchanged configured rates to cold storage; their complete text/roles/dates and
verified ordinals remain exact. Completed resume preserves trace and table bytes.
The disposable store is removed; final dumps/cutoff pins and receipts remain.
This is simulated default-rate aging, not an authentic67-day calendar observation.

Final full/no-Codex shared-store preparations each select both cold originals
in466 total prompt tokens. Warm-vector/recent diagnostics select none in285.
The sentence leg generates five claims; their complete role units already occur
in the admitted originals, so packing avoids duplicates. Graph emits no fragment;
that does not establish graph precision or usefulness on this small fixture.
No answers are generated/scored. These are dependent diagnostic preparations
sharing one aged full-writer store, not independent vector/recent controls. Only
two originals exist; neither is beyond40 intervening pairs. Source-window labels
remain separate from the empty warm recent table. Final recent controls must
use the same original-history window independently of tier changes.

Qualified: cadence, natural threshold crossing under configured defaults,
preserved source evidence, bounded cold reach and completed resume. Unqualified:
all-ten-job semantic maintenance, correction-answer accuracy, broad/long-lag
retention, independent component gain, fewer tokens at matched answer quality,
decay selection and tuning/final readiness. Immutable native-qualification.json
and reader-report.json bind the trace/identities; no owner closes or push occurs.

## 2026-10-11 — v3 preserved cold sentence cluster membership

Native authored source→claim→actual decay→SQL reproduction: one warm sentence
claim becomes zero under a matching cluster filter after archival, while an
unscoped claim and the cluster-scoped cold original each remain retrievable.
Known membership and original bytes survive; the claim reader's old restriction
predates the archived membership contract. Controlled embedding/NLI establishes
eligibility mechanics, not semantic precision. No model call in reproduction.

The human approves the exact one-file private candidate; applied byte-for-byte
to orchestrator._codex_claims. Its warm/cold source projection supplies actual
warm-link arrays and preserved cold cluster_ids to existing shared positive/
exclusion filters, under warm source precedence. Matching/known-empty sources
remain eligible; disjoint/excluded and constrained NULL-unknown cold sources
are withheld. Privacy, conversation/batch/date/source-hash/role checks, caps,
ranking, full author context, exposure and trust are unchanged. Existing lexical/
vector channels remain; newly eligible rows use existing source/claim lookups.

Candidate38 controls pass18.78s/14 warnings; existing70 compatibility controls
pass46.70s/32 warnings. Three native normal explicit/inferred-cluster/wide
preparations recover the complete50-token user role unit with its qualification,
in369 prompt tokens, when the24022-token complete original cannot fit; the old
reader supplied zero fragments. This authored role-separation case is not broad
long-user-turn compression or generated-answer quality. Models/classifier/NER
are controlled, native SQL/tokenizer/packing remain real.
Deployed38 permanent native controls pass38.60s/8 warnings, with fresh isolated
stores and actual archive job. Six paired actual warm-source reads, then the
same six applied checks, preserve complete outputs and statement counts, all35
saved tables and original trace/profile bytes+mtimes. These repeat the same
sampled cases; no cold corpus precision or throughput/speedup claim.

First authored harness epoch retained: cross-module dataclass type comparison,
wrong ledger field, fixture FK cleanup order and blocked lazy encoder were
corrected without changing the candidate. A broader wrapper's46 passes/24
missing-fixture setup errors remain; final wrapper loads the existing fixture
plugin explicitly. Private evidence: logs/v3-cold-claim-clusters-2026-10-11-r{1,2,3}
and logs/v3-cold-claim-clusters-applied-2026-10-11-r1. Candidate, application and
qualification receipts remain separate immutable epochs.

The new13-path approved frozen-reader profile exports/reuses byte-stably,
plans67 questions without execution and refuses ordinary/old-profile reuse.
Identity:9d9921a7aeb721fea17b21a5e93feaa1838d30e48582847fc131e914c657df55.
Profile SHA:9d87d88ab2bf86a8a1a8305c1056eeb54a222abbf38daba5064ae11c9c3be223.
Private profile: logs/v3-reader-adoption-2026-10-11-r6. Frozen writers are not
replayed or relabeled as current; original experiment progress stays unchanged.
Broader deployed smoke/dynamics1314 pass1174.84s/378 existing warnings; all stores
removed, source/instrument bytes held fixed. Public test import ordering is
cleaned afterward with the full-suite bytes preserved; the same focused38
controls pass39.03s/8 warnings. Import bindings and all non-import AST bodies
remain equal. Final-qualification.json binds exact deployed bytes, both test
epochs, original-table preservation and current profile. No source/instrument
behavior change or unrelated full-suite repetition. No tuning/final launch, new model,
owner closure or push.

## 2026-10-11 — v3 approved final standing-block observer and research capture

Human-approved exact four-file candidate, applied byte-for-byte:
native note-option selection, prompt assembler, final budget loop and shared
memory preparation collect actual rendered recent/slot/bookmark/fold identities.
Recent metadata follows only accepted fitted role messages in final order; slot
tiers preserve exact native eligibility. Bookmark IDs are parallel native-selector
receipts, never inferred from equal text. Callers without receipts remain
unobserved. Fold options collect actual note rows or compatibility root IDs;
the budget loop retains only its final assembly's whole-note/eviction metadata.
System-block character spans and recent message hashes bind receipts to final
messages; metadata stays outside answerer context. Content versions and complete
live/eligible/lifetime denominators are still separate unqualified work.

Eleven opposing native SQL/shared-reader controls pass20.24s with six existing
warnings;56 existing candidate regressions pass2.91s with one existing warning.
Complete native messages, retrieve/skip decisions and token ledgers are equal,
including actual multi-note replacement/eviction and explicit bookmark forwarding.
The first fixture incorrectly expects80 recent tokens to exclude an older clipped
pair; native minimum shares fit both. Preserve that failed attempt and use an
actual40-token boundary with offline native tokenizer and fixed query clock.
No source/model/threshold/query/write policy change or semantic-quality promotion.
Private evidence: logs/v3-prompt-block-artifacts-2026-10-11-r{1,2}.

Deployed11 permanent native controls pass15.23s with four existing warnings;
the converted below-required-budget fixture preserves the native overflow ledger
while checking complete optional-block eviction. Two paired passive current-store
panels on the actual one development conversation preserve complete messages,
ledgers, decisions and SQL. The512-budget panel emits no recent items;4096
emits5. Slots/bookmarks are absent, and the old fold is unreadable under the
new proof policy; those mechanics are covered by authored SQL, not corpus
precision. All35 original tables and source/profile/trace bytes/mtimes remain
unchanged. Native shared embedding uses installed local weights; no model HTTP.
Three failed fixture/startup attempts are retained: assumed conversation count,
and two blocked lazy HuggingFace metadata requests. The final check warms the
same native model/device with local-files-only loading before the strict guard.
Private deployed evidence: logs/v3-prompt-block-artifacts-applied-2026-10-11-r{1,2,3,4}.

The research parity wrapper now forwards parallel native bookmark receipts;
serialization captures final block ledgers under an explicit policy. Native
counting verifies system spans/recent role messages, keeps evidence versus block
rendered versions separate and deduplicates their final-context union within a
question. Static/anonymous items and old traces remain explicitly unmapped.
The13-transition exact frozen-reader profile preserves earlier profiles and the
original251/67 trace, supports67-question no-call planning and refuses ordinary/
old-profile reuse. Profile identity:
feb40243546ab416f72c56e537bc0415200ac56a93a0e6b0eff0e1f8ec42e0b8.
Private profile evidence: logs/v3-reader-adoption-2026-10-11-r5.

The isolated research inventory collector records13 physical artifact tables,
explicit stored-payload revisions and separately hashed non-vector row state.
Passive native catalogs match7805 rows against frozen table counts, repeat
identically and leave35 tables unchanged; one catalog takes0.77s on this store.
This is bounded accounting cost, not long-run throughput. The existing fold has
250 bound sources versus251 now, no missing/changed saved fingerprints,225
original and4 supported parts, and a changed representation proof policy. Its
rejection is expected frozen-writer compatibility, not evidence of lost sources
or a new append-freshness bug. Fresh current-policy writer qualification remains
necessary; do not relax old proofs. Private catalog/freshness evidence:
logs/v3-prompt-block-artifacts-applied-2026-10-11-r4/inventory-qualification.json.

Stable combined79 focused checks pass498.74s/4 existing warnings, including
native chronological writer/read/probe/catalog/report and interrupted quiet
resume. The earlier87-pass/one-failure epoch correctly refused a harness edited
mid-qualification; retained as failed, with TRAPS123. Full combined smoke/dynamics
regressions1276 pass1089.65s/372 existing warnings; disposable stores removed.
Final r4/final-qualification.json binds deployed source/instrument/test/receipt
bytes. This count is a new code epoch, not1239 plus1276 independent behaviors.

Observed live/ever-seen rows and row payload revisions are not true lifetime
write events or all-query eligibility. New parent captures before reads and
after originals; unseen between-capture transitions remain unmeasured. Answer
support/use, natural retention, semantic prerequisites and tuning readiness are
still open. No roadmap owner closure, cloud/long campaign or push.

## 2026-10-11 — v3 remaining retrieved-artifact candidate and writer-control correction

Human-approved two-file orchestrator/timeline metadata candidate, now applied
byte-for-byte: native
warm/cold original/chunk row IDs, canonical composite batch/conversation part
keys, compatibility root IDs and actual rendered graph/claim/name contributors.
Timeline IDs follow surviving transition/token caps. An empty-window notice
remains without a stored artifact. Ordinary text/return contracts, scopes,
scores, trust and writes stay unchanged; chunk SQL additionally selects an
existing primary key, preserving predicates/order/limits/query count.

Fifteen paired authored native SQL controls pass15.97s/50 existing warnings,
including complete shared preparation/prompt/ledger equality and opposing
selected/skipped chunks, indexed/stale/missing parts, quote privacy and timeline
caps. Wider private-candidate regressions82 pass14.51s/95 existing warnings;
one separate existing real-encoder test is deliberately deselected, not credited.
Six read-only retained-development panels (three chunk, three connected-current
graph queries) preserve existing outputs, declared SQL, scoring/tokens and1024-
token packing; all35 baseline tables and source/profile/trace bytes/mtimes stay
unchanged. Native packing uses existing embedding machinery; zero HTTP is not
zero local inference. Batch/cold paths absent in that retained store qualify
only mechanically through authored SQL, not corpus quality. Private candidate
and final receipts: logs/v3-artifact-producers-2026-10-11-r{2,3}.

Preserved failed preparation attempts: malformed fixture fields, unfrozen query
clocks, an excluded cross-conversation fixture and a below-overhead memory
budget. The first retained-store attempt also refuses missing isolation env;
an arbitrary orphan-entity sample then returns no graph output. The final sample
explicitly names connected current anchors without changing retrieval thresholds.
These are instrumentation/sampling corrections, not repairs to production memory.

The wider regression reveals a stale pre-author-review writer expectation.
Both unchanged deployed code and the metadata candidate withhold a proposed
numeric-disagreement relation plus an assistant suggestion as not asserted;
both original role-attributed claims survive. Two real author-review calls on
that same pair confirm this boundary; they are repeated controls, not four
independent precision cases. Replace the stale positive expectation with a
negative and add explicitly asserted positive source statements. Seven deployed
claim/writer/role/link controls pass14.81s with seven existing warnings, using a
controlled independently qualified author-review boundary. Production is unchanged.

The deployed check repeats the same six retained-development panels, preserving
all35 tables and old artifacts; it is not twelve independent precision cases.
Permanent deployed focused checks52 pass17.84s/31 existing warnings. The new
eight-transition frozen-reader profile preserves the earlier seven-transition
profile, producer and source keys, permits67-question no-call planning and
refuses ordinary/old-profile adoption. Current profile identity:
7e39eb1c10d9bd52031b57ea8411f3a07e794666c72962a8ffaf420f1d3341db.
Private applied receipts: logs/v3-artifact-producers-applied-2026-10-11-r1;
new profile: logs/v3-reader-adoption-2026-10-11-r4. Deployed combined smoke/
dynamics regressions1239 pass915.02s/370 existing warnings; disposable stores
removed. The earlier1224 count remains a separate code/qualification epoch.

Standing recent/
slot/bookmark/fold IDs, content versions, live/eligible/lifetime inventories,
semantic retention and other pre-tuning prerequisites remain open. No owner
closure, parameter promotion, cloud answer/judge run, long campaign or push.

## 2026-10-11 — v3 source-exposure counters, artifact IDs and quiet-query clocks

Continued pre-tuning qualification; no new long replay, tuning trial, cloud
answer/judge campaign or final run. The completed251-turn/67-occurrence producer
and its source/answer keys remain unchanged. No roadmap owner closes.

The new native reader bridge validates complete event ordering, source aliases,
question/scorer bindings and final recovery/dump/trace identity entirely offline.
Actual original preflights and read-only diagnostics have separate frequency
channels; inventory before a source excludes that new source. Native evidence
visibility checks the ledger and actual retrieved-context/acknowledgement block.
Copied current-question/history text cannot impersonate retrieved evidence.
Legacy default accounting matches the original actual251/67 trace exactly.
The retained actual local-model parent independently recounts two preflights,
two diagnostic occurrences/four arms with zero replay/model/DB calls; prior
producer bytes/mtimes and35 baseline tables remain intact.
The final current-instrument reader receipt is separately retained in private
logs/v3-native-reader-accounting-2026-10-11-r4; earlier receipt epochs stay intact.

An exact human-approved single production-file patch appends default-empty
`ContextFragment.stored_artifact_ids` and attaches native procedure/claim row
IDs. Six paired native development-store reads (three per mechanism) preserve
SQL, wording, score, token and ordinary/tight-budget outcomes. Equal-wording
rows retain different IDs; replacement/fusion/packing and research serialization
preserve the actual winner's identity. Deployed bytes match the candidate;
separate applied checks repeat those same six controls, not twelve independent
quality observations. No model/lookup/write/trust change. Original35 tables and
trace bytes/mtime remain unchanged. Rendered-text versions are separate from
stored semantic revisions; other producers/live/eligible inventories and answer
use remain unqualified. Private candidate/applied receipts are respectively in
logs/v3-artifact-producer-2026-10-11-r1 and
logs/v3-artifact-producer-applied-2026-10-11-r1.

Optional complete simulated probe clocks use source-event contract v2, preserving
all supplied original source clocks/provenance/ordinals/session semantics.
Delayed probes stay inside their source prefix and run actual due maintenance
before a read-only observation. A native two-source/three-hour interruption
control verifies six due calls, retained completed gap anchors, no repeated
writer, unchanged originals and stable immutable cutoff/completed resume.
One isolated SQL control passes92.43s with two existing warnings; its store is
removed. This qualifies clock/execution mechanics, not natural retention or
half-life selection. Revisited/quiet/correction/cold-crossing quality remains.

Applied focused controls80 pass3.40s; final combined smoke/dynamics1224 pass
952.30s with346 existing warnings; all disposable stores removed. The new
frozen-writer/current-reader profile admits exactly six approved src transitions
plus the research artifact serializer. Seven registered byte transitions,
stable reuse, old-profile/ordinary refusal and67-question no-call planning
preserve all old state; no writer is replayed. Profile identity:
af084e0ecf3536dae42d92d8597794d14c68bfc0e2b86ddcdff114bdd8c37a1b.

Audit correction: the native digest already covers eleven scripts/z1 helpers
beside src. The initial draft's missing-serializer-resume-guard claim was wrong;
spec/architecture/trap propagation was corrected before commit. Explicit helper
header fingerprints disclose existing coverage, not another guard repair.
Other artifact/block IDs, lifetime/live/eligible inventory, complete retention
and independent content/role/tier/gate/judge prerequisites still precede tuning.
No new model, default parameter, data fixture selection or final launch decision.

## 2026-10-11 — v3 native chronological source, writer and probe integration

New research-only full-memory one-history parent: actual successful job
bootstrap anchors, exact due groups before originals, shared native preparation
and exposure, recorded-reply importer/post-flight, read-only question-only
diagnostics and complete store/state/trace event checkpoints. Source roles,
hash, ordinal, supplied clock/provenance and frozen preflight classification
are checked after storage. Scoped logged-caught-exception observation retains
native logs/fallback policy and full active exception chains without locals;
unlogged swallowed exceptions remain unobserved. Maintenance binds version3
instrument identity; original version2 measurements remain historical.

Fourteen distinct authored controls qualify logger restoration/chain capture,
native summary fallback, input/key isolation, actual SQL writer/read/gap ordering,
interrupted store restore, responsive versus structural failure, missing-only
bootstrap resume and completed byte-stable resume. The initial10-control pass
has a failed network-guard teardown: lazy tokenizer metadata attempts trigger
native token estimates. Preserve it; corrected controls load the installed real
tokenizer offline before the strict HTTP guard. A malformed summary fixture
also remains as an attempt; only its input map is corrected.

Actual installed local models process two authored originals, all10 empty-memory
bootstrap jobs and eight diagnostic arm preparations at two cutoffs, preserving
exact source roles/ordinal/dates and completed-resume trace/table bytes. Zero
worker failures/logged exception receipts and no generated historical replies
or cloud answers. Empty bootstrap eligibility and short recent-answerable probes
do not qualify maintenance utility, long-term retention, graph precision or
answer improvement. Private evidence: logs/v3-chronological-parent-2026-10-11-r{1,2}.

Full regression1183 pass854.79s/346 existing warnings; the added bootstrap
control is separately qualified. All35 completed development tables, trace and
six input/producer artifacts remain unchanged; approved source and reader profile
bytes remain equal. Receipt: logs/v3-chronological-parent-2026-10-11-r2/qualification-receipt.json.
Subsequent checkpoint extension pins immutable as-of evaluation stores at each
probe event under bound hashed keys. One actual SQL control restores the earlier
one-source cutoff after later ingestion, verifies all35 tables, rejects a
completed resume on the older live state and restores the final prefix with
trace/evaluation bytes unchanged. Focused1 pass79.39s; final1185 smoke/dynamics
pass935.06s/346 existing warnings. All15 new controls are included in this final
suite. Source/preparation/writer/read callback ASTs are unchanged from the actual
r2 local-model pass; those model outcomes stay immutable and are not regraded.
Separate r3 receipt binds that scope and preservation, without repeating model
experiments. Ordinary recovery still retains current/prior generations; pinned
evaluations survive separately. No production/model/default
change, existing producer rewrite, tuning/final launch or roadmap-owner closure.
The API has no CLI and is not a final/manual execution-ready campaign.

## 2026-10-11 — v3 chronological source and diagnostic event contract

The new research-only source contract binds one complete history and interleaves
recorded originals with reviewed diagnostic occurrences after their exact cutoff.
Original dates/provenance remain distinct from explicitly simulated replacement
clocks; no gaps are invented. Source/key/prefix drift refuses reuse and runtime
projections omit answer/source-review metadata. This adds no deployed code,
model, writer or standalone launch command; full native parent execution remains
unfinished.

Seventeen authored source/order/projection/prefix controls pass. The actual
explicit frozen-reader audit projects251 originals and67 reviewed occurrences,
checking all318 runtime projections. Zero model calls/DB connections, no source
ingestion or prefix execution. The six input/producer artifacts remain byte-and-
mtime stable. All clocks are simulated; this is source identity/planning, not
calendar retention, independent semantic precision or new-writer outcomes.

The first diagnostic uses the old fresh loader, whose all-src preparation seal
correctly refuses approved source changes. Re-ground the spec and use the explicit
registered reader profile, complete producer audit and original full input SHA;
do not bypass preparation or rebuild its artifacts. A second diagnostic guard
incorrectly blocks harmless SQLAlchemy engine construction during native imports;
guard actual Engine.connect instead. Both failed attempts remain retained.
Current source/input/code/projection receipts:
logs/v3-source-event-contract-2026-10-11-r3. Final disposable smoke/dynamics
1170 pass489.07s/346 existing warnings; the test database is removed. Original
35 tables, input artifacts, producer trace and approved retry source remain
unchanged. No validation/final body review, campaign or owner closure.

## 2026-10-11 — v3 summary field fidelity and optional retry preservation

[Source/field/retry review](reviews/2026-10-11-v3-summary-field-and-retry-audit.md)
reads79 current internal supported outputs/236 assertions; six complete source/
output pairs are agent-reviewed, not independent precision. One summary omits a
ranking column, but its0.68 coverage fails the current0.7 reader prerequisite.
Do not infer prompt contamination or answer harm from its NLI receipt alone.
The original35 tables and producer trace remain unchanged.

Unchanged native E4B source checker with its exact model pin rejects the ambiguous
assistant-only statement and classifies seven unambiguous field/value controls.
Both four-case combined-input forms still accept it. Native calls/time are4/
37.18s,3/32.51s and3/31.10s. No extra summary critic is qualified. Complete
sources/native requests/responses/policies/code/decisions:
`logs/v3-summary-qualifiers-2026-10-11-r1/`. These overlapping checks cannot
isolate serialization or establish a general accuracy rate.

One shared-wording candidate and one smaller revision use actual post-flight
parser/NLI/chooser at unchanged model/windows/caps. The first repairs the field
and raises one coverage0.68→0.76 but loses a healthy long-input abstract. The
smaller revision names the field, lowers coverage to0.56 and again loses the
long result. Both are rejected; production wording remains unchanged. Complete
private attempts: `logs/v3-summary-bindings-2026-10-11-r1/`, `r2/`, `r3/`.
An r1 diagnostic callable was shadowed by a result dict: three sender attempts
fail locally before provider calls; the corrected remaining-only run preserves
that attempt. The final revision makes seven actual calls59.18s. No answers,
threshold/cap/policy change or original proof overwrite.

Captured source201 replies finish stop692, then length900 on optional coverage
retry. The existing helper lets that second exception discard the complete first
candidate. A one-file repair keeps the exact first object/coverage only when the
retry raises typed IncompleteCompletion, warning every time with finish/usage/
traceback excluding locals. Existing citation, source currency, NLI, coverage
and separate abstract gates decide eligibility. It adds no call/model/prompt.

Final candidate47 focused checks pass13.92s. Four actual parser/NLI/chooser/
100-token-budget playback panels include unchanged healthy outputs and the
observed incomplete retry. The retained first result in that observed case stays
NLI-unknown and earns no budget admission. An explicit off-default coverage1.0
trigger with a native length packet injected from a different request recovers
a separately NLI-supported47-token abstract versus no admitted baseline fragment.
That is controlled fault recovery, not observed answer gain. Playback makes
zero provider calls/store writes; the two healthy original-wording source paths
had three live replies31.98s. All35 original fingerprints remain equal.

The initial candidate lacks its new logger binding; focused checks catch four
failures before production. Its native healthy pass does not exercise that branch.
An import error and incorrect abstract-support expectation in playback are retained;
final corrected controls keep unknown support unknown. Final candidate/patch and
bound outputs: `logs/v3-summary-retry-2026-10-11-r3/`; earlier attempts stay in
r1/r2 and `logs/v3-summary-retry-native-2026-10-11-r1/`. Maintainer approved the exact final patch; applied bytes match its qualified
candidate. Actual-source focused47 checks pass14.13s and permanent failure/reader
controls25 pass13.23s. A fifth exact transition exports a separate byte-and-mtime-
stable current-reader profile; ordinary and old-profile commands refuse. No-call
planning validates67 pending probes. Final actual-source smoke/dynamics1153 pass
541.23s/346 existing warnings; disposable database removed. Separate applied
receipt: logs/v3-summary-retry-applied-2026-10-11-r1. No validation,
cloud/tuning/final campaign or whole roadmap owner closure.

## 2026-10-11 — v3 grouped chronological checkpoint qualification

The research-only native maintenance adapter versions its identity and adds an
explicit checkpoint_every_groups integer1..32, default1. Every job, cadence,
one-cycle call and semantic observation remains unchanged. Complete batches,
end-of-drain and persistent-outage boundaries publish durable state; interruption
restores the last native store/trace/state prefix before bounded suffix replay.
No production settings, cadence or model changed. The full source-event parent
and chronological semantic quality remain unfinished.

The no-call forecast under a common known initial anchor is4290 native calls/
1440 groups over30 hypothetical quiet days and25740/8640 over180 days. It does
not measure actual runtime, model cost or retention. Fifteen focused controls
pass349.96s/two warnings. Seven new cases exercise40 native calls with two
captures instead of four, actual committed SQL interrupted between grouped
boundaries, missing-only restore with60 unique observations/final fingerprint
parity, forced publication before outage at interval12, cache reuse and invalid/
drifted identity refusal. The single-original fixture leaves seven semantic
jobs without eligible candidates; these are durability, not quality controls.

Full disposable smoke/dynamics1142 pass494.56s/346 warnings. Both databases
removed. Preserved v1 adapter, no-call forecast, full test outputs and hash-bound
qualification receipt: `logs/v3-maintenance-durability-2026-10-11-r1/`.
The frozen development producer, original35 tables and current-reader profile
remain unchanged; no cloud/tuning/final launch or whole roadmap closure.
[Decision and limits](specs/V3_POST_RESEED_REPAIR.md#23n-bounded-durable-maintenance-groups-2026-10-11).

## 2026-10-11 — v3 actual procedural activation and selected content

Read-only inventory of the completed251-turn/67-probe development baseline
resolves all35 current pattern proofs against unchanged original user sources.
Twelve active/23 pending patterns each have one source session. The271 supported
observations are typed observed_request; this is internal currency/type evidence,
not independent semantic precision. Agent diagnosis reads all35 descriptions
and115 distinct complete originals. Saved160 merge comparisons are157 unknown/
three different; similarity/shared sources do not establish equivalence.

The actual full-arm traces contain51 ranked procedural fragments on51/67
occurrences,37 selected on37/67,3899 final tokens. Eight current descriptions
match those historical texts, but stable historical procedural IDs are absent;
retain the first text-to-ID diagnostic and corrected descriptive grouping.
Thirty-five overlapping procedural task labels do not prove habit utility or
that historical assistant advice survived in these behavioral descriptions.
No answers, tuning, threshold/model change or component removal occurred.

[Diagnostic and bounded decision](reviews/2026-10-11-v3-procedural-development-audit.md):
retain current source/activation/equivalence guards and qualify actual required
content, instruction scope and answer/context effects. Private complete packet,
selected text, failed datetime export and corrected source/telemetry receipts:
`logs/v3-procedural-review-2026-10-11-r1/`. All35 original tables are unchanged;
zero model calls/store writes. Independent source/answer quality remains open.

## 2026-10-11 — v3 retained extraction failures and matching decoder candidate

The [bounded contract diagnosis](specs/V3_POST_RESEED_REPAIR.md#21x-matching-extraction-json-contract--retained-failures2026-10-11)
uses all five degraded source turns from the completed development replay and
their immediate healthy successors:20 exact original user/assistant units,
20 native calls159.17s. Actual unchanged extraction/NER/encoder/transport reproduces
five assistant failures:three bare tabs in JSON strings,one delimiter error and
nine missing source_sentence keys in the fifth unit's15 rows. All finish with
normal stop, not length. Original provider bodies were unavailable; these newly
captured complete bodies cannot be substituted for the old outputs. Every DB
transaction is read-only and all35 table fingerprints and trace bytes survive.
Full private inputs/requests/responses/exceptions/code/pins:
`logs/v3-extraction-contract-2026-10-10-r1/`.

A single candidate retains the trained facts-object envelope and nullable
subject/relation/object fields, requires a quoted-source key when requested,
and adds native JSON format under the existing shape switch. Source alignment,
strict completion parsing, source-only evidence, NLI/author checks and all caps/
models remain unchanged. It avoids the earlier mismatched generalist array.
The official [NuExtract structured/type contract](https://huggingface.co/numind/NuExtract3/blob/main/task_instructions_structured.txt)
supports nullable leaves and extractive strings; the official
[Ollama decoder API](https://docs.ollama.com/capabilities/structured-outputs)
supports a format schema. These sources motivate the candidate, not certify it.

Eleven captured native requests change only format:ten assistant units plus the
empty-array control.11/11 complete114.34s. All five healthy controls retain
identical complete fact arrays; the empty control remains empty. Candidate
outputs contain293 proposals/285 matching quotes/eight unresolved quotes; source
matching is neither relation truth nor independent precision. Fourteen portable
factory/template/null/finish/polarity controls pass0.30s. Two actual read-only
extraction/NER/encoder paths then complete29.36s:38 relation proposals,44 retained
source sentences including six source-only rows, no graph/author/NLI write-stage
execution or answer experiment. All35 original table fingerprints remain intact.
These checks overlap inputs and do not sum to independent accuracy observations.

Immutable candidate, code/request identities, complete native packets, healthy
parity, actual-path receipts, tests and exact two-file proposal are retained in
`logs/v3-extraction-contract-2026-10-10-r2/`. The source changes affect
native transport and correct its extractor comment. **Approved and applied
unchanged,2026-10-11.** The shared native template now uses the matching grammar
under the existing default-true shape switch. Applied-source focused64 checks
pass16.22s; final disposable smoke/dynamics1135 pass354.82s/346 warnings.
Two actual read-only extraction/NER/encoder units complete37.96s,
40 relation proposals and46 source sentences, including six source-only rows;
no graph admission or independent precision is measured. All35 original tables
remain unchanged. Applied receipts: `logs/v3-extraction-applied-2026-10-11-r1/`.
Existing candidate/writer/checkpoint/proof/profile artifacts remain sealed.
A new four-transition reader profile exports/reuses unchanged; current no-call
planning sees67 probes, while ordinary and old-profile commands still refuse.
Profile receipts: `logs/v3-reader-adoption-2026-10-11-r1/`. No new model, trust
floor, cap change, validation inspection, tuning, cloud/final launch, push or
whole roadmap closure.

## 2026-10-10 — v3 graph argument consistency after source review

Read-only review of the completed251-turn development store verifies4060 current
source spans,1356 linked edges and1392 internally supported links. Confidence
tiers contain1161 edges at0.35,36 at0.7 and159 at0.9. Four hashed IDs per tier
plus one remaining negation produce13 diagnostic propositions: session source
review8 supported,4 uncertain and1 unsupported. Two share a draft source; this
is neither independent human precision nor a population sample. A definite
high-tier actor reversal survives NLI entailment0.989514 and an author reason
describing the correct source actors. [Findings and limits](reviews/2026-10-10-v3-repaired-development-audit.md).

The approved two-file production repair passes exact subject/relation/object/
polarity from the graph writer to existing E4B, requires typed subject/object/
qualifier agreement in addition to source assertion/support, and binds its
receipt as `author_assertion_arguments_v3`. Missing/malformed outputs stay
unknown; negative agreement withholds the proposed edge while source evidence
remains available. No extra model, NLI threshold/trust-floor change, migration,
old-edge rewrite or baseline reset. [Decision](specs/V3_POST_RESEED_REPAIR.md#21w-exact-graph-arguments--completed-development-source-review2026-10-10).

The first private candidate gets40/42 expected decisions, with no false admission
but an established-story regression and a modal uncertainty. One source-scope
clarification yields42/42 in83.02s. These are31 reused authored controls and11
focused source/argument controls, not independent corpus accuracy.15 candidate
controls pass50.73s/21 warnings, including two actual E4B/SQL writer/readers:
12 proposals,6 admitted and6 withheld, preserved original claims and retry
idempotency. Extraction/encoder/NLI are controlled. The exact approved source
patch then passes an actual production E4B/SQL writer check:3 admitted,3 opposing
actor/polarity proposals withheld,3 source claims retained and no retry call.

Final production regression passes1121 smoke/dynamics controls376.21s/346
warnings, all disposable stores removed. Earlier2failed/1118passed402.61s exposed
old fake relation responses missing required argument flags; only the fixture
was corrected. Three variant checks then pass16.18s. Earlier67 focused controls
pass91.34s/22 warnings; these overlap the final suite. Full native/provider/
fixture/candidate/failure logs remain private in
`logs/v3-argument-review-2026-10-10-r2/`, with the earlier candidate retained inr1.
Unused large Qwen was unloaded with maintainer approval; existing E4B was used.

Read-only preservation again matches all35 complete-table fingerprints and
both original-r4 and completed-development trace hashes.172/175 producer files
remain unchanged; the other three are exactly approved summary/argument changes.
The first graph packet erroneously compared native raw sentence hashes with
JSON identity hashes; corrected native hashing verifies4060/4060, and both
packets/scripts are retained. No old proof is regraded, new writer quality
inferred, validation inspected, cloud request made or whole roadmap owner closed.

## 2026-10-10 — v3 frozen-writer/current-reader adoption

The separate [reader-adoption instrument](specs/V3_POST_RESEED_REPAIR.md#23m-frozen-writercurrent-reader-adoption--completed-state-guard2026-10-10)
accepts only exact approved summary/graph-argument byte transitions while preserving
the original producer and coordinate seals. It reconstructs the old native code
digest from verified originals, binds all final/evaluation recovery/dump/manifest
bytes plus source trace/settings/model identities, and separately seals current
reader/instrument bytes. Ordinary collection still refuses changed writer code;
the explicit profile is revalidated before any prefix restore, even complete
cache reuse. Comparisons require the same reader profile. No old receipts become
new-writer outcomes, and no writer replay or trust/default change occurs.

25 focused controls pass78.48s/2 existing warnings, including native SQL prefix
interruption, missing-only continuation, source preservation, completed-cache
final restore and refusal under both ordinary and adopted profiles. Final
disposable smoke/dynamics1107 pass414.24s/327 existing warnings; stores removed.
One extra comparison control rejects different reader profiles. Earlier focused
1failed/24passed82.08s was a test-root fingerprint default, corrected in the
fixture; an initial wrapper command wrongly supplied another uv executable to a
Python-only wrapper and failed before tests, with its disposable store removed.
Focused checks overlap the broader suite; no new corpus quality score.

Private `logs/v3-reader-adoption-2026-10-10-r1/` retains logs and profile. Actual
no-call export and identical reuse yield profile
`eb644d16ea522ec91f024d1e2aa421362eb05c40a7ec2d73a744214b32763e0d`.
Actual collector planning accepts67 pending probes without model/DB calls.
No coordinate collection, cloud answer/judge, validation inspection, tuning
promotion or final launch occurs. Execution/readiness remains explicitly false.
Later approved changes require their own exact registered transition and new
profile; this summary-only seal remains immutable. Runtime validation now also
repeats resolved settings/model/owned-database checks before prefix restore.
The current three-transition profile is separately exported/reused unchanged in
`logs/v3-reader-adoption-2026-10-10-r2/profile.json`, identity
`b9900e94ce1a1b6a803ac238c15535a240f92943fbf68b5cf5cb80fd3fb0bd48`.
Actual current-profile planning validates67 pending probes without DB/model
calls. Final integrated smoke/dynamics1121 pass376.21s/346 warnings, after the
later approved production repair;39 focused reader controls pass72.94s/2
warnings before that application. No coordinate collection or quality promotion.

## 2026-10-10 — v3 completed repaired development and exact cited-span repair

The maintainer completed the selected251-turn/67-probe tuning replay. Existing
offline audit validates complete counts and every frozen question/source/task/
cutoff key across four preparation arms. Private immutable report/template:
`logs/v3-repaired-dev-audit-2026-10-10-r1/`; original completed bundle remains
`logs/v3-repaired-dev-tuning-2026-10-10-r1/`. Its trace SHA256 is
`80e46f45816586b615d7189e1fc5155b49f1c84dda122248b9bccc4c0bd34327`.
Read-only native counts/fingerprints confirm all35 live tables match the footer.
No working-store restore, proof rewrite or source mutation occurs. The101-turn
validation partition stays uninspected. No cloud answers/judgments or tuning
trial occurred. [Full findings and limits](reviews/2026-10-10-v3-repaired-development-audit.md).

The completed run retains5 degraded writers/12 failed attempts,88 summary
candidates (38 supported/50 unknown),82 abstracts (41 supported/41 unknown),
and226 raw-injection turns. Exact source-reviewed content audit exposes one
required literal generated but lost before full-arm budgeting; no-Codex retains
it, while warm vector retains the source ID but not the value. A verified
disposable as-of clone reconstructs native fusion/bonuses/64-candidate admission:
full's required BM25 text ranks75 and value-bearing vector chunk91, both excluded;
no-Codex admits its required BM25 text at62; warm vector excludes the required
chunk at67 while retaining other chunks of the same source. Full's pool has
only one graph fragment. Actual ranked primary texts agree on63/64 full and
59/64 per comparator; remaining alternative representations were unrecorded.
This isolates admission on this reconstructed case, not global graph harm,
fresh complete-reader parity or answer accuracy. No inference/default change.
All35 clone fingerprints match; inspection leaves them unchanged and the clone
is removed. Private immutable `pool-inspection-r3.json` binds trace/source/code.
The initial ORM-created clone failed physical-column-sensitive fingerprints
before ranking; the corrected clone installs the exact frozen native schema,
never weakens the guard. No source-ID count becomes a semantic or answer grade.

All82 oversized saved summary/abstract assertion checks are reconstructed from
their exact cited window role/hash/offsets. Removing duplicate interval overlap
makes25 fit:23 summary assertions and2 abstracts. A bounded native check uses
the existing DeBERTa model/revision, complete512-token limit and0.95 threshold:
24 supported,1 unknown. Four opposing controls withheld every unsupported
proposal; a separate positive control remains unknown (4/5 expected controls,
not5/5). This is dependent saved-assertion evidence, not independent precision,
whole-summary approval or answer/token improvement. No generation model called.

The maintainer conditionally authorized adoption on evidence. New shared
`summary_support` v2 proofs compose exact cited interval unions, retaining
roles, units, gaps, all bytes and corrections. Complete assertions use one
premise; genuinely oversized unions remain unknown. Known exact supported v1
proofs remain valid under the unchanged model/window/threshold/source contract;
unknown/mutated proofs are not upgraded. Native read-only store review after
the change retains all38 prior supported summaries and41 abstracts. Original-
only notes retain source-cache validity; generated compositions still need the
current snapshot policy and may regenerate. No completed artifact is rewritten.

36 focused controls passed0.17s. Final disposable smoke+dynamics1091 passed
315.49s/327 existing warnings; all disposable stores removed. Ten new controls
cover exact union, correction/order, role/gap/unit separation, inconsistent
spans, missing/duplicate citations, real shared complete-pair boundary and
legacy approval/unknown refusal. Focused tests overlap the broader suite.
Private code/patch/native/log/preservation evidence lives at
`logs/v3-cited-union-repair-2026-10-10-r1/`. Initial private candidate control
1failed/9passed because standalone tests were imported as a package; corrected
10passed0.13s. Its scoring candidate was edited after receipt binding; the
original was recovered byte-identically by hash under `native-qualified/`.
Failed diagnostic role/unique-literal assumptions and guessed missing paths
are retained in SESSION; no model output or source guard was relaxed.

The original r4 and completed development states/seals remain intact. Subsequent
source guards must refuse old execution identities: later read/derived
qualification needs an explicit versioned binding, not a weakened fingerprint
check or a claim that old proof-method-version1 receipts were written by the new verifier. No push,
new model/default/threshold, whole-owner closure, final or validation launch.

## 2026-10-10 — v3 native chronological maintenance and prefix recovery

The [native gap adapter](specs/V3_POST_RESEED_REPAIR.md#23l-chronological-native-maintenance-gap-adapter-2026-10-10)
executes the actual ten core registry functions at exact per-job cadence
boundaries, serially, in a new parent-owned isolated research store. It retains
different anchors/remainders, passes actual `needs_db`/`pass_cycles` arguments,
reuses native semantic/count observations and bounded WorkerRecovery policy,
and checkpoints fully observed time groups with actual Checkpoints/SQL dumps.
Changed profile/trace/state/tables/factories refuse before work; disabled jobs
execute nothing and retain their ledger. Source/condition/model/freeze and the
full original-turn/preflight/exposure/post-flight/probe parent remain unfinished.
This is ideal research cadence, not production idle/lease/tick latency, and is
not adopted by the running selected replay or deployed runtime.

Initial28 focused controls pass198.38s/2 existing import warnings: six new SQL
integration checks plus native checkpoint/recovery controls. They compare actual
interrupted committed SQL followed by native dump restore/missing-only resume
against uninterrupted table fingerprints; completed groups do not repeat.
The fixture uses hourly test cadences and one private old source to keep seven
semantic jobs ineligible. Twelve groups call120 native jobs; actual cold movement,
graph retention with confidence/validity unchanged and stale-procedure retirement
are positive effects. No HTTP model request occurs; this is no semantic quality
qualification, ordinary full-corpus schedule profile or answer experiment.

Two further actual observer/checkpoint-failure controls and complete derived
outage receipts were added after that initial focused pass. Final disposable
smoke+dynamics suite1081 passed331.66s,327 existing warnings, including all eight
new integration controls. Complete private journals preserve uncaught job,
observer, checkpoint and derived-pause errors. Three transport failures save
the third group's state before the native pause; those three attempts and one
derived pause are distinct receipts, not four model failures. Observer/storage
failure retains the previous pointer; actual restore recovers the prior tables.
An interrupted suffix remains separately archived. The same recovery policy
propagates authentication/storage/structural faults. No failed semantic output
is upgraded to a successful measurement. Job-boundary model identity is unknown,
not inferred from a GPU lane; request/provider and downloaded model pins remain
the parent's responsibility. Internally swallowed errors are still unobserved.

Private logs/qualification receipt: `logs/v3-chronological-instrument-2026-10-10/`.
Focused and broad controls overlap and cannot be summed as independent cases.
All disposable databases removed. Two inaccurate/no-op documentation anchors
refused atomically; corrected after reading exact sections, no guard relaxed.
All175 active producer fingerprints remained unchanged; the latest inspected
manual replay had234/251 durable turns and66/67 probes. No current producer
restore/source/settings/model change, native model/cloud experiment, push,
parent roadmap closure, tuning promotion or final launch occurred. Continue
completed-producer writer/content/maintenance qualification and final parent
integration; this adapter does not complete those acceptance scopes.

## 2026-10-10 — v3 chronological retention preparation and native controls

The [retention decision](specs/V3_POST_RESEED_REPAIR.md#23k-retention-targets-exposure-amounts-and-chronological-gaps-2026-10-10)
adds four omitted exposure/cap/ranking fields to conditional tuning. A new
immutable ledger revision records173 fields:13 planned read-grid,29 conditional,
130 held and1 retired; original ledger/read-grid seals are retained. These are
parameter dispositions, not roadmap item counts or executed trials.
`lifecycle_plan.py` binds safe actual policy/registry/cadence consumers and emits
three-job chronological events plus half-life/threshold/exposure/cap sensitivity
preparation. An explicitly simulated30-day no-call interval emits1440 events;
current endpoint numeric dispatch uses96 of480 cycles, omitting384 per worker.
Identical exports resume byte-stably. No target value/default is promoted.

20 focused controls pass11.32s with2 existing import warnings. In disposable
Postgres, actual native episodic/graph workers and current replay dispatcher
compare a ten-day interval: capped endpoint, larger endpoint and chronological
cadence. Old/new/accessed/creative/protected sources and graph truth are checked.
An old0.08 source stays warm at0.058807 under the cap but moves cold at0.049937
under chronology, versus0.047899 under the larger endpoint batch. A one-day-old
source at start ages four eligible days chronologically, versus six/ten in the
endpoint arms. Cold transfer stops warm aging at first crossing. All original
IDs/bodies/source receipts/clocks survive, graph confidence/validity remains
fixed, and actual duplicate/zero-increment/master-off/cap-ranking controls pass.
The dispatcher records96 cycles and stamps the endpoint; its next interval sees
one cycle rather than the omitted backlog. Procedural absolute-age behavior is
kept distinct; this dispatcher fixture has no procedural population.

Final disposable smoke plus existing dynamics invariants:1073 passed129.32s,
327 existing warnings; nested/outer databases removed. Focused controls overlap
this suite and do not measure empirical memory quality. Initial1failed/14passed/
5errors9.13s exposed a missing test-output parent and required fixture idempotency
keys. After those fixes,1failed/19passed11.55s disproved the test's assumption
that cold scores continue aging; first-transition assertions replaced it. The
intermediate20-pass11.18s run preceded the actual dispatcher addition. Failed
and final logs/native receipts remain private under
`logs/v3-retention-instrument-2026-10-10/`, plus the initial
`logs/v3-retention-focused.log`. Documentation patches with inaccurate/no-op
anchors refused atomically; no source guard was relaxed.

All175 running-producer fingerprints and original r4 trace hash remain unchanged.
The manual replay was observed at184/251 durable turns,64/67 probes without a
complete receipt; it was not interrupted. No production/settings/model change,
cloud/local model experiment, push, parent closure or final-run launch occurred.
Full chronological ten-job/source-event/recovery integration, independent source
quality and actual retention/answer tuning remain unfinished; preparation is not
their qualification. Current architecture/archive-filter descriptions corrected
against source, without modifying the frozen v2 report.

## 2026-10-10 — v3 complete tuning cloud-fault integration

The tuning-answer bridge now wraps its actual SDK adapter call with the complete
private fault observer inside the native recovery boundary. Frozen session/probe,
exact input, source clock/cutoff, coordinate/arm/model/profile/window and durable
hashed attempt reservation are matched before requests. Per-arm journals verify
before SDK construction even with complete answer caches; modified chains refuse
reuse. The helper's code is bound in the answer plan. Successful original answers
and native retry/pause policy remain unchanged; final writer/judge/internal caught-
error hooks are still separate work.

25 focused controls pass3.99s without native provider calls. Actual controlled SDK
interrupt/quota/two-exhausted faults retain full stacks/context and saved successes;
corrupt journal refuses before client load. Native environment loading happens
after observer construction, so redaction now refreshes secret values at record
time. A controlled unlabelled late-loaded key is redacted in the full sidecar.
This does not rewrite old native logs. Final disposable smoke/background suite
1051 passed124.79s with327 existing warnings; databases removed. The earlier1050
pass138.19s preceded that last fix, and is not the final qualification. These are
overlapping recovery/accounting controls, not semantic memory/cloud quality.

An initial1failed/23passed control misplaced the previous resume assertions into
the new test; the assertions were restored to their own function, no guard relaxed.
Private failed/final logs remain under
`logs/v3-read-coordinate-instrument-2026-10-10/`. The original/running writer,
model roles, settings and source evidence remain unchanged. No long/paid campaign,
qualified tuning result, parent roadmap closure or push was performed.

## 2026-10-10 — v3 reader/fault/automation/tuning observation audit

The [current audit](reviews/2026-10-10-v3-observation-and-tuning-audit.md)
traces actual final eviction, stored original/source aliases, automatic jobs and
human-review proposals. `report_reader_usage.py` adds per-arm sampled source
frequencies/zero observed reads, selected-text visibility and separate graph
lineage/fragment-version frequencies. Exact derived/recent/slot inventories,
eligibility and semantic answer use remain unobserved; this is a partial counter.
`FaultRecorder` captures complete sanitized chain/group/stack/context and safe
provider metadata in a private durable hash chain around the existing recovery
policy. Final dispatcher/provider/internal-catch integration remains required;
the running producer and old truncated errors are not modified or reconstructed.

The actual no-call immutable ledger export and identical rerun retain173 field
dispositions:13 read-grid,25 conditional with no guessed trial ranges,134 held
and1 retired. The30 coordinates include baseline. Sixteen fixed maintenance
profile controls are recorded separately from the old prefix inventory. Source
verification/completion/privacy/model guards remain fixed. Automatic core jobs
stay enabled with pending review proposals preserved; direct reflection
`pending_items` append is a distinct qualification branch if that slot is seeded.
Three stale document/clustering lane labels are corrected to actual GPU lanes.

28 focused controls pass34.31s with2 existing warnings. Actual native SQL replay
output feeds the reader counter; long chained two-attempt faults feed actual
WorkerRecovery with complete private receipts, preserving native degradation and
structural-fault propagation. Other controls refuse changed denominators/cutoffs,
cache/profile/ledger corruption, partial journal tails and unrecognized metadata.
Final disposable smoke/background regression1049 passed122.35s with327 existing
warnings; both disposable databases removed. Counts overlap preceding checks.
These qualify accounting/recovery, not semantic memory quality or automation.

Private logs/ledger/receipt remain under
`logs/v3-read-coordinate-instrument-2026-10-10/`. All175 producer-bound file
fingerprints and original r4 trace SHA were independently recomputed unchanged.
The maintainer's latest inspected durable checkpoint was163/251 with55/67 probes;
no stop, source/default change, new model or native cloud call was made by this
pass. Missing final capture and source/judge/quality/freeze gates stay open; no
parent roadmap closure or push follows from these observer controls.

## 2026-10-10 — v3 diagnostic tuning cloud-answer recovery

`run_tuning_answers.py` prepares one complete same-producer baseline and at most
two explicit survivors from one read stage. It reuses the existing Luna SDK/native
answer loop, exact final inputs, atomic attempt/cache receipts, bounded isolated
faults and persistent-outage pauses. Scorer references remain outside answering
requests. Coordinate-specific session identifiers and complete cached-body/source/
task checks prevent cross-coordinate or changed-input reuse. Separate immutable
coordinate/arm grading inputs preserve raw answer-cache bytes and retain the
existing independent grader's shared absolute-task cache behavior.

40 focused controls pass1.74s, including seven new bridge controls and existing
answer-resume/completed-cache checks. They exercise the real provider adapter and
native answer runner with a fake SDK client: no-call planning, exact messages,
16 distinct request/session identities, interrupted/exhausted/quota recovery,
immutable complete-cache reuse, altered-source/body refusal and independent
grader input compatibility. No native cloud response or judge was requested.
The initial broader1033 pass preceded the derived grading-tag addition; final
disposable smoke/background regression1033 passed122.56s with327 existing
warnings after that integration. Counts overlap; they are accounting/recovery
qualification, not memory-quality evidence. Private logs remain under
`logs/v3-read-coordinate-instrument-2026-10-10/`.

Writer-bound code/settings/model defaults and original r4 evidence are unchanged.
The maintainer's replay remains separate. Current writer/content qualification,
independent judge qualification, tuning promotion and final-run gates stay open.
No whole roadmap owner is closed and no push is performed by this instrument.

## 2026-10-10 — v3 matched local coordinate reports

`compare_tuning_contexts.py` validates complete per-question cache bodies,
aggregate equality and the common producer/code/settings/seal/source/task/control
roster before reporting local token/input/gate/source deltas. Precise rank
diagnostics use only reviewed eligible lookups. Optional source-unit packets
bind the original trace and exact role/hash/offset alternatives through the
existing evidence-content auditor. A shared packet cannot transfer content-bound
semantic grades to a changed candidate. Missing labels remain unmeasured;
literal retention, source IDs and local deltas never earn answer quality.

23 focused controls pass42.72s with2 existing warnings. Opposing fixtures preserve
the same selected source while removing its required value, retain the value in
a negation without a positive grade, exclude procedural tasks from precise ranks,
and refuse body/metadata/producer/aggregate/source-review corruption. Identical
derived reports are byte-stable. The native SQL collector control now feeds its
actual output through the reporter's unit/aggregate loader; its encoder/classifier
remain controlled. This is reporting/accounting qualification, not a new native
memory-quality or model benchmark.

Final disposable smoke/background suite:1026 passed109.49s with327 existing
warnings; nested and outer databases removed. These overlap earlier controls.
The first integration1failed/22passed lacked the direct fixture's planning header;
the fixture now supplies the receipt, with no relaxed guard. Failed/final logs
remain in `logs/v3-read-coordinate-instrument-2026-10-10/`.

The maintainer's251-turn repaired development replay was observed active;
read-only checkpoint inspection found10 durable turns and no saved questions
before the first reviewed cutoff64. It was not interrupted or changed. Writer
and installed-model/content/lifecycle qualification needs its actual output.
No long/cloud campaign or tuning promotion was performed by this report pass.
Current model roles, defaults, original r4 evidence and parent roadmap counts
remain unchanged; full cloud tuning and final-run gates stay open.

## 2026-10-10 — v3 local read-coordinate recovery qualification

The new `experiments/v3_repair/run_tuning_contexts.py` implements local prompt
collection for one sealed coordinate. Complete development trace/key/policy/code/
settings guards precede model load. Producer-bound final/evaluation receipts,
exact native dump/table restores, read-only observers, four-arm shared
preparation and explicit final-input caps are reused. Atomic per-question units
bind their complete saved bodies; unchanged reruns complete only missing work.
Final producer restoration is required even after all questions are cached.
Neither a failed restoration nor changed cached content can report success.

34 focused controls pass65.46s with2 existing warnings. The native PostgreSQL
control uses three synthetic observations over two historical states, controlled
encoder/classifier output and actual shared prompt preparation. It interrupts
after one durable unit, resumes without repeating it, keeps the scorer-only
value outside every answering input, propagates the4k cap to all four arms and
restores every table fingerprint. Complete-cache reuse loads no model; altered
writer receipt and simulated final-restore failure have opposing refusals.
This qualifies recovery/accounting, not real model precision or answer gains.

Final disposable smoke/background validation:1013 passed108.90s with327 existing
warnings; both the nested snapshot database and outer test database are removed.
The counts overlap the focused checks and earlier controls. An initial test
collection failure came from treating the un-packaged tests tree as a package;
the preexisting empty replay fixture now lives in smoke conftest. A subsequent
1failed/33passed run omitted the required synthetic-row idempotency key. These
fixture errors were corrected without relaxing production or snapshot guards.

Private logs/receipt: `logs/v3-read-coordinate-instrument-2026-10-10/`.
The recorded producer code fingerprints and original r4 trace hash remain
unchanged; no long replay/cloud call was launched by this instrument pass. The
offline manual-command check still plans251 complete-history turns/67 reviewed
question occurrences at12 cutoffs. Validation101/6 remains reserved; B/C stays
out of new tuning. Formal roadmap counts remain93 checked/67 open. The interim
7/7/4 operational grouping is withdrawn, not18 roadmap owners; use the existing
exclusive29 partition7 prerequisite/16 development-tuning/4 final/2 conditional.
Actual repaired writer/content/lifecycle qualification, downloaded model/runtime
freeze, cloud comparisons, independent grades and promotion remain pending.
No parent closure, new default/resident model or final-run readiness is inferred.

## 2026-10-10 — v3 selected development replay and real cap consumers

The [named-policy audit](reviews/2026-10-10-v3-policy-consumers.md) reconciles
the twelve old drift clusters: bookmarks already use verified representation,
Codex already uses the namespaced job key and cluster filtering has seven
shared consumers.60 focused controls pass14.79s; structural/controlled checks
do not establish memory quality. Keyword/referential semantics and broader
live tuning effects remain open. No parent roadmap box closes.

The new selected development adapter reuses the existing sequential production
preparation/original writer/post-flight/schedule/checkpoint engine. It plans251
tuning turns/67 reviewed questions, keeping validation101/6 independently locked
until qualified tuning/freeze. Original replies are supplied; no cloud answers
or grades are generated. Offline task/source diagnostics and pending content
review are separate from the answering input. Source-ID hits cannot become
supported-content or memory-use grades. The bounded tuning seal contains30
read-side coordinates with unmeasured live outcomes; its full executor remains.

Actual short SQL recovery preserves source roles/rows, ten registered controlled
periodic callbacks, one write per turn and unchanged completed trace bytes.
The small-cap control loses its exact value from final input while keeping the
original. This is a recorded controlled loss, not semantic failure-rate evidence.
The proposed cap initially changed allocation only: actual memory budget1949,
larger routed final window. Explicit research caps now reach both preamble and
final ledger, retain output reserve/margin and refuse infeasible windows.
Uncapped behavior/defaults remain unchanged; no production-budget defect claimed.

Final validation:1000 disposable smoke/background controls pass66.40s with327
existing warnings;38 focused cap/recovery/content controls pass25.08s. These
overlap and control models/extractor decisions/job callbacks; they are not1000
memory-quality measurements. Earlier broad1failed/987passed exposed preexisting
fixture residue; the fresh replay test now owns a nested disposable DB and
removes it even on failure. Later failed assertions confused memory allowance
with total cap and expected a clipped fact to survive; they were corrected to
the actual accounting contract without raising a budget or hiding the loss.
An initial short-test import loaded the shared encoder before its controlled
seam; the seam now precedes that import. No background/cloud completion was
performed by this implementation pass. Both test databases are removed.

Private development plan logs/v3-repaired-dev-tuning-2026-10-10-r1 has identity
3ff2593d56eadb975929151d86366296a505d31e41db48ffbbeeccd85e0669a5.
The30-coordinate seal is logs/v3-bounded-tuning-plan-2026-10-10-r1, identity
aaa6e1fe4de4461c5fe8cabe1df788983add891802a24b7a0dcc06e99c8b60e2.
Actual identical CLI/function resumes preserve all three JSON bundles, including
the eight input-plan products. Original r4 trace hash remains unchanged. Logs
and resume receipt live in logs/v3-development-instrument-audit-2026-10-10/.
The maintainer manually launches the real development refresh; no new long run,
validation disclosure, tuning result, final launch or push occurred here.

## 2026-10-10 — v3 historical claims, reviewed metric consumers and model identity

Three prerequisite audits continue the existing post-reseed plan, without a
new model tournament, long replay, grading API call or working-store mutation.
The [16-entry historical register](reviews/2026-10-10-v3-historical-finding-register.md)
binds the complete original08-11→08-24 window and verifies all12 artifact hashes
in the immutable r4 campaign report. Later suspensions/withdrawals supersede
surviving headlines: the direction-rule null used a reversal-blind judge; detector
rates used simulated anchors; the small NuExtract pre-write pilot is not current
precision. Independent current tier/role truth and answer benefit remain pending.

Actual r4 recount confirms117 occurrences per arm and113/114/113/116 successful
answers (full/no-Codex/warm-vector/recent), with4/3/4/1 errors. Admitted full
prompts select2062 episodic,201 Codex and2 batch-summary fragments,0 procedures/
cold. Raw259-probe replay instead selects3 procedural and15 batch-summary
fragments; historical-turn preparation selects24 procedures. These populations
must not be pooled to declare a component dead. Same-full-answer disagreement
36/111 includes two before controls; the older-source cohort has36/109 with
grades in all three contrasts. Both remain unqualified old-rubric diagnostics.

The [taxonomy consumer audit](reviews/2026-10-10-v3-task-metric-consumers.md)
finds generated origin/target types differ from reviewed semantic intent. New
independent grading gave labels to the judge but dropped them and repeat phase
from the report. A shared scorer-only metric contract now reaches prepared keys
and own-arm absolute reports, retaining overlapping tasks, exclusive scope,
older/before/unknown-age, uncertain/unavailable grades and dependent families.
Only5 tuning/2 validation of73 development occurrences qualify for precise
single-source rank diagnostics; the other tasks remain for separate qualified
content/answer outcomes. Actual offline four-arm planning has454 unique pending
grade tasks from456 successful occurrences; each arm retains115 older-source
records and2 before controls,0 unknown-age,9 rank-eligible. No new grade is made.

The [model consumer audit](reviews/2026-10-10-v3-background-model-consumers.md)
queries the actual factory as E4B and traces the extractor/general-model split
and ten periodic registrations. It is a code map, not dynamic coverage of every
semantic branch. Actual earlier preparation accepted changed background/extractor
pins while retaining the same seal. Preparation now binds a safe declared-model
allow-list (including NLI revision and classifier/schema paths), excluding
credentials. Each actual changed pin/revision refuses reuse before any write.
Declared identities do not qualify downloaded bytes, runtime capacity or quality.
The research pair stays E4B/NuExtract; broader unpinned semantics remain open.

Current private offline plan is logs/v3-offline-input-plan-2026-10-10-r4,
identity d35eff7d087ddd6668ddf1858a4034118910509ddbd24c57334fd68fdd281e67.
All eight JSON products survive unchanged resume and each changed-model refusal.
Earlier r1/r2/r3 preparations and original r4 corpus/answers/judges are preserved;
both replay/score readiness flags stay false. Private historical-section/hash
receipt is in logs/v3-historical-claims-audit-2026-10-10/; taxonomy/model/plan/
refusal/test receipts are in logs/v3-taxonomy-consumer-audit-2026-10-10/.

61 focused task/preparation/SDK controls pass2.16s; after the model-identity fix,
68 focused controls pass2.10s. Final disposable smoke/background rails976/976
pass60.93s with327 existing warnings; database removed. The earlier965 smoke
pass52.37s predates the final model-identity addition and is not its final check.
These counts overlap; controlled provider responses do not qualify Muse or memory
answer quality. First read-only grading invocation lacked an explicit profile
and correctly refused before calls; the explicit Muse planning invocation passes.
No src/default/model change, parent checkmark, tuning promotion, final launch or
publication occurs. Counts remain160/93 checked/67 open. SESSION remains intact.

## 2026-10-10 — v3 remaining-owner readiness audit

The current roadmap/spec recheck matches all29 dependency-sensitive owners to
their still-open parent entries. Formal count160/93 checked/67 open is unchanged:
29 evidence-dependent owners,35 later/product/research entries and3 experiment
gates. The exclusive next-work grouping is7 prerequisite audits/scoring/state/
instruments,16 repaired development/tuning qualifications,4 frozen contribution
comparisons and2 conditional/after-baseline decisions. These are next evidence
stages, not29 independent fixes or promised parent closures. Broader original
NER/model/default/product scopes remain visible.

All23 prerequisite/development owners need relevant evidence or explicit bounded
dispositions before final launch. Final-comparison outcomes wait for frozen
B/C semi-LSREP and oracle, but their truth/clock/baseline/ablation/judge/recovery
instruments must be ready first. The eleven repair dispositions and offline
input preparation do not pass these gates. The35 later items remain outside this
repair pass; new final failures cannot be counted before results exist.

Private machine-checked receipt: logs/v3-pre-tuning-readiness-2026-10-10/
readiness-map-r2.json (earlier readiness-map.json retained), binding current
roadmap/spec hashes,29 unique owner IDs and the
7/16/4/2 counts. Every mapped parent remains unchecked; no claim was retired or
promoted solely from the package audit. No DB/model/API/long run for this audit.
The [current item ledger](specs/V3_POST_RESEED_REPAIR.md#52-remaining-work-by-next-evidence-stage--rechecked2026-10-10)
and roadmap entry notes own the remaining order.

## 2026-10-10 — v3 fusion-diversity consumer reachability

The already documented unread `retrieval_leg_guarantee_enabled` is reproduced
through the actual budget method: true/false both select one episodic plus one
Codex fragment under the same100-token cap. Guarding only Phase1 would also
leave the equivalent first round of Phase2's family fairness. The existing flag
now controls the whole fusion-fallback diversity strategy. False fills by
descending fused score through unchanged representation/source-redundancy/
session/cap guards; true retains the existing behavior. Successful reranking
retains its own relevance order with either flag. Effective selection mode is
reported beside the existing leg-share/token receipt.

The repaired opposing control keeps100 tokens in each mode but changes the
false selection to two episodic candidates. This is reachability, not evidence
for disabling diversity or improving answers. A corpus where all reranking
succeeds can legitimately leave this fallback strategy unexercised. Default
true, source truth policy and model roster are unchanged.

Ten new helper/main/wide caller controls are included in55/55 focused controls
(7.28s,two existing warnings). Source-fetch/scorer boundaries are controlled;
real fusion, deduplication, caller routing and admission/budget logic participate.
Successful-rerank order, oversize alternatives, source deduplication and admitted
conversation caps are preserved. No SQL visibility/model semantics is credited
to those controlled source-fetch tests. Complete disposable smoke/background
rails944/944 pass45.87s with327 existing warnings; cloud-adapter rails18/18
pass0.21s with controlled provider responses. These overlap the55 focused
controls and do not establish memory quality. A first broad test invocation
used nonexistent test filenames and ran zero tests; its failed log is retained,
then the paths were corrected from the file inventory. No fallback to the normal
database occurred; both disposable databases were removed.

Private baseline/repaired JSON and focused/smoke/background/cloud logs live in
logs/v3-pre-tuning-readiness-2026-10-10/. A fresh offline input plan is
logs/v3-offline-input-plan-2026-10-10-r1, identity
4839672fc6d7d2af2d835c7d4b1a102fb44e9aaed0331bf6be4f679d382646a4.
Its173 static candidates now have only the deliberately retired procedural
threshold without a reader; static verdicts remain unmeasured. The earlier
Oct09 plan and immutable r4 remain unchanged. New writer identity requires fresh
development state; no old-manifest override or new long/cloud campaign.

## 2026-10-09 — v3 offline B/C input and tuning preparation

The current semi-LSREP fixture decision selects both original paper histories
B and C, separately, with the same complete condition roster. This is a v3
longitudinal replication, not a fresh independent-user test or a comparison
against published v2 scores. Both are reserved from new tuning. The new offline
planner makes no DB/embedding/model/API/replay call and leaves r4 unchanged.

Two other development histories supply352 original recorded pairs and73 valid
through-cutoff keys. Complete-history grouping reserves6 keys for validation
and67 for tuning before new outputs; no declared family IDs exist in these
selected reviews. Earlier development exposure and the thin two-history reserve
prohibit an untouched-population claim. Original reviews retain73 invalid and31
uncertain dispositions. B/C supply1444 original pairs (1119/325) and792 legacy
occurrences: B91 families/638 observations/20 historical cutoffs, C37/154/10.
All128 legacy families still need the improved source/correction/repeat review.
No reviewed gold turn or later-cutoff answer is invented from historical scores.

Historical curation matches1118 of B's1119 selected pairs, with one disagreement
and81 rows beyond the paper endpoint excluded; C's archived prefixes match248
of325 pairs, leaving77 unproven by those files. Both original/archive artifacts
remain unchanged. Selected source identity/counts are verified; full historical
byte identity is not. Constructed source clocks retain their provenance and do
not substitute for the future declared lifecycle/aging schedule.

The oracle-only release binds500 official keys,468 strings and32 integers,
with original question/session/source/date/role identities. No full-S file is
included. Official keys do not qualify the new replay adapter or judge. The
static inventory records173 relevant setting candidates, all live verdicts
unmeasured. Two existing inert declarations have no static reader; this is not
new evidence of benefit, a tuning result, or permission to revive a retired knob.

The private r3 bundle is `logs/v3-offline-input-plan-2026-10-09-r3`; its manifest
identity is564cfed7ea573989601f299f1aa34549f3239b50af22e8b78f37f2a32bdd3909,
binding12 input artifacts,119 code files and all eight product hashes. A real
identical CLI rerun preserves all eight JSON files byte-for-byte; the separate
resume-hash receipt and logs stay private. An earlier r1 plan is retained;
r2 stopped before products because its string-only validator rejected an
official integer answer. The corrected validator preserves numeric JSON keys.
The first static scanner also missed Settings parameters; corrected before the
qualified r3 inventory. Static read sites still are not live-effect verdicts.

Focused preparation controls14/14 pass0.13s, including interrupted pre-seal
recovery, unchanged resume, corrupt/code/source-review drift refusal, separate
scorer lanes, original-clock/endpoint coverage and official integer keys.
Opposing budget/gate controls reach real pure production decision helpers, not
DB/HTTP/model execution. Combined disposable smoke/background/cloud-provider
rails952/952 pass47.21s with327 existing warnings; these overlap the focused
checks and do not establish memory quality. The full log is
logs/v3-input-preparation-complete-rails-2026-10-09.log.
Prescribed precommit disposable smoke927/927 pass46.86s with the same327
existing warnings; this is an overlapping rail run, not additional independent
quality evidence. Its log is logs/v3-input-preparation-smoke-2026-10-09.log.

The planner leaves `replay_ready`/`score_ready` false. Fresh repaired development
state, live consumer deltas, bounded tuning, final source labels/time schedule,
condition runner, call/cost table and short full-cycle recovery controls remain.
The maintainer manually launches long/cloud experiments after readiness; the
old r4 command is not their tuning/final launcher. See
[the preparation guide](../experiments/v3_repair/README.md).

## 2026-10-09 — v3 source-proof original-copy invariance

A controlled actual proof/parser baseline accepts an exact quote; changing only
case/whitespace returns unknown before any NLI call. Same source/value/frames,
not a semantic contradiction. The guards now reuse Codex's existing unique
original-span aligner; exact matches retain priority, copying restores source
bytes, and each alignment warns without text. Original records, model values,
NLI premises/claims, CPU backend, four checks, threshold and bounds are unchanged.
Paraphrases, punctuation/negation edits and distinct ambiguous spellings remain
unknown. This is a core source-access repair, not a lowercased memory store.

Focused disposable parser/proof/route/extraction/SQL-final-rescue controls70/70
pass15.21s with47 existing warnings. Eleven new cases include older-source
rescue after the40-turn window; actual ranking/classifier/LLM output is controlled
there, while real SQL/retrieval/final packing and proof guards participate.
Actual pinned float32 CPU NLI/proof5/5 controls accept original/case/space-copy
sources and withhold explicit negation/hypothetical claims. Frames/provider fills
are controlled; this is neither E4B generation reliability nor population recall.
All four original/leading-context typed/direct pairs retain original bytes.
Final combined disposable smoke/background/cloud-provider rails938/938 pass
53.48s with327 existing warnings. These overlap the70 focused cases; the extra
SQL-path warnings are existing legacy Query.get calls, not new failure types.

Private baseline source-quote-copy-baseline.log, focused source-quote-focused.log
and actual source_quote_actual_nli.py/.json/.log live under
logs/v3-repair-p5-2026-10-09/. Actual script/source/policy hashes are embedded in
run metadata. No cloud/new LLM call, working-store change or r4 rewrite.
Broader source intent/contextual/multi-source utility remains unqualified; the
previous fixed13 guard panel's two misses were framing/uncertainty, not this
copy contract, and are not claimed repaired.

## 2026-10-09 — v3 bounded resource and periodic cold-read profile

Two completed, deliberately bounded local controls use the deployed six-model
set: shared Qwen0.6 encoder/head/MicroNER, pinned Qwen0.6 reranker/DeBERTa NLI,
NuNER_Zero, gemma4:e4b and NuExtract3Q8_0. E4B is initially resident/warm;
both Ollama models remain resident at32768 context during the measured work.
No cloud model or local answering model, working-store write or r4 rewrite.

| completed control | coverage | wall time | sampled global GPU peak | minimum system RAM available |
|---|---|---|---|---|
| component envelope v2 |12 local stages, including native source proof and one serial/overlap pair |44.928s |15,817MiB /15.45GiB |40,284,221,440B /37.52GiB |
| integrated envelope v5 |real shared final preparation,10 actual synchronous periodic jobs, cold read |54.365s |16,837MiB /16.44GiB |41,071,611,904B /38.25GiB |

GPU polling every0.2s plus subprocess cost yields sampled lower bounds; physical
card24463MiB and policy ceiling23.5GiB. Own allocator v2 allocated/reserved
4,748,665,856/4,760,535,040B; v5 4,269,325,312/4,341,104,640B. These are exact
process allocator counters, not whole GPU accounting. CPU head663,067 parameters;
encoderCUDA, background NLI returnsCPU, request proofCPU. E4B/NuExtract API
size_vram3,441,489,344/5,366,758,767B is not the global footprint. V5 measured
descendant RSS includes two llama-server children (peaks7.64/4.58GiB) and Python
(7.42GiB); shared/mapped pages mean these must not be added as physical RAM.

V2 source proof9.0197s and first NuNER load6.3693s dominate tiny warm calls.
First/later reranking1.4107/0.3776s, NLI1.6032/0.3737s. Serial1.4581s versus
overlap1.1094s is one dependent pair, not a throughput estimate or permission
for unrestricted concurrency. Keep the existing model set, serial maintenance
GPU lane, owned idle drain and CPU-between-call policy. Worst-case interactive,
long-input, local-answerer and heat/throughput behavior remain unqualified.

V5 directly inserts42 synthetic original-role turns with real embeddings and
controlled50-day timestamps; one old source starts archived at0.001 strength.
Actual classifier/B2, conversation pressure/budget, request NER, reranker and
source proof participate in shared preparation. Read-strengthening is disabled
only for this diagnostic. B2 remains negative and source-need rescues one complete
source before/after episodic decay moves it cold. Both final prompts retain the
required value, fit1944 tokens and select that source. All42 original hashes
are preserved. Before/after preparation17.8303/10.2020s includes local proof;
this is not an interactive throughput estimate.

All10 production registry/cadence periodic jobs return complete in3.6907s total.
Reflection creates2 pending review proposals; cluster assignment processes and
assigns25 rows, creates1 cluster and accepts2 labels from20 source occurrences.
Episodic decay makes the real cold transition. Other branches are explicitly
inert: no graph/procedure candidates, no reconciliation decision or enrichment
candidate, no compaction snapshot, conversation note below window, no batch
note. Cluster merge precedes assignment and has no candidates. Completion is
calling/state-conservation evidence, not semantic coverage or natural retention.
Separate actual graph/procedure/fold/enrichment controls remain their evidence.
No HTTP/route/stream, original post-flight ingestion, async runtime dispatch or
cloud answer is exercised by this fixture.

Private scripts/JSON/logs: logs/v3-repair-p5-2026-10-09/resource-profile-v2.*
and resource-profile-v5.*. Script SHA256 respectively
618766b51cea408884c2c00cf0c959f0d68c1b42d8094bbf25c7b9ccace06646 and
4fc8c3739adc4385c38ea0ccfda5e268a79964b2f88141a7304b41d094f859f0.
Failed v1 scratch-name collision, v3 ambiguous generic/history-task assertion
and v4 raw ReviewQueue/default failure remain retained with their actual status.
V2's RSS collector omitted llama-server children; v5 corrects descendant capture.
V2 globalGPU/systemRAM metrics are unaffected; its process RSS breakdown is
incomplete. No failure is hidden and no population QA/context gain is claimed.

Final regression before documentation commit: disposable927/927 rails51.41s,
283 existing warnings. This overlaps the reflection fix's927 checks. Immutable
r4 trace SHA remains0d718f970071ebf264b274e102c880e3153687597a0e156e9abe717e987af185.
No configuration/residency policy change or additional resident model.

## 2026-10-09 — v3 reflection proposal schema parity

The bounded42-original shared-preparation/periodic control reached the older
fact, then real reflection failed on review_queue.id NOT NULL. Read-only actual
migrated-schema inspection finds gen_random_uuid()/pending/now() server defaults;
the existing ReviewQueue model instead provides client defaults, and the isolated
runner deliberately creates current ORM tables. This is a raw writer/default
mismatch, not evidence of a production outage. Working data was not changed.

Both reflection producers now instantiate the existing ReviewQueue ORM model.
Proposal payloads remain JSON, pending review and never auto-applied. Two actual
SQL producer controls pass; final disposable smoke/background/cloud-provider
rails927/927 pass49.32s with283 existing warnings, including those controls.
The subsequent actual E4B periodic/cold-read control completes, exercising real
reflection. Proposal quality, broad maintenance utility and answer improvement
are not established by these checks. Private evidence lives under
logs/v3-repair-p5-2026-10-09/resource-profile-v4.* (failure),
resource-profile-v5.* (completed path) and reflection-schema-final-rails.log.
No cloud call, working-store mutation, r4 rewrite, new model or schema change.

## 2026-10-09 — v3 complete graph projection checkpoints

A disposable two-round SQL baseline initially snapshots two edges, then uses
actual _expire_edge and adds a negated third edge. The second snapshot loses
the unaffected works_at edge and polarity. Actual expiration payload has only
edge_id, unlike the old parser's required relation/target. Journal retention
preserves recovery evidence but does not prove the old snapshot is complete.

V3 now snapshots the maintained entity/full outgoing-edge projection under a
repeatable-read transaction. Version2 JSON includes edge identity/polarity,
source/observation/validity/trust metadata, unexpired storage-state IDs and
entity note/properties/aliases. Unexpired is not a world-date or factual-support
verdict. Only observed pending events are marked compacted atomically with new
snapshots. Old snapshots, all journal content and all graph rows remain. No
model, schedule, threshold, source gate or retrieval consumer is added.

Actual SQL controls 3/3 pass in 13.44s: two rounds through real expiration plus
production registry/worker/replay collector; a concurrent new edge/event stays
outside the consistent snapshot and remains pending; commit failure rolls back
both products. No-op repetition creates no snapshot. Legacy bytes and source/
trust/polarity metadata survive. Final disposable smoke/background/cloud-provider
rails 925/925 pass in 49.05s with 283 existing deprecation warnings. Checks overlap
and provide no population memory/answer-quality evidence. No new model call,
working-store mutation or immutable-r4 replay occurs.

Private baseline/control logs: logs/v3-repair-p5-2026-10-09/compaction-*.log.
The complete-state checkpoint role was checked against the primary Azure
[event-sourcing reference](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing).
Using ICE's existing projection is the local design decision; no new framework.
CodexSnapshot remains write-only for production retrieval. Historical field-
level replay, full scheduled lifecycle and complete-stack resource qualification
remain open; repaired checkpoint counts cannot be credited as answer benefit.

## 2026-10-09 — v3 source-grounded cluster decisions and cold membership

Actual disposable SQL opposing controls show a planted generated recurring
cast makes a pairwise merge eligible at cosine 0.86, despite no shared source
entities. Complete provider output was not required for naming; short and late
original content was omitted. V3 now derives overlap only from literal NuNER
mentions in a deterministic ten-member distinct-source cohort. Complete
attributed member input and typed E4B schemas use name160/description500 output
reserves through the existing capacity/finish guard. Invalid/incomplete labels
preserve old metadata. Labels remain topical proposals, not verified facts.
No new model, threshold or cadence change.

Actual cold-move controls expose warm-only counts misclassifying two-member
clusters as singletons and bypassing the stricter pairwise merge gate. A
three-member centroid also changes from [0.894427,0.447214] to [0,1] after two
originals go cold. Shared logical membership now supplies counts, centroids,
sessions, source casts and label regeneration; merges transfer known cold IDs.
Unknown legacy membership remains unknown. Originals and source roles survive.

Focused cluster/provider/assignment/replay/report controls 27/27 pass in 13.94s;
existing cluster behavior 13/13 passes. A final score-path control caught a
new case mismatch: raw `Mira` against normalized `mira` lost the 0.08 bonus
at cosine 0.55. Normalize candidate and cast surfaces alike. An opposing
case/whitespace control restores the bonus; final combined disposable smoke/
background/cloud-provider rails 922/922 pass in 44.37s with 280 existing warnings.
These overlap and are not independent memory-quality observations.

The actual local NuNER_Zero plus gemma4:e4b SQL path accepts both topical labels
for two synthetic coherent originals in 9.316s including first NuNER load;
E4B calls take 0.555/0.739s. A third source at cosine 0.55 joins through genuine
source overlap with no label call. Shared Qwen encoder loads, but grouping
vectors are controlled, so this does not measure embedding cluster coherence.
No cloud answer/judge call or working-store write occurs. Earlier real-path
check also passed; failed baseline/control logs remain.

A read-only r4 recount marks274 cluster maintenance calls unobserved for the
new label receipts. Trace SHA0d718f...af185 is unchanged; no writer replay or
baseline rewrite. Receipt attempts count generation admission, not network calls
or semantic accuracy. Private evidence: logs/v3-repair-p5-2026-10-09/cluster-*.
Failed baseline/control logs remain. The model table's old cluster-naming
comparison is now explicitly retracted, matching G74. Existing runtime drain
already releases NuNER, contrary to a stale architecture sentence corrected here.
Broad naming specificity, coherence, downstream answers/context cost, scheduled
lifecycle/compaction and whole-stack resource qualification remain open.

## 2026-10-09 — v3 ordinary archival and probation recall

A disposable SQL/full-retrieval control stored one original only in cold
storage, with no graph/claim/procedure rescue. Ordinary recall missed it;
an explicit source-record window found it. Originals remained intact. This
implemented the older dated-only temporal contract, rather than a random crash.
A deliberate v3 revision now offers meaning/lexical-ranked cold originals in
normal and wide-net searches under the existing five-parent cap, shared scopes,
reranking and prompt budget. Date-only browsing requires an explicit source
clock. Lexical-only lookup cannot match unrelated rows just for having vectors.
A separate cold ablation preserves the temporal/cold distinction and narrow
warm-vector/recent-only controls.

The real decay → cold → final preparation → restore control exposed a second
policy conflict: restored 0.12 probation became invisible on the next ordinary
query behind the current 0.2 floor. Warm archived 0.08 originals were also hidden.
V3 bounded warm source readers now permit archived/probation originals while
retaining positive-score eligibility, decay-dependent ranking, date constraints,
scopes/privacy and global reranking. Graph truth/validity, procedures and all
writer decay/retirement/reinforcement thresholds are unchanged. Deferred, evicted
and write-off reads cannot restore rows; admitted exposure preserves original
identity/time/roles/chunks and starts at the existing probation score.

Focused SQL/preparation/lifecycle controls 47/47 pass 19.56s before two additional
direct-exposure controls. Final combined disposable smoke/background/cloud-
provider rails 900/900 pass 49.63s with 280 existing deprecation warnings. The
existing temporal behavioral suite 66/66 passes after its deliberately superseded
current-only expectations were updated. These overlap and are not independent
memory-quality observations. Actual shared Qwen0.6 encoding, request NER function,
pinned Qwen0.6 reranking, SQL and final preparation place the source in the
prompt for cold, warm archived and warm probation tiers, in both normal and
weak-confidence paths. Six dependent positive controls retain all three original
candidates; no rejection-floor, precision, answer or token-efficiency claim.
Classifier/source-need decisions are controlled, no cloud answers/judges called.

Initial focused failures were a one-argument NER mock against a two-argument
actual caller. The revised old wide-net fixture initially demanded final
archived admission among newer same-conversation peers; diversification correctly
omitted it. Its corrected eligibility assertion observes actual SQL candidacy;
isolated positive controls separately test final admission. No ranking/cap was
changed to satisfy that fixture. Failed logs remain. Evidence is private under
logs/v3-repair-p5-2026-10-09/undated-cold-* and restored-recall-baseline.log.
R4 trace SHA 0d718f...af185 is unchanged; no working DB restore or writer replay.
Full scheduled lifecycle, maintenance specificity and whole-stack resource and
end-answer qualification remain open. Temporal/post-reseed specs, architecture,
inventory, roadmap and README record this policy change; no quality parent closed.

## 2026-10-09 — v3 source-bound entity accounts

A controlled disposable SQL/worker baseline writes a length-marked false
approval into an entity description while the actual source refusal beyond
character600 never reaches the generator. This proves two writer contracts are
broken, not a model/corpus hallucination rate. New enrichment uses up to eight
complete event-linked warm/cold originals with supplied roles, typed cited
assertions and the existing pinned NLI. The shared complete-input/finish guard
has an optional JSON schema and900-token reserve; other callers are unchanged.
Schema bytes count conservatively toward capacity. Only supported accounts
update/journal descriptions. Uncertain/incomplete/invalid candidates retain
previous notes and originals. Complete malformed output stays in reserved
private review data, excluded along with proofs from factual payloads.

Readers re-resolve current sources before labeling an account source-supported;
exact entity/source/candidate/model/policy agreement is required. Legacy/stale
notes remain unverified, while identical warm-to-cold copying preserves support.
Reflection returns actual attempt/status/error counts; production registry →
worker → replay collector → report controls preserve the receipt. Reports
separate observed, legacy-unobserved and invalid calls rather than fabricating
model-call or precision counts. Repeated entities are dependent observations.
No schedule/threshold change, new model, cloud call or original deletion.

Final focused source guards25/25 pass14.28s, collector/report controls13/13
pass13.78s. Actual final typed E4B generation/pinned NLI/SQL/reader controls admit
one positive and withhold a planted false approval; both originals remain.
These overlap and do not establish population precision, note completeness,
answer gains or context savings. The supported tiny note still includes an
assistant acknowledgment; entailment is not a utility score. Final combined disposable smoke/background/cloud
provider rails882/882 pass42.78s with226 existing warnings after report integration.

Initial fixture omitted required context_reliance before writing anything.
Later four focused failures were fixture residue: stale entities became later
case candidates. Targeted cleanup fixed that without changing production
eligibility. First actual positive was withheld at citation parsing; capture
rerun supported it and rejected the opponent. The final schema-constrained
candidate also passed; failed logs remain, not a100% reliability claim.
Private evidence stays under logs/v3-repair-p5-2026-10-09/entity-note-*.log.
The completed r4 bundle remains unchanged; a read-only recount shows71
reflection calls without the new receipt, explicitly unobserved rather than a
zero-failure claim. Trace SHA remains0d718f...af185. Broader P10 semantic maintenance/
lifecycle and P9 whole-stack resource qualification remain open.

## 2026-10-09 — v3 independent grading and preference separation

The new explicit diagnostic scorer grades one successful frozen answer against
its complete question/reference/source, knowledge scope/tasks, question-time
provenance and cutoff. Exact content/rubric/profile/model/endpoint/transport/code
identities key private per-task cache files; arm names and comparators do not.
Adding a comparator reuses an identical grade. Preference-only tasks show both
display orders without grades, and cannot revise absolute results. Plans/report
bind grade receipt hashes and values; disagreement remains uncertain. Historical
r4 answers and paired verdicts are unchanged. Default invocation only plans;
this path is not automatically wired into the historical campaign.

Actual SDK MockTransport → scorer → durable cache/report controls19/19 pass1.52s:
unique-answer reuse, interrupted calls and second display order, two persisted
attempt limits, quota pause/recovery, three fresh exhausted-task outage pause,
terminal-error resume, unavailable answers, source mismatch, missing completion,
malformed verdicts and corrupt cache. Full disposable smoke/background/cloud
provider874/874 pass42.94s with226 existing warnings. These are overlapping
instrument checks, not semantic judge-quality examples. No network call occurred.

Actual read-only r4 planning finds454 unique grading tasks among456 successful
answer occurrences;12 failed occurrences remain unavailable. The plan created
no cache directory and preserves the baseline. Private logs remain under
logs/v3-repair-p5-2026-10-09/independent-scoring-*.log. Rubric semantics await
independent human labels and qualification; the new report explicitly says
unqualified_diagnostic. No parent roadmap quality item closes. Whole resource
profiling and source-backed semantic maintenance/lifecycle remain repair work.

## 2026-10-09 — v3 completion and resource receipts

The shared cloud adapter now retains bounded text-free completion receipts on
success and incomplete exceptions: response ID/model/status, supplied incomplete
reason/error code and numeric usage/reasoning/cache counters. Answer failures,
failed attempts and raw judge errors preserve them; successful retries clear
stale failure receipts. No request profile, token cap, retry count or success
policy changed. Native duration diagnostics add nonnegative unattributed
provider seconds only from all finite, consistent load/prompt/eval/total values;
missing/inconsistent values stay unknown. The residual does not prove queue,
thinking or loading causality.

Controlled actual SDK/answer/judge artifact paths and seven native-duration
cases pass. Initial combined rails correctly rejected three historical
completed-answer transitions after runner/adapter hashes changed. A closed
exact telemetry-only revision now binds inspected component hashes and composes
registered runner edges; changed inputs/profiles/unknown adapters and partial
stages remain refused. It permits only finished byte-stable read reuse, never
new calls under an older identity. Combined disposable smoke/background/cloud
provider852/852 passed42.11s with226 existing warnings. Additional file-byte
checks and transition controls26/26 passed1.02s; these overlap, not new memory
quality examples. A test-path typo caused one collection error before correction;
failed logs remain alongside passing logs.

All four actual r4 completed answer files match the closed read-only helper and
remain byte-identical. No cloud call or existing campaign mutation occurred.
Private evidence stays under ignored logs/v3-repair-p5-2026-10-09, including
completion-receipts-rails-v2.log and completion-receipts-r4-readonly.log. Old r4
provider reasons cannot be recovered from absent metadata; output-cap causality
remains unknown. Whole-stack peaks, latency and concurrency qualification remain
P9 work; neither a resource nor an answer-quality roadmap parent closes.

## 2026-10-09 — v3 independent answer review packet, labels pending

The frozen r4 files independently reproduce111 common fully graded successful
full-answer occurrences and36 cross-contrast grade disagreements. The new private
packet selects all36 plus24 fixed-seed agreement controls across old grade,
knowledge scope, task type and answer-length bands. Controls cover24 of51
eligible joint cells; this is a stratified development sample, not full coverage.
Before labels,20 cases are reserved for qualification and40 for development;
repeated question families stay together. No answer is regenerated and no
existing campaign output changes. Complete source, exact question/reference,
cutoff and provenance remain; old grades/arms/models/partition are hidden.

Six ten-answer Markdown batches and an independent labels template are under
ignored `logs/v3-post-reseed-answer-review-2026-10-09`. Immutable input/policy/code
and rendered-file hashes bind the packet. An identical actual rerun verifies all
immutable bytes and retains labels. Pure controls7/7 pass; combined smoke/
background820/820 pass40.79s (226 existing warnings). These overlap previous
checks, not new answer-quality examples. No DB/model/API calls construct it.

The initial builder rejected `complete=false` before writing output: r4's
terminal faults make that flag false despite `processing_complete=true`.
Grounding/acceptance now uses terminal-processing completion and excludes failed
or ungraded answers, while operator-required/unfinished inputs still fail. The
original statuses remain unchanged. Failed/passing/resume logs stay ignored.

Human labels are pending; the maintainer will review later. This prepares the
independent reference only. Single-answer grading/cache, actual independent
rubric qualification and pairwise-only comparison remain P8 work; the current
Muse judge is not newly qualified and no roadmap quality parent closes.

## 2026-10-09 — v3 question breadth and factual source rescue

Captured baseline: an unspecified workplace question became city-only frames;
its correct employer source returned `not_supplied` with no NLI call. Repair the
existing E4B framing instructions to preserve requested breadth and explicit
subtypes. Current local models, native caps, complete-source requirements and
four-pair CPU NLI policy/threshold remain unchanged; no new model/call stage.

Actual workplace positives4/4 (ordinary, lowercase, rambling, typo) now reach
NLI and support the employer. Wrong-year/hypothetical sources remain non-admitted;
explicit-city positive supports, employer-only city evidence remains unknown;
current-supplied evidence is recognized. Two corrected temporal controls—undated
past event and unknown import clock—are non-admitted. These11 combined controls
span the first and supplemental panel; they are not held-out population accuracy.
The initial panel stopped on an invalid negative label: present work status at
an original2010 recording can identify status then. Its supported result is
diagnostic, not a false positive, and does not establish a job start date.

Actual production shared preparation over44 synthetic turns, with the original
outside40 recent turns, rescues and supplies exactly one proven complete original
within the prompt ledger. Classifier/ranking/graph producers are controlled;
E4B source need/frame/fill, pinned NLI, SQL and final assembly run for real.
Retained fixed13-case development source guard panel remains11/13, zero false
admissions and the same two unresolved misses. This is not independent human gold.
Focused50/50 pass17.39s; smoke/background813/813 pass44.36s (226 existing warnings),
overlapping mechanism checks. No cloud answering or judge qualification claim.

Ignored evidence under `logs/v3-repair-p5-2026-10-09`: `source-frame-actual.log`,
`source-frame-temporal-rescue.log`, `source-frame-legacy-guards.{log,json}`,
`source-frame-focused.log`, `source-frame-rails.log`. Native/frame/NLI inputs and
hash-bound run metadata retained. Original r4 untouched. Broad style/entity
activation, contextual-material utility and end-answer gains remain open.

## 2026-10-09 — v3 procedural clocks, retirement receipts and temporal-note budget

P6 keeps the existing180-day/three-reinforcement retirement rule. Actual
PostgreSQL controls retire one stale single-sitting row, protect a stale
three-sitting row, preserve the exact boundary/recent/inactive cases and retain
all five stored patterns. A second cycle retires zero. No description, support
count or observation timestamp changes from reads. The production registry
and replay collector/report preserve the second receipt with observed-call
denominators; older absent receipts remain unobserved, never zero retirements.

The actual procedural SQL→pinned reranker→final budget path renders a qualified
instruction with an original2010 source date, separately labeled2026 ICE
observation time and verified within-conversation order. A synthetic-imported
cold source remains calendar-unknown and stored cold; an excluded source date
is absent from presentation.115 tokens fit the existing256-token control cap.
Source-semantic decisions and other retrieval producers are controlled here;
this is clock/reader qualification, not natural retention or answer utility.

Initial focused37/38 exposed a production budget defect: a temporal note added
after budgeting produced127/100 tokens. Whole-note admission now uses only
remaining capacity and says no episodic records were selected; it does not
claim all memories are absent or widen the window. Optional nearby-era details
may be omitted whole. Subsequent focused48/48 pass5.21s; smoke/background
813/813 pass46.73s (226 existing warnings). These overlap, not independent
quality examples. Standalone source-clock regression66/66 passes. Actual clock
controls use the existing pinned Qwen reranker; no cloud calls or long run.

Private ignored logs under `logs/v3-repair-p5-2026-10-09`:
`procedural-clocks-focused.log`, `procedural-clocks-focused-v2.log`,
`procedural-clocks-actual-v2.log`, `procedural-clocks-rails.log` and
`procedural-clocks-timescope.log`. Actual runner binds input hashes/model pins.
R4 remains immutable. No new resident model or activation/decay default change;
broad answer benefit/lifecycle quality remain unqualified, no parent box closes.

## 2026-10-09 — v3 cited-message semantic support for procedures

The existing E4B typed source checker passes20 authored positive/opposing/style
controls, including informal/typo requests, conditions, quotes, hypothetical
behavior and unsupported universal frequency. It reviews complete authoritative
user messages; old raw-imperative NLI rejection is not used as a deletion or
truth rule. NLI remains the bidirectional description-equivalence authority.
No new resident model. Native policy: batches12, input8192 estimated tokens/
16384 bytes, context32768/output2048; groups split, originals never truncate.

Actual source-check/writer/collector controls: ten citations with only two
requests store two supporting IDs/inactive confidence.3; all-topic proposal
creates no habit and records a complete negative bucket. Originals remain
byte-identical and unchanged completed buckets do no new work. Four actual
E4B-source/shared-encoder/NLI/SQL-writer controls preserve paraphrases, opposites,
conditions and valid second neighbors; a third independent sitting activates
the qualified procedure and typed wording reaches the actual reader.
The full native generator→source check→encoder→SQL control also succeeds:
ten repeated real requests produce one active procedure with ten positive
source IDs, a completion receipt and unchanged originals. These are synthetic
mechanism controls, not population precision or cloud answer/context gains.

Admitted observations bind source/pattern/model/prompt/policy/native completion;
paraphrases retain independent source proof plus their equivalence link.
Legacy/stale unqualified rows cannot reinforce, but remain stored and explicitly
render unverified. Source kinds reach the reader as explicit instructions versus
observed behavior. Proposal diagnostics use existing StoreMeta separately from
facts. Replay counters observe unique buckets, not repeated reads as support.
Transport/status errors preserve the existing recovery's error type/status;
model uncertainty retains retries, not false completion. No threshold change.

A fixed read-only retained preview uses both active patterns and two other
high-citation patterns, selecting their two shortest complete cited originals:
two receive model support on both selected sources, two do not. This does not
grade all citations, establish the latter patterns false or create independent
gold labels. The immutable dump SHA is checked; no restore or original mutation.
Private exact sources, outputs, source hashes and run conditions remain in
`logs/v3-repair-p5-2026-10-09`, especially `procedural-source-probe.json`,
`procedural-retained-source-preview.json`, `procedural-full-writer.json`,
`procedural-source-writer-collector-actual.log` and
`procedural-sources-writer-reader-actual-v2.log`.

Final overlapping isolated rails805 pass in40.71s with226 legacy warnings,
including complete-receipt and transport/status recovery controls.
The first focused collection caught a fixture cleanup indentation error; fixed
the fixture and retained failed logs. Earlier805/804 and focused39/31 counts
overlap, not independent memory cases. No cloud/full campaign, publication,
working-store restore or broad-owner closure. Retirement/lifecycle interaction,
independent source precision and final answer utility remain open.

## 2026-10-09 — v3 procedural eligibility before the SQL cap

Five disposable SQL/retrieve/final-budget baseline controls with limit1 each
return zero fragments despite an eligible lower-similarity procedure. Foreign
project, unallowed source, excluded source and topic/intent mismatch candidates
consume the SQL cap before rejection. Existing eligibility now runs before
similarity ordering/LIMIT, with the same active/confidence/date/candidate caps
and Python admission defenses. Reserved equivalence metadata is not a trigger.

All five actual pinned-reranker/SQL/final-budget controls now return the valid
13-token procedure, scoring exactly one candidate. Controlled classifier,
embeddings and other producers isolate candidate eligibility; this is not a
cloud answer or independently verified habit. Six additional SQL controls
preserve project batch-scope exemption, partial excluded support, empty allow
sets, active/confidence floors and source-clock limits. Candidate and final
prompt caps are unchanged; no new model or setting.

Final combined isolated smoke/background rails783 pass in41.18s with226
legacy warnings. An earlier guard fixture wrongly expected only one total
fragment on a source-clock query; the normal timeline helper also emits a
note. Corrected the procedural-family count and total-budget assertion, not
runtime behavior; failed focused/full logs remain. Private hashed
`procedural-scope-{before,actual}.log` and focused/full rails live in
`logs/v3-repair-p5-2026-10-09`. Source-semantic admission, explicit/inferred
procedure distinctions, retirement interactions and corpus utility remain
P6 work. No r4 mutation, working-store restore, cloud/full run, push or broad
owner closure.

## 2026-10-09 — v3 semantic procedural description matching

Actual disposable SQL/writer baseline with the shared Qwen encoder merged
opposite review orders at cosine0.9861: one description remained, the old
reinforcement count became2, and opposite sources were assigned to it. A
paraphrase scored0.8744; the pinned NLI supports both directions, while the
opposite and a narrower condition lack mutual support. This is a write-identity
defect, independent of whether the proposed underlying habit is true.

The writer now nominates at most five same-project candidates by cosine;
exact description identity or complete bidirectional current-policy NLI support
permits merging. Existing NLI runs on CPU, no resident model is added.
Overlong candidates cannot hide valid bounded neighbors. Unknown/contradiction
keeps separate patterns. Bounded reserved metadata records description hashes,
policy, scores and candidate decisions. The former similarity threshold is
inert and excluded from current tuning; replay pins the new candidate cap.

Four synthetic actual-encoder/NLI/SQL-writer controls pass: a paraphrase
reinforces, opposite/narrower instructions stay separate, and a valid second
neighbor wins over the opposing nearest candidate. Same-sitting growth leaves
count, sources and observation time unchanged; unchanged buckets make no new
proposal call. Extraction proposals are controlled, so this does not qualify
source-habit precision or end-answer/context improvement.

Focused controls17 pass in13.25s; overlapping combined smoke/background rails
772 pass in41.61s with226 legacy ORM/deprecation warnings. Private hashed
artifacts in `logs/v3-repair-p5-2026-10-09`: `pattern-equivalence-probe.json`,
`procedural-merge-before.json`, `pattern-equivalence-actual.log` and focused/full
rail logs. The initial baseline scratch reader accessed a detached row; its
failed log is retained, and the corrected DB query establishes the baseline.
No r4 mutation, working-store restore, cloud/full run, push or owner closure.
Next P6 work is source-semantic admission, explicit versus inferred procedures,
eligibility before the SQL cap and the observed activation/retirement interaction.

## 2026-10-09 — v3 procedural candidate opportunity within the rerank cap

Read-only frozen COPY audit verifies the saved dump SHA and95 patterns/2active.
All cited batches resolve;89 have one source session,4 two,2 three.14 cite at
least10 turns but13 are inactive with confidence.8/reinforcement1–2. All95
trigger dictionaries are empty. This is lifecycle/semantic-review evidence,
not permission to lower activation thresholds. A corrected actual trace count
finds236/259 as-of contexts generate927 procedural candidates;3 reach ranking/
selection on2 unlabeled general probes, none on117 answered occurrences. The
first scratch count used source_type instead of the receipt's type; corrected
before interpretation. Private retained rows/stage counts:
`logs/v3-repair-p5-2026-10-09/procedural-retained-{private,counts}.json`,
`procedural-stage-counts.json`; no pattern/source text is published.

The reranker's prefix64 input cap could exclude a source family before semantic
comparison. Actual Qwen3-Reranker-0.6B scores a supported procedural workflow
6.5234 versus2.3906 for same-topic noise, but the old66-fragment pool never
shows it to the model. The new pool nominates each source family's highest
fusion candidate, fills the remainder by original order and keeps the same64
cap. If too small for all families, fusion order wins. Complete-input/alternative
bounds, failure fallback, rejection floor and final token budgets are unchanged.
Available/pool family counts and selection method are logged.

Two actual model controls use normal retrieve/RRF/rerank/budget paths, controlled
producer/encoder/classifier inputs and live Factual_Retrieval/Software weights.
The useful procedure has fusion rank66 yet reaches a20-token final input; the
unrelated-query control has procedure rank67 and selects the9-token factual
memory instead. Both score exactly64 candidates. Initial balanced/no-label
fixture did not prove prefix exclusion; corrected to the actual fusion/weight
path and assert the pre-rerank position, without changing production weights.
This is model ranking/candidate access, not cloud answers, independently verified
habit extraction or corpus-wide relevance. Private hashed artifacts:
`rerank-pool-before.{json,log}`, `candidate-pool-fusion-actual.log` in that directory.

Focused reranker20 checks pass; final combined isolated rails755 passed in40.59s
with226 ORM/deprecation warnings. These overlap, not independent quality cases.
P6 still owns semantic source validation, similarity-only merging, retirement
and eligibility-before-LIMIT review. No new model, setting, activation/floor
change, whole-owner closure, r4 mutation, cloud run or push.

## 2026-10-09 — v3 requested date versus source-clock exclusion

The retained44-turn control loses a2020 statement about a2010 event under the
old parsed query window. `TimeScope` now carries independent `source_record`,
`event` or `unknown` axis. The deterministic parser resolves dates with unknown
axis; explicit constructors and legacy serialized scopes retain source_record.
Only source_record permits hard recording/knowledge-clock filters, date recency,
timeline crop, procedural-observation overlap and empty-window claims. Event/
unknown dates remain question conditions and telemetry, not invented event dates.
Warm/cold meaning search keeps existing candidate/prompt caps; graph navigation
stays live, with original claims/history separately available. No new model call,
resident weights, interval migration or hyperparameter introduced.

Five actual store/query/final-preparation controls recover the correct2010
source from warm and cold storage, retain its2020 source label and find its
claim; explicit source_record controls still exclude it. The opposing source
asserts a2011 employer but was recorded in2010, so recording labels cannot be
used as event truth. Gold remains outside40 recent turns (80 speaker messages).
Inference/ranking controls use fixed classifier/encoder, graph disabled and a
controlled positive source gate; no answer generation or quality score.
Private focused log: `logs/v3-repair-p5-2026-10-09/temporal-axis-focused-v2.log`.

Two actual final preparation paths exercise the existing E4B current-source
gate, warm/cold retrieval, budgets, exposure and archived probation restoration.
Both keep retrieval and the answer-bearing source in the final prompt. A
separate optional real question/proof check rejects the wrong-year source but
reports unknown on the gold; a traced repeat refuses gold before NLI because
the request framer adds an unrequested city category to an unspecified workplace
question. Do not attribute this solely to NLI or count it as a clean proof.
P7 owns the captured frame/fill/support repair. Baseline-positive retrieval is
preserved; negative-prior rescue usefulness is not qualified by this result.
Actual traces and hashed script/config receipts:
`actual-temporal-axis.log`, `actual-temporal-axis-proof-inputs.log` in that directory.

Final isolated rails751 passed in41.75s with226 ORM/deprecation warnings; the
existing source-clock temporal suite66/66 passes. These overlap26 focused checks,
not independent memory/answer examples. First cold fixture called a nonexistent
helper, corrected to actual `_cold_lookup`; parser/policy was not relaxed.
No cloud experiment, r4/working-store mutation, broad roadmap-owner closure or
push. Source-clock versus event/unknown semantics remain explicit in receipts.

## 2026-10-09 — v3 ordered corrections and bounded maintenance reachability

The old reconciliation guard required one distinct source unit with an original
calendar. Completed r4's508 inspected review items therefore failed before model
inference; two independently corroborating old turns also could not reach it.
The optional importer receipt now binds a canonical source-conversation SHA,
positive position and complete raw SHA beside speaker spans. The reseed supplies
it explicitly; original live calendars keep authority, synthetic dates do not.
Current-source/same-speaker/same-conversation guards remain. Select the latest
comparable old observation and require a strictly later original calendar or
shared verified sequence. Disagreeing/incomparable authority retains both.
Expiry stays the operation time; the event records source ordering separately.
Complete original premises and date/order labels reach real source readers.

Fair per-detector quotas share the unchanged50-candidate scan cap; small budgets
rotate in runtime state, unused/error quotas are not refilled. Returned receipts
separate allocated limits, actual returned items, detector errors, source-authority
defer reasons and actual model calls. Limits are not physical SQL row counts.
The job's old counting wrapper also dropped `schema=` before the actual JSON
client. It now forwards constraints to the real decider while adapting bounded
test signatures, and a non-stop provider finish cannot authorize maintenance.

Four synthetic actual E4B/store paths cover inline/periodic explicit correction
and coexistence. Each makes one model call; correction expires the old edge,
separate test/primary uses retain both, repeats make no call. Three source turns
include two old observations, so selection and journal prove positions2→3 with
both calendar values unknown. Source storage, claim linking and original readers
are exercised; encoder, proposals and claim support are controlled. This is not
independent corpus retirement precision or a full extraction/answer experiment.
Private logs include run metadata and hashes:
`logs/v3-repair-p5-2026-10-09/actual-ordered-complete-schema-v5.log`.

A separate actual SQL/retrieval control confirms the next P5 repair:44 turns,
gold supporting a2010 event recorded in2020, outside the40-turn recent window,
plus a non-answering2010 source. Detected range filtering returns the distractor
and hides the gold in lexical and budgeted retrieval; current lexical finds it.
Fixed encoder/classifier, graph disabled, source refinement/cloud answering not
exercised. The recent receipt is80 speaker messages, not80 turns. Artifact:
`logs/v3-repair-p5-2026-10-09/temporal-axis-before.{json,log}`. Source order alone
does not repair referenced-event versus source-record dates.

Initial isolation passed30 checks. Full rails found a prior author-check fixture
leaked its own reconciliation review, affecting the later periodic assertion;
cleanup now removes only that fixture's batch-owned reviews. A cleanup patch
initially misindented one line, caught during collection and corrected before
publication. Failed logs are retained. No working-store/r4 mutation, cloud run,
model addition, broad-owner closure or push.

Final combined isolated rails:739 passed in40.71s with92 ORM/deprecation
warnings (`tests/smoke` plus7 background-output contracts). These overlap the
focused controls, not739 independent quality examples. Four actual final local
paths pass with constraints and complete finishes. Original r4 trace SHA remains
`0d718f970071ebf264b274e102c880e3153687597a0e156e9abe717e987af185`.

## 2026-10-08 — v3 procedural completion bounds and negative receipts

Read-only tracing of r4's three terminal post-flight IncompleteCompletion cases
finds procedural E4B output truncation at the hardcoded160-token cap. That caller
now exposes `procedural_extraction_max_tokens=512`, checks the complete actual
request and output reserve against observed/configured capacity, and retains
strict complete-output/citation requirements. A truncated pattern cannot stamp
completion or reinforce memory. Replay identity pins the new cap. No model,
source/session grouping, pattern similarity or activation threshold changed.

A second mechanism was measured directly: a complete `NONE` result returned
without a session-bucket key. Two actual caller invocations on unchanged
synthetic sources made two model-seam calls and wrote zero keys. Exact complete
`NONE` now records a negative bucket receipt with an observable no-pattern event,
without storing/reinforcing a pattern. Same-bucket repeat makes no call; a new
bucket remains eligible. Prefixes, malformed text and provider-length never
become empty success. This preserves the existing stepwise scheduling contract.

An actual E4B reconstruction of the retained152-turn session returns stop with
54 output tokens; a6-turn control returns stop with26. Both acquire valid job
receipts and repeat calls0. These reconstruct session/source eligibility rather
than original saved idempotency state; they do not isolate the old160-token
cap's causal effect, qualify semantic habits or prove all three old failures are
resolved. Private request/response captures and receipts:
`logs/v3-repair-2026-10-08/procedural-session-*`,
`procedural-negative-baseline.{json,log}`. No private pattern text is published.

Six new controls cover negative reuse/new bucket, strict complete literal,
valid-looking truncated prefixes and unsent over-capacity sources. DB-backed
new smoke controls require disposable stores; procedural fixtures remove their
own sources/keys. An initial test incorrectly called base ARRAY.contains;
only its own-source membership assertion was corrected, no production array
change. Final combined rails:683 passed in42.83s,5 existing warnings (676 smoke
plus7 background contracts, not independent memory-quality cases). P6's semantic
support/relevance/answer contribution remains pending. No full/cloud experiment,
production-state restore or publication was performed.



## 2026-10-08 — v3 source-qualified relation rewrite recovery

The writer previously discarded the emitted predicate before source verification.
A retained temporal proposition changed past to present; rejecting that rewrite
protected truth but could also discard a supported graph relation. Extraction
now keeps the mechanically normalized positive source predicate before vocabulary
matching. Deduplication retains distinct predicates and source quotations.
Canonical/source variants each require their own paragraph NLI and complete-role
author proof. Prefer supported canonical; otherwise choose supported source;
otherwise preserve the source claim without an edge. At most one candidate per
emitted proposal is written. Same-batch repeats remain noncorroborating.
Selected/proposed/source relations and the chosen exact proposition proof are
stored together; rejection counts explicitly identify verification variants.

Initial real E4B checks withheld the raw historical control or returned malformed
decision shape. Native captures separated the causes: one run correctly rejected
present and supported past, but a safe synonym control rejected capitalization
and uses/utilizes solely for spelling. Author-check protocol now uses
`author_assertion_v2`: native typed decision schema, required fields/ID enum/exact
batch length, strict parser including duplicates and complete finish, plus a
semantic-form clarification. Meaningful identifier case, numbers, polarity,
direction, tense and modality still matter. No parser loosening or model change.
Failed logs/native requests/responses remain in ignored
`logs/v3-repair-2026-10-08/relation-variant-*`; no personal source content published.

Actual E4B plus injected positive NLI through the real writer/readers recovers
`worked_at` instead of unsupported `works_at`, and retains supported `uses`
instead of creating a second synonym edge. Both keep 1 source claim/1 edge and
make0 repeat calls. The same two controls also pass with the deployed real
paragraph NLI scorer plus real E4B/writer/readers. Extracted proposals and source
embedding/compression remain controlled synthetic seams; these are not full
corpus extractor, retrieval, answer or graph-precision evaluations.

The final v2 author-check protocol passes30/31 semantic/style controls in 36.25s:
one explicit modal remains unknown, no false admission. Retained12 complete
original role units produce 6 admitted/6 withheld in 21.74s. It nowrejects an
objective-potential proposition derived only from a speaker's belief, alongside
question/proposal/malformed/temporal candidates. These are model decisions over
a development preview, not independent human truth labels; previous7/5 derived
policy observations remain historical, not overwritten. Captures:
`author-assertion-controls-v2.json`, `author-assertion-retained-v2-*`,
`relation-variant-actual-nli-writer-v2.log`.

A final consumer audit found that global full-role approval cannot justify
rendering only the selected paragraph: that paragraph may ask a question while
another supplies the affirmed fact. Both direct and linked readers nowresolve
the complete original role premise for positive, withheld and legacy claims;
source-unavailable callers retain the stored paragraph. Two opposing legacy/
positive-proof controls and the real E4B writer/linked reader pass. This can add
context tokens; no smaller-context or downstream answer gain is claimed until
packing/cited-context qualification. Originals and r4 remain unchanged.

Additional controls cover extraction preservation, raw recovery, supported
canonical preference, both-rejected originals and complete-premise rendering. Combined rails704 passed
in 40.10s,19 warnings (697 smoke plus7 existing background contracts, overlapping
checks). Initial fixtures mistook first-source observation for an initialized
observed-batch list; fixed the assertion to include implicit source_batch, not
production observation logic. Confidence/cosine thresholds, inverse guards and
model inventory are unchanged. No full/cloud run, production restore, r4 mutation
or push. Independent graph precision/identity utility remains open; proceed to
source-order eligibility and fair temporal maintenance.

## 2026-10-08 — v3 source-authority graph repair and retained-state audit

A disposable clone of the immutable r4 final snapshot contains1471 episodes,
12600 entities,11559 edges,22826 claims and11674 links. Existing confidence
counts are9248 at0.35,669 at0.7,1642 at0.9; none changed. No stored alias or
normalization key maps ambiguously to multiple entities. Legacy working-store
rows are not this reseed and were not used as evidence or modified.

Initial restore row hashes failed in7 tables because ORM-created tables have a
different physical column order from the producer migrations. Actual SQL row
projection in original COPY-header column order reproduced every saved table
fingerprint; dump SHA and counts were verified. No manifest hash was substituted,
source row changed or working-store restore performed. Private exact projection
receipt: `logs/v3-repair-2026-10-08/p4-producer-projection-check.json`.

A deterministic4-per-confidence-tier source preview identified question,
proposal, malformed and temporal assertions. Speaker-framed full-paragraph NLI
admitted all12, worsening the original9-supported result. Flat E4B also missed
question/proposal errors. These failed candidates were not promoted. Reasoned
complete-source checking initially rejected a valid explicit conjunct; a generic
support-versus-completeness clarification passed31 synthetic controls. This is
not independent human graph precision, world truth or answer accuracy.

The first production input envelope referenced shared originals beside isolated
quotes. A real E4B writer control still admitted a proposed declarative sentence;
a prompt-only clarification failed again. Re-grounded input places the complete
original role unit beside each proposition, matching the successful standalone
case format. Real E4B plus actual graph transaction/readers nowadmit3 asserted
relations including a negation, withhold3 question/proposal relations, preserve6
source claims/full framing and make0 repeat calls. Proposed triples and positive
NLI were injected in this control to isolate author authority; it does not qualify
NuExtract or NLI accuracy. Both failed actual-run logs and successful receipts
remain private under `author-assertion-actual-writer-*` and
`author-assertion-writer-original-input-receipts.json`.

Current complete-source function passes30/31 synthetic semantic/style controls:
one valid modal assertion remains unknown; no false admission. It uses existing
E4B, native reasoning, batch≤12, input8192/context32768/output4096 and strict
complete response/identity/boundary checks. No extra resident model. A12-case
retained full-role-source check produced one internally inconsistent true boolean
with hypothetical status. Admission now requires both assertion/qualified-report
status and affirmative support: reapplying this closed policy to the preserved
exact model receipts yields7 admitted/5 withheld; this is derived admission, not
another model call or independent precision estimate. Private captures:
`author-assertion-controls-current.json`,
`author-assertion-retained-current-receipts-private.json`,
`author-assertion-joint-admission.json`. Candidate/role/source/quote/prompt/policy
identities and usage are retained; unknowns warn, preserve originals and never
create an edge. Dedicated reasoning is explicitly unqualified/unknown.

Claim readers no longer shorten a paragraph merely because NLI approves its
literal substring. Withheld author checks mark full-role context for both claim
search and linked rendering; originals supply that context, not generated text.
New seed receipts count supported/not-asserted/unknown claim-proposal observations
with gate state. Old trace absence is unobserved, not zero errors. Writer/settings
changes require new development state, never r4 resume. No lowered confidence,
new identity resolver, full/cloud experiment or publication. Broader graph
precision, raw canonicalization recovery, context costs and answer benefits remain
open. Final combined rails:698 passed in39.05s,15 warnings (691 smoke plus7
existing background contracts, overlapping mechanism controls, not independent
quality cases). New controls cover strict identities/bounds/yields, contradictory
true/nonassertive outputs, actual writer/readers and explicit unobserved metrics.

## 2026-10-08 — v3 incomplete note source preservation

Conversation notes now expose `conversation_summary_max_tokens=900` instead of
a hardcoded400-token output cap. This matches the existing turn-note allowance
and reserves room for cited JSON around the unchanged250-word content target.
It is a bounded sizing decision, not a guarantee of complete or faithful output.
Actual complete request plus output reserve still must fit the serving window.
Replay identities now pin this and the relevant note/extraction chunk/output
settings; changed writer behavior uses new development state, never r4 resume.

A provider-marked length failure is still rejected by the real completion reader.
The shared note builder discards its prefix and returns the complete original
source group as source mode, with no support verdict, an `incomplete_generation`
reason and finish/usage/output-limit metadata. Original parts retain the reason
when split into selectable turns. The conversation writer reports source-fallback
and incomplete-group counts separately, and can advance coverage only because
complete originals were retained. Unconfirmed calls, input capacity, transport,
other finish reasons and cooperative yields still propagate. Batch notes share
this preservation path at their existing1200-token output limit.

A real writer→manifest→part index→prompt reader disposable control supplies a
false approval as a length-marked prefix. Both complete original refusal turns
survive with receipts; the prefix never reaches the stored note or prompt.
An unchanged source checkpoint resumes without another model call. The existing
batch control now verifies source-only coverage, rather than incorrectly equating
coverage with successful generation. Its cleanup follows actual batch-note FK
ownership. The previous-checkpoint failure control remains for nonlength failure.

One actual E4B/pinned-NLI original group reconstructed at a recorded failed-fold
cutoff spans14 turns/19,967 characters. It finishes under the new output cap but
fails semantic support and retains every original character. This is not its
exact historical cached request, nor positive compression evidence. Receipt:
`logs/v3-repair-2026-10-08/retained-note-group.json`. Completeness and answer benefit
remain open. Combined smoke/background rails677 passed in43.25s with5 existing
warnings; no cloud call or full experiment. Failed fixture assumptions and the
unsuccessful first extraction recovery remain recorded privately.

## 2026-10-08 — v3 specialist task and extraction output repair

P3's read-only receipt bucket finds58 terminal extraction failures:43 provider
output-length,9 invalid JSON,3 missing quotes and3 invalid fields. All20 terminal
conversation folds and3 other post-flight completion failures also report length.
Historical receipts lack returned responses; their exact parser causes are not
reconstructed by these counts. The completed r4 bytes remain unchanged.

A retained assistant-source failure reproduced on the unchanged specialist:
613 prompt tokens,3000 output tokens, provider length;55 diagnostic complete
objects in its rejected prefix,24 unique. A nearby larger input completed with
528 output tokens. One smaller-input recovery removed length but exposed an
unescaped JSON control character in a stop-marked child; that failure remains
recorded, and no prefix was committed or parser relaxed.

Installed `/api/show` identifies NuExtract3's structured task and typed template.
ICE instead wrapped legacy empty-string extraction tags inside the default
content document. [NuMind's official model card](https://huggingface.co/numind/NuExtract3-GGUF)
confirms typed string/verbatim-string leaves and separate template/instruction/
document sections. The corrected text-only renderer matches the installed
non-thinking template byte for byte (template SHA256:
31e44d28615d268efdc3dcf59cb59bd2d51714d517455fbad97518d351b84119).
Shared mode uses native raw generate inside the existing model-ownership lock;
dedicated mode supplies official chat-template kwargs but is not live-qualified.
Ordinary background/instruct chat is unchanged. Actual rendered input plus output
reserve is checked; impossible requests are not sent. Provider length permits
one smaller-source retry; all children must finish before graph/completion writes.

The retained failure now completes in one call at465 output tokens; the nearby
control completes at557. Five retained paired turns then traverse the actual
local extractor, quote storage, encoder, NLI relation gate and graph transaction:
four prior failure strata (length/JSON/quote/fields) and one successful control.
All five complete with originals unchanged,54 exact original-paragraph claims,
25 internally supported links and five job completions. This is narrow output/
source-integrity qualification, not independently judged graph precision or a
58-case success rate. No cloud model, full reseed or original-store restore.

Private captures/receipts: `logs/v3-repair-2026-10-08/extraction-output-*`,
`actual-graph-write*`, `extraction-strata-actual-write*`,
`nuextract-template-render-check.json` and `worker-failure-buckets.json`.
Source/model text stays ignored. New controls reject partial child writes,
malformed complete JSON, impossible capacity and unconfirmed native completion,
and verify ordinary-chat dispatch. Combined current rails:677 passed in43.25s
with5 existing warnings (smoke plus7 background contracts; overlapping earlier
checks). Whole G63 graph-quality acceptance remains open.

## 2026-10-08 — v3 answer-bearing source selection repairs

P2 fixes two demonstrated content losses without increasing context allowances.
Recent history previously divided each turn's budget equally between speakers,
even when one reply used only a few tokens. Unused role allowance now transfers
to the other role before clipping; both-oversized turns keep the existing split.
Both directions preserve complete evidence under the same1400-token turn cap.

Lexical episodic SQL omitted `is_document` in its main and fallback SELECTs.
The existing converter therefore bypassed its query-selected document chunks.
Carrying the real flag through activates that existing selector; no new model,
reranker, document heuristic or expected-answer query injection is introduced.
A disposable regression preserves parent-source ID while contrasting a wrong
excerpt with the existing relevant chunk and the final same-budget prompt.

An isolated reproduction used the retained r4 code-value source:2020 words,
12 chunks written by the actual post-flight/document writer. Fixed lexical
retrieval supplies the required private value through candidate, packing and
final input, using766 evidence tokens within the unchanged2048 retrieval cap.
The assembled request also fits its4096-token serving window with512 reserved
for generation. The reproduction skips unrelated graph/procedural writers and
controls density/key-term preparation; it does not restore or replay all r4
state, call the answerer, or establish an accuracy gain. No private value or
source text is published. Other stable misses remain in P2's acceptance scope.

Private artifacts: `logs/v3-repair-2026-10-08/document-source-reproduction.json`
and its log/script. Original r4 artifacts remain unchanged. The combined smoke
suite passed652 checks; recent-role and real SQL/document selection controls
are included. This closes two causes, not whole G55/G70 or corpus answer quality.

## 2026-10-08 — v3 bounded summary support

P1 replaces the failing whole-long-source input with source-window-cited complete
assertions. Original role units retain exact offsets/hashes; the unchanged pinned
DeBERTa tokenizer creates overlapping224-token windows including attribution.
All cited premises for one assertion are scored together under512 tokens and the
existing0.95 cutoff. Every assertion must pass. Proofs bind candidate, source,
method/policy, citations and immutable results. Complete source-window coverage
is not a claim of summary completeness. Unknown/unsupported proposals retain raw.

The existing E4B emits structured turn/abstract and rolling/batch notes, with
source text in the user role and instructions in the system role. An invalid
optional abstract is independently withheld. Unchanged original-only caches
remain readable across the new method policy; generated caches need current
proofs. No new model, threshold, resident-model policy or historical rewrite.

Initial local generator controls exposed bad citations, window metadata treated
as content and neutral paraphrases; those failures remain in private diagnostic
artifacts. Format, attribution and provider roles were repaired rather than
force-approving output. Final actual local-model/disposable-DB seam suite:
5 passed in30.42s with9 warnings, using E4B and the pinned NLI. Two long synthetic
turns traverse writer→chat/explicit/BM25 readers; both real note clients traverse
the cited contract. A false approval with term coverage1.0 is rejected and its
original refusal remains available. These are mechanism controls, not a corpus
faithfulness/completeness rate or cloud-answer improvement. Unrelated graph,
procedural and chunk writers are isolated in these summary-only controls.

The existing background-contract fixture lacked authoritative role spans and
never reached its intended procedural incomplete-completion boundary. The fixture
now supplies synthetic provenance; no production procedural rule was changed.
Current combined smoke:652 passed,5 existing warnings,40.03s. Private artifacts:
`logs/v3-repair-2026-10-08/actual-summary-path-complete.log`, initial/final
`summary-generation-controls*` and `summary-nli-controls*`. No full experiment
or cloud answer/judge call. G75's whole quality acceptance remains open.

## 2026-10-08 — v3 corrected representation and evidence measurements

P0's instrument repair derives a new report from the completed r4 trace without
changing its source, original reports, answers or judgments. Report schema2
binds trace/reporter SHA256 and independently counts summary/abstract candidates,
absent text, missing/invalid verdicts, statuses and reasons. A completed current
report resumes read-only only after complete recomputation matches; differing
identities require a new derived path.

Actual CLI recount:1,471 writes;986 summary candidates, all986 unknown with
SupportInputError,485 absent candidates;980 abstract candidates,9 supported,
971 unknown with SupportInputError,491 absent candidates. No missing/invalid
verdicts occur among these candidates. The original zero-unknown report is
retained. Derived receipt: `logs/v3-repair-2026-10-08/replay-report-corrected.json`;
its exact initial reporter is archived beside it as `report_v3_replay_initial.py`.
Trace SHA256 remains0d718f970071ebf264b274e102c880e3153687597a0e156e9abe717e987af185.

New `scripts/z1/evidence_content.py` checks reviewed exact-value requirements
against immutable original role/hash/character spans, then independently scores
generated/ranked/budgeted/selected/final-input literal survival. Retained literals
do not pass semantic support without content-bound review; absent necessary
literals fail support. Old stages without text remain unobserved. One existing
valid r4 code-value source was checked through the real CLI:source-ID selected
count1, required value missing in selected text and final input; earlier stages
unobserved. No private source/value is published. Packet and receipt remain in
`logs/v3-repair-2026-10-08/{required-evidence-review,evidence-content-audit}.json`.
New child traces retain text in generated/ranked/budgeted receipts; originals
and keys never enter runtime ranking through this offline evaluator.

Validated nine focused report/content controls (including real CLI, source
mutation, wrong-role, changed-cutoff, negated literal and byte-stable resume).
The current combined repair smoke suite passed649 checks with five existing
warnings in44.22s; this includes other pending repair controls and is not a
memory-quality benchmark. No cloud call or full experiment was launched for P0.
General semantic coverage, synthesized claims and answer use remain unqualified.

## 2026-10-08 — v3 campaign closeout and next-phase planning

No new memory-quality experiment or model call. A read-only recount of r4
independently reproduces all four answer totals, the115-occurrence outcome and
prompt-cost tables,36/111 comparator-dependent full-answer grades,986 unknown
summaries and971 unknown abstracts. Every campaign-report artifact hash still
matches. The private derived receipt is
`logs/v3-post-reseed-closeout-audit-2026-10-07.json`; the dated result entry below
is the public aggregate record, with no conversation text or answer values.

Merged `work/jmlr-v2-submission` into main as`d0b8565`, retaining its final
eight paper files byte-for-byte, including the author-edited cover letter and
the separate online appendix. Both archive PDFs match the merged PDFs; the
original local copies exactly matched that branch and were backed up before
merge. This is frozen-v2 manuscript packaging, not a v3 scientific result.

New [post-reseed repair/tuning/Z2 spec](specs/V3_POST_RESEED_REPAIR.md) records
confirmed causes, bounded hypotheses and unexercised paths. Runtime changes,
tuning and Z2 runs are not claimed complete. All29 dependent roadmap entries
now reference their actual r4 evidence; the formal anchored count stays93
checked/67 open of160. Completed replay/source-review/cloud-processing
submilestones are checked under the live-system gate.

Validation:618/618 isolated smoke checks in38.37s after the paper merge,
then618/618 in45.47s for the documentation pass, five existing warnings each;
these are the same suite, not1236 independent behaviors or new memory evidence.
Logs: `logs/v3-post-reseed-closeout-smoke-2026-10-07.log` and
`logs/v3-post-reseed-docs-smoke-2026-10-08.log`. Introduced relative links resolve,
all29 owner notes are present, and the history-sensitive-path check passes.
No production/test code, model default, frozen campaign artifact or working
memory database changed in this closeout. SESSION is retained by explicit
maintainer instruction; publication is authorized once for this closeout.

## 2026-10-07 — v3 completed r4 development campaign

**Status: complete diagnostic, not a score of record.** The maintainer completed
all five stages of `logs/z1-v3-manual-2026-10-04-r4`. This entry records the
subsequent read-only evidence audit; it did not launch another seed, restore the
working database, regenerate answers, or call a model. The closeout separately
ran disposable smoke checks. The frozen v2 paper is unaffected.

### Identity and populations

The private bundle contains `seed.jsonl`, `replay-report.json`,
`campaign-report.json`, four `answers-*.json` files and three final paired
`judge-full-vs-*.json` files. All hashes listed by the campaign report were
rechecked successfully during closeout. Seed SHA256:
`0d718f970071ebf264b274e102c880e3153687597a0e156e9abe717e987af185`.
The source-code digest remains
`0870efc6d86b04c29509d2edca857419bd3fd5c9edbe686751a362513c47f0a2`;
two exact registered instrument continuations are retained. Thirty-nine
immutable as-of stores remain under `seed.recovery/evaluation/`, along with
the final full-store snapshot and durable recovery manifests. Final judge
files bind the current answer bytes and the same seed hash. Completed partial
judge files also remain; their presence does not imply unfinished work.

The corpus has **1,471 original user/assistant turns across three histories:
1,119, 251 and 101 turns**. The first two use declared synthetic import dates;
the third's dates match its provider export. Replay froze **259 question
occurrences at 39 checkpoints**, including four repeat occurrences. Original
255 source reviews: **113 valid, 102 invalid, 40 uncertain, none pending**.
Linked124 split77/25/22; native131 split36/77/18. Invalid/uncertain labels are
excluded dispositions, not missing mappings or failed memory answers.

The 113 valid base questions plus four repeats produce **117 admitted answer
occurrences at 31 scored checkpoints**. By history these are44/67/6, across
17/12/2 scored cutoffs. Median age of the latest required old source is
108.5/54/50 turns; maxima532/217/61. Two deliberately recent BEFORE controls
are reported separately, leaving **115 older occurrences** for the main table.
Task labels overlap; most natural question-family equivalence remains
unreviewed. These are not117 independent random samples or three independent
judge replications of the same question.

Local generation: `gemma4:e4b` general background, NuExtract3-Q8_0 extraction;
existing pinned Qwen encoder/reranker and DeBERTa source support. Cloud
answerer `gpt-6-luna` using provider-default temperature; judge
`muse-spark-1.3-contributor`, `opencode-muse13` Responses, both display orders.
Current answer-pair qualification is pending. No Laya model participates.

### Answers, preferences and context cost

Of468 planned answer records, **456 returned successfully and12 ended in
`CloudCompletionError` with `incomplete` status**: full113/4 successful/error,
no-Codex114/3, warm-vector113/4, recent116/1. The stored receipt does not establish
whether an output/reasoning cap caused the incomplete responses. Errors are
ungraded, not incorrect answers or ties. Every planned record is processed.

The following are **diagnostic Muse judgments on115 older occurrences**.
“Correct” excludes partial, uncertain and ungraded; denominators include all
planned occurrences. Full answers are identical across comparisons but their
judged grades can change with comparator.

| Comparison | Full correct | Control correct | Full preferred | Control preferred | Tie | Uncertain preference | Ungraded |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full vs direct Codex evidence off |74/115|65/115|23|13|52|22|5|
| Full vs ICE warm-vector control |73/115|68/115|21|18|47|23|6|
| Full vs recent history |79/115|19/115|83|7|14|7|4|

Across all117 including BEFORE controls, absolute grades
correct/partial/incorrect/uncertain/ungraded are:

| Contrast | Full | Control |
|---|---|---|
| no-Codex |76/7/12/17/5|67/10/15/20/5|
| warm-vector |75/9/10/17/6|70/10/10/21/6|
| recent |81/5/14/13/4|21/18/64/10/4|

Paired definitive correctness on the115 older occurrences,
both-correct/full-only/control-only/neither: no-Codex56/9/3/13,
warm-vector56/8/5/11, recent11/63/5/13. Other rows are unresolved; do not silently
drop them to quote a cleaner total. The private-history stratum has33 older
occurrences: full/control correct22/15 versus no-Codex,20/19 versus vector,
24/1 versus recent. Synthesis24 has full9 vs vector11 correct with substantial
uncertainty/errors. Sparse, overlapping strata cannot establish a general winner.

Mean estimated total prompt tokens on115 older occurrences:
**full21,909.4; no-Codex21,663.0; warm-vector21,464.3; recent5,752.8**.
Across117, means21,882.2/21,639.4/21,440.5/5,848.1 and medians
18,957/18,590/18,507/5,799. Full costs about2.1% more than warm-vector and3.8×
recent on the older panel. Successful full provider inputs have median18,333
tokens; common-tokenizer estimates and actual provider usage are different
measures. Failed/retried requests have incomplete usage, so this is not a total
cloud billing calculation.

Interpretation: strong case-specific evidence that v3 accesses useful old
memory beyond recent history; a modest diagnostic direct-Codex gain; **no
established dominance over vector or better memory at lower context**. The
warm-vector control retains ICE's reader policies; no independent bare-vector
baseline was run. Direct-Codex omission inherits graph-created state and query
effects; it is not an all-graph writer ablation.

### Judge reliability and repeated probes

Relative order consistency among117 pairs: no-Codex90, vector88, recent105;
absolute pair-grade consistency83/82/94. Of111 full answers graded in all three
contrasts, **36 receive different final full-answer grades** across contrasts;
75 agree. This instability is large relative to the vector correctness gap.
The current combiner exposes disagreements as uncertain; it does not qualify
the underlying rubric. Some reviewed questions remain ambiguous between general
advice and recalling historical assistant advice. Source linkage alone cannot
settle that intent. No single certified full-ICE accuracy is inferred.

Two reviewed development-repeat families were correct for full/no-Codex/vector
both before and after leaving recent history; recent-only changed from correct
to incorrect for both. AFTER source ages were78 and102 turns. Full prompt cost
increased1,340 and3,296 tokens. This is useful individual retention evidence,
**not final semi-LSREP, genuine calendar retention, or two independent users**.

### Compression, source survival and component use

The trace records1471 `written` events,1180 lossless flags and **1471 raw
injection flags**. There are986 nonempty turn summaries: **all986 have nested
unknown/SupportInputError verdicts, none supported**. Of980 nonempty abstracts,
9 have supported/model-score verdicts and971 unknown/SupportInputError.
462 summaries clear term-coverage0.7, but none clear source support. The deployed
verifier checks complete attributed source plus candidate against a512-token
bound; long inputs never reach model scoring. Unknown correctly retains raw
evidence, but this corpus gets no approved turn-summary substitution.

The report's `post_flight_writes.summary_support_unknown=0` is **incorrect for
that label**: its implementation tests whether the entire container is None,
not the nested verdict status. Keep that original report immutable and derive a
corrected version during repair. Unknown model_score, overlength input,
missing verdict and absent candidate need separate denominators.

Snapshot notes:1395 conversation notes,1394 source-mode and1 supported-mode;
265 batch notes, all source-mode. Eight batch summaries exist. Claims can still
supply shorter exact source evidence; these counts do not mean every possible
compact representation is absent.

On the115 admitted older probes,193 gold-source occurrences yield185 generated,
170 ranked,136 at fragment rank≤5,148 at≤10,164 budgeted,140 selected and29
visible through source-mode notes; selected-or-note union166. Distinct-source
rank≤5/≤10 is146/159. **These remain source-ID metrics.** In an inspected stable
failure, the correct parent source ranked first and was selected, but the
required historical code value occurred in none of the candidate fragments or
the frozen final prompt. Its complete original remained stored. This establishes
answer-bearing selection loss without publishing the private source/value.
Other stable misses include no candidate and selected-evidence loss; a correct
reply still needs separate evidence-use review. Raw replay candidate metrics
include excluded labels and must not replace this admitted denominator.

On all117 scored full prompts, selected fragments comprise2062 episodic
(1111 hybrid,289 BM25,662 vector),201 Codex,2 batch-summary,0 procedural or cold.
Selected Codex text contributes55,439 estimated tokens, about2.2% of total
prompt tokens. The procedural store has95 patterns,2 active,6 with more than
one reinforcement. Zero selected procedures identifies a utility gap; it does
not identify whether activation, matching, ranking or packing is responsible.

### Graph and maintenance

Snapshot counts:22,826 claims;11,559 edges;12,600 entities;11,674 claim links;
13,365 graph events;28 relation-gap rows;10 compaction snapshots;21 clusters;
1470 episodic-cluster links;1471 originals;2038 chunks. All edges have links,
and all11,674 relation-verification receipts say supported. Claims include
18,904 assistant and3922 user assertions. These are internally verified
source assertions, not independently established relation/world truth.

Graph connectivity over active edges:11,551 active,8 expired;2 negated;
2409 undirected components,7 isolated nodes,10,352 degree-one nodes (82.2% of
12,600); largest component6518. Alias-like name variants remain separate;
their identity still needs source review. Extraction-confidence tiers:
1642 at0.9,669 at0.7,9248 at0.35. The direct-read floor is0.5 and access cannot
raise a low-confidence edge across it. Claims remain searchable. No evidence
here authorizes deleting the80% low tier or forcing graph connectivity.

The seed records790 scheduled job calls: cluster assignment224, merge50,
conversation summary71, batch summary71, reflection71, maintenance agent21,
each of three decay jobs89, compaction15. Twenty-one agent passes inspect1000
items, touching508 distinct reconciliation items (at most twice): **zero model
decisions, applications or proposals**. All touched old/new source pairs have
synthetic import timestamps. `_reconciliation_evidence` requires original
timestamp authority and rejects these before the decision model. This is an
eligibility/fixture restriction, not a measured model failure or an infinite
retry of one set of50 items. Priority scans consume their cap before later
detectors. The final pending review queue contains8152 rows
(7641 reconciliation,120 slot-update,391 new-cluster proposals).

Reflection left1750 nonempty entity descriptions and109 session summaries;
semantic precision of these outputs and the21 cluster names remains unreviewed.
Compaction changed state in4 calls, compacting1259 events into10 snapshots.
Recorded job elapsed sums include conversation-summary41.9min,
reflection35.2min, cluster-assignment13.1min and batch-summary2.0min. These are
job totals, **not whole-campaign throughput, peak VRAM or a serving benchmark**.

### Degradation and limits

There are81 terminal degraded local calls:58 post-flight extraction-output
errors,3 post-flight incomplete completions,20 incomplete conversation folds.
The144 failed attempts include retries:116 extraction,8 post-flight incomplete,
20 fold incomplete. Thus1410/1471 turns report complete post-flight. Among117
admitted prefixes:2 clean,14 with degraded gold sources,101 degraded elsewhere.
Two clean cases cannot estimate healthy-system quality. A zero fatal-failure
list at completion is not a zero quality-failure rate.

The replay anchors1471 source-time scopes and550 explicit SQL-NOW statements.
Recorded selected lineage has no future/unresolved source occurrence, but no
cold rows or cold retrieval were exercised. Slots, bookmarks, projects and
document workflows are not represented. This synchronous recorded-response
schedule does not certify live asynchronous/idle timing or local foreground
residency. It does exercise historical preflight/exposure, original-response
storage and real local memory jobs. Diagnostic probes do not write memory.

**Decision:** preserve r4 and repair its demonstrated compression, evidence
selection and measurement defects; investigate the source-backed graph,
procedural and authority restrictions with bounded controls. Then tune and
freeze before final semi-LSREP plus oracle. The plan and all29 dependent-item
owners are in [V3_POST_RESEED_REPAIR](specs/V3_POST_RESEED_REPAIR.md). No whole
roadmap item is closed merely by these diagnostic counts.

## 2026-10-07 — v3 byte-stable completed-answer resume and preserved judging

Actual r4 logs show an input identity refusal at the judge phase, after the
maintainer completed1471 original turns,259 checkpoint prompts and all four
117-record answer arms. The partial judge contains three complete pairs, seven
returned orders and an unconfirmed eighth order reservation. Muse Spark1.3,
judge code/rubric, transport and recovery hashes all match; only the two answer
file hashes differ. Successful retries kept a temporary UnconfirmedCloudCall
type. The next answer-stage resume falsely added degraded_final to four full
successes and three no-Codex successes, then rewrote those finalized files.

Removing only those false disposition fields reproduced BOTH original judge
input SHA256 values exactly. `repair_judge_inputs.py` verified the unchanged
judge identity, acquired campaign/answer/judge locks, archived original inputs
and untouched judge state with durable receipts, restored proven bytes, and
verified the outputs. No old identity or grade was edited. The seed, snapshots,
answer text/source labels, genuine faults and all seven returned orders survive.
Full/no-Codex input hashes are now9039f97f/33925244 respectively, matching the
original partial state. All private originals/receipts remain in r4's logs.

Completed answer reruns now remain byte-stable after receipt validation; new
successes clear request reservation error metadata, and terminal promotion
requires an actual error. Progress counts actual failed rows rather than stale
success dispositions. A closed exact answer-runner transition admits the
already completed old artifacts read-only, with every other identity intact;
old partial files and changed models/adapter/inputs remain refused. New artifacts
pin compatibility helper/registry bytes too. No production code/settings/model
role changed; answers remain GPT-6-Luna and judges Muse Spark1.3 Responses.

Validation: **618 disposable smoke passes in34.70s**, five existing warnings;
16 new recovery/composition cases are included, not an additional independent
sample. An earlier89 focused passes and617 smoke passes precede the final small
archive-parent-fsync/campaign-lock controls. Composition uses actual answer and
judge runners with mocked network: one recovered retry, a terminal answer fault,
interrupted second judge order, completed upstream rerun and missing-order
continuation. Closed-transition negatives cover changed trace/model/adapter,
partial/failed/undeclared outputs; repair negatives cover changed text, changed
judge and active campaign/answer operators; already-restored inputs are reusable.

All FOUR actual r4 answer arms passed the real runner's receipt/label preflight
and completed resume with byte/mtime identity unchanged and a model-construction
trap. Returned answers/errors: full113/4, no-Codex114/3, vector-only113/4,
recent-only116/1. This is456 returned answers and12 genuine terminal failures
among468 planned records, not a correctness score. A private copy of actual
judge state passed the real paired-input and pending-order preflight up to the
next missing request, with a network trap. Three completed pairs/seven returned
orders were reused; the original judge bytes are unchanged. These checks made
ZERO API calls, launched no campaign and did not restore an experiment database.
The maintainer resumes the same r4 command/directory. Independent judge
qualification and memory-quality review remain open; score_of_record=false.

## 2026-10-06 — v3 Muse judge profile without reseeding

The maintainer questioned the v3 judge before resuming r4. Actual PROBE_MODEL
was `deepseek-v4-flash`, and r4 had no judge artifacts. This was a legacy paired
judge pin, distinct from the selected v2 LongMemEval judge: Muse1.3 through
Responses. Prior small Muse-family human-label calibration favored Muse73%
versus gateway DeepSeek v4 Flash60%; the v3 DeepSeek pilot was only three
all-correct human pairs (12/12 factual grades,3/6 preferences). Neither result
establishes current v3 paired-answer superiority or independent qualification.

Current provider catalogGET returned200 and lists both `muse-spark-1.3-contributor`
and `deepseek-v4.1-flash`; [official OpenCode Go documentation](https://opencode.ai/docs/go/)
also lists both. New manual bundles/current r4 now explicitly select
`judge_profile=opencode-muse13`. Only judge children receive ICE_JUDGE_PROFILE;
global .env/PROBE_MODEL remains frozen and old unprofiled tools retain their
declared legacy route. Reuse the existing cloud TextGenerator for Responses,
with ICE user-agent/stable session, explicit completion status and usage, no
hidden SDK retries and unchanged complete-source rubric/both orders. An explicit
`opencode-deepseek-v41-flash` alternative uses the exact available v4.1 ID;
there is no automatic model fallback or silent old-artifact migration.

Judge/calibration resume identities now bind selected model/profile/endpoint/
decoding/transport bytes. Raw verdicts retain response IDs/status/usage. Parent
status/report expose the selection. Persisted attempt/error/access/outage
policies are unchanged. Two actual cloud requests on one synthetic public
port-choice pair returned correct/incorrect with A preferred, then
incorrect/correct with B preferred when swapped. The shared v3 judge request
was used; no raw personal corpus was sent by this health check. This is endpoint,
schema and elementary discrimination evidence, not population accuracy or an
independent v3 calibration. V4.1 has catalog/mock transport evidence only; no
live v4.1 judgment or comparison was run.

Validation:89 focused passes overlap with **602 disposable smoke passes
in42.36s**, five existing warnings. SDK mock transport checks Responses versus
Chat Completions, exact model IDs, full-source marker, session/UA headers,
completion refusal,500 one-call behavior and quota operator pause. Parent child
controls ensure the profile reaches judge only. Resume identities differ across
models/endpoints/profiles. The original private campaign configuration is
archived and only judge_profile was added; no previous judgment existed.

Read-only actual r4 continuation verification still matches the registered seed
code digest0870efc, all8 input files,259 planned prompts, both local writer
manifests and full settings identity. It retains1434 durable turns/213 probes.
No actual experiment DB restore, full campaign, corpus answering or corpus
judging was launched. Independent judge qualification remains pending and
score_of_record=false. GPT-6-Luna answering/local writers/publication freeze
are unchanged. Private selection/readiness/health artifacts are in logs and the
existing r4 directory; no global setting or production file was changed.

## 2026-10-06 — v3 clean prompt controls and second preserved continuation

The maintainer's r4 paused at1434 durable originals (1119+251+64),213 saved
probe contexts, during the third-history turn65 probe batch. Its recent-only
control got a temporal empty-window/nearest-era fragment from a direct SQL
helper outside the disabled legs. The zero-fragment assertion correctly
rejected comparison contamination. A separate low-confidence wide-net branch
also bypasses the normal leg wrappers. These are instrument faults, not model
outages or evidence that the store lost its original turns.

Recent-only now keeps shared recent budgeting but bypasses the entire search;
its final retrieval flag is false while the B2 prior remains recorded.
Vector-only excludes temporal notes and follows the normal warm-vector leg
under low confidence. Full/no-Codex helpers and all ingestion/derivative writers
are unchanged. An audit of all213 committed contexts found zero recent-only
selected/budgeted/ranked/generated fragments or source-note IDs, zero selected
off-vector legs and zero selected Codex/timeline fragments in no-Codex.
The screenshot's228 includes15 provisional probes in the unfinished tail.
They must be archived/rebuilt on normal resume, not credited as durable.

The second closed registered transition changes only `seed_v3.py` and
`replay_checkpoint.py`, from code digest
`4fa0d72a93cee5dd75b7b41c4fdbc36026a6e9143d96a59b7f8e657d24d150ed`
to `0870efc6d86b04c29509d2edca857419bd3fd5c9edbe686751a362513c47f0a2`.
Checkpoint snapshot Git850df12 reproduces the old digest; original header Git
predates the first continuation and cannot identify this second boundary.
Distinct identity-bound receipt names preserve the legacy1120-turn receipt,
archives and both trace boundaries. Completed replay verification requires an
ordered chain of exact registry transitions, correct counts and identical
non-code identities. Unregistered tool/writer/configuration changes still refuse.

Actual preparation saved an independent committed-prefix copy plus hard-linked
immutable checkpoint files. The original pointer, recovery manifest, store and
trace remain unchanged. Read-only actual runtime verification matches all eight
input digests,259 planned prompt identities, both installed writer manifests,
settings/database/model identity and the verified archive receipt. No campaign,
cloud call or actual experiment DB restore was launched. Resume the same r4
command at third-history turn65;1471 originals/259 prompts remain the plan.
Private audit/receipt artifacts are under the existing r4 run directory; test
logs are `logs/z1-control-{path,restore,repair-smoke}-2026-10-06.log`.

Validation: focused42 overlap with **592 disposable smoke passes in44.52s**,
five existing warnings. A separate synthetic PostgreSQL/shared-preparation
control uses fixed embeddings, an explicit8192-token fixture window, disabled
source judge/reranker and empty non-vector model legs. It proves temporal
nearest-era notes and wide-net fragments occur in full/no-Codex, recent performs
no similarity query, vector stays on its leg, scoped thresholds restore and
all35-table store fingerprints remain unchanged. This is path/control integrity,
not trained-model accuracy, production serving capacity or answer quality.
The initial fixture used a nonexistent ORM token_count field; it failed before
retrieval and is not counted. A second actual-SQL fixture restores all35-table
fingerprints through two archived continuation boundaries, retaining both
receipts/prefix copies and unfinished tails. Its synthetic code identities are
fixture-only; exact real Git/file hashes are verified separately above and in
registry refusal tests. An initial readiness invocation miscalled keyword-only
load_plan; it mutated no state and the corrected verification passed.

No new memory-quality rate, throughput improvement or judge qualification is
claimed. Content/output-length failures remain degraded quality evidence for
post-seed review/tuning. Version2 paper results and publication freeze unchanged.

## 2026-10-05 — v3 responsive-output pause and verified instrument continuation

The maintainer's r4 paused at 1120 durable originals (1119+1) with 82 historical
probe contexts. The cause was the conversation-summary worker's third successive
`IncompleteCompletion(length)`, after first-history turns 1070/1095 and second
history turn 1. Five summary jobs had failed; 29 post-flight calls were degraded,
mostly `ExtractionOutputError(length)`, with one missing source sentence.
These are responsive output failures, not proof of an unavailable provider.
Summary source notes still ask up to 250 words under 400 output tokens; specialist
extraction still uses 3000 output tokens. No output budget or memory writer was
changed in this repair, so these failures remain explicit quality/tuning evidence.

Local transport streaks now count only recognized connection/timeouts/temporary
server faults. A responsive local content failure resets that streak while
retaining every failed/degraded receipt. Actual saved-state reclassification
kept all 34 degraded records and cleared only the false summary-outage count.
Non-code identity remains strict. All pinned writers and other tools match the
original Git baseline; only the two reviewed recovery tools differ. A closed
exact old/new digest registry prevents arbitrary compatibility approval.
Preparation archives the original immutable checkpoint files with hard links
and independently copies its committed trace prefix; original DB, trace, pointer
and manifest remain unchanged. Resume uses normal SQL row/hash verification and
records the instrument boundary in trace/report, never an edited old manifest.

Final disposable smoke: 578 passed in 37.66 s, five existing warnings. Focused
36 controls cover responsive/transport failures, legacy streak reclassification,
exact registered code acceptance, settings/writer/prefix/archive refusals and
trace-bound instrument changes. Earlier 577 full pass overlaps; no independent
samples are added. Private logs: `logs/z1-transport-final-smoke-2026-10-05.log`,
`logs/z1-transport-final-focused-2026-10-05.log`. Actual four-turn local transport
fault/resume control retained three originals/probe before outage and processed
only turn 4 after restore: `logs/z1-transport-worker-final-2026-10-05.{log,jsonl}`.
Its first attempt was invalidated by editing pinned code during the disposable
test; strict identity correctly refused. That attempt is uncredited; the final
fixture ran with code frozen. Test databases were removed.

Actual r4 continuation preparation/validation passed with 1120 retained originals
and 82 saved probes, no DB restore or campaign launch. Actual resume-time
configuration identity, all eight source/model/schema/repeat file digests and
installed local writer manifests also match the receipt; private readiness:
`logs/z1-v3-manual-2026-10-04-r4/continuation-runtime-readiness.json`. Receipt/archive are private
under `logs/z1-v3-manual-2026-10-04-r4/seed.recovery/`; preparation log:
`logs/z1-r4-continuation-preparation-2026-10-05.log`. No live cloud calls, memory
writer/model/configuration/parallelism changes or push. These checks establish
tested recovery/instrument compatibility, not complete replay, throughput,
independent judge qualification or supported answer gain. Summary/extraction
budget quality remains for the agreed post-seed output review/tuning.

Concurrency inspection distinguishes cached weights from GPU residency and
parallel inference. Encoder remains a singleton; reranker/NLI cache CPU weights
and move for guarded inference; classifier/MicroNER are small shared-encoder
heads. Existing GPU job lane and per-model locks are not a complete shared
residency budget. Bounded independent work within one turn may be a future
measured optimization; historical turns must remain ordered. Ollama confirms
parallel contexts multiply memory requirements and concurrent loads need to fit
([official concurrency contract](https://docs.ollama.com/faq#how-does-ollama-handle-concurrent-requests)).
The earlier live GPU-utilization snapshot was 96%, not evidence that adding
parallel calls speeds this workload. No residency/latency experiment was run.

## 2026-10-04 — v3 turn 80 source copying and isolated-failure recovery

R3 failed twice at turn 80 after restoring its 70-turn checkpoint. The third
campaign-only attempt was stopped gracefully with SIGINT after verifying its
process group; its interruption receipt and old manifests remain unchanged.
Actual local role-unit capture reproduced one user/32 assistant NuExtract rows
in 29.467 s: 31 assistant quotes literal, one 212-character quote differing only by
first-letter capitalization (211 remaining characters exact). Private receipt:
`logs/z1-turn80-actual-extraction-2026-10-04.json`; raw source stays ignored.
An initial generic similarity matcher obscured the localized difference; direct
inspection of the actual source and copied quote established the cause.

Shared v3 comparison now resolves unique case/whitespace copies back to original
bytes. Unsupported typed proposals are isolated before graph writes, preserving
original chunk evidence; malformed/incomplete executions still fail. Saved
actual completions through production parser/writer/reader/NLI stored 33 exact
original claims, 20 source-supported edges and withheld two unknown relations
in 20.458 s. Original case was stored/retrieved. Private receipt:
`logs/z1-turn80-writer-control-2026-10-04.json`. This is one regression control,
not independent graph truth, answer quality or a new corpus measurement.

New manual worker/cloud continue policies retain isolated model faults as
explicit degraded sources/ungraded ERRORs. Post-flight/cloud calls have two
attempts; periodic jobs get one per due cadence because commits may be partial.
Three successive degraded worker/cloud invocations pause; source/schema/DB/
identity/preflight/probe/unknown/access failures remain controlled pauses.
Original-turn coverage, successful derivatives and attempted versus successful
cloud output have separate status. Faults stay in denominators and prefix/gold
source strata; no completion key/answer/grade is invented. Cloud reservations
are saved before sending; interrupted unconfirmed requests consume attempts.
Parent child cap is two total, superseding the earlier three-attempt policy.

Final disposable smoke: 564 passed in 38.06 s with five existing warnings. Earlier
focused 70 (source/recovery), 47 (worker/validation), 77 (legacy cloud boundaries)
and 95 (combined fault controls) overlap and are not independent samples. Logs:
`z1-turn80-focused-2026-10-04.log`, `z1-isolated-worker-focused-2026-10-04.log`,
`z1-cloud-fault-focused-2026-10-04-r2.log`,
`z1-combined-fault-focused-2026-10-04.log`, and
`z1-launch-final-smoke-2026-10-04.log`, all under ignored `logs/`.
Earlier full passes (37.11 s and 44.71 s) overlap. A later progress fixture
incorrectly expected a committed degradation to vanish on checkpoint restore
(1 failed/563 passed). The corrected control retains the committed fault while
discarding an unfinished one; all seven progress controls and the final full
suite pass. This was a test-expectation mistake, not evidence of clean processing.
The first cloud-focused invocation named a nonexistent test file and ran no
checks; no pass is credited to it. No live cloud call was made.

Actual four-turn synthetic fault/resume control (real preflight/writer/postflight,
local models, one read-only as-of probe; periodic cadence disabled for this
fixture) exhausted six injected Codex attempts, preserved/checkpointed originals
1–3, paused for outage, restored all 35 table identities and processed only turn 4.
Its probe's degraded-gold metadata reflects only its historical prefix. Log /
trace: `logs/z1-worker-fault-path-2026-10-04.{log,jsonl}`; final changed-code
rerun also passed at `logs/z1-worker-fault-path-final-2026-10-04.{log,jsonl}`.
These runs overlap, not independent samples. Actual SQL periodic control captured a
committed partial rewrite with IncompleteCompletion, preserved before/after
rows, recorded failure separately from last success, and did not replay within
cadence: `logs/z1-periodic-fault-sql-2026-10-04.log`. These controls test recovery,
not memory quality, final asynchronous scheduling or representative outage rate.

Actual 70-turn checkpoint copy plus synthetic next-turn interruption verified
35 tables, 17.45 MB dump, checkpoint 71 restore, retained failed tail and two rolling
generations. Captures took 4.213648/4.124807 s. Private final receipt:
`logs/z1-checkpoint-granularity-control-2026-10-04-r4/receipt.json`.
Three setup fixtures were not credited: migrated/ORM column-order fingerprint
difference, vector extension removed with the test schema, and missing nonnull
fixture context. Corrected test used frozen campaign DDL and complete synthetic
fields, not weakened manifests. Per-turn snapshots reduce prefix replay, but
cost grows with store size; final-store and whole-campaign speed remain unmeasured.

Fresh `logs/z1-v3-manual-2026-10-04-r4` is initialized/prepared only. All five
reviewed packet copies are byte-identical to r3; admission validates 117 cases,
1471 original pairs/259 frozen prompts. `prelaunch-validation.json` and
`restart-preparation.json` retain current policies and packet hashes. No full
seed, owned campaign database or cloud stage was launched. Source/answer review
is complete, independent judge qualification pending; score_of_record remains
false. Roadmap counts/research gates unchanged. Full execution is maintainer-run;
end-stage conditions remain LME oracle and semi-LSREP only. Main-local commits,
no push under the active freeze. [Current audit](reviews/2026-10-03-v3-campaign-fault-audit.md).

## 2026-10-03 — v3 turn 54 source alignment, bounded recovery and reload cost

The r2 manual campaign, launched by the maintainer, processed 53 turns with a
durable 51-turn checkpoint and 5 saved probes before post-flight failed on turn 54.
No agent stop/kill/signal was issued. Actual background-NER/NuExtract replay of
the failing source returned three nullable rows, with one source quote differing
only by collapsed whitespace. The earlier null-field repair had not covered
this copying difference. Whitespace-only alignment now resolves to original
bytes; changed content or distinct ambiguous original spans remain unsupported.
An actual local-model source-unit writer/reader control committed three
attributed claims, zero graph edges and a completion key, and retrieved the
original spacing. It took 17.488 s including model/NER/NLI startup. This is one
regression case, not a truth-rate or throughput sample.

Codex/procedural post-flight stages now progress independently before propagating
failure. The live runtime already catches/retries jobs; the serial instrument
had bypassed that behavior. Coordinator recovery now classifies only fresh
persisted failure metadata, gives known transient/local-output failures at most
two retries after 2/8 s, and restores the seed checkpoint before every retry.
Each attempt is fsynced; unknown/schema/identity/resource/quota/authentication
problems remain explicit operator pauses. Cloud profiles have zero SDK retries;
no live cloud call was made. No failed job becomes a completed turn or grade.

The actual foreground route also reproduced a cancellation bug: closing at the
first status left its generation-in-flight count at 1 because its finally had
not begun. The flag now starts immediately before the protected generation
try. Actual before-repair route check failed; after-repair route/transport checks
passed 6/6, including status cancellation, content cancellation, successful
native output, upstream context failure and compatible-provider fallback.

Four identical native frame requests under keep-alive policies 0,0,-1,-1 took
3.543/6.771/6.409/3.213s. Provider load times were 0.329/3.522/3.197/0.307s.
The first retained call still loaded; the next retained call avoided roughly
3s of reload. Frames remained `not_supplied` for this request. Request judges
now retain their owned model until existing idle-drain release; serial seed
exit performs guarded owned-model cleanup. Background wall-time and native
load/prompt/evaluation telemetry were added. Reference: official
[Ollama chat API](https://docs.ollama.com/api/chat) and
[keep-alive FAQ](https://docs.ollama.com/faq). This tiny same-input control does
not establish full-run speed, maximum residency or the cost of other laptop
applications. Through turn 53, maintenance job time was 148.03 s and semantic
observer time 0.81 s. The screenshot's 28:03/51 was about 33 s per fully processed
pair, not just row insertion; no total-run ETA was qualified.

Validation: 101 focused parser/source/progress/recovery checks, 12 disposable
extraction/claim checks, 49 live-runtime checks and 76 focused coordinator/cloud
answer/judge checks passed (overlap; do not add them). Real Python child failure,
resume and persistent three-attempt pause controls used no DB/model/cloud.
The final broad suite passed 546 disposable smoke checks in 34.80 s, including
exit cleanup, actual route cancellation and the real urllib judge failure→
receipt→recovery boundary. Five existing SQLAlchemy deprecation
warnings remain; the disposable database was removed. This confirms the tested
recovery paths, not error-free full-campaign execution or improved memory quality.
A final privacy-neutral fixture rerun passed 12/12 DB checks. An actual source-unit
writer/reader rerun passed again in 14.728 s with three claims and zero edges.
The final privacy-neutral parser fixtures also passed 27/27 checks.
These reruns are not additional independent quality samples.
An editing mistake initially inserted the new DB test into another test's body;
inspection caught and repaired it before execution. No faulty test was credited.

Both failed attempts and r2's 51-turn recovery are unchanged. Prepared r3 only,
with byte-identical reviewed packet copies; 117 admissions, 1471 recorded pairs,
259 scheduled prompts. No full seed/cloud campaign was launched and no push was
made. Changed code requires the fresh writer identity; old manifests were not
edited to manufacture resumability. Research roadmap checkmarks/counts and
model assignments/tuning defaults are unchanged. Detailed boundary audit and
operator command: [fault audit](reviews/2026-10-03-v3-campaign-fault-audit.md).

Private receipts, bodies retained only under ignored logs:

| artifact | SHA256 |
|---|---|
| turn 54 actual extraction | `f2ee64a89e8376dd9ca48ec3a68f9258bcf2c7bdd8ceea031266777fb7f4b73a` |
| actual quote writer/reader control | `af51b6661b696f3f30a1421da405b20df529ff420e079258f5d9335f44ee0f79` |
| native residency control | `48dc2f3fdce2dc81e159a2ba5755050b4adf81d72fefc5ab55ca8b82c6e45418` |
| r3 initialization/copy receipt | `ac444bec6ea11a7d7625d92a40e262b331a8cd2bbd4c04fff298619218d0c49b` |
| actual quote writer/reader rerun, 2026-10-04 | `2e5a4434fa8cdf6b41d42709153b6d477b5caa84a5a909dbd11c50a3f1b73034` |
| final 546-check smoke log, 2026-10-04 | `d6829ade506f3d12f424da07f387402834bd78e9b90c931a791e81ff56eb94d7` |
| failed initial cancellation control | `000cfad67b9778fb8f85b7cd77a32dc420669fadd1804254bf34f8863b7bca7d` |
| repaired cancellation/transport control | `b8a044ee86fd6366d86d7393208d82ab6100a7b19d4db9396c768472e4740357` |

## 2026-10-03 — v3 manual seed crash, nullable-source repair and restart

The maintainer launched the original manual bundle; its seed stopped in turn4
post-flight with `ExtractionOutputError: invalid fact fields at index 0`.
Three turns had written/clock events, but the last durable checkpoint was the
initial empty state. The original database retains four turn rows, including
the unfinished fourth write. This was a parser/model-contract mismatch, not
a Python/venv failure. An actual extractor request with background NuNER
reproduced a subject plus exact source sentence and null relation/object.
A request without that actual NER context returned an empty array instead;
the simpler request did not reproduce the failure. NuExtract3's official
[model card](https://huggingface.co/numind/NuExtract3/blob/a7f03ef71dc97c726ce4a7f7de41640f2fc5f308/README.md)
documents null as an absent field. The earlier source-only repair covered null
objects alone; it had not qualified this shape. No source bodies are published.

Updated the repair contract first. Template-only nullable triples now retain an
exact attributed original sentence, with every triple key present and nonnull
values nonblank strings. They cannot canonicalize, reinforce or create edges.
Absent/wrongly typed fields, unsupported quotes, bad polarity and incomplete
completions still fail. 25 parser checks, seven disposable claim-writer/reader
checks and six standalone extraction-completion/retry checks passed. The latter
cover empty success, later-chunk rollback, privacy, cooperative yield and
post-flight retry despite already completed density evaluation.

Two real local-model controls replayed the same first four originals in fresh
test databases with E4B, NuExtract3-Q8_0, background NuNER, the deployed
classifier/encoder/reranker/NLI and all ten periodic memory jobs. Both finished
turn4 with a retained source sentence and no fabricated edge for that output.
The second control saved four durable turns and resumed with identical written rows and
matching complete-store fingerprints. These are short execution controls, not
answer quality, all-corpus qualification, latency or peak-VRAM measurements.
The first fixture incorrectly demanded byte-preserving resume of a limited
replay; a partial run legitimately appends resume/final receipts. Corrected the
fixture and reran. All disposable databases were removed.

Private actual-response receipt: `logs/z1-crash-actual-extraction-2026-10-03.json`,
SHA256 `c0ada7fb50ea994873faa0fd4a757b38aa607e264334a51be0987d58f74ea75a`.
Passing four-turn trace: `logs/z1-crash-four-turn-control-2026-10-03-r2/seed.jsonl`,
SHA256 `9908f9b27c90c4214c37900dddee17d88265244aa829018b7a87911a3e43a8dd`.
The original `logs/z1-v3-manual-2026-10-01` trace, recovery pointer, config,
stage status and label/repeat packet hashes are unchanged. Its owned store is
retained. The repaired writer uses prepared `logs/z1-v3-manual-2026-10-03-r2`
with byte-identical reviewed packets and the same replay/model/answer policies,
but a fresh identity/database name. No new database, seed or cloud calls were
created/launched by preparation. Real catalog validation admits 117 occurrences;
progress targets remain 1471 turns/259 frozen probes, source review pending 0.
Private preparation receipt SHA256
`ab174a0cae6dda96f7836d2891bf44fa8fcdfdbf9d4d012213e0dd97ec96ded7`.
Never alter an old checkpoint's pinned code hash to resume a changed writer.

## 2026-10-03 — v3 saved-work progress and later-stage fault audit

The manual coordinator now observes artifacts in a parent thread, retaining the
existing subprocess calls and child arguments. A terminal bar shows stage/arm,
processed and durable turns, frozen checkpoint probes, successful saved answers
and judge orders; snapshot/report use indeterminate elapsed work. JSONL reads
consume only complete events, reset after restored/truncated prefixes and
deduplicate turns/probes. A saved first judge order counts once when the second
order fails. Logs remain private files; failed/interrupted stages retain status
and show a concise notice. This presentation does not modify replay identity,
model inputs/decoding, writes or cadence. A real subprocess-write control and
a real TTY display control advanced counters; synthetic display controls make
no model, database or cloud calls. The four-turn real replay also exercised it.

The audit found that nonempty cloud text, or parseable judge JSON, previously
could be accepted despite an explicit provider noncompletion marker. The shared
cloud adapter now rejects non-`stop` chat finish reasons and non-`completed`
Responses statuses, and successful answer receipts retain available completion
metadata. Missing compatibility metadata remains unconfirmed. The judge rejects
explicit non-`stop` completion before parsing. Existing failure/resume paths save
errors, retain earlier successes/orders and avoid quota retry loops. No prompt,
generation ceiling, model assignment or temperature policy changed.

Validation: 79 focused provider/answer/judge/coordinator controls passed, followed
by **522 disposable smoke checks** (five existing deprecation warnings). Counts
overlap; they are not independent experiment samples. Controls include all five
parent-stage failures, empty/transport/incomplete answers, parseable-but-truncated
judge replies, first-order reuse after second-order interruption/outage, quota
failure, partial JSONL, checkpoint failure and changed-identity refusal. The first
smoke pass had 514 pass/one fixture failure: its dummy private-repeat packet had
mocked label validation but not the new read-only progress plan reader. Added
the reader mock; actual packet/privacy validation was not weakened. An initial
scratch import used a nonexistent helper and failed before any model call;
it was corrected for the actual-path reproduction. No full campaign or live
cloud request was launched by this audit. Independent judging, semantic output
review and actual supported-answer gains remain unmeasured.

## 2026-10-03 — v3 complete source/answer adjudication (final r3)

All 255 frozen base questions have complete-history-through-cutoff dispositions;
0 pending. Native 131: 36 valid, 77 invalid, 18 uncertain. Linked 124: 77 valid,
25 invalid, 22 uncertain. Total 113 valid, 102 invalid, 40 uncertain. All imported
original histories were read fully (1119/251/101 turns), preserving source bytes;
whitespace-only display normalization retained all words. Third-history 88–101
was read after its cutoff 87 reviews were finalized and did not alter those keys.
Every earlier label excludes future evidence. 248 reviewed key overrides correct
or qualify originals; seven keep their reviewed catalog keys. Valid source lists
contain only older targets; recent supporting context is not an old-memory hit.
113 valid base cases are 31 private, 26 mixed, 33 assistant-history and 23 public
controls; by history 40/67/6. Overlapping task counts are 80 episodic, 40 procedural,
24 summary, 21 relation, 16 temporal, 12 update, 16 negative and one abstention;
zero valid multi-hop. These are coverage counts, not independent samples or
successful answers. Independent human qualification and output-specific truth
audits remain separate. Invalid/uncertain rows are excluded honestly.

Immutable private `source-reviewed-labels-2026-10-03-r3.json`, SHA256
`a049dafb880f348267a8621aa10977efe7217597795f607d1dad019288e68439`;
receipt `source-review-checkpoint-2026-10-03-r3.json`, SHA256
`0d5e887ef99c0ec74c3e4a18197919c77eefa1b9034eae53f63125eed8ed56b5`.
Both live under ignored `logs/z1-v3-manual-2026-10-01`; earlier receipts remain
unchanged and the final receipt pins its predecessor. Source IDs, original
histories, metadata, answer keys and bounds passed the real campaign validator.
Final schedule overview SHA256
`93c9e02b91badb2056987ec610384c21332f3d8d10c76ce3c5de6e81794c8c0e`.
The actual plan is 1471 recorded turns, 39 checkpoints and 259 scheduled prompts
(255 base plus four authorized repeats). 113 base admissions plus four repeat
occurrences plan 468 answers/702 both-order judge requests before retries.
No full campaign or cloud completion was launched; these counts do not prove
better memory, lower prompt cost or calibrated answer judgments.

## 2026-10-03 — v3 final prelaunch instrument sweep

The campaign status no longer says completed source reviews are still missing.
The seed now freezes each initial summary/abstract and original-body hash, plus
exact added/removed/changed semantic rows before/after periodic jobs. Explicit
watched tables, composite keys and source/manifests support later inspection of
rewrites that preserve row counts. Vectors and repeated original bodies are
omitted from the observer but retained in complete snapshots. Separate real
observer/job timings declare recording overhead; this is neither a complete
transaction log nor a semantic correctness metric. The spec was updated first;
no production code, job scheduling or memory write policy changed.

Validation: 13 focused status checks passed, then 498 disposable smoke checks
before telemetry and 499 after telemetry (5 existing deprecation warnings).
Actual schema bootstrap/reattachment confirmed 35 empty tables with production
indexes/defaults/constraints and safe ownership/drift refusal. Actual SQL output
capture detected a summary rewrite with unchanged aggregate counts; the actual
procedural-decay callable through the replay boundary recorded deactivation.
The first SQL fixture used a nonexistent Conversation.title and failed before
any capture; corrected to the current ORM and rerun successfully. This is a test
fixture error, not a measured production failure.

Actual local-model two-turn replay was interrupted after a committed second
write, then resumed. Both the initial control and the telemetry-enabled repeat
passed: first-turn identity preserved, unfinished second write restored/replayed
once, failed tail retained, all 10 registry memory jobs exercised. The final
fixture recorded 79 changed semantic rows and 122.641 ms total observer time;
this tiny fixture is not a full-run latency/VRAM benchmark or output-quality
result. Model pins remained gemma4:e4b and NuExtract3-Q8_0; configured future
answerer gpt-6-luna and judge deepseek-v4-flash were not called. Disposable test
databases were removed. All source/label checks pass; campaign stages remain
empty. score_of_record remains false until independent qualification.

Private artifact SHA256 receipts:

- `logs/z1-v3-final-smoke-2026-10-03.log`: `618f9e4e3c5433c8ad1e1df77a742698af6d5e8e274795fdf8ea68d5064a0f34`.
- `logs/z1-v3-final-schema-sweep-2026-10-03.log`: `52b605714491c2704a9d439d00614d772be2db21d9e9f08121a2e6fd5893ee68`.
- `logs/z1-v3-semantic-trace-2026-10-03-r2.log`: `3fb6f35cf9400bec1e295ef82c69b7d0d10b5745fd9b16a0ab6a71a387c21fa3`.
- `logs/z1-v3-final-sweep-recovery-2026-10-03-r2.jsonl`: `daa7f73a4db16f74e2bf540ccaae66fa626ba49cc2f47a4cf087a57e4902c31b`.
- `logs/z1-v3-final-recovery-sweep-2026-10-03-r2.log`: `5b522f2033e663389d11f2b95e09f131c33e77c504bf550023298cf7f0e4d932`.
- `logs/z1-v3-final-prelaunch-status-2026-10-03.json`: `05f6239ad863b55801c38647006bedea5765fcabbbba6eca82d63a5185748e92`.

Final metadata-only prelaunch audit `logs/z1-v3-final-prelaunch-audit-2026-10-03.json`, SHA256
`12733ebcc07da03500b68ff0195479ce0afc52939bfbb4d20a59182a6ff8558f`.
No full 1471-turn replay, campaign database, cloud campaign or push occurred.
The manual guide separates reusable raw evidence from seeded output review,
additional controls/tuning and final LME oracle/semi-LSREP conditions.

## 2026-10-03 — v3 source adjudication checkpoint

Ground-truth preparation only: 153/255 base questions reviewed, 102 remaining.
Complete imported original review reaches 555/251 in two histories; third-history
adjudication remains pending. 66 native reviews comprise 21 valid, 40 excluded
and five uncertain; 87 linked reviews comprise 60 valid, 15 excluded and 12
uncertain. Ten structural-only early exclusions are not credited as reviews.
81 old-source admissions are 17 private, 17 mixed, 24 assistant-history and
23 public controls. 146 reviewed keys preserve immutable catalog provenance.
Later direct corrections override assistant drafts; speculative scientific
claims and proposed fictional details are attributed rather than treated as facts.
The actual catalog validator rejected a valid mapping containing recent support
among old gold targets. Corrected old targets retain recent support explicitly
as shared context; no recent fact receives old-memory credit.

Immutable private packet `source-reviewed-labels-2026-10-03-r1.json`, SHA256
`a32fa66cabbbe8e4c18dd3a48da90811813b2e95d58b232fa449468c877a30a3`;
receipt `source-review-checkpoint-2026-10-03-r1.json`, SHA256
`fe50288d1851f5a0459130bc3c0fb698e2e52afb7bf3e7daaa07ad50ef975607`.
Both live under ignored `logs/z1-v3-manual-2026-10-01`; the receipt pins its
predecessor and hashes unmodified read originals. Earlier artifacts remain intact.
Whitespace-only display normalization retained all source words.
Private schedule overview `logs/z1-v3-manual-schedule-overview-2026-10-03-r1.json`,
SHA256 `6facf0eb1deba3721c3ffd1ca887e0c1e51ef08634dbc4e0e88d5b886c2fa705`.
Read-only CLI status `logs/z1-v3-source-readiness-status-2026-10-03-r1.json`,
SHA256 `3c97b4cf12f401e57c229e84966e3b775578cbcfe4534d54bf382750ed177b5c`.
Actual catalog admission: 81 base plus four authorized development repeats,
85 occurrences; 340 four-arm answers and 510 both-order judge requests if run.
No full campaign, cloud request, production change or push. Review completion
does not establish better answers, lower prompt cost or human-qualified judging.
The unchanged instrument's latest disposable smoke remains 498/498.

## 2026-10-02 — v3 source review through the next two checkpoints

Source/measurement admission only; no full replay or cloud campaign.
Complete imported user/assistant review reaches 216/128 in two histories.
The fifth and sixth receipts add 42 source/answer reviews: 88 total, with 28 native
(six admitted, 22 recent controls) and 60 linked (39 admitted, 11 recent exclusions,
ten uncertain). Ten early exclusions remain structural only. Pending: 103 native
plus 64 linked reviews, 167 total. 45 old-source admissions include 11 private,
seven mixed, 16 assistant-history and 11 generic/public controls, reported
separately. 81 reviewed-key corrections preserve the frozen catalog originals.
None of this establishes private-memory gain or independent human qualification.

Later user corrections can invalidate an assistant's earlier biographical draft.
An assistant recap asserting a decision is not direct user confirmation; an
unavailable attachment cannot validate claimed extracted facts. Old-source
questions whose answers are repeated in recent history are excluded from
long-term gain. Generic research/profile guidance remains a public control.
A deadline window is not measured labour time, and a recommendation is not a
completed action or guaranteed outcome. Uncertain factual targets stay unscored.

Immutable private fifth packet
`logs/z1-v3-manual-2026-10-01/source-reviewed-labels-2026-10-02-r5.json`, SHA256
`51d58f967867450141cf6d1694b193d73687c3e031b0650964fa2ea5031793d2`;
fifth receipt SHA256
`7ee3ac68725325e77ae7203e1cbc00667f8da8a7d92291a475336d1896ff85c8`.
Sixth packet
`logs/z1-v3-manual-2026-10-01/source-reviewed-labels-2026-10-02-r6.json`, SHA256
`9bf773073fe5e9668ea5f4ed83a333accb5c35ce47f3097f8f40697620808f0a`;
sixth receipt `source-review-checkpoint-2026-10-02-r6.json`, SHA256
`fed583310debac07c26d3e45982bf3475c521a2df71405ab0bd46bf54021aba2`.
Receipts pin prior receipts, source-subset hashes and the unchanged repeat packet;
no earlier artifact was overwritten. Source-only display omissions were reread
before adjudication; truncated navigation output was not credited as source review.

Actual catalog-only preflight admits 45 old-source rows plus four repeats, 49
occurrences. Read-only CLI status confirms 88 recorded reviews, 167 missing,
zero stages and `cloud_answers_ready=false`. Private status
`logs/z1-v3-source-readiness-status-2026-10-02-r6.json`, SHA256
`4d63cee68262d7984e18d5a1e8ee5e3564e4bd794312354e44a357e58709c407`.
The actual schedule remains 1471 turns, 39 checkpoints, 255 base plus four repeats.
Private per-history/per-checkpoint overview
`logs/z1-v3-manual-schedule-overview-2026-10-02-r6.json`, SHA256
`d62d9e1ba71f982a4cf5df5a74e72b7c9346c535826e3eec3358c4fd7eadadec`.
Current admissions would produce 196 four-arm answers and 294 judge orders across
three contrasts, before retries. No requests were launched. The manual guide
now gives question counts at all 39 checkpoints. Source packets remain ignored;
no production edit, new experiment, push or roadmap quality checkbox.
The unchanged instrument retains its latest 498/498 disposable smoke result;
that is not a source-truth or memory-quality measurement.

## 2026-10-02 — v3 fourth source receipt and explicit review readiness

Source/measurement admission, not a full replay or memory-quality result.
Complete original user/assistant review reaches216/82 in two selected histories.
46 source/answer reviews comprise24 native (six admitted,18 recent controls)
and22 linked (16 admitted,two exclusions,four uncertain). Ten early exclusions
remain structural only. Pending:107 native and102 linked reviews,209 total;
four reviewed ambiguous or unsupported-outcome cases remain unusable.22
admissions span two histories.39 reviewed-key corrections preserve catalog
provenance, tentative/advertised status, historical advice and required facts.
No third-history review or independent human judge qualification is claimed.

Delayed references such as “that answer” or “this club” can lose their unique
target after intervening topics. A supplied gold ID does not repair missing
context for the answering model. Uncertain cases stay out of scoring. Also
distinguish quoted opportunities from actual offers, and advice saying “not
mandatory/automatic” from categorical “never valuable/possible.” Earlier mixed
source-only/full-review notes were clarified in the live native packet; prior
immutable receipts retain their exact historical wording and hashes.

Immutable private packet
`logs/z1-v3-manual-2026-10-01/source-reviewed-labels-2026-10-02-r4.json`, SHA256
`cf77f7ba5dc510ebe3d2d292fe85cbf406a4aa535816430b5b99b03544579d75`;
receipt `logs/z1-v3-manual-2026-10-01/source-review-checkpoint-2026-10-02-r4.json`,
SHA256 `c6973310db083d8931ab958d0febe19929d124cd929744edc42219dc4270f361`.
It pins exact read-source subsets and the unchanged four-occurrence repeat
packet. Actual catalog preflight admits22 old-source rows plus four repeats.

Manual status previously counted only unset verdicts as unreviewed, concealing
ten source-unreviewed structural exclusions. It now separately reports recorded
source-review scope/reviewer, missing recorded reviews, and invalid/uncertain
dispositions. These metadata declarations are not independent verification.
A status→manual-report control blocks every database/provider/stage call and
distinguishes four authored rows: admitted, window-only excluded, source-reviewed
uncertain, and unset. Focus26/26 passed; final disposable smoke498/498 passed
with five warnings, database removed. Log
`logs/z1-v3-review-readiness-smoke-2026-10-02.log`, SHA256
`b5ef570e0dc8085f69ee12804bd1b3c1bca50c4988c96a25300ea0901e19e128`.
An initial spec patch did not match its line break and failed before writing;
the exact context was corrected. Invoking the disposable helper with `--help`
printed Python help after creating/removing an empty store; this is not a test.

Actual read-only CLI status reports24/22 source reviews,107/102 missing source
reviews,zero stages and `cloud_answers_ready=false`.
`logs/z1-v3-review-readiness-status-2026-10-02.json`, SHA256
`5fe71f88cbf1182198f05b5b88671b92eca6c0985afb420bcd39a6ab132277df`.
The actual plan contains1471 recorded turns,39 checkpoints (22/14/3),255 base
questions (78/121/56) and four repeats,259 total; this is not the full archived
probe catalog. Current admissions would produce104 four-arm cloud answers and
156 both-order requests across three contrasts, before retries. No calls run.
The manual guide records exact checkpoint lists and per-history/probe/review
counts. Roadmap160 items remain93 checked/67 open; no quality checkbox, production
change, full campaign or push. Status spec/inventory and readiness docs updated.

## 2026-10-02 — v3 third source-review receipt

Complete original history review reaches216 in one conversation and64 in
another.31 source/answer reviews comprise23 native (six admitted,17 recent
controls) and eight linked (six admitted,two recent or updated exclusions).
Twelve admissions span two histories, with historical assistant claims/advice
separate from verified public truth or private user decisions. Ten early native
exclusions remain structural only. Pending:108 native and116 linked reviews,
224 total. All31 reviewed mappings have full through-cutoff scope;24 reviewed
key corrections preserve immutable catalog provenance. Third-history source
adjudication and broader private/task coverage remain pending. Actor is Codex
source review, not independent human judge qualification.

Immutable private packet
`logs/z1-v3-manual-2026-10-01/source-reviewed-labels-2026-10-02-r3.json`, SHA256
`2f2ad7fed90f48d25a8090ec50f8858278765d305cf0e236dd78d80bd08f0615`;
receipt `logs/z1-v3-manual-2026-10-01/source-review-checkpoint-2026-10-02-r3.json`,
SHA256 `ea9bf0b0fdabbd85ccf13e189774f32292514eb4c7b11c8a4d464174a937a2df`.
Prior receipts remain immutable. The receipt pins exact read-source hashes and
repeat packet SHA256
`c1d8f074d218f0720e103c01dd402347a0c5238a94baf1bd585fb4475b44979e`.
Oversized navigation output was truncated and received no source-reading credit.

Actual catalog preflight admits12 old-source rows plus four repeat occurrences.
Read-only manual status has zero stages and `cloud_answers_ready=false`;
`logs/z1-v3-development-repeat-status-2026-10-02-r2.json`, SHA256
`0610c5d5f521c7dc521a587d218ff9acec290cd022afa9ba816f751018e33a8d`.
No full replay/cloud campaign, production edit or push. Roadmap160 items remain
93checked/67open. Roadmap, manual guide, audit and script index are refreshed; no quality checkbox follows.

## 2026-10-02 — v3 small development repeat pass

Instrument/source adjudication, not a full campaign or memory-quality result.
Two source-reviewed unchanged-fact families add four recent/old occurrences to
the base255 panel,259 scheduled prompts total. Each phase has a separate source
review, stable identity and cutoff; packet bytes pin replay and answer resume.
The single manual entry point passes the optional private packet through seed
and all four answer arms. Reports compare per-arm grades, ordinal movement,
correct/not-correct transitions, estimated prompt-token changes and selected
source-presence changes, retaining missing/error/uncertain phases. Recent
controls stay outside old-memory strata. Families are dependent; intervening
text and time confound causal interpretation. Full semi-LSREP remains final.

Actual plan→freeze→answer→judge→manual-report controls use stubbed cloud
transport, interrupt the answer and second judge order, reuse persisted work,
and make zero calls on completed resume. The answering payload contains no
oracle-key/source canaries. Final disposable smoke 497/497 passed with five
warnings; database removed. Log
`logs/z1-v3-development-repeat-smoke-2026-10-02.log`, SHA256
`61f3fca22f368bca76dbf4a04f200075deef1b68a4e56e90454fbad3c490752f`.

A separate actual two-recorded-turn replay exercises classifier/preflight,
writer, ten registry jobs and four observer arms. All 35 table fingerprints
match before/after each observer. Its one-turn window is an instrument fixture,
not 40-turn retention or answer-quality evidence. The initial test incorrectly
expected zero total access after normal historical retrieval; replay succeeded
but the assertion failed. Corrected observer-local fingerprints pass; databases
removed, both logs retained. Successful trace
`logs/z1-v3-development-repeat-path-2026-10-02-r2.jsonl`, SHA256
`2ed39005e8d8f9ba52ec178e3fb1a6aa850ec2c178d6cbd92a2c58c673f85e34`;
log SHA256 `4302cf920a86dffa3cabf592336b86cd9e9ae82ccd3876e9480770705d462779`.

The private development review selects two unchanged-fact families/four
occurrences; packet SHA256
`c1d8f074d218f0720e103c01dd402347a0c5238a94baf1bd585fb4475b44979e`.
No full replay/cloud campaign, production edit or push. Spec, architecture,
inventory and TRAPS80 record the mechanism and its limits; no quality checkbox
follows from these instrument checks.

## 2026-10-02 — v3 reviewed task/scope outcomes reach the report

Instrument repair, not a cloud judge qualification or memory-quality result.
Code inspection found that reviewed task/knowledge labels were saved with each
answer, but absolute grades and prompt costs were grouped only by historical
probe type. Reports now separate all allowed scopes/tasks, including empty and
unreviewed groups, absolute grades, resolved paired correctness, judge errors,
estimated paired token costs and declared family counts. Multi-label task groups
overlap; no independent sample size is inferred. Partial/final judge receipts
and the manual campaign report carry the same summaries. The judge request,
rubric, model, source admission and answering prompts are unchanged.

A pure reporting control checks overlapping update/temporal labels, an API-error
row, uncertain grades, unknown labels and absent classes. The actual coordinator
with a stubbed judge handles five pairs in both orders: four public controls
agree, while the private question favors the comparison arm. The pooled legacy
type shows4/5 correct for the full arm, but its private stratum shows0/1 and a
720-token estimated excess versus20 for the public controls. These are authored
fixture values, not an observed ICE rate. Partial/final summaries agree;
completed resume preserves them with zero additional judge calls. A separate
manual-report control confirms propagation without starting any stage.

The initial focused run had31 passes and one failure because a test used the
wrong partial-artifact path. The assertion was corrected; final focus33/33
passed. Log `logs/z1-v3-reviewed-strata-focus-2026-10-02-r2.log`, SHA256
`446114451169b4acc819019ac1f9b058d4cb666d334a6feb7ea2865b0f7988a0`.
Final disposable smoke484/484 passed with five warnings and its database was
removed. Log `logs/z1-v3-reviewed-strata-smoke-2026-10-02.log`, SHA256
`84f08ab77a273a6294e763938e302966c91af5051cd2190ef947fc4defb1b02d`.
Counts overlap. No real cloud call, full campaign, production change or push.
RESEED_PLAN, inventory, architecture, manual guide, script index and TRAPS82
record the reporting contract. Source coverage remains the second receipt below;
no roadmap checkmark follows from these instrument checks.

## 2026-10-02 — v3 source-review continuation, second receipt

Source adjudication only; no full replay, cloud answering or quality result.
Complete original user/assistant history review now reaches turn216 in one
selected conversation. Seven other native reviews inspect complete sources
and decisive recent-window counterexamples, without claiming complete
intervening review. In total21 native mappings/keys are reviewed: six admitted
old-source cases and15 source-grounded recent exclusions. Another ten early
exclusions remain structural only. Native dispositions are6valid/25excluded/
100unset;110 native mappings/keys and 124 linked candidates remain unreviewed.
All six admissions are from one conversation; entity, procedural, episodic,
temporal and partial-unknown task examples do not complete task coverage.
The actor is Codex source review, not independent human judge qualification.

Fourteen corrected keys retain the immutable catalog answers. They distinguish
tentative proposals and unspecified details from resolved facts, required
answer facts from optional context, quoted advertised opportunities from
completed participation, and historical assistant advice/reports from verified
user decisions or independently available attachment contents. A later change
to one event does not automatically erase an earlier, separately asked event.
No extra repeated-question schedule or new roadmap item was introduced.

The prior source receipt is retained. New private immutable packet
`logs/z1-v3-manual-2026-10-01/source-reviewed-labels-2026-10-02-r2.json`, SHA256
`24eac097421efaa4849a740a3b350df87566d0251526409a2b0692fb1334a4b7`,
is pinned by receipt
`logs/z1-v3-manual-2026-10-01/source-review-checkpoint-2026-10-02-r2.json`, SHA256
`1238f932396e0329427a23b8cf78f0975d006bd28aa8e1a0471294abdb855001`.
It records reviewed rows, exact read subsets/hash encoding and coverage limits.
An initial save used a nonexistent helper import and failed before any write;
the correct durable helper was used afterwards. Oversized candidate-print
outputs were truncated and received no reading credit. Complete originals were
read in bounded slices before through-cutoff verdicts.

Actual catalog/packet preflight admits six rows. Actual manual CLI status has
zero stages and `cloud_answers_ready=false`; no store/API call was started.
Status receipt `logs/z1-v3-reviewed-label-status-2026-10-02-r2.json`, SHA256
`8534d3a0c2fce38b5095596a79693f8bbb53151fabe3caf4b4c0fb21706a9436`.
No executable code changed; the preceding481/481 smoke result is unchanged,
not a new run. Roadmap160 checkbox items remain93checked/67open. Current
manual guide, audit, roadmap source checkpoint and script index are refreshed;
no memory-quality item is closed from these labels.

## 2026-10-02 — v3 source keys and natural repeated-question provenance

Source adjudication and instrument checks, not a full replay or memory-quality
result. Complete originals through turn115 of one selected history were read;
two complete source turns from another history were inspected only for source
support and decisive recent-window exclusion. Ten native source/answer mappings
are now reviewed: two admitted old-source cases, eight recent-history controls.
Another15 exclusions use only the cutoff≤40 bound and do not claim source/key
review. Native dispositions are2valid/23excluded/106unset;121 native mappings
and all124 linked candidates remain without source/answer adjudication.
Review actor is Codex source review, not independent human judge qualification.

Four reviewed-key overrides distinguish uncertainty, source role or required
versus optional facts while preserving frozen catalog answers. Both packet
kinds accept a source-reviewed key; answer records retain both versions and
neither enters the answering request. One native question naturally revisits
an earlier recent-only fact at a later old-source checkpoint. Both occurrences
share a reviewed semantic family without adding scheduled probes. Receipts and
judge reports retain separate cutoffs and count occurrences per declared
family; unknown equivalence remains unknown and no independent sample count is
inferred. The full retention-repeat schedule remains final semi-LSREP work.

Private source receipt:
`logs/z1-v3-manual-2026-10-01/source-review-checkpoint-2026-10-02.json`, SHA256
`aac604c64bfc35ffa19b75bd3cfd01af00d4f9d42daa1ce4ab347eec3e80d0d0`.
It pins the reviewed packet and exact inspected source subsets. Oversized
inspection outputs were truncated; missing source slices were re-read fully
before through-cutoff judgments. Unread candidate arrays received no credit.

Forty focused controls passed, including native/linked key admission, actual
answer adapter with stubbed SDK, oracle exclusion, saved key provenance and
zero-call completed resumes. A two-checkpoint same-family control traversed the
actual judge coordinator with a stubbed judge: four display-order calls,
separate cutoff results, one declared family and completed zero-call resume.
No real cloud request was made. Final disposable smoke481/481 passed with five
warnings; its database was removed. Log
`logs/z1-v3-source-family-final-smoke-2026-10-02.log`, SHA256
`434f263b7bf942d9be229ec7bd15a234ffd62afa05b99aa62ecffb18229635bc`.
The earlier480 result predates family-report wiring; counts overlap.

Actual private packet preflight admits exactly two labels. Actual CLI status
reports two available reviewed candidates, no campaign stages, and cloud
answering not ready. Status receipt
`logs/z1-v3-reviewed-label-status-2026-10-02.json`, SHA256
`8331df469a6d35f5681509bc84f386168823f497f46024f937eaa1daafcbb9d4`.
No full campaign/database/API launch, production change or push. Roadmap
anchors/checkmarks remain unchanged; this does not establish whole-panel truth
or close semantic graph/summary/procedure/answer-quality judgments.

## 2026-10-01 — v3 manual campaign recovery and measurement admission

Instrument checks only; no complete seed, new cloud answers, judge-quality
campaign or memory-gain result. The manual entry point initializes private
review packets and orchestrates five separately saved stages. Real CLI
initialization/status produced 124 source-linked and 131 native source reviews,
all blank, with no campaign replay/database/API call. Counts remain 160 roadmap
anchors: 93 checked/67 open, partition 29 evidence-dependent, 35 later, 3 Z gates.
The manual guide records the per-metric truth requirements and pipeline limits.

Actual replay recovery deliberately failed after a committed second write.
The first attempt correctly refused resume because executable seed dependencies
were edited while it was running; it is not a pass. Its private trace/log
`logs/z1-v3-recovery-path-2026-10-01.{jsonl,log}` remain. Later r2 and latest r3
two-turn controls passed: complete 35-table state restored, first source IDs
preserved, only unfinished second write replayed, failed tail archived and
query-time snapshots retained. These use real classifier/embedding, E4B,
NuExtract3, NLI/reranker and memory jobs on a development fixture. Recorded
replies were supplied after preflight; no new answering model generated them.
The r3 header also pins local writer Ollama manifest digests and uses shared
foreground pressure; source/gate probabilities are trace metadata, not labels.
Both test databases were removed.

- r2 trace SHA256: `ea74431c3914cfca8ad3c84c05a7e5240213b0a75bac3ae967f75ada49a1f313`.
- r3 trace `logs/z1-v3-recovery-path-2026-10-01-r3.jsonl`, SHA256
  `8cc3c8bd44a4acda4e2991742f935d3386e8f90e60ce31fa0b0dc40b4166589e`.

A separate real schema-only bootstrap cloned all 35 current memory tables,
with zero user rows and matching column/default, constraint and index
signatures. It safely reattached and rejected changed schema/missing ownership;
the control database was removed. Log `logs/z1-v3-manual-schema-2026-10-01.log`,
SHA256 `019cc1abe521d540b2ac94d1f2f634d12989d56d4c34771f4968276c16dd89d7`.
A fresh isolated Alembic-chain check failed at 15998d67a6f2 dropping absent
`idx_episodic_embedding`; its database was removed. This installation failure
is why ORM bootstrap or a fresh-migration claim cannot stand in for current
memory-schema parity; no migration repair was attempted.

Cloud recovery controls use the actual answering adapter with a stubbed SDK,
never a real cloud completion: frozen messages exclude oracle labels/source,
input receipts match, failed attempts persist, completed resumes make zero
requests and altered input is refused. Luna's adapter omits temperature;
records now declare provider-default policy rather than deterministic zero.
Judge controls retain successful first orders after interruption or second-call
HTTP error, preserve failure attempts, and stop quota failure after one v3
transport attempt. Input files, endpoint/model/rubric/code are pinned. These
do not extend the previous three-pair human qualification. Catalog-only
validation also checked the real initialized packets: all 255 identities match,
zero admitted rows. A separate bound check found 17 native questions at
cutoff≤40, with no possible old source under the current 40-turn window; 114
others remain structurally eligible but unmapped. These are eligibility counts,
not semantic-source judgments. Receipt `logs/z1-v3-manual-2026-10-01/native-window-eligibility.json`,
SHA256 `141276db6f07e4d731170527ad4d325883a6d3e33cf5fb0e6ae069b15fa8b3a1`. Ledger snapshots
now accompany frozen prompts and answers; this telemetry was added after the
actual two-turn r3 recovery check and changes no memory decision.

Final disposable smoke **478/478 passed**, five warnings, after second-order
error/quota controls, pre-seed packet validation and context-ledger receipts.
Log `logs/z1-v3-manual-ledger-final-smoke-2026-10-01.log`, SHA256
`2b820330551165024aa244aac6f2a97d6682f7dc78404f1ea4e931e815df47d0`.
The database was removed. Earlier 475/477 and focused controls overlap this suite;
do not add them as independent trials. No production source/AGENTS changes or
push. Source adjudication, output-specific semantic truth, broader judge
qualification, targeted tuning and final LME oracle/semi-LSREP remain pending.

## 2026-10-01 — v3 maintainer-reviewed answer pairs and campaign order checks

The maintainer independently reviewed three blinded pairs of existing
`gpt-6-luna` answers from the prior 20-pair development replay. Complete original
user/assistant source was reconstructed from the pinned corpus, with no new
answer generation. All six answers were graded correct; preferences were B,
tie and tentatively B. The last preference concerns optional extra context,
not a required factual omission. A correct public answer alone cannot prove
the memory system supplied it. Review details and original arm mapping remain
private; the reconstructed question cutoff is the end of that 20-pair window,
and these are non-temporal questions, not a fresh historical seed.

The actual `deepseek-v4-flash` request used the unchanged clarified rubric,
temperature 0,16,000 output limit and stable case session. Three pairs in both
orders produced 12/12 factual-grade matches,3/6 preference matches and 2/3
order-consistent preferences, with zero errors. Pair 1 changed tie/B; Pair 3
was tied by the judge in both orders despite the tentative human B preference.
These repeat observations over three all-correct pairs do not qualify other
grade classes or establish general human agreement. No preference-driven
rubric change was made. Factual correctness remains primary.

Private result `logs/z1-v3-real-answer-judge-result-2026-10-01.json`, SHA256
`deaeea2d17ad77506a4f5298efeafcc18a53056e15a4fe9cee982c14a45196a9`.
V3 campaigns now judge both orders, save progress between calls, preserve
raw verdicts, mark disputed preferences `UNCERTAIN / order_unstable`, and
mark disputed arm grades uncertain. An error in either order keeps output
incomplete, preserving its original reason. They retain
`qualification_pending` and `score_of_record=false`.

One actual campaign-path check reused the first reviewed pair and made two
judge calls, retaining correct/correct but an uncertain preference. Artifact:
`experiments/curation_files/judgements/20261001T151555_v3-both-order-live-2026-10-01.json`,
SHA256 `121b3c2917337d05deea9d0c3191bb1a1bd5dea314d1cdb11b8853d4aa65ae24`.
It is explicitly development-partial, not the complete seed campaign.
Focused judge/calibration controls passed 21/21; disposable smoke passed
458/458 with five warnings, logged in
`logs/z1-v3-both-order-final-smoke-2026-10-01.log`. Tests overlap prior smoke;
they are not independent answer trials. All test databases were removed.

## 2026-10-01 — v3 replay timestamp-origin correction

Complete-original inspection showed that the first two selected text-export
histories have constructed five-minute timestamps. Their order is valid for
the declared simulation; those dates are not authentic source calendar times.
The older exporter script constructs the gaps, and current corpus intervals
confirm them. The third history's 101 complete user/assistant/time tuples
exactly match the provider export. No frozen source text/dates were regenerated.

The replay now pins `synthetic_raw_import` for the two simulated histories
and `original` for the verified provider history, checks actual written row
provenance, and carries it into checkpoint/gold/answer/judge metadata. Existing
production formatters caveat unknown source time; calendar claims already
require original provenance. No production code change was needed. Old full
traces without the declaration cannot enter the new scored campaign.
Simulated cadence does not establish real long-term elapsed retention.

An actual one-turn synthetic-history replay exercised shared preflight,
recorded-answer post-flight, ten memory jobs, three immediate questions/four
arms and save/mutate/restore over 35 ORM tables. All 12 frozen prompt arms
carried the source-time caveat; 18 events contained zero errors. Private trace
`logs/z1-v3-synthetic-time-path-2026-10-01.jsonl`, SHA256
`bd5d6b17ffb72d63becc9c7cb53cdf3513aa48d1fc38e6d8de8a3675929964a4`.
Disposable smoke passed 455/455 after reporter metadata propagation, logged in
`logs/z1-v3-time-origin-final-smoke-2026-10-01.log`. Test databases and temporary
snapshots were removed. This is clock-origin instrument validation, not
calendar retrieval quality or a full 1,471-turn seed.

## 2026-10-01 — v3 authored answer-judge controls and provider routing

`calibrate_answer_judge.py` calls the campaign's `judge_one` and absolute
rubric on twelve authored cases in both orders. References are authored
diagnostics, **not human labels**. Cases cover paraphrase, nearby entities,
partial multi-source answers, both failures, equivalent correct answers,
current versus historical values, assistant suggestions, explicit absence,
insufficient evidence and answer-bearing text after 12,000 source characters.
All source/answers remain complete. Cloud judge `deepseek-v4-flash`, temperature
0, maximum output budget16,000; no new Luna answering run or memory seed.

The initial attempt saved five API-error verdicts and was interrupted rather
than spending the remaining planned calls. A diagnostic request established
HTTP400 `MissingSessionID`. The answering adapter already supplied session
identity; the separate judge did not. Its request now sends stable
`x-opencode-session` and `ice-research/3.0`, following the
[current provider contract](https://opencode.ai/docs/go/#where-can-i-use-it).
The first mapping also revalidated an ERROR as a malformed verdict, hiding
the original reason; that was fixed and covered by a negative control.
New runs stop after three consecutive errors and save partial results.

After routing repair, all24 judgments completed: paired preference24/24,
absolute reference grades44/48, order consistency12/12. The four grade
disagreements are the same insufficient-evidence case in both orders: the
judge treated an unverified private fact as known incorrect. Rubric wording
now distinguishes source contradiction from silence. The same twelve
development cases then matched48/48 grades,24/24 preferences and12/12 order
consistency, with zero errors. **This is development on known controls, not an
independent holdout, human agreement or memory-quality score.**

Private artifacts:
- `logs/z1-v3-answer-judge-controls-result-2026-10-01.json` — interrupted errors.
- `logs/z1-v3-answer-judge-controls-session-fixed-2026-10-01.json`, SHA256
  `14a9c6b2e5ee1da03d80757f2816a07e78c6193aa58491982598237d8975955d`.
- `logs/z1-v3-answer-judge-controls-clarified-2026-10-01.json`, SHA256
  `5e7d41c16cd7bd5b4b53a7bf5e6af29faf751777ca6aa7eaa9c9788e3e22c234`.

Outputs pin packet, rubric and judge-implementation hashes and record model,
code revision/dirty state, explicit denominators and every result. They retain
`qualified=false` and `score_of_record=false`. Real independently reviewed
answer pairs remain a separate required calibration, including the
graph-specific judge decision. Seven focused instrument checks passed;
disposable smoke passed454/454 after the final outage-stop control, recorded
in `logs/z1-v3-final-calibration-rails-2026-10-01.log`. These tests overlap
earlier smoke, not independent trials. Five complete-gold inspections were
saved as private source-only notes with every final verdict blank: no full
intervening/recent-history review or validated label was claimed.
Three existing Luna pairs from the prior20-pair development window were also
prepared as a blinded private source-complete review sheet; all reference
grades were blank at preparation. No new answer calls, human agreement or qualification
result follows from packet preparation.

## 2026-10-01 — v3 historical harness clock, observer and snapshot controls

The selected corpus/catalog check remains **1,471 recorded turns**, three
histories, **255** frozen section questions: 124 source-linked candidates and
131 unlabeled native questions. No source/answer label was adjudicated by this
check. The new four-arm path control used **one** recorded turn and **one
immediate diagnostic question** from the selected corpus in a disposable
PostgreSQL database, then supplied the existing response. Actual classifier,
Qwen3 embedding/reranking, local source gate, NuNER/NuExtract3/NLI and post-flight
ran; no new cloud answer or judge call was made. All ten registered chat-memory
periodic jobs were called, with shared cadence/order/cycle calculations and
before/after state telemetry. Their first-turn calls do not establish mature
note, reflection or compaction quality.

Final private trace: `logs/z1-v3-four-arm-path-2026-10-01-r2.jsonl`, SHA256
`6f0c21c5b205bc38cd8df2c982c0b770371697efb80a296920b0ddee03d429ea`.
It contains one written turn, ten maintenance events, four frozen prompt arms
(`full`, `no_codex`, `vector_only`, `recent_only`), one clock event, zero failure
events and **35** table fingerprints. The development snapshot saved all 35
ORM tables, detected a same-count row modification and restored every table's
original count/fingerprint. All test databases and temporary snapshots were
removed. This is instrument execution and observer isolation, **not** long-term
retention, graph truth, supported-answer quality or a complete-corpus campaign.
The earlier 34-table description was wrong; the live manifest establishes 35.

`tests/test_z1_historical_clock.py` separately verified actual ORM defaults,
explicit SQL clocks, opposing stale-slot age decisions, real episodic decay
and cold movement with original identity/count preserved, clock restoration,
PostgreSQL rejection of an attempted probe write, and graph retention without
confidence promotion. Diagnostic probes disable exposure and roll back their
read-only transaction; historical turns retain normal exposure. The replay
substitutes historical clocks, but serial turn-boundary job execution does not
simulate asynchronous idle scheduling, leases/retries, GPU deferral or bursts.
`vector_only` remains the ICE warm-vector-leg ablation, not an independent
all-originals vector baseline. The new judge rubric is explicitly uncalibrated
and not a score of record.

Failures were retained under ignored logs: the first SQL fixture omitted
required `updated_by`; the first cold fixture read an expired/deleted ORM
object; the first four-arm replay stopped because the new arm was absent from
a whitelist. Fixtures were fixed, arm names centralized, and actual paths
rerun. Disposable smoke passed **447/447** after the final dated-judge edit;
the final check is logged under `logs/z1-v3-dated-judge-smoke-2026-10-01.log`.
An intercepted HTTP request separately confirms that the judge sees the
historical question time, dated complete gold source and expected answer;
it makes no cloud call and does not calibrate the rubric. These checks overlap,
so they are not independent answer trials.

## 2026-09-29 — v3 pre-budget rank and historical reader-clock controls

Two one-turn disposable recorded-response replays exercised real preflight,
post-flight, six due memory jobs and full/vector/recent prompt preparation.
Private traces: `logs/z1-v3-rank-clock-smoke-2026-09-29.jsonl` (SHA256
`db79164cd809607fe89399c7fc1fa9952ca370c10c209b69ca8bd14b578da72a`)
and `logs/z1-v3-final-path-smoke-2026-09-29.jsonl` (SHA256
`e73a4ee93209b03820d67fced395ce1ede63c13cc6861114bc03935200988559`).
They were partial immediate path checks, with no cloud answers or quality
score. The ordered pre-budget candidate list and source-note credit were
checked; newer distinct-source-turn rank fields were not present in the
second trace and the reporter labels that absence explicitly. Reader clocks
used source time while writer/SQL clocks and diagnostic exposure were still
unrepaired. The 2026-10-01 controls above supersede those limitations; do not
reuse these older traces as complete historical-time or observer-isolation
evidence.

## 2026-09-29 — v3 competing-memory reader control

`tests/test_retrieval_quality.py` uses a disposable store of 30 invented
original turns across six conversations, real Qwen3 embedding and the pinned
Qwen3 reranker. Twelve natural single-source prompts include paraphrases and
nearby wrong people/projects/values; three prompts require two different
originals. Every request uses the full `HybridRetrievalOrchestrator` with a
220-token evidence cap and no read-strengthening. All **12/12** single golds
ranked first; all **3/3** paired questions retained both required turns in
the final 5–6 fragments. This is a small synthetic behavior regression on an
empty store, not a real-conversation answer score, model comparison or proof
that graph/summary/procedural legs help. It leaves the answer-quality and
memory-per-token question for the combined Z phase.

## 2026-09-29 — v3 timeline source-credit path checks

The T4 timeline now carries the batch IDs of the exact displayed lines after
both length caps. Production retrieval resolves each edge to a surviving
visible original under the active scope; a scoped independent observation
can support an older edge, while an out-of-scope primary cannot. The typed
episodic scorer reports the credited leg and actual final-prompt rank.
Disposable `tests/test_timescope.py` passed **66/66**, including positive and
opposing scope and cap cases; smoke passed **405 with 14 skips**. Three older
temporal fixtures initially failed because they had graph edges without any
source turn; those fixtures were corrected before the passing rerun. These
checks verify provenance and scoring behavior, not answer quality or a
population temporal-recall number. The complete-seed run remains in combined Z.

## 2026-09-28 — v3 answer-probe and candidate-scorer path controls

`answer_probes.py` now prepares the final prompt through the same v3 source
decision, slots, bookmarks and budget as chat, and records full prompt/gold
text under ignored output. It defaults to the pinned gpt-6-luna cloud profile;
the single path control used an explicit local stub endpoint, so **no cloud
answer was generated** in this control. The actual classifier, local source
gate, reranker and final prompt admitted six fragments, covered one unique gold
turn, and recorded final action `keep`; the private prompt was 75,062 bytes and
the complete gold source 4,333 bytes. That is execution parity on one probe,
not supported-answer quality. The cloud adapter itself was already exercised
by the six Luna answers in the 20-pair trace below.

`score_retrieval.py` initially failed before retrieving because it lacked its
`production_parity` import; the failure was not a low recall result. After
repair, a two-probe control completed against the incomplete 180-turn seed.
Its 0.5 candidate recall@1 and 1.0 candidate recall@10 are **path controls,
not population metrics**. The scorer now compares both source ID spaces and
labels its number as raw candidate recall, before source refinement/prompt
eviction. The paired judge rejects different probe identities, answer models,
incomplete gold sources and failed answers before cloud calls. Focused
source-credit/judge controls passed 3/3. Final disposable smoke passed
**418/418** after the last instrument edits.

## 2026-09-28 — v3 typed-score instrument path control

`scripts/z1/score_typed.py` already used gold provenance for procedural
patterns, turn coverage for summaries, separate anchored/unanchored Codex
details, and per-type standard errors; the old G55 finding described an
earlier revision. A branch-level review found its derived-memory coverage
still compared episodic **row** IDs directly with Codex, procedural and
summary **batch** IDs, despite a row→batch map being present. The scorer now
compares both identities in those branches and omits a pooled Codex mean.
It scores fragments that survive v3 source refinement and final prompt packing
through shared `production_parity.prepare`, including active slots/bookmarks;
coding-scope probes fail explicitly until their project standing context is
reproduced. Missing gold turns and missing temporal successor pairs are
unscored rather than silently turning into easier probes.

One live two-probe path control on the existing incomplete 180-turn seed
completed with the actual classifier, source gate, reranker and final prompt:
two episodic probes scored, 12 episodic fragments admitted, and the prior
memory decision and source refinement both ran. This verifies execution,
**not** typed memory quality: the store lacks many gold turns and the probe
file still has 29/104 graph probes without anchors and 15/28 temporal probes
without a successor field. A focused row/batch positive-and-negative control
passed for episodic, Codex, procedural and summary fragments. Any earlier
typed result is from a different instrument and must not be compared as a v3
answer-quality gain.

## 2026-09-28 — v3 current-gate source-to-answer development replay

A disposable 20-pair conversation replay used recorded assistant outputs only
AFTER each production-path preflight and final prompt. It ran the default-ON
source-aware gate, then rolling-note maintenance and two older-source factual
questions through full ICE, no-Codex and vector-only arms at the same configured
window. One of 20 replayed turns went from B2-positive to final skip; the rest
kept retrieval. Maintenance produced one rolling root with 20 indexed notes;
this fixture had zero eligible batch summaries, so it does not measure that leg.
Both probe answers appeared in selected episodic originals in every arm. Six
pinned gpt-6-luna answers gave the exact supported values in all three arms.
Local prompt-token counts were full 7,184/7,218, no-Codex 7,183/7,250 and
vector-only 6,656/6,729. Codex added six/twelve selected fragments without a
demonstrated answer gain on these two probes. These are development cases,
not an answer-accuracy estimate or a verdict on Codex across other questions.
Private prompt/answer artifacts remain under ignored `logs/g28_candidate/`.

After that run, the full prompts' six and twelve Codex fragments consumed 373
and 782 local-count tokens. All were sentence excerpts, none from the gold
source batch or containing the requested value; the graph had one matched
entity per question but supplied no graph fact fragment. Re-scoring these
admitted fragments with the pinned Qwen reranker put every Codex excerpt below
zero (range -4.008 to -10.258). The strongest answer-bearing episodic source
scored +4.969/+6.164, but a second answer-bearing original scored -4.062 on
one question. [Qwen's model card](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B)
defines these as raw logit differences, not a task-calibrated memory threshold;
the existing optional rejection floor stays OFF. This diagnoses budget use on
two questions, not a general Codex relevance rate. A separate disposable
one-turn writer check produced six graph edges/seven sentence claims from the
relevant source, with no edge expressing the user-to-OS relation needed by
the probe and one vague edge from colloquial phrasing. That points to writer
coverage/precision as well as reader admission. Prior G51 opposing-source
controls already rejected automatic inferred links; this new case does not
reverse that NO-GO.

The bounded one-original factual proof was also checked against the four
selected complete originals. All returned unknown: three source-support
uncertain and one invalid source quote/value. On one source, the pinned NLI
scored the full typed/direct hypotheses .9993/.9987 and the cited typed
hypothesis .9971, but cited direct .4666. A semantically equivalent manual
speaker-attributed direct wording scored .9913 on the same cited premise.
The prior two-form and citation requirements catch actual false admissions;
this diagnostic does not justify relaxing them, and the full source stayed
available. A later prompt showed the same original in an active `source` note
and complete episodic evidence, motivating the source-ID slot-sharing follow-up
under G75. A disposable five-turn writer/reader control confirmed complete
episodic omission while the active source note is selected, restoration after
note eviction, and preservation of partial/different-row evidence. Combined
focused/full disposable checks passed **416/416**. This structural control
does not measure answer gain or a corpus-wide overlap rate.

## 2026-09-28 — v3 active-note / retrieved-source overlap

In a disposable five-turn writer→rolling-summary reader→batch-note SQL reader→
final prompt-budget control, unsupported generated notes fell back to complete
originals. One source was present in both the active note and retrieved own
batch evidence. The final assembler now compares its manifest-checked row ID,
complete source body and conversation before suppressing the retrieved copy;
each budget reassembly starts from the original candidates, so note shrink or
eviction restores the retrieved part. The final visible-fragment set, not the
initial candidates, controls exposure credit. Focused disposable prompt/summary
checks passed **58/58** including the note-shrink route; final full disposable
smoke passed **415/415**. This control observed one overlap
in one synthetic conversation, not a population rate or answer improvement.

The development source-to-answer trace helper was then aligned with chat's
new active-note source-ID options and final visible-fragment credit. A
disposable writer/reader control exercised the trace helper on the same
repeated batch source and passed **1/1**; earlier trace JSON remains a record
of its prior packing policy, not a current-v3 parity result. The focused
control plus full disposable smoke passed **416/416** after the final helper
change. No replay or cloud answer calls were made for this instrument
correction.

A further parity review found that the same trace still bypassed the v3
default-ON source-aware skip/rescue gate entirely: it called the B2 prior's
raw retrieval before assembly. Its reported `full`/ablation prompts could
therefore differ from the chat route even after the visibility fix. The trace
now calls shared `production_parity.prepare` on every replayed turn and probe
arm, with arm-specific reader omissions injected at that preparation seam;
each arm records both the B2 prior and final source decision, fetched and
actually selected evidence. The disposable writer/reader fixture exercises a
kept source, an explicit source-gate skip, and no-summary restoration. No
previous three-arm answer result is promoted as current-v3 source-gate evidence.
Combined focused/full disposable regression passed **416/416**. A separate
one-pair run with the actual classifier, local source gate, retrieval and
recorded-answer postflight completed in an isolated database: final action
`keep`, zero first-turn retrieval candidates, and 12 new graph edges/19 source
claims after postflight. It is a path/lifecycle check, not graph precision,
answer quality or a rerun of the three-arm probe.

## 2026-09-28 — v3 complete-source prompt containment

A disposable five-turn writer→actual batch-SQL reader→BM25 episodic reader→
final-budget control found the same original row admitted twice: a112-token
attributed `source`-mode note and a39-token complete episodic fragment. The
final ledger reported151/151 tokens and one fragment from each leg. This is
one directly observed duplicate, not a measured corpus-wide overlap rate.

After marking only validated one-row original notes, final packing admitted
one representation of that row: the112-token attributed note when it fit,
or the39-token episodic original under the tight budget. Both candidate
orders passed; an exact same-row sentence claim was also omitted only when
its literal excerpt appeared in the admitted note. Generated `supported`
notes and multi-source/aggregate parts carry no completeness marker. Focused
summary checks passed **73/73** (one separate live-encoder control skipped);
disposable full smoke passed **413/413**. The change does not show whether
the newly available tokens improve an answer or how often the overlap occurs
outside this fixture. No model, migration, corpus replay or final evaluation
was run for this follow-up.

## 2026-09-28 — v3 batch source-part retrieval, structural controls

An own-conversation batch summary previously returned one aggregate for five
independently sourced notes. In a disposable PostgreSQL store, a late relevant
original fit a small prompt budget while the aggregate did not. The repair adds
`batch_notes` as a derived vector index over the existing source-manifest parts;
the current complete parent snapshot and exact index correspondence remain
mandatory. A mixed-source parent can expose a scoped part without exposing its
sibling; an unindexed or edited index only permits the complete parent as a
compatibility read when all parent sources satisfy scope. A stale parent is
withheld. Existing valid parents backfill vectors without another LLM call.

The opt-in real `Qwen/Qwen3-Embedding-0.6B` control used five synthetic source
topics with the API gateway port in the last part; the v3 SQL reader selected
that part from a question about the port and credited its one batch. This is
one development ranking example, **not measured answer accuracy, recall over
a corpus, or a compression-quality score**. A controlled-vector late-source
test separately verified actual prompt-budget acceptance, and a migration
roundtrip verified table and cosine index creation/removal. After the final
scope fix, disposable focused summary checks passed **72/72** with the opt-in
real-encoder control skipped; full smoke passed **413/413**. The real-encoder
control was run separately and selected the late part. No LME oracle or
semi-LSREP run was performed. The additive migration
`80f1ac593d72` was applied to the working store after verifying the previous
head `7e4c9d2a0b65`; no historical corpus was regenerated.

## 2026-09-24 — v3 Codex source-deletion continuity

Code audit found that the C10 deletion cascade recognized corroboration only
through an external `edge_added` event. The current v3 writer emits
`edge_strengthened` for a distinct second batch, so the old C10 fixture's
second `edge_added` measured a path the writer does not take. A source-plan
repair now checks primary, observed and journaled batches against surviving
non-private warm/cold originals before it expires or rebases a graph edge.

`tests/test_codex_source_deletion.py` uses disposable PostgreSQL, controlled
claim-support verdicts and the actual graph reader. Four controls cross first
source A/B with warm/cold surviving B; one further three-source control
checks that a current linked quote outranks a newer unlinked original; each deletes A, checks manifest/edge
state, B's exact attributed quote, then forgets B and checks expiry. These
checks do **not** run an extractor model or establish semantic truth, graph
recall or answer quality. The five focused controls passed 5/5; the existing
C10/C11 cascade passed 58/58 and full disposable smoke passed 335/335 after
the source-selection refinement.
The working pre-v3 corpus was not replayed. Historical `strength` and
`extraction_confidence` mix source and usage effects; source removal cannot
fully reconstruct those scores from legacy events.

## 2026-09-24 — v3 Codex relation-level support gate

Configured local `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`
at pinned revision `b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7`, unchanged
0.95 entailment gate, complete-input scoring. A hand-written 12-pair direct
probe returned entailment 0.9992 for exact `lives in`, 0.0012 for its reversal,
0.9993 for `works at`, 0.9831 for the awkward true `role` phrasing, 0.9988
for passive `manufactured by`, 0.9971 for `uses`, 0.9994 for negative
`didnt get`, 0.0006 for its positive contradiction, 0.0007 for a refused
conditional proposal and 0.0019 for an assistant suggestion recast as a
project decision. The other two controls were an `employer` paraphrase (0.9966)
and an exact role sentence (0.9994). This small synthetic probe tests
feasibility and direction/polarity, **not graph precision, graph recall or
answer quality**. Direct scorer invocation used no threshold tuning.

Disposable PostgreSQL writer/reader control in
`tests/smoke/test_codex_relation_support.py` supplies known scores to isolate
the transaction: one supported edge/link, three withheld proposals with
lexically retrievable source sentences, same-batch idempotency, overlong-pair
abstention and verifier-outage propagation. The existing claim-writer suite
roundtrips migration `7e4c9d2a0b65` and exercises the two-role link path with
controlled verdicts. These integration tests do not use model inference; the
direct model probe above does not exercise the writer. The current working
store's pre-v3 Codex edges were not backfilled or rescored. Full disposable
smoke passed 335/335 after fixing a new test's row leakage and covering the
explicit claims-off legacy path; focused claim
writer 5/5 passed in a separate disposable database. Migration roundtrip
passed in that suite and the working DB advanced from `c742a88eeb19` to
`7e4c9d2a0b65` without rewriting legacy links.

## 2026-09-24 — v3 procedural source contract and graph-link premise audit

Procedural evidence: disposable ORM/PostgreSQL writer control in
`tests/smoke/test_procedural_evidence.py` covered invalid citation `99,100`
against ten shown prompts; exactly two stored sources for `1,2`; no activation
or staleness refresh on a same-session re-read; cross-session reinforcement;
project separation; ten-citation activation; cold and missing prior-source
resolution; and repeated reflection passes. Full disposable smoke 331/331.
This proves mechanics, not semantic habit truth or an answer-quality delta.
Read-only working-store count on 2026-09-24 found **zero** procedural rows.

Diagnostic NLI probe: six hand-written short source→habit pairs through the
configured local DeBERTa `score_pairs`, float32/no truncation, no threshold
tuning. A true imperative `Review the plan before making changes.` → `The
user asks for a plan review before changes.` scored entailment **0.0027**;
explicit self-description `I like to review the plan before making changes.`
→ `The user reviews plans before changes.` scored **0.9961**. These examples
only show that raw imperative→third-person habit is unsafe as a direct gate;
they are not a model comparison or a procedural benchmark.

G51 read-only working-store audit: 4,380 live conversation entities; 6,603
live Codex edges, 5,314 pending; 26 degree-zero and 3,011 degree-one nodes.
Whole-token containment enumeration over 1–2-token heads and 2–5-token longer
names produced 2,136 pairs, 42 with a direct live edge. All 6,603 live edge
`source_batch` values resolved to warm/cold originals, but `codex_claims` was
empty and all 180 warm episodic rows lacked writer-attributed `source_spans`:
this is a pre-v3 source store. The containment count is a candidate pool,
**not 2,094 missing facts** or a graph-quality score. It does not compare to
the older 8,280-node arm-1 percentage. The old G51 name-inferred `pending`
edge plan is rejected because v3 retrieval traverses pending edges above its
trust floor and the synthetic agent batch would not identify a real source.

## 2026-09-22 — v3 summary source-tier continuity

542 combined smoke/SQL/settings checks passed in disposable databases; the
subsequent archive-and-restoration extension passed7/7 targeted controls. Actual
decay + own/cross/active-summary reader controls establish cache continuity,
unchanged source credit and no regeneration on archive-only moves. Cold source
edit/delete/privacy changes invalidate old caches; rolling notes rebuild from
cold originals. Cluster exclusion is enforced through shared filter builders.
An initial structural test caught a duplicated cluster predicate; the production
builders were extended instead of bypassing the invariant.

Migration fb29355706c8 roundtripped in isolation and was applied from verified
ea182446f5b7; it adds nullable cold batch coverage with ON DELETE SET NULL. No
legacy values inferred or corpus regenerated. Generation/NLI scores are controlled
in these integration tests, not evidence of a benchmark gain. Batch generation
still selects warm sources; stale all-cold batch regeneration remains unfinished.

## 2026-09-22 — v3 archived excerpt continuity

536 combined smoke/SQL/settings checks passed in disposable databases. New actual
decay→cold selection→100-token packing→restore controls cover vector and lexical
ranking, excluded conversations, original chunk identity/text/vector preservation,
and conflicting chunk IDs retaining the cold source. Migration ea182446f5b7
roundtripped in isolation, then applied from d9071335e4a6. Logs live at
`logs/v3-cold-chunks-final.log`; no model inference or benchmark gain claimed.
Prior interrupted run output under /tmp was absent on resume and not credited.

## 2026-09-21 — v3 cold cluster visibility

531 combined smoke/SQL/settings checks passed in a disposable database. Three
new controls exercise cluster inclusion/exclusion, explicit empty/nonempty batch
lists, unknown versus known-unlinked membership, actual decay→read→restore with
multiple cluster links and a deleted cluster, and migration roundtrip. These use
synthetic source text and actual PostgreSQL; no model-quality claim.

Nullable migration d9071335e4a6 applied from c8f60224d395 after isolated roundtrip.
No inferred historical memberships or corpus regeneration. Legacy unknown cluster
membership remains available without cluster constraints but is withheld when
membership is needed to enforce scope. Chunk/parent links and aggregate source
continuity are unfinished.

## 2026-09-21 — v3 cold representation/identity round trip

527 smoke/SQL/settings checks passed; standalone temporal suite61/61 passed.
Actual decay→cold SQL read→restoration controls preserve source-bound verifier
metadata, coverage/abstract/raw choice, session, intents, context and idempotency
identity. Write-off prevents restoration; a conflicting original idempotency key
retains the cold source. Verification scores are controlled here; no semantic
quality claim. Legacy unverified cold text still uses complete raw evidence.

Nullable migration c8f60224d395 roundtripped in a disposable store, then applied
from verified b7e5f013c284 to the working schema. No historical values inferred,
no corpus regeneration. A planted private SQL parameter control additionally
checks that retrieval failures log only exception class/SQLSTATE. Cluster/chunk/
parent links and aggregate source-manifest continuity remain unfinished.

## 2026-09-21 — v3 archive collision correction

313 smoke plus actual SQL decay controls passed in a disposable database. A newer
private live source and an older public cold row shared an ID; after a real decay
cycle the cold copy retained the corrected full text, summary metadata, role hash,
source timestamp/provenance, conversation/batch identity, privacy and vector, and
only then was the live copy removed. No model call or answer-quality inference.
Wider archival metadata/source-manifest parity remains open.

## 2026-09-21 — v3 batch-note support and source freshness

523 smoke/SQL/settings checks passed in a disposable database; the final loading-
race review was followed by13/13 batch writer/reader/provider/migration checks.
Standalone batch coverage11/11 passed. Model outputs/support scores are controlled
in these batch integration tests; prior actual-model source-note qualification
covers the reused verifier, not new batch answer-quality evidence.

Controls cover supported/unsupported compression, complete-source fallback,
source/output/policy/privacy changes, deletion, legacy NULL manifests, idempotence,
concurrent edits and incomplete generation. Provider controls prove whole input
and output reserve handling. Nullable migration b7e5f013c284 roundtripped in an
isolated store and was applied from a6d4e902b173 to the working schema. No corpus
regeneration or broad evaluation ran. Cold-source manifest parity remains open;
archival currently invalidates a batch cache rather than trusting missing evidence.

## 2026-09-21 — v3 budget-time source alternatives

Actual cached Qwen3-Reranker-0.6B, revision e61197ed45024b0ed8a2d74b80b4d909f1255473,
passed4/4 synthetic capacity controls: the deliberately oversized pair remains a
complete unscored fallback, smaller pairs still rank, and packing selects the
answer. Script `scripts/oneoff/v3_reranker_capacity_control.py`; artifact
`experiments/v3_repair/results/reranker_capacity.json`. The control temporarily
sets a512-token pair ceiling; production default remains4096. No threshold fitted.

510 smoke/SQL/settings checks passed in a disposable database, including real
normal/wide-net SQL and packing with reranking on/off (controlled scores). Separate
standalone suites: density13/13, document chunks15/15, temporal61/61. These validate
mechanisms, not comparative answer quality or a smaller-context benchmark win.
An earlier final regression failed5/508 after helper deletion also removed
adjacent constants; restored them and reran. The working corpus was not modified.

## 2026-09-20 — v3 complete fold input/output preservation

465 smoke/SQL/settings checks passed in a disposable database, plus a subsequently
added positive provider-boundary control (1/1) and the standalone conversation/
slot suite (28/28). The actual fold writer receives a late correction beyond the
former400-word cap and rejects an unsupported summary as its input. Unit controls
retain complete output tails, compact supported inputs, whole-unit grouping and
explicit pre-provider refusal of oversized complete requests. Snapshot controls
also invalidate changed support verdicts and verifier/coverage policy.

Provider responses are controlled here; these tests establish preservation and
integration, not semantic improvement of generated folds. No broad experiment or
additional model qualification ran. Snapshot policy2 requires regeneration of
older snapshots; no corpus rewrite/backfill was performed. Evaluation scope is
now explicitly LME oracle and semi-LSREP only, per the user; no full LME-S campaign.

## 2026-09-20 — v3 rolling-summary source freshness

317 smoke/SQL checks passed in a disposable database, including10 source-snapshot
controls and an additive migration roundtrip. Actual writer plus active/cross
readers reject edited/deleted/backfilled sources, changed output, and legacy NULL
snapshots; strictly newer additions preserve a dated checkpoint and increment it.
Generation and embeddings are controlled in these freshness tests: no semantic
accuracy is inferred. The standalone conversation/slot suite passed28/28 after
mirroring its migration-owned slot uniqueness index in ORM metadata. Its earlier
26/28 result was a disposable-schema mismatch, not a production slot regression.
Working migration a6d4e902b173 applied after checking f3c8d5e02b19 and verifying
the existing slot index; nullable source_manifest confirmed. No historical
snapshot backfill or corpus regeneration ran. Recursive fold quality remains open.

## 2026-09-20 — v3 background role and completion integrity

Fresh resume validation:306 smoke/SQL checks passed (three dependency deprecation
warnings) via the disposable database wrapper, including
`tests/test_background_output_contract.py` and `tests/test_representation_support.py`.
Actual worker callers receive controlled provider responses: cloud foreground name
never selects the background model; length-limited output cannot stamp batch
coverage, procedural completion, or overwrite the previous rolling checkpoint.
Runtime yield propagates. Separate standalone batch coverage script passed11/11
with a stop-completed provider fixture. These are integration/contract checks, not
LLM summary accuracy results. First fixture run had302 passes/3 errors because its
key-term fixture omitted required list keys; fixed before the fresh306-pass run.

## 2026-09-19 — v3 prompt budget and bookmark consumer repair

`uv run python tests/support/disposable_database.py -m pytest tests/smoke
 tests/test_representation_support.py -q --tb=short` passed288 checks with three
existing dependency deprecation warnings. The wrapper created/dropped its own
PostgreSQL database. Actual assembler controls check exact ICE-token accounting,
static-before-evidence eviction, constraints, unknown capacity and answer reserve.
Actual chat route with controlled classifier/window reaches HTTP400 before graph
usage; actual SQL bookmark reader preserves a late correction beyond1200 words
and rejects an unsupported summary. Project SQL filters active/scoped constraints
and sees a newly added constraint without a new sitting. No cloud model or paid
API was used; no answer-quality or tokenizer-calibration result is claimed.

## 2026-09-14 — v3 adversarial NLI and source-sentence follow-through

`qualify_nli.py --attribution` compares the original multilingual candidate and
`MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli` at
`b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7` on the same20 controls plus10 attribution
controls. Artifacts: `experiments/v3_repair/results/nli_multilingual_attribution.json`
and `nli_adversarial_attribution.json`. The second model accepts13/13 supported
and0/17 unsupported controls by argmax; it fixes the first model's three failures.
Complete-input float32 CUDA; short-pair inference+transfer1.397s, peak allocated
1.762GB. No source uploads. Training differences motivate selection, not a causal
claim from this comparison. The tiny non-English subset does not establish
multilingual reliability. Source/correctness labels are hand-authored synthetic
controls, not representative held-out ICE conversations.

`nli_production_path.json` records the same30 controls through
`src.memory.support.score_pairs` and `verify_support`:13 supported,17 not supported
at the explicit0.95 policy cutoff; an807-token input returns unknown before
inference, without truncation. The cutoff is not calibrated to a population.
Claim reading uses the shorter quotation only with supported current hashes;
otherwise it keeps the complete evidence paragraph. This establishes a consumer,
not a claim that NLI verifies world truth or solves every summary/conflict case.

A bounded live NuExtract3-Q8_0 template check added `source_sentence` to the three
existing slots. Its three exact source sentences preserved a PostgreSQL choice,
a hypothetical Redis cache and teaching direction; the Redis triple flattened
its condition. That motivates source-sentence rendering instead of trusting slot
order/modal information. This single synthetic response is not a new extractor
accuracy estimate. The subsequent controlled DB tests exercise the actual writer,
independent lexical/vector lookup, source roles/hashes, graph links and forgetting.

## 2026-09-13 — v3 NLI candidate diagnostic controls

`experiments/v3_repair/qualify_nli.py` ran the pinned multilingual mDeBERTa
candidate8adb042d on20 synthetic source/hypothesis pairs, float32 CUDA, complete
inputs without truncation. Artifact: `experiments/v3_repair/results/nli_qualification.json`.
Six supported controls were classified entailment; three of14 unsupported
controls were also classified entailment: hypothetical0.8634, quoted denial0.5722,
negated reporting0.8286. This disqualifies argmax entailment as an assertion
authority; no threshold was fitted. Source attribution/context preservation
remain mandatory. Inference plus GPU transfer1.285s, peak allocated1.136GB for
these short pairs, excluding model load and unrelated process VRAM. This is
candidate qualification, not ICE production semantic accuracy. No NLI gate activated.

# Provenance ledger

## 2026-09-12 — v3 local reranker qualification

One candidate: `Qwen/Qwen3-Reranker-0.6B` at HF revision
`e61197ed45024b0ed8a2d74b80b4d909f1255473`, downloaded into the local HF cache.
No corpus upload. Sentence Transformers 5.5.1, Transformers 5.9.0, Torch 2.11.0;
CUDA float16 on the 24 GB laptop GPU. Exact production instruction in
`src/retrieval/reranker.py`; no training or threshold sweep.

`uv run python tests/test_reranker_quality.py` scored 60 synthetic pairs:
five questions (port, discontinued tool, change date, deployment procedure,
authentication module), each in three forms and against four candidates.
**Correct item first 15/15; positive at zero 15/15; distractors below zero
41/45.** Four false admissions changed across phrasings: zero-floor rejection
is **unqualified and OFF by default**. Ordering is enabled; these controls do
not establish universal style invariance, multilingual performance, semantic
truth, multi-hop coverage or end-to-end answer improvement.

Both real `retrieve()` paths, with synthetic leg output and the actual scorer,
changed a fixed-budget selection from a distractor to the answering fact with
reranking on versus off (2/2). This tests selection wiring, **not database search
quality or a vector benchmark**. The final implementation requests only the
last-token logits, disables KV caching, and returns weights to CPU after scoring.
Final 60-pair call including lazy load: 2.876 s; process peak CUDA allocation
1.178 GiB. Not whole-proxy latency or peak under maximum-length inputs.

Artifact: `experiments/v3_repair/results/reranker_qualification.json`.
Earlier feasibility calls and the initial failed all-distractor rejection
assertion led to the ordering-only decision; no threshold was fitted to these
examples. Controlled-score smoke checks cover invalid results, repeated warning
fallback, representation-specific scoring, provenance and token packing.


## 2026-09-12 — frozen-v2 paper final analysis and NORA preparation

No new model run. Existing matched-cloud LongMemEval records reproduce ICE/vector
50.8/72.8% oracle and 43.0/69.5% full-S. Paired 20,000-resample intervals are
−22.0 [−26.6,−17.4] and −26.5 [−31.3,−21.8] points; common-question extra
phase degradation is +4.4 [−0.2,9.2]. Full-S abstention remains descriptive
(7/1 discordant; exact McNemar p=0.0703125). Aggregate outputs include paired
cells, four-outcome phase cells, provider-token and generation-time distributions.

LSREP repeats 219 probes into 1,211 observations at 52 checkpoints. Whole-probe
resampling yields ordinary-density Δ=+0.002 [−0.148,0.158]; without manual
replacements −0.020 [−0.169,0.136]. Merged vector-generalist scores include 130
failure assignments and two sibling substitutions. Complete-case all-data
Δ=+0.046 [−0.101,0.199] removes most density failures and does not replace
reliability. Paired ordinal ordinary counts are 216 ICE-higher, 215 vector-higher,
626 ties. These estimates condition on the same single-user histories.

Artifacts and reproducible entry points: `experiments/paper/ARTIFACTS.md`.
Canonical: `ICE_paper_v2.{tex,pdf}`; anonymous NORA research-track preparation:
`ICE_paper_arr.{tex,pdf}` (later renamed byte-for-byte to `ICE_paper_NORA.{tex,pdf}`). Paired/ordinal controls and PDF compilation validate
analysis and presentation, not universal system effectiveness or judge correctness.
Current v3 development state and the frozen architecture report are unchanged.


**What produced each artifact, recorded when it was produced.**

This file exists so that writing the paper is a matter of *reading* rather than
archaeology. Every entry below was captured at the time the run happened — model
revisions, library versions, row counts, decisions. Reconstructing any of it six
months later means guessing, and the parts that matter most (which exact weights,
which exact corpus) are the parts that become unrecoverable fastest.

**Standing rule (2026-07-26):** when a run produces an artifact that anything
downstream depends on — a corpus, a labeled set, a checkpoint, an experiment
result — add an entry here *in the same session*. It belongs in
`ICE_Architecture.md` eventually, but that describes the system as it *is*; this
records what was *done*.

**Pin model revisions, not just names.** A community quantization can be
re-uploaded, silently revised, or deleted. `cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit`
is not a reproducible reference; that repo *at revision `0ef577a5…`* is. HF caches
the revision as the `snapshots/<sha>` directory name, so it costs nothing to record:

```bash
ls ~/.cache/huggingface/hub/models--<org>--<name>/snapshots
```

---

## Environment (as of 2026-07-26)

| | |
|---|---|
| GPU | NVIDIA GeForce RTX 5090 Laptop, 24 GB (23.46 GiB usable), driver 610.43.03 |
| RAM | 62 GB |
| Python | 3.11.9 (`.python-version`), deps via `uv` |
| torch | 2.11.0+cu130 |
| transformers | 5.9.0 |
| vLLM | 0.22.0 — **the serving engine actually used** |
| SGLang | 0.3.6.post2 — installed but **unusable**: cannot import against this Triton (`default_cache_dir`) |
| Postgres | `pgvector/pgvector:pg16` via `docker/docker-compose.yml` |

---

## B1 — classifier retrain (schema v2), 2026-07-25/26

**Commits:** `1f834f1` core · `48e65cd` pipeline · `0e3c684` context-prefix fix ·
`04990b7` prompt cap + synth reorder · `b534863` gpt-oss profile + comparator ·
`7c7aeed` per-model request overrides · `6b275e8` labeler roster + High_Complexity
rule · `07e1f0c` hang fix · `5ed75ff` validation principle · `83f435a` two piles +
curation dedup. Migration `c4d7e91a2b58` (curated_labels schema v2).

### Embedder (unchanged from C17)

| | |
|---|---|
| model | `Qwen/Qwen3-Embedding-0.6B` @ `97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3` |
| width | native **1024** (v2 classifier); `slice384` MRL prefix only for v1 checkpoints + micro-NER |

### Corpus (`data/labeled/v2/`)

**39,289 rows**, 34% context-prefixed in the live exchange format (asserted
byte-identical to `classifier._get_context_turns`: last 3 user→assistant
exchanges, 150-word cap each, 500-word total).

| source | rows | origin |
|---|---|---|
| personal | 11,009 | 6,320 v1-corpus text + 4,689 fresh from `data/simulation/` via F10 adapters |
| lmsys | 8,570 | `lmsys/chatbot_arena_conversations` |
| wildchat | 8,479 | `allenai/WildChat-1M` |
| sharegpt | 8,465 | `anon8231489123/ShareGPT_Vicuna_unfiltered` |
| synthetic | 1,468 | v1 synthetic rows, **text reused, labels discarded** |
| icedev | 1,298 | 6 stitched DeepSeek ICE-N chats, 3,473 turns, 2026-06-04 → 07-03 |

v1 labels were never mapped forward — the single-label 3-way context head is the
defect B1 removes, so every row was relabelled from scratch.

### Labelers

Three distinct lineages, run sequentially (24 GB holds one model at a time).
Served by vLLM 0.22.0, `--enable-prefix-caching`, context length 8192,
temperature 0.0, seed 42, JSON-schema constrained decoding via `response_format`.

| slot | model | revision | family | throughput | notes |
|---|---|---|---|---|---|
| A | `Qwen/Qwen3-14B-AWQ` | `31c69efc29464b6bb0aee1398b5a7b50a99340c3` | qwen | 1.77 rows/s | needed `enable_thinking: false` + `max_tokens 1400`; without it ~10% truncated JSON |
| B | `cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit` | `0ef577a5710035bd2d3a3f27e4f5cb2e86a9a9ba` | gemma | 2.34 rows/s | cleanest run: 0.01% degenerate, 116 failures / 39,289 |
| C (tiebreak) | `openai/gpt-oss-20b` | `6cee5e81ee83917806bbde320786a8fb61efebee` | openai | 1.20 rows/s | MXFP4, MARLIN MoE kernel; needs the largest token budget of the three |

**Rejected candidates, with the reason** (so they are not re-picked):

| model | verdict |
|---|---|
| `mattbucci/Qwen3.6-27B-AWQ` | will not load — "input size is not aligned with the quantized weight shape" on `visual.blocks.*`; misquantized vision tower |
| `jeffcookio/Mistral-Small-3.2-24B-Instruct-2506-awq-sym` | loads and serves, emits **token soup** behind schema-valid JSON (18/18 rows). The reason `label.is_degenerate` + its abort gate exist |
| `cyankiwi/Qwen3.6-35B-A3B-AWQ-4bit` | 25.0 GB of weights > 23.5 GB VRAM |
| `hugging-quants/Mixtral-8x7B-Instruct-v0.1-AWQ-INT4` | 24.7 GB — same |
| `cyankiwi/GLM-4.5-Air-AWQ-4bit` | 63.4 GB — not close |

**On community quantizations:** unavoidable at this size (24 GB cannot run these
models unquantized, and official 4-bit AWQ frequently does not exist — Google ships
gemma-4 as bf16 + QAT GGUF only). Mitigations actually in force: two of six
candidates were rejected on *measured* behaviour rather than reputation; labels come
from consensus across three lineages plus a human audit; and FINAL's judge and GT
generation are **cloud/full-precision**, so quantization never touches a scored
result. For FINAL's local conditions the rule is to serve the *same* model across
conditions, so quantization is a constant in the ICE-vs-baseline delta.

### Measured agreement (two independent pairs, same stratified sample)

| | vs Gemma (n=184, qwen3-14b) | vs Gemma (n=142, gpt-oss) |
|---|---|---|
| Needs_Memory | 90.8% | 94.4% |
| Temporal_Recall | 96.7% | 98.6% |
| Needs_Live_Info | 97.3% | 95.1% |
| High_Complexity | 84.2% | 83.1% |
| topic / intent | 77.7% / 66.3% | 80.3% / 64.1% |
| all three heads | 36.4% | 38.0% |

The memory signals — the ones that gate retrieval — agree 90%+. The all-three
figure is a property of the gate (it compounds topic/intent noise onto context),
which is why `High_Complexity` was removed from the agreement requirement.

### Run 1 merge (2026-07-26, before the tiebreak)

A 39,203 labeled / B 39,173 / overlap 39,154 → **19,710 settled (50.3%)**,
19,444 queued for tiebreak, human queue 0 (rows reach a human only after the
tiebreak fails). Per-head disagreement: intent 11,059 · topic 8,303 ·
context_reliance 5,512. T2's deterministic detector contributed 288
`Temporal_Recall` positives. Audit sample 983.

⚠ Label counts from this merge are **half-counts** over the settled subset —
`Codebase_Query` at 24 is not a drop signal until the tiebreak completes.

### Run 2 merge — after tiebreak, union rule, and Pile B (2026-07-26)

**38,669 settled of 39,154 (98.8%).** gpt-oss tiebreak resolved 19,214 rows; the
union rule auto-settled the fuzzy heads (intent 3,263 · topic 1,740); Pile B added
289 hand-authored rows. **Human review queue: 544, all of them context-reliance
disputes** — the fuzzy-head arguments never reach a person. T2's detector
contributed 612 `Temporal_Recall` positives.

**Every label clears the 300 floor. Nothing is dropped**, including the spec's
predicted casualty:

| context signal | settled |
|---|---|
| (derived Zero_Shot) | 28,242 |
| Needs_Memory | 7,997 |
| High_Complexity | 2,520 |
| Temporal_Recall | 2,297 |
| Needs_Live_Info | 1,262 |

`Codebase_Query` 316 · `Code_Change` 1,567 · every other intent ≥ 873.

**909 corpus rows (2.3%) never settled** — 230 short of the tiebreak queue, 67
never labeled by either A or B, the rest labeled by only one so there was nothing
to compare. Accepted as loss (user).

### Pile B — hand-authored rows (289)

Written because the corpus **could not contain** these classes, not because they
are rare. A label gated on a capability the collection environment lacked stays
rare however much data you gather:

| class | organic | why censored |
|---|---|---|
| Needs_Memory across conversations | **0** of 6,806 | assistant couldn't see other chats, so nobody phrased it that way |
| Codebase_Query | 65 | no repo access — "where is X in my project" was pointless |
| Memory + Live_Info | ~137 | no web search to make it worth asking |
| Meta_AI about ICE's own memory | ~0 | no system with memory to interrogate |

Labels ship WITH the prompt and never reach the labelers (`scripts/classifier/
pipeline/authored.py`); batch scripts under `scripts/oneoff/b1_authored/`.

### Independent evaluation set — 207 probes (NEVER trained on)

`data/labeled/v2/eval_probes_independent.jsonl`, built from the user's own
`data/labeled/probes_labeled_ltm.jsonl` (708 rows → 238 unique prompts; 42 dropped
as already present in the training corpus).

This exists because train/val/test all descend from the same two labelers and
therefore inherit their shared blind spots — a split cannot detect the bias of the
process that produced it. Pile B cannot serve as the exam either, since it is
trained on. These probes were written by the **user**, months earlier, for
Experiment-1 curation, and no labeler in this pipeline has touched them.

Asserts **one** label, `Needs_Memory`, which is true by construction (a curation
probe is asked to test recall). The v1 topic/intent labels came from a weak 7B
model and are carried as an unscored hint. 64 of the rows carry model reasoning
concluding `Zero_Shot` against a stored label of `Long_Term_Memory` — the user's
override, and correct.

### Training splits (2026-07-26)

**33,197 rows → train 23,756 / val 4,386 / test 5,055.** 38.8% context-prefixed
(v1: ~0%), 1,000 hard-negative context pairs, template render 100%.
Conversation-grouped split so turns of one conversation cannot straddle train and
test. Hand-authored rows are **exempt from the standalone down-sampling** — the
first build discarded 32 of them to hit the context ratio, which throws away the
only examples of the censored classes.

### Training run 1 (2026-07-26) — miscalibrated, superseded

Cap 20, threshold 0.3. Recall 0.87–0.97 with precision 0.04–0.81 on **all 28
labels** — a model that fires nearly everything. Kept in the record because the
shape of that failure is the diagnosis: at ~1% prevalence the neg/pos ratio
saturates a cap of 20, so a miss costs 20× a false alarm and "always yes" is the
cheapest policy each head can learn.

### Training run 2 (2026-07-27) — the shipped candidate

`models/classifier/ice_classifier_v4_schema2.pt`. Seed 42, identical splits and
cached embeddings, so every number below is reproducible by re-running `train.py`.

| | |
|---|---|
| architecture | trunk 512→256, heads 11 / **12** / 4 = **27 logits**, 663,324 params |
| pos-weight cap | **5** (module default 3) |
| tag_threshold | **0.65**, fitted on val and stamped into the checkpoint |
| early stop | epoch 55, best val loss 0.9078 |
| schema change | **`Codebase_Query` dropped** — intent 13 → 12 |

**pos-weight cap sweep** (identical splits/seed; mean macro-F1 on test at
per-label fitted thresholds): cap 20 → 0.585 · cap 10 → 0.595 · cap 5 → **0.602**
· cap 3 → 0.595. **The cap was not the root cause.** After fitting thresholds all
four are within 0.017; the cap mainly moves *where* the optimum sits (0.55–0.65 at
low caps vs 0.85–0.95 at cap 20). The threshold did the work: 0.526 at the
inherited 0.3 vs **0.610** fitted — a bigger gain than any architectural change in
B1. Per-label thresholds were measured and **rejected**: 0.610 vs 0.609 global,
and the head where they would matter (context_reliance) never passes through
`_tags_above`.

**Test scores, per-label fitted thresholds** — topic 0.654 macro / 0.798 weighted ·
intent 0.521 / 0.622 · context_reliance 0.654 / 0.708. Key labels: Needs_Memory
**0.794** · Needs_Live_Info 0.685 · High_Complexity 0.572 · Temporal_Recall 0.567 ·
Code_Change 0.481.

**Gate 1 — D5 non-regression** vs the live v1 checkpoint, each model at its own
threshold: topic +0.193, intent +0.227, context_reliance +0.169, overall
0.453 → 0.649. **PASS** (a floor, not proof — the baseline is graded on a v2 rubric).

**Gate 2 — 207 independent probes + a 3,774-row false-fire control.** Retrieval
fires on real memory prompts **0.705 → 0.831**; false fires on no-memory rows
**0.238 → 0.118**; separation +0.467 → **+0.713**.

**Gate 3 — 104 hand-authored adversarial probes** (`hard_probes.py`, authored this
session, never trained on). Full 3-head exact match 53/104. On the decision that
matters — does retrieval fire — **accuracy 84%, precision 0.83, recall 0.82**
against the live v1's 78% / 0.73 / 0.84: false alarms nearly halved (15 → 8) for
one extra miss. The context-twin check confirms B1's central claim works: the same
sentence scores p_mem 0.74 without context and 0.22 with it (also 0.88→0.75,
0.64→0.40 — correct direction every time), which v1's 3-way softmax was
structurally incapable of.

### The label ceiling — the run's most important measurement

Per-label inter-labeler agreement (A vs B, positive-class F1) placed beside the
trained model's per-label F1: **correlation 0.90, mean gap −0.01.**

| label | labelers agree | model scores |
|---|---|---|
| Codebase_Query | 0.10 | 0.10 |
| Open_Exploration | 0.26 | 0.37 |
| High_Complexity | 0.42 | 0.57 |
| Code_Change | 0.55 | 0.48 |
| Troubleshooting | 0.71 | 0.69 |
| Generation | 0.76 | 0.75 |
| Needs_Memory | 0.79 | 0.79 |

The model has extracted what its supervision contains. **No amount of further
training, tuning, or fine-tuning on this corpus can move these numbers** — only
supervision from outside these labelers can. Record this before anyone plans
another retrain.

Two supporting measurements. (a) **Intent disagreements are 90–100%
one-directional**, not mutual — A said `Factual_Retrieval` where B said
`Open_Exploration` 1,030 times vs 8 the other way; B uses `Open_Exploration` 4.1×
and `Ideation` 2.4× more than A. That is labeler calibration, *not* label overlap,
so merging confused labels would delete real distinctions to hide one model's
bias. (b) A **22-row random audit**, all heads judged by hand: context_reliance
~5% wrong, topic ~10–15%, intent ~25–30%, with over-tagging the dominant error and
almost all of it on rows where all three labelers split (8.4% of the corpus, left
on the union rule by user decision).

### Codebase_Query — dropped, and how to bring it back

219 training positives (above §4's <150 floor) but test F1 **0.10**, precision
0.16, recall 0.08. Not a scarcity failure: labeler A tagged 452 rows, B tagged
221, and they **overlapped on 33**. The head reproduced its supervision exactly.
The corpus is website chat with no repository access, so the class barely occurs.
The annotations remain in the data and `dataset.py` ignores schema-absent tags, so
re-adding the schema entry and retraining restores it **with no relabeling** —
worth doing only once E7's MCP surface produces real navigation traffic. Roadmap
**E12** owns the decision; `label_schema.json`'s `dropped_labels` block carries the
definition and rationale.

### B2's weights after the v2 swap — predicted mistuned, measured fine

**The prediction, and why it was reasonable.** B2 consumes the classifier as a
scalar so a retrain would not force a rewrite; that seam held. But type
compatibility is not distribution compatibility: v1's `p_ltm` was one class's share
of a 3-way softmax (compressed, roughly ±2 in logit space) while v2's is an
independent sigmoid that saturates (roughly ±4.6). Every additive bump was sized
against the old range. Supporting evidence: on the 104 adversarial probes the v2
*head* wins 84% vs 78% with half the false alarms, yet end-to-end through
`decide_memory_retrieval` the two **tie at 80%** (v2 TP42/FP14/TN41/FN7, v1
TP41/FP13/TN42/FN8).

**The measurement, which refuted it.** `scripts/classifier/pipeline/tune_b2.py`:
coordinate descent over seven knobs, two passes, scored on 256 positives / 655
negatives (207 user curation probes + 104 authored adversarial probes + 600
held-out rows with no `Needs_Memory` gold). Under the correct objective the shipped
defaults are already essentially optimal; the sole admissible change is
`ltm_bump_creative` 0.7 → 0.35, worth **+0.005 specificity with 0.000 change on
both probe families**. Noise. **Not applied — B2 ships unchanged.**

Shipped operating point on that set: **balanced accuracy 0.865, recall 0.922,
specificity 0.808** (TP236/FP126/TN529/FN20).

**The objective is the finding worth keeping.** Plain balanced accuracy *does* find
+0.0105 — by zeroing four bumps and trading recall for specificity (0.922 → 0.871),
and the user-probe family loses 0.058 doing it. For a silent gate that is the wrong
direction: a false negative means retrieval never ran and nothing says so, while a
false positive costs one round-trip the assembler's budget already bounds. So the
objective is *maximise specificity subject to recall ≥ the shipped baseline*, and
per-family accuracy is reported to catch precisely that overfit.

Two mechanical traps recorded because they would fool a hand-tune:
`ltm_bump_low_confidence`, `ltm_bump_reference` and `ltm_length_weight` are **inert
on this data** — every grid value scores identically, so an argmax zeroes them by
tie-breaking and it looks like a result; and `ltm_bump_reference` only fires through
DI3's anaphora path, which a direct-model harness never exercises. The script keeps
the current value on ties for this reason.

So the end-to-end tie is **not** B2 miscalibration. B2's bumps deliberately spend
specificity to buy recall, which is correct here, and that trade flattens the head's
precision gain when measured by a symmetric metric.

### Live configuration changed this session

`temporal_label_threshold` **0.6 → 0.85** (`src/api/config.py`). `Temporal_Recall`
fires as a shadow of `Needs_Memory` (79% co-occurrence in training positives; mean
p_temporal 0.87 on hand-authored memory prompts with no temporal content), and it
is OR'd with T2's deterministic detector, so a low threshold makes the parser
redundant and biases toward always-retrieve. Z1-prep owns the final value and must
sweep it against the **independent** probe sets, never the held-out split.

---

## D8 / A9a / E12 — the post-promotion audits, 2026-07-27/28

No model was trained and no artifact re-generated; these runs *measured* the
promoted checkpoint against the code around it. Recorded because three deletions
and one roadmap item (T5) rest on the numbers, and because two of the findings
contradict what the specs predicted.

**Inputs, common to all three.** Checkpoint
`models/classifier/ice_classifier_v4_schema2.pt` (schema_version 2,
template_version 2, input_dim 1024, tag_threshold 0.65). Rows: `test.jsonl`
5,055 + `val.jsonl` 4,386 = **9,441** held-out, read through
`ICEClassifierDataset` so the cached `.emb_*.pt` embeddings are reused — the
inference input is byte-identical to training. Device CPU; no GPU needed.
Probe sets: `hard_probes_authored.jsonl` (104) + `eval_probes_independent.jsonl`
(207). Reproduce: `scripts/classifier/pipeline/eval_di3.py --splits test val`
and `scripts/classifier/pipeline/audit_labels.py`.

### D8 — DI3 vs the v2 head, on the rows DI3 intercepts

Slices are first-match rule order, i.e. the population each path was responsible
for. `conversation_length` is 0 because no caller passes it.

| slice | rows | share | topic F1 DI3→model | intent F1 DI3→model | retrieval acc DI3→model |
|---|---|---|---|---|---|
| code | 675 | 7.1% | .878 → .928 | .191 → .515 | .692 → .803 |
| sentiment | 92 | 1.0% | .238 → .791 | .246 → .622 | .707 → .772 |
| meta | 149 | 1.6% | .248 → .790 | .156 → .594 | .745 → .805 |
| noise | 0 | 0.0% | — never fires — | | |
| reference | 1,694 | 17.9% | (emits no tags) | | .852 → .777 **with** the bump |
| passed to ML | 6,831 | 72.4% | | | |

Decisions taken: all five paths deleted; no inline noise guard (zero population);
`ltm_bump_reference` and `ClassificationResult.reference_signal` deleted with them.

End-to-end gate on the 311 independent probes — **the only instrument that can
see this change**, because `score_hard_probes.py` and `eval_probes.py` both load
the checkpoint directly and never call `classify()`:

| | accuracy | precision | recall | silent misses (hard / user) |
|---|---|---|---|---|
| pre-D8 | .884 | .951 | .906 | 8/49 · 16/207 |
| post-D8 | **.897** | .952 | **.922** | **7/49 · 13/207** |

T2 side-effect: non-current TimeScopes 465 → 416; all 49 removed were false
positives (long pasted documents, p_ltm 0.00–0.16). `REFERENTIAL_WORDS` as a
substitute measures worse (527).

### A9a — the rollback contract, verified before touching it

`ice_classifier_v3_qwen_ft3.pt` carries **no metadata dict** (bare state_dict);
`load_checkpoint` infers schema_version 1 / input_dim 384 / heads (11,11,3) from
the weight shapes. Loading it through the live `PyTorchClassifier` returns
`Long_Term_Memory p_ltm=0.987` — and does so *only* because of the narrowing
branch A9a proposed deleting. Six copies of that branch consolidated into
`embedder.fit_width`; post-change both generations serve (v1 0.987, v2 0.993),
an illegal 512 narrowing raises, and `eval_probes` reproduces B1's recorded gate
off the v1 arm exactly (retrieval .705 → .831, false-fire .238 → .118).

### E12 — do B1's labels reach a decision?

`Code_Change`: head fires on 543/9,441 (5.75%), precision 0.42 / recall 0.50
against gold; mean **1.79** intents when it fires (alone on 148 = 27.3%), so it
delivers ~56% of its profile weight and shifts the largest leg by **0.291**
(base weights 0.2–1.2). Companions: Troubleshooting ×269, Generation ×105.
Against the B1 label-ceiling table its 0.48 sits under a 0.55 labeler ceiling —
**5× more learnable than the dropped `Codebase_Query` (0.10)**. Kept.

`Temporal_Recall`: gold co-occurrence **P(Needs_Memory | Temporal) = 78.1%**
(557 temporal rows, 2,140 memory rows, 122 temporal-without-memory), and
**P(Temporal | Needs_Memory) = 20.3%**. Label fires ≥0.85 on 310 rows, T2
detector on 416, overlap 135; the 175 label-only rows carry mean p_ltm **0.931**
and 172 (98.3%) already retrieve, so disabling the whole arm moves **1 decision
in 9,441**. As a *filter* on T2's gate instead: precision 84% (416 rows) → 89%
(≥0.5, 259) → **93% (≥0.7, 187)** → 94% (≥0.85, 135). As an extra OR-arm: admits
2 of 116 refused rows, both wrong. 250 of 557 gold-temporal rows carry no
parseable date; 206 never reach the gate at all. → roadmap **T5**, post-Z1.

### The style-dependence measurement (feeds G28)

Per-source firing of T2's gate arms, the finding that reframed G28:

| source | n | has `?` | starts with an interrogative | interrogative in first 8 words | signal discarded by the first-word rule |
|---|---|---|---|---|---|
| **personal** | 2,859 | 40% | **2%** | 23% | **21%** |
| lmsys | 2,084 | 45% | 25% | 35% | 10% |
| wildchat | 2,060 | 31% | 14% | — | — |
| sharegpt | 2,042 | 30% | 13% | 22% | 10% |

The rule reads word position 0; people write `"so what about comparision to the
ground truth"`. Note the public corpora disagree with each other 2x as well (25% / 14% / 13%), so this
is instability across populations, not one unusual user.

**And the head is not automatically the fix.** Firing-rate spread across the same
four sources: `has "?"` 1.5x, `interrogative-1st` 10x, `p_temporal>=.85` 8.2x,
**`p_ltm>=.5` 16.2x** — the model's outputs swing more than the crudest
heuristic. This is confounded (personal rows genuinely need memory more than
one-shot public prompts) and **the confound is the finding**: firing-rate-by-source
cannot separate different people from different meanings. Standing consequence:
treat it as a smell detector, and use paraphrase invariance (same intent, N
surface forms, measure the decision-flip rate) as the acceptance test — for the
heuristic AND its replacement. Roadmap **G28** owns that probe set.


## C16 — context measurement runs (2026-07-29)

The ledger's trigger fires here: this session produced measurements that later
claims rest on. Machine: RTX 5090 Laptop (24 GB), CachyOS. Ollama 0.30.x.

### The ruler — `words × 1.33` vs the real tokenizer

Tokenizer: `Qwen/Qwen3-Embedding-0.6B` (the embedder's own, already loaded).
Ratios are estimate ÷ real, so <1.0 is an UNDERCOUNT:

| content | words×1.33 | chars/4 |
| --- | --- | --- |
| plain prose | 1.20× | 1.12× |
| fenced Python | 0.53× | 0.72× |
| ICE's `[date] User:/Assistant:` stamped turn format | 0.55× | 0.60× |

**Why this matters beyond C16:** Experiment 2 measured BOTH arms with
`words × 1.33`. The vector-RAG baseline injected raw prose (overcounted ~20%);
ICE injected stamped structured text (undercounted ~1.7×). The reported "~25%
fewer tokens" is therefore biased in ICE's favour by an unquantified amount.
Any re-measurement must use a real tokenizer for both arms.

### Exp 2 re-read (no new run — re-analysis of `experiments/mature/results/`)

*Not a new discovery: `docs/specs/FINAL_experiments.md`'s reviewer table already
lists the 4.26-vs-4.25 ROI and the 22,411-vs-21,025 tokens as criticisms 2 and 3.
What was NOT recorded anywhere is the measurement bias in the section above,
which changes how those numbers should be read.*

| slice | ICE tokens | baseline tokens | ICE score | baseline score |
| --- | --- | --- | --- | --- |
| all 1,211 probes | 22,099 | 29,550 | 4.27 | 3.87 |
| excluding `ice_dev` (1,057 probes) | 22,411 | 21,025 | 4.26 | 4.25 |

`ice_dev` is where the baseline fed 88k tokens, OOM'd on 145 probes and scored
1.23. The headline −25.2% is that one conversation; on everything else ICE
costs **+6.6% more for +0.01 score**. The baseline's std was 27,006 on a mean
of 29,550 — the mean summarised nothing. ICE's own std was 3,026 on 22,411,
i.e. it emitted ~22k regardless of the question. **Acceptance statistics from
here on: paired median and win-rate, never a mean of means.**

### Embedder device

Same model, same texts, `sentence-transformers` on this machine:

| | CPU | GPU |
| --- | --- | --- |
| one encode | 321 ms | 21 ms (11 ms warm) |
| batch of 100 | 22.5 s | 0.38 s |
| VRAM held | — | ~1.2 GB |

`device="cpu"` was hardcoded (uncommented) since G23/C17's embedder
consolidation `d4d0a79`. Every chat turn encodes the prompt on the pre-flight
path. Now `embedding_device` = auto | cuda | cpu, defaulting to GPU when one
exists (user decision 2026-07-29: GPU by default, never GPU-only).

**Cross-device vector difference:** cos(cpu, gpu) = 0.9998–0.9999, max
component |Δ| ≈ 2.2e-3, TF32 matmul off. **Decision impact, live v2 head
(`ice_classifier_v4_schema2.pt`), all 207 rows of
`data/labeled/v2/eval_probes_independent.jsonl`:**

- `context_reliance` (the memory gate): **207/207 identical**
- all labels identical: **199/207** — 8 borderline multi-label tags cross the
  0.65 threshold

So the gate does not move; leg weighting wobbles at the margin.

### Serving-window truth

`tinyllama:latest` — registry `8192`, GGUF `2048`, live runner (`/api/ps`)
`2048`. `derive_total_budget`'s minimum guardrail returned **4,000** for it,
i.e. twice the whole window before any output. Fixed: reality outranks the
floor, and `context_generation_reserve` (2,048) comes off the top.

### Silent truncation — confirmed, not inferred

Ollama's `/v1` shim **does** honour `stream_options: {include_usage: true}`.
Prediction vs the server's own `prompt_eval_count`, per request:

| prompt | predicted | actual | ratio |
| --- | --- | --- | --- |
| short | 283 | 331 | 0.855 |
| short | 341 | 408 | 0.836 |
| **oversized (~2,900 tokens)** | **2,909** | **2,047** | **1.42** |

The last row is the finding: the server received 2,047 tokens — exactly the
model's window — for a prompt of ~2,900. **The prompt was silently truncated,
and truncation keeps the newest messages, so the block most likely destroyed
is the retrieved-memory block.** The 0.83–0.86 ratios on the short prompts are
the embedder-vs-Llama vocabulary gap and are why
`token_count_safety_margin` was raised 1.10 → **1.20** (measured, not assumed).

---

## A9b / A12 / G4 — the background-pipeline evaluation (2026-08-03)

An evaluation session: no production code was written, and the ledger's trigger
fires because the A9b, A12 and G4 decisions now rest on the measurements below.
Machine: RTX 5090 Laptop (24,463 MiB), Ollama **0.30.7**, service env
`OLLAMA_KEEP_ALIVE=-1  OLLAMA_FLASH_ATTENTION=1  OLLAMA_KV_CACHE_TYPE=q4_0`.

### The turn set

58 turns from `data/simulation/simulation_full.jsonl` (gitignored, personal —
never committed, and no turn text appears in this file). Stratified over the
four Exp-2 conversations (Shinchan, Flaw, ICE-Dev, Masters) plus the rest of the
personal corpus, crossed with a length band (short <150 w / medium <600 w /
long), 4 per cell, turns over 2,500 words excluded. Seed **20260803**. Chosen
because these are the domains ICE actually serves and the ones Z2 reuses, so
results transfer.

### ⚠ The finding the rest of the session hangs off

**Every background LLM call returned nothing.** Reproduced on six real call
sites against the live default background model, each at its own shipped
`max_tokens`:

| call site | budget | as shipped | with `reasoning_effort="none"` |
| --- | --- | --- | --- |
| `codex_extractor.extract_triplets` | 500 | **0 triplets**, empty response | 6.5–7.5 triplets/turn |
| `post_flight._summary_llm_call` | 300 | **empty string** | median coverage 0.92 |
| `maintenance_agent` decider | 200 | **None** (`agent_llm_failed`) | `{"verdict": "merge"}` |
| `decision_extractor._extract_llm` | 300 | **None** | decision + rationale JSON |
| `clustering._generate_cluster_name` | 200 | **`"Unnamed Cluster"`** | `"Symbolism of Existential Flaws"` |
| `documents.detect_blob_kind` | 8 | `blob_kind_unparsed` → default | decides correctly |

*Not* individually tested: reflection ×5, batch_summarizer, conversation_summary,
procedural_extractor, the codex reconciler, raw_slicer, registry tagging. They
share the mechanism; that is an inference, not a measurement.

**Mechanism.** Every model in the live registry except `qwen3:4b-instruct` is a
reasoning model. Ollama spends the output budget inside a hidden reasoning
block, returns `finish_reason="length"` with `content=""`, and puts the thinking
in a separate `reasoning` field ICE never reads. Measured budget needed for ONE
summary: **gemma4:12b 810 tokens, gemma4:26b-a4b 919**. ICE allows 300.

**Thinking ON is not the alternative.** 26B, thinking on, budget raised 5× to
2,500: **0 triplets on 12/12 turns at 42.0 s each**, against 7.5 triplets at
6.6 s with thinking off. The reasoning block scales with input length.

**Two of the six degrade silently** — `"Unnamed Cluster"` and
`blob_kind_unparsed → document` are fallbacks that make a dead layer look like a
working system. That is why this survived undetected.

### What Ollama's OpenAI-compatible `/v1` endpoint accepts

⚠ **This table is what was TESTED, not the complete control surface.** It was
assembled by hitting the four things this session happened to need; the native
API exposes more, and the gap has not been enumerated. Treat it as evidence that
the shim drops parameters, not as the list of parameters it drops.

| parameter | honoured on `/v1`? | evidence |
| --- | --- | --- |
| `options` (`num_ctx`, …) | **NO** | ctx stayed 32,768; native `/api/chat` allocated 16,384 and 745 MiB less on a 4B |
| `keep_alive` | **NO** | expiry stayed at year 2318; native honoured 30 s exactly |
| `think` | **NO** | content still empty |
| `chat_template_kwargs` | **NO** | content still empty |
| ~~JSON-schema constrained decoding (`format`)~~ | ~~**NO** (native only)~~ | ~~documented upstream; OpenAI `response_format` is ignored by Ollama~~ |
| **⚠ THE ROW ABOVE IS WRONG — corrected by the G32 audit below (2026-08-03).** It was recorded from upstream documentation, not measured, and it is the one row in this table nobody tested. `response_format: {"type":"json_schema"}` **IS honoured** (8/8); only `{"type":"json_object"}` is ignored (0/8). | | see *G32 — the Ollama control-surface audit* |
| `reasoning_effort: "none"` | **YES** | `finish_reason=stop`, 35 output tokens, clean content |
| `stream_options.include_usage` | YES | C16 already relies on it |

### NER candidates

`numind/NuNER_Zero` @ **`c90187673f464518dca09f41689184ed6976242c`** — MIT,
448.9M params, backbone `microsoft/deberta-v3-large`, `max_len=384`
**GLiNER-words** (punctuation counts: 350 whitespace words measured 424 and was
silently truncated), `max_width=1`, so the card's `merge_entities` is mandatory.
`numind/NuNER_Zero-4k` @ `7a7cd8d65af2572c297054dbaf8f25c0d46da55d` (max_len
2048, longformer backbone) — exceeding its limit is a CUDA device-side assert,
not an exception. `urchade/gliner_large-v2.1` measured as a cross-check and lost
on every probe (`Redis/dataset`, `My character/character`, `competes/event`).

Latency, median ms, by device and input size:

| | micro-NER GPU | micro-NER CPU | NuNER GPU | NuNER CPU |
| --- | --- | --- | --- | --- |
| short prompt (pre-flight) | **13** | 272 | 16 | 446 |
| full turn (background) | 345 | **16,811** | **101** | 4,458 |

197 relation labels accepted in 0.088 s; 5 → 19 labels costs +7%. **Label count
is not a constraint**, which settles the open question in the A9b entry.

Style invariance (20 turns, meaning fixed, form varied; Jaccard of the
case-folded entity set against the original):

| variant | micro-NER | NuNER Zero |
| --- | --- | --- |
| lowercase | **0.000** (0/20 identical) | 0.732 |
| punctuation stripped | 1.000 | 0.855 |
| `"ok so like "` prefix | 1.000 | 1.000 |
| filler inserted | 1.000 | 0.932 |

### NER per consumer — the result that made A9b a division, not a swap

**Codex grounding** (`extract_triplets`, 10 turns, same model and prompt, only
the NER swapped): micro-NER **104** triplets total / median 9.5, winning on
**9 of 10** turns; NuNER 80 / median 7.0, winning on 0. The entity list is a
*permissive whitelist*, so a long noisy list gives the model more legal subjects
and it discards the junk itself, while a short clean list forbids real facts.

**Union arm, run 2026-08-03 after the `reasoning_effort` fix landed** (10 turns,
same model and prompt, three arms in one run):

| grounding | total triplets | median | grounded share | median s | paired vs micro |
| --- | --- | --- | --- | --- | --- |
| micro-NER | 166 | 17.5 | 0.952 | 6.97 | — |
| NuNER Zero | 84 | 7.5 | 0.738 | 5.54 | median −6.0, 2W/1T/7L |
| **union** | **170** | 15.0 | 0.953 | 7.94 | median **+1.0**, 5W/2T/3L |

So the union is a **tie-to-marginal-win over the micro-NER alone** (+4 triplets
over 10 turns), not the clear win the pre-flight numbers suggested — and it
costs +14% latency. NuNER alone remains clearly worst here, and its lower
grounded share (0.738 vs 0.952) is the mechanism made visible: the narrow
whitelist does not stop the model proposing facts, it just marks a quarter of
them low-confidence.

⚠ **Absolute counts vary run to run** — the micro-NER arm scored 104 in the
first run and 166 in this one on the same turns with the same model at
temperature 0. Only *within-run* comparisons are used anywhere in this entry.

**Clustering** (within- vs across-conversation entity overlap, five
conversations as weak labels):

| | mean within | mean across | ratio | entities in ≥3 conversations |
| --- | --- | --- | --- | --- |
| micro-NER | 0.0435 | 0.0221 | 1.97× | **28** (`and`, `but`, `for`, `not`, `now`, `let`, `like`, …) |
| NuNER | 0.0252 | 0.0009 | **28×** | **1** |
| union | 0.0395 | 0.0182 | 2.2× | 31 |

The micro-NER tags **function words** as entities; `_NER_STOP` does not contain
them and `_EDGE_TRIM` only trims them at span edges, not as standalone spans.

**Pre-flight graph matching** (entities from the user's prompt against real
Codex node names, built by running `extract_triplets` over the same
conversations):

| | node hits | prompts with ZERO hits (of 58) | median entities/prompt |
| --- | --- | --- | --- |
| micro-NER | 58 | **48** | **0** |
| NuNER | 43 | 33 | 3 |
| union | **94** | **30** | 3 |

### Background model candidates — generation

30 turns, `reasoning_effort="none"`, must-terms held fixed per turn, production
summariser path verbatim. Paired against the incumbent (median delta + win rate,
never a mean of means):

| model | size | median coverage | median Δ | W/T/L | win rate | speed |
| --- | --- | --- | --- | --- | --- | --- |
| `gemma4:26b-a4b-it-q4_K_M` | 18.0 GB | 0.92 | — | — | — | 1.0× |
| `gemma4:12b` | 7.6 GB | 0.90 | −0.020 | 11/4/15 | 0.42 | 0.53× |
| `qwen2.5:7b` | 4.7 GB | 0.08 | −0.817 | 0/0/30 | 0.00 | — |
| `qwen3.5:4b` | 3.4 GB | 0.92 | 0.000 | 13/7/10 | 0.57 | 1.60× |
| `qwen3:4b-instruct` | 2.5 GB | **0.98** | +0.040 | 17/3/10 | **0.63** | 1.69× |

`qwen3:4b-instruct` emitted the required `Abstract:` line on only **60%** of
summaries — format compliance is a separate axis from coverage.

### Background model candidates — extraction

Same turns, ICE's own `extract_triplets`, `reasoning_effort="none"`:

| model | median triplets | mean | turns yielding zero |
| --- | --- | --- | --- |
| `gemma4:26b-a4b-it-q4_K_M` | **7.5** | 11.17 | **1 / 12** |
| `qwen3:4b-instruct` | 3.5 | 4.17 | 4 / 12 |
| `qwen3.5:4b` | 2.0 | 1.75 | 4 / 12 |

Only the 26B handled all four negation probes correctly. **This gap was measured
against an UNCONSTRAINED decoder** — see the A12 entry for why that makes the
number provisional.

### Rejected candidates, with the symptom (so nobody re-tests them)

* **`qwen2.5:7b`** — degenerate repetition on short *and* long inputs, with a
  recurring Spanish token (`pérdida`); `llama3:8b` and `tinyllama` are clean on
  the identical prompt, so it is a bad quant, not the q4_0 KV cache. It is
  currently `settings.default_fallback_model`.
* **`gemma4:12b`** — worse than a 4B on summaries at 3× the size and half the
  speed.
* **`numind/NuExtract3`** @ **`2e9fca82ee641e6bb6e1f5d905241e994be27a07`** —
  Apache-2.0, base `Qwen/Qwen3.5-4B`, 4.54B BF16, vLLM 0.22.0
  (`--max-num-seqs 16` required: the hybrid Mamba cache refuses the default
  256), **12,587 MiB resident**. Its template grammar *does* express ICE's
  triplet shape including a `"boolean"` negation field, and it was flawless on
  four short probes — it even split "no longer uses PostgreSQL, moved to SQLite"
  into a negated and a positive triplet, which the incumbent did not. **But with
  the 197-relation enum, 1 turn in 3 enters an infinite repetition loop** — the
  same triplet emitted forever, still looping at 6,000 output tokens. Enum size
  is the driver: 197 → 66.7% parse / 11.07 s; 51 (property leg) → 91.7% /
  4.89 s / 10.5 triplets; none → 100% / 0.58 s. Kept only as a property-leg
  candidate.
* **`knowledgator/gliner-multitask-large-v0.5`** — its "Open Information
  Extraction" mode is `labels=["match"]` plus a natural-language prompt, i.e.
  prompt-matched spans, **not** open triplets. This closes the one question the
  previous session left open; the earlier conclusion stands.

### Shortlist for the deferred model benchmark (selected by property, not size)

Chosen on the three properties the measurements showed actually decide the
outcome — non-reasoning, sound quantization, structured-output discipline — and
explicitly **not** on parameter count, since a 7B was the worst arm and a 12B
lost to a 4B:

* **IBM Granite 4.1 3B / 8B** (Apache-2.0) — non-reasoning by design, built for
  structured output, leads tool-calling benchmarks, notably token-efficient.
* **Ministral 3 8B** (Apache-2.0), **Gemma 4 E4B** — closest peers.
* **Nemotron-mini 4B** — reported to produce valid JSON where Llama 3.2 3B fails.
* Incumbents to beat: `qwen3.5:4b`, `qwen3:4b-instruct`.

**The benchmark is deliberately deferred until constrained decoding lands**,
because the extraction gap above was produced by an unconstrained decoder and a
schema constraint is expected to change the ranking.

### GPU / residency measurements

| | |
| --- | --- |
| chat model resident (`gemma4:26b-a4b-it-q4_K_M`) | 16,446 MiB, cold load **7.24 s** |
| `qwen3.5:4b` | 3,439 MiB, 3.27 s |
| `qwen3:4b-instruct` | 3,916 MiB, 1.62 s |
| 26B + a 4B co-resident | 19,661 MiB by Ollama's own accounting, **21,662 by nvidia-smi** (Ollama under-reports ~2 GB) |
| `num_ctx` effect on the 26B | 16,329 MiB at ctx 4,096 vs 16,446 at 32,768 — **120 MiB across an 8× range**, because the KV cache is q4_0 |
| explicit unload | `POST /api/generate {"model": X, "keep_alive": 0}` → `done_reason: "unload"`, gone from `/api/ps` |

A CUDA OOM occurred during the session with 22 GB held — a 26B nobody was using
plus a 4B in use — because `OLLAMA_KEEP_ALIVE=-1` means nothing is ever
released. One unload call freed 18 GB.

### Two silent-degradation traps confirmed, both CWD-relative model paths

| path | file | behaviour outside the repo root |
| --- | --- | --- |
| `models/ner/ner_model.pt` | `ner_utils.py` | silently falls back to a capitalized-word regex, **no log line** |
| `models/model_registry.json` | `registry.py` | `load_registry()` returns `{}` → `get_fallback_model()` → `settings.default_fallback_model` = `qwen2.5:7b`, the broken model |

Both fired accidentally during this session and both produced results that
looked like findings until the working directory was checked: one run's NER
entity count silently dropped 52.7 → 34.1, and one run's background model
silently became the broken quant.

### Tooling note

`gliner==0.2.28` + `onnxruntime` were installed into `.venv` with `uv pip
install` for this evaluation and are **not** in `pyproject.toml`/`uv.lock`; a
`uv sync` removes them. Scripts were run via `.venv/bin/python` directly,
because `uv run` re-syncs the environment on every invocation.

---

## G32 — the Ollama control-surface audit (2026-08-03)

The audit G32 makes its own first deliverable. No production code was written.
Same machine as the A9b/A12/G4 session above: RTX 5090 Laptop (24,463 MiB),
Ollama **0.30.7**, service env `OLLAMA_KEEP_ALIVE=-1 OLLAMA_FLASH_ATTENTION=1
OLLAMA_KV_CACHE_TYPE=q4_0`. Probe models `qwen3:4b-instruct-bg` and, for the
thinking arms, the resident `gemma4:26b-a4b-it-q4_K_M`. Full write-up in
[specs/G32_ollama_transport.md](specs/G32_ollama_transport.md) §0.

Every probe is two-sided against an **observable** effect (a number in
`/api/ps`, a response field, schema conformance). "It didn't error" is never
the test — the shim accepts unknown parameters silently.

### Correction to the table above

`response_format: {"type": "json_schema", …}` is **honoured** by Ollama's `/v1`
shim. Measured on the schema shape codex extraction needs — an array of
triplets whose `relation` is enum-constrained:

| arm | conformance (n=8) |
| --- | --- |
| native `format: <schema>` | **8/8** |
| `/v1 response_format: json_schema` | **8/8** |
| `/v1 response_format: json_object` | **0/8** |
| `/v1` no constraint (control) | **0/8** |

Conformance is checked two-sided: valid JSON **and** correct keys **and** every
`relation` inside the enum. A stronger arm confirms the constraint actually
binds rather than the model merely cooperating — with the enum narrowed to the
single value `RELATES_TO`, which no verb in the text implies, both the native
and `json_schema` arms emitted `RELATES_TO` five times out of five.

⇒ `json_object` — **the form `maintenance_agent.py:399` sends today** — is
indistinguishable from sending no constraint at all.

### Parameters still confirmed dropped by `/v1`

| control | native | `/v1` | observable |
| --- | --- | --- | --- |
| `options.num_ctx` | 8,192 allocated | 32,768 (the default) | `/api/ps` `context_length` |
| `options.top_k=1` @ temp 1.6 | 3 → **1** distinct | 6 → **6** distinct | output spread, n=6 |
| `keep_alive: 0` | **unloaded** | still resident | `/api/ps` membership |
| `think: false` | 0 ch thinking, real content | no such key | `message.thinking`, on the 26B |

Honoured on both: `temperature`, `seed` (1 distinct at temp 1.6, n=4), `stop`,
`max_tokens`. Native streaming carries `prompt_eval_count`/`eval_count`/
`done_reason` on the final chunk **unconditionally**; `/v1` needs
`stream_options.include_usage`.

### Truncation — the C16 finding explained, and one arm invalidated

⚠ **A first comparison here was invalid and is recorded because the shape
recurs**: the native arm sent `num_ctx=2048`, the `/v1` arm sent nothing — and
`/v1` *drops* `num_ctx`, so it ran at 32,768 and never truncated. The apparent
result ("native is loud, the shim is silent") was an artifact of two different
windows. Redone with the window pinned on the resident runner.

Ollama 0.30.7 does **not** truncate by default — it **reloads the runner at a
larger window**. A runner pinned at 2,048 received ~6,012 tokens and came back
resident at 32,768, answering normally, on both transports.

Silent truncation happens only when the model **cannot** grow. On `tinyllama`
(GGUF ceiling 2,048), a ~6,012-token prompt returned, on **both** transports:

    HTTP 200 · done_reason "stop" · prompt_eval_count 2047

~4,000 tokens discarded, no error, no flag, **natively too**. This reproduces
and explains C16's `predicted=2909 / actual=2047`: tinyllama was the model that
could not grow. **The native endpoint is not inherently louder about
truncation.** Loudness comes from the *combination* — send `options.num_ctx`
explicitly and the same request becomes a typed refusal:

    HTTP 400 exceed_context_size_error
    "request (6012 tokens) exceeds the available context size (2048 tokens)"
    n_prompt_tokens 6012 · n_ctx 2048

`n_prompt_tokens` and `n_ctx` are the two numbers ICE's budget arithmetic wants
to check itself against, and `num_ctx` is exactly what the shim drops.

### `/api/show` exposes a `capabilities` list

`gemma4:26b-a4b-it-q4_K_M` → `['completion','vision','tools','thinking']`;
`qwen3:4b-instruct-bg` → `['tools','thinking','completion']`; `gpt-oss:latest`
→ `['completion','tools','thinking']`.

⚠ **Template-derived, not behavioural.** `qwen3:4b-instruct-bg` advertises
`thinking` and emits **0 characters** of it under both `think:true` and
`think:false`. Usable as a negative filter (absent ⇒ unsupported), never as a
positive guarantee.

### Endpoints, and what ICE uses

All present on 0.30.7: `/api/chat`, `/api/generate`, `/api/embed`,
`/api/embeddings`, `/api/ps`, `/api/show`, `/api/tags`, `/api/pull`,
`/api/push`, `/api/create`, `/api/copy`, `/api/delete`, `/api/blobs/:digest`,
`/api/version`, `/api/signout`, plus `/v1/{chat/completions,completions,
models,embeddings,responses}`. ICE uses **four**: `/v1/chat/completions` (chat
path via raw httpx; background path via the OpenAI SDK), `/api/tags`
(`registry.populate_from_ollama`), and `/api/ps` + `/api/show`
(`runtime_probe`). `/api/embed` returned **501 "does not support embeddings"**
and is a non-lever regardless — ICE embeds locally and G23 pinned embedding
identity.

### Two live defects found while auditing, both transport-independent

1. `maintenance_agent.py:399` sends `response_format={"type":"json_object"}` —
   measured 0/8, i.e. no constraint at all.
2. `registry.py:162` hardcodes `model="Qwen/Qwen2.5-3B-Instruct-AWQ"` (the
   *dedicated*-mode default) while `get_bg_client()` in the default *shared*
   mode points at Ollama → verified `404 model 'Qwen/Qwen2.5-3B-Instruct-AWQ'
   not found`, swallowed by `except Exception: return {"topic_tags": [],
   "intent_tags": []}`. Background model auto-tagging has been dead in the
   default configuration, silently — a third instance of the CLAUDE.md
   silent-fallback rule.

### The relation-matching evidence run (2026-08-04)

Run to decide how G32/a1 should handle the relation vocabulary. **It overturned
the design the session had converged on**, so the numbers matter more than the
conclusion that preceded them.

**Setup.** 300 turns, **identical across both arms** (fixed seed 20260804):
150 personal (`data/simulation/simulation_full.jsonl`, gitignored) + 150 public
(50 each lmsys / wildchat / sharegpt from `data/labeled/v2/corpus_raw.jsonl`),
all ≥60 words. Model **`qwen3:4b-instruct`** — the 26B arms were dropped
mid-run because A12 already decided one small model, so characterising the 26B
would describe a model ICE will not ship. Harness is standalone (`harvest.py`),
**not** `extract_triplets`, because that function drops out-of-vocabulary
relations at `codex_extractor.py:514` — the dependent variable. Fidelity is
preserved where it counts: the prompt is **captured from the real
`extract_triplets` via a stub client**, asserted to contain **197/197**
relations, the category headers, and the *"if nothing fits, SKIP IT"* rule.
No filtering of any kind is applied afterwards.

**Arm C — JSON shape constrained, `relation` left free text.**

| | |
|---|---|
| triplets | 1,699 (689 distinct relations) |
| in-vocabulary | 547 — **32.2%** |
| **out-of-vocabulary** | **1,152 — 67.8%**, every one silently destroyed today |

Out-of-vocabulary rate by source: lmsys 62% · personal 66% · wildchat 70% ·
sharegpt 78%. The most frequent misses are not near-misses of vocabulary terms,
they are **ordinary English the 197-word list does not contain**: `is` (92×),
`has` (68×), `includes` (29×), then a long tail of free inventions
(`is_exam_of`, `exists_in`, `designed_as`, `has_task`).

**The deterministic ladder, measured on that real output.** Levels are
exact → lexical normalisation → rule-based (helper verbs, articles, preposition
synonyms) → alias dictionary → lemmatisation (nltk WordNet) → fuzzy
(rapidfuzz) → token containment → embedding.

| level | distinct resolved | occurrences resolved |
|---|---|---|
| L1 exact | 0/606 | 0.0% |
| L2 normalize | 2/606 | 0.2% |
| L3 rules | 5/606 | 0.7% |
| L6 lemmatize | 13/606 | 2.7% |
| L5 fuzzy WRatio ≥90 | 52/606 | 20.9% |
| L5 fuzzy ratio ≥92 | 4/606 | 0.5% |
| containment | 30/606 | 3.7% |
| L7 embedding ≥0.85 | 46/606 | 23.9% |
| **cascade L1▸L2▸L3▸L6▸L5(92)▸containment** | **38/606** | **5.7%** |

⚠ **A 31-probe hand-authored set scored this same cascade at 24/24 with zero
errors.** Real output scores it at **5.7%**. The probe set was written by the
same author as the ladder and tested the failures that author imagined
(space-vs-underscore, typos, helper verbs); the model's actual failure is
**inventing new concepts**, which no string method can map. Recorded as
[TRAPS](TRAPS.md) #13.

Hand-audit of the cascade's 29 distinct proposals: ~4 are wrong (≈14%), and
**two are direction inversions** — `is_used → uses` and `is created by →
created` reverse the subject and object. Both came from containment/lemmatise,
neither of which knows about direction.

**Arm D — same 300 turns, plus the 197-value enum at the decoder.**

| | |
|---|---|
| triplets | 1,673 (143 distinct) — essentially unchanged volume |
| in-vocabulary | **100%** by construction |

Paired against arm C on the **716** `(turn, subject, object)` triples both arms
produced identically: the relation agrees on 406 (**57%**), differs on 310, and
in **292** of those the shape arm's pick was out-of-vocabulary — i.e. those are
facts today's code destroys and the enum "rescues".

**Hand-audit of the top 45 rescues: roughly 8–10 are acceptable and ~35 are
wrong (≈75–80%).** The failure has a clear shape — a few relations act as
**attractors** that absorb anything inexpressible:

    is                    -> is_employed_by   (7x)
    is_defined_by         -> is_dating        (6x)
    is_family_member_of   -> is_dating        (3x)
    monitors              -> is_employed_by   (3x)
    is_sibling_of         -> is_separated_from(2x)
    has_environmental_impact -> is_founder_of (2x)

against genuine successes like `includes → contains` (10×), `feature →
features`, `worked_on → works_on`, `involved_in → participates_in`.

⇒ **The enum converts ~1,126 silently-dropped facts into confidently-wrong
ones.** A dropped fact costs recall; a wrong fact is retrieved and served as
truth. The enum is **not** adopted.

**Truncation — a separate live bug, confirmed.** At production's
`max_tokens=500`, `finish_reason == "length"` occurred on **2 of 12** turns and
the JSON was unparseable every time. **Constrained decoding does not prevent
this** — it guarantees a valid grammar *prefix*, not completion within budget.
`finish_reason` is present on every response and **no caller in `src/` reads
it**.

**What the run actually establishes.** The problem is not the transport, the
constraint, or the matching algorithm — it is that **the 197-relation
vocabulary does not fit real conversation**, and the three most-wanted
relations are `is`, `has` and `includes`. Neither dropping (32% kept) nor
forcing (100% kept, ~78% wrong) is acceptable, and string matching recovers
5.7%. The decision belongs to a vocabulary experiment with this data in hand —
scheduled at **Z2** — and the 606 ranked missing relations this run produced
are its input.

## G31 / G5 / G25 — cluster ①, the instrument-trust pass (2026-08-08)

**Why these are recorded.** None of them produced a corpus or a checkpoint, but
all three produced *measurements a later decision will rest on* — specifically,
two measurements that **contradict what the roadmap said was true**. A future
session scoping G25, or wondering whether a pre-2026-08-08 result is
trustworthy, needs these numbers rather than the entries' prose.

**Environment.** Same machine and stack as the 2026-08-03 sections. Postgres
`pgvector/pgvector:pg16` (docker), Ollama on :11434, live store **empty**
(0 conversations, 0 turns) before and after — the three residue rows created
during validation were removed, see CLEANUP.md.

### G31 — what the working directory silently changed

Probe: import `src.api.config` + `src.model_registry.registry` from two
directories and diff. Read-only, no DB, no model load.

| observable | from repo root | from `/tmp` (before fix) | from `/tmp` (after fix) |
|---|---|---|---|
| `.env` read | yes | **no** | yes |
| `confidence_fallback_threshold` | 0.5 | **0.75** | 0.5 |
| registry models | 6 | **0** | 6 |
| `get_fallback_model()` | `gemma4:26b-a4b-it-q4_K_M` | **`qwen2.5:7b`** | `gemma4:26b-a4b-it-q4_K_M` |
| micro-NER ckpt found | yes | **no** (→ regex) | yes |
| classifier ckpt found | yes | **no** (FileNotFoundError) | yes |
| label schema | yes | yes (already anchored) | yes |

**The `.env` row is the one that was not in the roadmap entry and matters most
for the paper**: `confidence_fallback_threshold` gates the orchestrator's
wide-net fallback, a *degraded single-leg retrieval mode*. Any result produced
by a script launched outside the repo root before 2026-08-08 ran with 0.75, not
the intended 0.5. The other three `.env` keys (`DATABASE_URL`,
`OLLAMA_BASE_URL`, `BACKGROUND_MODEL_MODE`, `CLASSIFIER_THRESHOLD`) happen to
equal their code defaults, so they are unaffected — by luck, not design.

⚠ **This retro-taints an unknown set of earlier measurements.** The 2026-08-03
session already recorded two runs where the NER and the background model
silently swapped; the `.env`/threshold arm was not known then and was not
checked for. Treat any pre-2026-08-08 number whose producing command's working
directory is not recorded as **suspect on this axis**.

### G5 — SSE damage rates on a healthy stream

Driven live through the proxy (`uvicorn src.api.main:app`) against Ollama
`qwen3:4b-instruct`, two single-turn conversations.

- Healthy 14-line stream, **first** taxonomy: `parsed=13, dropped=1`. The one
  "dropped" line was the **terminal usage chunk** (`"choices": []` → IndexError)
  — i.e. the new WARNING would have fired on **100% of turns**. Recorded because
  it is the measurement that changed the design.
- Same stream, **shipped** taxonomy: `dropped=0, salvaged=0, no_content=2`
  (usage chunk + `finish_reason` chunk). Zero damage warnings on two consecutive
  live turns; `raw_text` stored verbatim and correct both times.
- The splice defect was **not** exercised live (it needs a primary-model
  timeout); it is pinned by a two-sided unit assertion instead, which checks
  that the *old* flat join really did swallow the fallback's first line.

### G25 — what actually reaches `logs/`

Method: one real turn through the proxy against a live Ollama with an **empty
store**, then grep the resulting structlog output for the prompt and the
response text.

- **0** occurrences of the user's prompt text; **0** of the assistant's answer.
- **18** distinct structlog events emitted (`classified`, `memory_decision`,
  `context_ledger`, `prompt_measured`, `turn_stored`, `token_prediction_reconciled`,
  `context_window_truth`, `cluster_assignment_complete`, …) — all metadata.
- `logs/` is gitignored (`.gitignore:51`) and `git ls-files logs/` is **empty**:
  no log file has ever been committed, so this is not a public-repo exposure.
- Static sweep of every `log*.{info,warning,error,debug}` call in `src/` found
  the hot path logs counts by design (`query_words=len(...)`, `words=len(...)`,
  and `context_ledger` storing token counts, never text). Content-bearing lines
  that remain are derived and short: `pattern_text[:50]`, `cluster.name`,
  `canonical_name`, `title[:80]`, plus `error=str(exc)` as an indirect channel.

⚠ **Explicitly PARTIAL — do not cite this as a clean bill of health.** One turn,
empty store, so the background workers (which own every content-bearing line
listed above) were barely exercised. The number that matters — what a populated
store logs over a real session — is unmeasured. Re-run under Z2's conditions.

### G34 — the relation detector, measured (2026-08-08)

Read-only probe against the live vocabulary and the shared embedder
(`Qwen/Qwen3-Embedding-0.6B`, 1024 dims, GPU), run from the repo root. No DB
writes. Recorded because G34's design decision rests on these numbers and the
"raise the floor" fix looks obvious until you see them.

**Vocabulary:** 197 relations, of which **110 are single words** (those match on
any one-word hit in channel 1). `RELATION_SIM_FLOOR` 0.45, `RELATION_TOP_K` 5.

**Channel 2 — relations above the floor, by prompt:**

| prompt | above floor | top-1 |
|---|---|---|
| `"ok"` | 197 / 197 | `ally` 0.844 |
| `"hello"` | 195 / 197 | `ally` 0.736 |
| `"thanks, that helped"` | 189 / 197 | `complements` 0.625 |
| `"what does Kael own"` | 154 / 197 | `owned_by` 0.626 |
| `"what is 2 + 2"` | 143 / 197 | `complements` 0.600 |
| `"what is Kael using for the ritual"` | 123 / 197 | `wields` 0.586 |
| `"what does Kael use for the ritual"` | 109 / 197 | `wields` 0.585 |
| `"who is Rika married to"` | 66 / 197 | `married_to` 0.667 |
| `"who inspired Kael"` | 43 / 197 | `is_founder_of` 0.575 |
| `"write me a haiku about rain"` | **0 / 197** | `foreshadows` 0.409 |

The ordering is the finding: **absolute cosine is anti-correlated with
relational content** across these samples. Short contentless strings embed near
the centroid and are close to everything, so no absolute threshold can separate
`"ok"` (0.844) from `"who inspired Kael"` (0.575). The one clean negative is a
long, semantically specific non-relational prompt.

**Channel 1 — the stemmer's symmetry claim is false.** `_stem` only strips a
suffix when `len(w) > 4`, so short vocabulary words are never stemmed:

| vocabulary | prompt | → | → | meet? |
|---|---|---|---|---|
| `uses` | using | `uses` | `us` | NO |
| `uses` | use | `uses` | `use` | NO |
| `owns` | owning | `owns` | `own` | NO |
| `has` | have | `has` | `have` | NO |
| `inspired` | inspiring | `inspir` | `inspir` | yes |

`uses` and `owns` are both live vocabulary entries. Confirmed end-to-end:
*"what does Kael use for the ritual"* and *"what is Kael using for the ritual"*
produce **zero** channel-1 hits; *"what does Kael own"* finds `owned_by` and
misses `owns` — one concept, two entries, reachability decided by word length.

**Latency.** `_detect_relations` median **12.2 ms** (min 11.8, max 13.6, n=10)
on the synchronous pre-flight path. The cosine loop is pure Python: 197 × 1024
≈ 202k multiply-adds per turn. ⚠ Four other pure-Python dot-product loops exist
(`orchestrator.py:1193` entity resolution — **unbounded, loops every entity in
the graph**; `clustering.py:334`, `:348`, `:674` — background).
`retrieval/coverage.py` already uses `np.dot`.

---

## 2026-08-08 — Experiment 3's ablation ladder: two arms were the same configuration

Recorded here because it changes what a **published number means**, and the run
that produced it cannot be re-read to find this — the defect is in the harness,
not the data.

**What was measured.** `ConfigurableOrchestrator._apply_bonuses` implemented the
`recency_boost: False` arm by importing `BONUS_RECENT_TOP_10PCT` /
`BONUS_RECENT_TOP_30PCT` from `orchestrator.py` and rebinding them with
`global`. That writes the *subclass module's* copies; the scoring code is the
parent's `_apply_bonuses`, reading the *parent module's* copies. Verified
directly at the interpreter: after the ablation zeroes its own globals, the
subclass sees `0.0` and the parent still sees `1.0`.

**Consequence, in the buildup ladder** (`experiments/flaw_ablation/buildup/`):
the branch only runs when keyword is on and recency is off, which is exactly one
arm — `add_keyword_boost`. So that arm ran with recency bonuses **on**, making it
identical to `full_ice`. The recorded results agree: 27,769 vs 27,768 tokens and
15.1 vs 15.0 fragments, i.e. one configuration run twice.

⇒ **`add_keyword_boost`'s +0.12 step is keyword AND recency combined**, and
**`full_ice`'s −0.06 step is run-to-run noise, not the recency boost's
contribution.** Both lie inside CIs the paper already reports as spanning zero,
so no qualitative finding changes; the per-step attribution does.

A second defect in the same file meant the harness **could not run at all** on
current `main`: `_batch_summary_lookup` never gained the `include_cross`
parameter the parent took on with C6, and `retrieve()` passes it by keyword ⇒
`TypeError` at that leg.

**Disposition (user decision, 2026-08-08): record now, correct at FINAL.**
`experiments/` is a frozen record and was not touched; `ICE_paper_v2.tex` was not
edited. FINAL re-runs the ladder on the fixed flag and replaces the table. Both
defects are fixed on `main` (`73169a3`) and guarded by
`tests/smoke/test_ablation_flags.py`, whose signature check reproduces the
`include_cross` drift when it is re-introduced.

**No other artifact this session.** G9 produced no corpus, checkpoint or
experiment result — its equivalence runs (1,356 leg-weight combinations, 51,040
recent-fraction, 3,600 growth-cap, all zero divergence except 180 unreachable
`Null_Noise`-as-intent cases) are validation evidence, recorded in the roadmap
entry rather than here.

---

## 2026-08-09 — G36: a third ablation flag that toggled nothing, and Experiment 1's HyDE arm

**Not an artifact-producing session** — no corpus, checkpoint or experiment
result. Recorded here because it **falsifies a published ablation row**, which
is the same trigger the G19 entry above was written under.

**The finding.** `_hyde_rewrite` was unreachable by every path, and had been
since before the `v2-paper-eval` tag. Verified three ways: the call site is
commented out in the tagged file (`git show v2-paper-eval:src/retrieval/orchestrator.py`,
lines 313–322); nothing anywhere sets `_force_hyde`; and
`ConfigurableOrchestrator` never calls `_on("hyde")` and does not override
`retrieve()`, so its `hyde` flag reached no code.

**What that means for Experiment 1.** `phase2_run_evaluation_matrix.py`
(`RUN_HYDE_ABLATION = True`) built its `full_ice_no_hyde` arm by monkeypatching
`_hyde_rewrite` to return `None` — a method nothing invoked. **`full_ice_no_hyde`
and `full_ice` were therefore the same configuration.**
`experiments/unmature/generate_paper_summary.py:105` reports *"HyDE has minimal
impact (possibly because the background model is weak)"*; the parenthesised
cause is wrong. The true statement is that the arm never exercised HyDE. This
is the **third** instance of the shadow-subclass drift G19 warns about, after
`recency_boost` (Exp 3's `add_keyword_boost` ≡ `full_ice`) and the
`include_cross` signature break.

⚠ That runner cannot be executed today in any case — it imports
`src.workers.sentinel_monitor`, deleted by D1/D2.

**Disposition — identical to the G19 decision above: record now, correct at
FINAL.** `experiments/` was not touched and `ICE_paper_v2.tex` was not edited.
The method, the flag, the `_hyde_used` telemetry and `self.bg_client` are
deleted on `main` (`4e3b43d`), with an in-place comment at each deletion site
recording why real HyDE was rejected (roadmap P0.1) so it is not rebuilt from
the history.

**Also measured, and load-bearing for how the rest of G36 was judged.** A
`sys.settrace` probe counted every exception propagating through an
`orchestrator.py` frame while fifteen seeded suites ran (476 checks):
**zero swallows**, generator-teardown excluded. That is the baseline behind the
decision to log on *every* swallow rather than first-occurrence-only — a
warning that never fires in normal operation is signal, per TRAPS #13b. Re-run
the probe after any change to the legs; the method is a trace function keyed on
`frame.f_code.co_filename`.

**Store state at session end:** 1 row — `conversations`, the deterministic
`ice://mcp-notes` shell (`ab934e9c-…`), which is production state, not residue.
Three genuine orphan row-sets were removed; see CLEANUP.md and TRAPS #15/#16.

---

## 2026-08-11 — Z1 run configuration: two local overrides that no commit records

**Both live in `.env`, which is gitignored.** Recorded here because a run has to
be able to state what produced it, and neither of these is visible in the tree.

| Key | Value | Why |
|---|---|---|
| `BACKGROUND_MODEL_NAME` | `gemma4:26b-a4b-it-q4_K_M` | G27 option (b) — the pin |
| `CODEX_RELATION_DETECTION_ENABLED` | `false` | G34 — neutralises A4 for tuning |

### The pin changes nothing today, which is the point

Unset, `get_bg_model_name()` falls through to `get_fallback_model()`, which
returns **the first entry in the registry JSON carrying `confirmed: true`** —
insertion order, no scoring, no relation to the model serving the chat. Resolved
live before and after the pin:

```
get_bg_model_name() -> gemma4:26b-a4b-it-q4_K_M     (both)
```

So the pin is not a behaviour change; it removes a **silent** one. Regenerating
the registry, or confirming a new model that lands earlier in the file, would
have swapped the background model with nothing in any log or artifact to say so.
This is the model the 2026-08-10 retrieval ground-truth key was derived with, so
the key and everything scored against it now name the same thing.

Registry order at the time of the pin, first to last: `gemma4:26b-a4b-it-q4_K_M`,
`qwen3-coder:30b-a3b-q4_K_M`, `qwen3.6:27b`, `gemma4:12b`, `tinyllama:latest`,
`qwen2.5:7b` — **all six `confirmed: true`**, so the fallback is decided purely
by which one is written first.

### The relation override is the real off, not the boost

The plan was `CODEX_RELATION_OVERLAP_BOOST=0.0`. Measured and abandoned: that
setting is read at **one** site and leaves three effects of a detected relation
running — fact lines in the fragment text, fact edges into
`_reinforce_codex_edges` (which commits), and the `_codex_enumeration` gate. See
ROADMAP G34. `CODEX_RELATION_DETECTION_ENABLED=false` returns from
`_detect_relations` before any work, which is inert at all four sites.

⚠ **Both keys are run configuration, not decisions about the product.** The
declared defaults in `config.py` are unchanged (`background_model_name=None`,
`codex_relation_detection_enabled=True`), and the relation override carries a
revert marker in `.env`. `tests/test_settings_freeze.py` was changed the same
day to compare declarations rather than resolved values, so overrides like these
no longer turn that suite red — which means **this file is now the only record
that they are set.**

---

## 2026-08-11 — G34: three candidate detectors measured, and none of them works

Read-only, no DB writes, no LLM. `scripts/oneoff/g34_ablation.py`, against the
live 197-relation vocabulary and the shared `Qwen/Qwen3-Embedding-0.6B`. Run
before designing anything, because the obvious fixes look convincing until they
are scored.

**Candidates.** `base` = today's absolute cosine ≥ floor. `B` = centre prompt and
glosses on the vocabulary centroid first (embedding anisotropy is the suspected
cause: everything shares a large common component). `A` = z-score within the
prompt's *own* similarity distribution, so the question becomes "does this
relation stand out?" rather than "is it close?". `A+B` = both.

**Each design is swept over its own threshold grid.** Comparing them at one
number would be invalid — centring changes the scale of the similarities, and
judging `B` at `base`'s 0.45 silences it completely (0% firing) while making it
look perfectly style-invariant, which is the vacuous stability of a function
that always returns nothing.

**Best operating point per design** — `neg` = mean relations fired across the
five negative probes (want 0); `pos` = positives whose expected relation was
returned, of 5; `rate` = % of 120 real corpus turns firing anything.

| design | threshold | neg | pos | rate | verdict |
|---|---|---|---|---|---|
| `base` | 0.45 (live) | 4.00 | 4/5 | 82.5% | no operating point separates: `neg`→0 only at 0.85, where `pos`=0/5 |
| `B` | 0.30–0.40 | 0.00–0.20 | **1/5** | 2.5–18% | silences the noise *and* the signal; never exceeds 1/5 at any threshold |
| `A` | 2.5 | 1.00 | 3/5 | 83.3% | best of the four, and still not separation |
| `A` | 3.0 | 0.40 | 2/5 | 54.2% | |
| `A+B` | any | — | ≤2/5 | — | **strictly dominated by `A` alone** |

**Three findings, and the third is the one that matters.**

1. **Combining the candidates is worse than either alone.** `A+B` is dominated by
   `A` everywhere on the grid. The instinct to stack fixes is wrong here.
2. **`base`'s 4/5 is flattering and should not be read as recall.** It returns 5
   relations on essentially every prompt, so "the expected relation is among 5 of
   197" is nearly free. `A` at 2.5 returns fewer *and* still reaches 3/5.
3. **No design achieves separation.** On this evidence the embedding channel
   cannot answer "is this prompt relational?" at all. The candidates trade noise
   against recall along one curve; none breaks it.

**Style invariance (G28), same meaning varied form.** `base`, `A` and `A+B` all
**FLIP** — five distinct decisions across five phrasings of *"who inspired Kael"*.
`B` is stable only because it returns nothing. **No candidate passes.**

**⚠ A correction to the option set this run was built to test.** "Require a
resolved entity before trusting relations" was proposed as a separable fix. It is
**already the behaviour**: `_relation_facts` is reached only inside
`for anchor in matched:`, so relations are entity-gated on the fact path already
(the one exception is `_codex_enumeration`, which needs an explicit cue word).
The entity gate therefore cannot be the fix, and the real mechanism of harm is
narrower than "the detector fires on everything":

> Given a matched anchor, `_relation_facts` filters `CodexEdge.relation.in_(detected)`.
> With ~197 relations detected that filter is a **no-op**, so the leg returns the
> anchor's top-`codex_entity_edge_limit` edges by strength *regardless of the
> question*, and the `+0.25` overlap boost applies unconditionally. The
> "entity ∩ relation joint hit" that A4 documents as its precision anchor
> degenerates into "dump the anchor's edges".

So the requirement is not a better *score* — it is a relation set that is
**restrictive**, and the three candidates above fail to be restrictive without
also being empty. Design continues from here; nothing was changed in `src/`.

### G34 continued — inverting the question, and it works

Same script, same run. Design **D**: instead of asking "which of 197 abstract
glosses is this prompt near?", ask "given we are already rendering this anchor's
edges, **which of its own handful of relations** does the question point at?"

That is a different problem, and a much easier one. It is also what A4's docstring
has always claimed the leg does.

**Method.** The anchor's candidate relations are drawn at **random** from the
vocabulary with the true relation inserted — a hand-assembled neighbour set would
be a probe of the author's imagination (TRAPS #13) and would agree with whatever
design it was written for. 400 trials per row. Two baselines, because "better
than nothing" is not a result: `random` is chance, and `strength` is today's
behaviour (edges ordered by raw strength, i.e. the question ignored entirely).

**Top-1 accuracy of the expected relation within the anchor's set:**

| anchor edges | random | strength (today) | **D** | D + centred |
|---|---|---|---|---|
| 3 | 32.0% | 33.0% | **97.5%** | 95.5% |
| 5 | 23.0% | 19.0% | **94.2%** | 86.5% |
| 10 | 11.0% | 8.0% | **93.2%** | 83.0% |
| 20 | 3.0% | 4.8% | **83.5%** | 62.8% |

**Why this succeeds where the gate designs failed.** It never has to say "no".
The unanswerable question was *"is this prompt relational?"*; ordering an anchor's
existing edges is a strictly weaker claim that does not require one. `codex_max_fanout`
([G35](ROADMAP.md#g35), landed the same day) already bounds *how many* edges are
rendered — D decides *which*, and the two compose.

**Centring hurts here too** (83.0% vs 93.2% at 10 edges). That is the third
independent measurement in this run saying the same thing: stacking these
corrections makes things worse, not better.

**⚠ Caveats, both real.**
- **Style invariance is improved but NOT solved.** Across five phrasings of
  *"who inspired Kael"* the pick was `['co_authors', 'inspired_by', 'inspired_by',
  'inspired_by', 'knows']` — 3 distinct, with the typo variant landing on `knows`.
  Better than the gate designs (5 distinct) and not good enough to call invariant.
  This is a **single random candidate set** and therefore noisy; it must be
  re-measured over many seeds before any number is quoted.
- **Simulated anchors, not a real store.** The candidate sets are sampled, not
  read from `codex_edges`, because the store is empty. Re-run against Z1's
  populated graph before trusting the absolute numbers; the *ordering* of D
  against its two baselines is the durable part.

### G34 — the style-invariance gate, threshold agreed before measuring

The spec makes this **blocking**, and the acceptable rate was fixed with the user
**before** the run so it could not be chosen to fit the result: **≤ 10% flips.**

Meaning held fixed, form varied — ± question mark, "ok so"/"like" prefixes,
lowercase, typos, terse vs rambling, and a possessive rephrasing. Seven phrasings
per group, three groups, **60 random candidate sets each** (10-edge anchors,
relations drawn at random with the true one inserted). A "flip" is any phrasing
disagreeing with its group's majority pick.

| group | flip rate | top-1 correct |
|---|---|---|
| `inspired_by` | 8.3% | 91.7% |
| `married_to` | 0.0% | 100.0% |
| `owns` | 6.4% | 88.8% |
| **overall** | **4.9%** | **93.5%** |

**PASS** (4.9% against ≤10%).

⚠ **This supersedes the single-seed caveat recorded above**, which suggested ~3
distinct picks in 5 phrasings (~40%). That sample was one random candidate set and
was explicitly flagged as noise rather than a result — correctly, as it turns out.
The lesson is the cheaper half of TRAPS #13: a single fixture is not a measurement,
whichever direction it points.

**Still owed:** these anchors are simulated, because the store is empty. Re-run
against Z1's populated graph and record the numbers; the *ordering* against the
two baselines is the durable claim, the absolute rates are provisional.

## A12 — the eight-arm background-model comparison, 2026-08-12

**Setup.** Each candidate seeded the SAME 60 turns (20 from each of the three Z1
corpus conversations) through the real pipeline — `post_flight.evaluate_turn`
(density, grounded summary, chunking, codex, procedural) plus clustering and
batch summaries — so every background job was exercised, not the two with
text-level entry points. Store measured per arm by `scripts/z1/store_report.py`;
output sampled by `scripts/z1/sample_bg_output.py` and judged by a subagent
reading all five sections of all seven viable arms (nemotron-mini excluded on
measured grounds).

**Measured (60 turns each).**

| arm | entities | edges | patterns | summary coverage | junk % |
|---|---|---|---|---|---|
| gemma4:26b-a4b (incumbent) | 1142 | 1243 | 57 | 0.979 | 2 |
| gemma4:e4b | 761 | 554 | 49 | 0.976 | 8 |
| qwen3.5:4b | 233 | 190 | **0** | 0.970 | 1 |
| qwen3:4b-instruct | 353 | 281 | 57 | 0.956 | 3 |
| ministral-3:8b | 1611 | 1485 | 59 | 0.918 | 1 |
| granite4:micro | 252 | 176 | 25 | 0.913 | 6 |
| granite4:tiny-h | 250 | 230 | 50 | 0.895 | 7 |
| nemotron-mini:4b | 23 | 15 | 48 | 0.607 | 30 |

Every arm summarised exactly 50 of 60 turns — the density gate picks which turns
earn a summary, not the model, so coverage differences are about quality alone.

**⚑ THE EYEBALL OVERTURNED THE METRIC RANKING, and the reason is the metric's
stated blind spot.** `granite4:tiny-h` scored coverage **0.9375–1.0** — mid-pack
— while **12 of its 12 summaries were bare `Key terms: [list]` dumps with no
synthesis at all**. `summary_coverage` measures term PRESENCE, so a model can
score ~1.0 while producing no summary whatsoever. That caveat was written into
`store_report.py` before the run; this is it at the extreme.

**Ranking after reading (agent, all five sections):** gemma4:e4b > qwen3:4b-instruct
> gemma4:26b > ministral-3:8b > qwen3.5:4b > granite4:micro > granite4:tiny-h.

- **The 26B is NOT the winner** — "more generic-subject-heavy than gemma4_e4b for
  no quality gain, at nearly 2× the VRAM". ⇒ **A12's premise holds: the
  background pipeline does not need a 26B.**
- **Practical pick: `qwen3:4b-instruct`** — tied with e4b on summary quality at
  **2.5 GB against 9.6 GB**.
- `qwen3.5:4b` is bimodal: 5/12 summaries bare, **zero** procedural patterns, yet
  the best vocabulary-gap signal in the set.
- `granite4:tiny-h` fabricates *specific* unsupported detail (`kael --role-->
  fire mage`, a `goo blade`), contradicting its own output, with zero
  corroboration across 60 turns × 7 models.

**⚑ TWO DEFECTS ARE ICE'S, NOT THE MODELS' — present in ALL SEVEN arms.**

1. **Codex subjects are unusable.** Generic non-entities (`universe`, `story`,
   `music`, `post-study pathway`) and unresolved pronouns (`i --possesses-->
   diverse skills`) — a graph node named "i" cannot be looked up. Universal ⇒
   prompt/design, not model capability. Consistent with the store's shape: 65%
   of entities are degree-1 standalone triplets.
2. **Procedural patterns are fabricated by construction.** Every pattern from
   every model is a SINGLE-turn restatement wrapped in "the user consistently…",
   evidenced by exactly one occurrence. `extract_procedural` asks one turn to
   reveal a *recurring* habit, which it definitionally cannot. qwen3.5:4b's zero
   output is arguably the honest answer.

**Vocabulary harvest (feeds [Z2](ROADMAP.md#z2)).** 14,091 relations dropped
across the arms; **3,244 distinct candidates** after junk removal and
normalisation. Top gap: **`main --is--> X` dropped 875×, found independently by
TWO models** — "X is the primary/main choice" has no slot at all. Also
`global cs rank --has--> cmu` and `b1 german --has--> likely pr` at 238× each.
Candidates and their proposed opposites: `scripts/z1/harvest_vocabulary.py`.

**Real-world errors worth recording:** `granite4:micro` read a recurring **9.65
CGPA as "$9.65 per hour"**; `qwen3.5:4b` placed **CMU in Seattle** (Pittsburgh);
`gemma4:26b` attributed a CSI-Club fact to a turn that never mentions it.

**The output defects the read found, in full** (2026-08-12; the four not already
covered by [G42](ROADMAP.md#g42)–[G44](ROADMAP.md#g44) are recorded here because
they decide model selection and would otherwise survive only in a chat log):

1. **Bare key-terms degeneration** — the "summary" is a term list plus one
   generic sentence. `granite4:tiny-h` **12/12**, `qwen3.5:4b` **5/12**,
   `granite4:micro` 1/12. Coverage scores it 0.9375–1.0. (TRAPS #21.)
2. **Echoing the user's own ALL-CAPS emphasis as content.** `qwen3.5:4b` and
   `granite4:micro` did this on the *same* source turn — key terms came back as
   `SO, REGENRATE, THE, ENTIRE, CORNICLE…`, the user's typos preserved. Two
   models failing identically on one turn ⇒ an instruction/content boundary
   failure, not noise.
3. **Generation repetition loops.** `qwen3.5:4b`: *"across regions including
   India, Europe, SE Asia, Australia, Asia, India, Europe, SE Asia, USA…"*
4. **Role-label leakage / verbatim turn reproduction.** `granite4:micro`'s
   summaries open with literal `User:` / `Assistant:` and reproduce the source
   turn instead of paraphrasing it.
5. Unresolved pronoun subjects · 6. generic non-entity subjects → [G44](ROADMAP.md#g44).
7. Whole-clause-as-object contract violations → [G45](ROADMAP.md#g45).
8. Confident fabrication · 9. misattribution → [G43](ROADMAP.md#g43).
10. "Seen 1×" claimed as consistent → [G42](ROADMAP.md#g42).
11. **Real-world factual errors independent of the corpus** — `qwen3.5:4b` put
    **CMU in Seattle** (Pittsburgh); `granite4:micro` read a recurring **9.65
    CGPA as "$9.65 per hour"**.
12. **Raw formatting/encoding leakage** — `qwen3.5:4b` emitted unescaped UTF-8
    byte sequences (`<0xE2><0x80><0xAF>`); `ministral-3:8b` wrapped every cluster
    name in quadrupled markdown asterisks.

**⚑ PER-SECTION WINNERS DIVERGE, and that is the more useful finding than the
aggregate.** Best summariser `gemma4:e4b`; best vocabulary-gap signal
`qwen3.5:4b` — which is also the worst summariser and produced zero procedural
patterns. **No model is good at codex extraction and none produces a valid
procedural pattern**, which is why those two are [G43](ROADMAP.md#g43)/[G44](ROADMAP.md#g44)
and [G42](ROADMAP.md#g42) rather than model-selection criteria. If the pipeline
ever splits these into separate model calls, `qwen3.5:4b` is a poor default and
a genuinely useful second opinion for Z2's vocabulary repair.

---

## 2026-08-13 — the instrument was the finding: 0.250 → 0.508, and five pipeline fixes

**Everything below is on the restored 293-turn `gemma4:26b-a4b-it-q4_K_M` store
(3 conversations: `ecc64aab` 145, `355a5709` 87, `cca73c87` 61), alembic head
`505f12031434`, tree dirty throughout — no commit describes what ran.**

### 1. The retrieval numbers were about the harness

| | legacy scorer | production path |
|---|---|---|
| recall@1 | 0.076 | **0.135** |
| recall@10 | 0.250 | **0.508** |
| MRR | 0.108 | **0.209** |
| fragments returned (median) | 6 | **14** (8–46) |
| retrieval budget (median) | 5,000 | **10,700** (8,100–11,350) |
| zero-fragment probes | **242 / 592** | **0** |

**The control is what makes this attributable:** a legacy-mode run reproduced the
recorded numbers exactly — `recall@1 = 0.07601351351351351` to the last digit,
`recall@10 = 0.250`, MRR 0.1083 vs 0.1087 — so the delta comes from four
instrument fixes and nothing else. **ICE did not change.**

Four defects (G46): the scorer never called `set_budget_from_turn_count`; the
probe→row map came from a file the arm runs had overwritten; the classifier's
raw `Zero_Shot` reached a guard `main.py` makes unreachable; leg attribution was
first-leg-wins. Corrected attribution: of 377 hits, **`bm25+vector` produced 376
and `vector` 1** — see G48.

⚠ *"15 of 592 zero-fragment probes"* was itself an artifact: the old scorer wrote
`misses[:40]`, so 15 was the truncation. True legacy figure **242 (41%)**.

### 2. Noise floor

* **Determinism:** `access_count` is incremented on every retrieval and read by
  nothing; with it on, two identical runs agreed on **26/40** result sets, with
  it off **40/40**. Now gated by `retrieval_strengthen_writes`.
* Residual: pass 1 differs from passes 2–3 on 2/60 fragment counts (no rank
  changes) — process warm-up, cause not isolated, `_relation_gloss_cache` the
  prime suspect. Mitigation: one throwaway retrieval before scoring.
* **Paired MDE (592 probes): 0.037 absolute (~22 probes).** The instrument fix
  itself measured **+0.258 [+0.221, +0.296]**.
* Marginal 95% CI on recall@10: **[0.470, 0.549]**.

### 3. The probe set is 64% contaminated

The generator's ambiguity guard scored `question + answer` while retrieval sees
only the question. Replayed over the same 592 probes: the old rule rejects **5
(0.8%)**, the fixed rule **385 (65.0%)**. **380 probes (64%) are in the set only
because the guard scored words retrieval never sees**, and the 0.508 inherits it.

### 4. Pipeline defects, measured then fixed

* **G42:** all **247** stored patterns evidenced by exactly ONE turn; only 2 ever
  reached `reinforcement_count >= 3`. Session-scoped extraction now yields e.g.
  *"Restates or asks to restate the plan before proceeding"* citing messages
  [1,2,3,4,5]. ⚠ Two extractions of the SAME habit score **0.708** against a 0.85
  reinforcement threshold — promotion remains effectively dead; threshold now a
  swept setting, deliberately unchanged on one observation.
* **G43:** 51 property relations (30% of all edges) never had their OBJECT
  checked. `november --eye_color--> golden black`, `krishna --role--> god of
  love`. Verbatim source-text check marks **30 edges (0.72%)**.
* **G44:** 155/3,671 entities ≤3 chars, incl. `8`, `3`, `6`, `2`, `d` typed
  **person**. Refused at write; promotion folds zero-edge stubs only.
* **G45:** **1,259** relations destroyed in one seed (`i --didnt_get--> csi`,
  `my father --t_get--> first` from an apostrophe split). Vocabulary opened;
  111 multi-arm candidates seeded as `data/relation_seed.json`.
* **Degradation chain DOES fire:** 104 degradations / 60 probes, median **1,056**
  tokens saved, 113,921 total; 88.5% of returned fragments still raw and **1,462
  dropped while carrying an unused summary** — that is the headroom.
* **Corpus defect:** the seeder spread 293 turns evenly over 120 days, so
  `resolve_session_id` produced **293 sessions of one turn**. Sitting-shaped
  timestamps now give 6/9/4 sessions of 11–20 turns.

### 5. Relation-threshold calibration (30 pairs, live encoder)

Converses are inseparable by similarity: `before`/`after` **0.8791**,
`parent_of`/`child_of` 0.8569, `teaches`/`learns_from` 0.8159 — all above the
0.86 threshold then in force. With converses guarded deterministically the
highest unsafe pair falls to **0.787**, so the threshold moved **0.86 → 0.82**:
0 wrong merges either way, 11/15 true merges instead of 9/15. Classes still
overlap (one true synonym scores 0.645); the guards, not the threshold, do the
load-bearing work.

### 6. Typed probes

**420 after three runs** (`deepseek-v4-flash` via OpenCode Go): episodic 232 ·
**codex 89** · procedural 40 · summary 40 · temporal 19. 344 episodic candidates
rejected by the fixed ambiguity guard.

⚠ **The first run produced only 12 codex probes, and the cause was the harness
again.** The codex prompt demanded a verbatim quote from EACH of up to four host
turns; that text was the bulk of every reply and truncated the JSON mid-object,
whereupon the whole generation was discarded. Replacing the quotes with turn
numbers took codex from **12 → 89 on the same corpus and the same model** — the
material was never the limitation. (A partial-object salvage was added at the
same time and never fired: 0 events. Shortening the reply was the entire fix,
which is worth knowing before anyone attributes the gain to the salvage.) Every artifact from here carries a `run_meta` provenance block
(commit, dirty state, resolved settings, corpus digests, seeds).

## 2026-08-15 — the two-arm re-seed on the fixed pipeline

**What was run.** `scripts/z1/two_arm_seed.sh`, 293 turns per arm, whole corpus
(3 conversations: 87 / 61 / 145 turns), `CODEX_NODE_PROMOTION=true`, post-flight
chain complete (density, grounded summary, chunking, codex, procedural) plus
catch-up clustering and batch summaries.

| arm | model | wall clock | entities | edges | procedural | chunks | batch summaries |
|---|---|---|---|---|---|---|---|
| 1 | `qwen3:4b-instruct` (2.5 GB) | 85 min | 8,280 | 9,662 | 61 | 895 | 0 |
| 2 | `gemma4:e4b` (9.6 GB) | 108 min | 7,949 | 7,052 | 58 | 895 | 3 |

**293/293 post-flight per arm, 0 failures, 0 classify failures.** Snapshots:
`snapshots/fixed-qwen3-4b-instruct.sql` (132 MB), `fixed-gemma4-e4b.sql` (127 MB).
The store was TRUNCATED before arm 1 — the previous "empty" store still held 59
entities from the pre-fix pipeline (`hackathon team` typed *person*, whole
sentences as node names) that `seed_store.py --clean` preserves by design, plus
28 from test suites and 3,692 stale idempotency keys. Pre-truncate state saved as
`snapshots/pre-truncate-2026-08-15.sql`. **Anything measured on top of that
residue would have scored the OLD pipeline's junk against the new fixes.**

### What the fixes did (measured on arm 2 unless stated)

* **[G42](ROADMAP.md#g42) procedural — WORKS.** All 58 patterns cite **≥3 turns**
  (`source_batch_ids` 3–30), against the pre-fix **247/247 invented from ONE turn**.
* **[G43](ROADMAP.md#g43) property grounding — WORKS, no leak.** 463 property
  edges: **0 ungrounded values carry full confidence.** All 21 that fail
  `_value_in_source` sit at `codex_conf_rejected` 0.35; 331 grounded at 0.9; 111
  grounded but demoted (the subject, not the value, failed). ⚠ A raw SQL
  substring check reports 42 "ungrounded" — half of that is the check, not the
  store. Use `_normalize_term`, and cross it against `extraction_confidence`.
  The `november --eye_color--> golden black` class is **absent entirely**.
* **[G44](ROADMAP.md#g44) junk nodes — WORKS.** `codex_entity_name_unusable`
  fired **2,273 times** across the run; **0** nodes named `8`/`3`/`i`/`the`, 0
  non-alphabetic. ⚠ Residual: **5 single-LETTER nodes** (`d`, `z`, `e`, `f`, `g`,
  1–4 edges each) pass because the rule is functional, not a length rule — which
  is deliberate (`ai`, `ml`, `q4` must survive). 5 of 7,949 = 0.06%.
* **[G45](ROADMAP.md#g45)/[G49](ROADMAP.md#g49) relations — CANONICALISATION IS
  NOT BINDING.** **1,801 distinct relations** against G49's ~1,000 alarm line;
  **1,029 used exactly once (57%)**. Tense variants never meet: `has` 491 ·
  `have` 78 · `had` 60. `codex_relation_out_of_vocabulary` fired **once** — the
  vocabulary is open, and nothing is converging it.
* **Bi-temporal — written.** `learned_at` on all 7,052 edges, `unlearned_at` on
  1,350. Whether anything READS them is G49's second prediction, untested here.
* **[G49](ROADMAP.md#g49) prediction 1 CONFIRMED — procedural cannot activate.**
  0 of 58 active; 56 at `reinforcement_count` 1, 2 at 2, threshold 3; every
  pattern has `first_observed == last_observed`. **The procedural leg will score
  zero and it is NOT retrieval.**

### Node promotion does nothing on this corpus, and it nearly cost the run

`codex_node_promoted` fired **0 times in 586 turns**. `codex_node_promotion_skipped_in_flight`
fired **98 times** — every single candidate was an endpoint of the triplet being
written. Before the same-day fix each of those was a `ForeignKeyViolation` that
cost its turn the codex **and** procedural extraction (`evaluate_turn` re-raises),
while the run still completed and printed a total. Measured pre-fix: **1 turn in
6**; post-fix 0 in 6 with the guard firing 3 times, and 0 in 586 on the full run.
⇒ **G44's repair half is inert here.** Do not tune it; see [TRAPS #31](TRAPS.md).

### Also observed

`bg_model_output_truncated` **154 times** across the run (the salvage path from
2026-08-13 is what keeps those generations usable). Arm 1 produced **0** batch
summaries against arm 2's 3 — unexplained, and worth one query before any
summary-leg number is trusted.

## 2026-08-16 — the answer half, and a metric that could only score one leg

### Z2-mini: retrieve → assemble → ANSWER (the half no Z1 number measures)

`scripts/z1/answer_probes.py`, built this session. 150 typed probes stratified
30 per type (30 is the smallest count that resolves a per-type difference
against the ~22-probe paired MDE), the production chain end to end, then the
**real** `assemble_prompt`, then a generated answer. Answering model pinned to
`gemma4:26b-a4b-it-q4_K_M` for both arms — **neither arm under test**, so it
cannot favour its own summaries.
⚠ **CORRECTION 2026-08-22: this entry called it "A12's top-ranked model" and
that was wrong twice over.** A12 ranked it **THIRD** — see `:1485-1488` in this
same file, *"The 26B is NOT the winner"*, behind `gemma4:e4b` and
`qwen3:4b-instruct` — and A12 ranked models for **background extraction**, not
for answering, so its ranking does not transfer to this job at all. The
independence argument above is the real and sufficient justification; the
appeal to A12 was decoration, and it propagated into `MODELS.md` where it read
as a measured endorsement. Arm 1 147/150 answered,
arm 2 149/150.

### Judging: paired, blind, and the taxonomy is the instrument

`scripts/z1/judge_answers.py`. Absolute 1–5 scoring drifts between batches, so
the judge sees the question, the gold turn as SOURCE, and two answers as A/B,
with the slot randomised per probe and arm identity never disclosed. Verdict
plus a reason from a fixed enum, of which **`both_failed` is load-bearing** — a
tie because both answers are good and a tie because both are useless are
opposite findings, and collapsing them hides the most important result.

**Final run (reasoning on, no ceiling): 65 usable verdicts of 150; 85 lost to a
cloud usage limit mid-run.**

| type | qwen3:4b | gemma4:e4b | tie |
|---|---|---|---|
| codex_multihop | 4 | 3 | 6 |
| episodic_lookup | 3 | 2 | 8 |
| procedural | 4 | 2 | 7 |
| summary_synthesis | 3 | 2 | 8 |
| temporal | 4 | 1 | 8 |
| **total** | **18** | **10** | **37** |

Probe order is round-robin across types, so the 65 that landed are balanced
rather than 65 of one type — the reason a limit-killed run still produced a
readable result. Partial state is written after **every** probe for the same
reason.

### ⚠ THE JUDGE WAS WRONG ONCE, AND THE FIX FOR ONE BUG CAUSED IT

`deepseek-v4-flash` returns `reasoning_content`. At `max_tokens` 300 it spent the
whole budget inside the hidden block and returned empty content **only on long
inputs** — a toy prompt worked perfectly, which is exactly what makes it read as
a broken judge rather than an exhausted one (TRAPS #11). Setting
`reasoning_effort="none"` fixed that and **caused a worse failure**: the judge
stopped deliberating and over-called `both_failed` on **30 of 73**, several at
100% content overlap with the expected answer. Reasoning restored with the
ceiling removed, `both_failed` fell from **49% to 31%**. ⇒ **A comparison task
needs the thinking; pay for it in budget, never by switching it off.**

### ⚑ RECALL COULD ONLY EVER CREDIT THE EPISODIC LEG

The largest measurement finding of the session, and it changes every number in
the 2026-08-15 entry above. Fragments carried no link to the turns they were
derived from, so on one harvest:

| leg | fragments returned | ever credited as gold |
|---|---|---|
| episodic | 4,124 | 249 |
| codex | 474 | **0** |
| procedural | 400 | **0** |
| timeline | 207 | **0** |

Not because those fragments were wrong — because nothing could attribute them
to a turn. **Every recall number ICE has produced is an episodic-leg score
reported under the whole system's name.**

Fixed by carrying `origin_batch_ids` onto derived fragments. Measured on 25
typed probes with **ICE unchanged and only the metric altered**: codex 0 → 18
gold credits, procedural 0 → 4, probes with a gold hit **15/25 → 21/25 (60% →
84%)**.

⚠ **Two identifier spaces, and the first two attempts at this fix produced a
false finding.** A fragment's `source_batch_id` is the episodic **row id**;
`codex_edges.source_batch` and `procedural_memory.source_batch_ids` hold the
turn's **batch id**. 9,662 edges join on `batch_id` and **0** on row id, so the
comparison could never match — which read as *"the graph does not cover the gold
turns"*, a conclusion about to be written down. Carry both ids.

### Graph shape, re-measured from both snapshots (confirms 2026-08-15)

| arm | degree-1 | degree 5+ |
|---|---|---|
| `qwen3:4b-instruct` | 5,762/8,280 = **69.6%** | 8.5% |
| `gemma4:e4b` | 6,401/7,949 = **80.5%** | 4.4% |

**Dead ends are the LEAST duplicated part of the graph** (nearest-neighbour
cosine, 400 sampled per bucket): degree-1 mean **0.8194** with 12.2% above 0.90,
against degree-5+ mean **0.8908** with 47.6%. ⇒ fan-out is an **extraction**
property, not a resolution failure, and no merge policy moves it. Near-duplicates
concentrate in the hubs — exactly where merging is most dangerous, because a hub
carries facts to re-attribute.

**Nor is it one bad relation.** Relations touching a dead end are flat: `has`
6.1% of dead ends, `description` 3.0%, `contains` 2.1%, with the top 18 covering
~21% across a ~1,800-relation tail. There is no concentrated pattern to catch.

### Procedural activation was gated on the one signal the system cannot produce

61 patterns citing **514 turns** between them, **one active**. Patterns citing 20
turns sat at `reinforcement_count` 1, because activation asked whether a later
session re-emitted a *similar sentence* three times — and two write-ups of the
same habit measure **0.708** against a 0.85 bar. Activation now also fires on
cited turns (`procedural_min_cited_turns`, default 10). Projected on the existing
arm: **29 of 61 would activate**, which is where config's own C9 note anticipated
the calibration landing. ⚠ 10 is a defensible default, not a calibration.

### Relation canonicalisation converged to several attractors

`known_relations()` is read **once per extract_codex call**, and a turn yields
**24.5 distinct relations on average (164 at worst)** — so same-turn variants
were structurally blind to each other. That is why `have` merges into `has` on
demand at 0.9469 while the store still holds `has` 491 / `have` 78 / `had` 60.
Accepted relations are now fed back into the set the turn is matching against.

That fix exposed the threshold: at 0.82, feeding the set forward made things
**worse** — `has` merged into `contains` at 0.8608, and a wrong attractor then
captures everything after it. **Raised 0.82 → 0.90**: `have`→`has` 0.948 and
`had`→`has` 0.9255 still merge, `has`/`contains` (0.8848) no longer does,
`built`/`built_by` stays split. Cost, stated: `asks`/`asked` (0.8912) no longer
merge.

### An unknown relation defaulted to supersession and was destroying facts

`handle_triplet` superseded whenever `relation not in MULTI_VALUED_RELATIONS`,
so every relation the open vocabulary invented counted as single-valued and each
new object retired the previous one. Worked case: **eight genuine components of
one explanation, seven retired by the eighth** — silent, because the edges stay
in the table with `valid_until` set. Now supersedes only for relations *known*
single-valued. A missed supersession leaves a visible stale edge; a lost fact is
neither.

### Also measured, and NOT acted on

* **`PROPERTY_RELATIONS` needs no extension.** Only **50** edges use property
  relations against **9,602** open-vocabulary ones, and open-vocab facts render
  identically in the context payload. The list is a storage style, not a gate —
  so the claim that a closed property vocabulary was destroying facts (asserted
  repeatedly earlier in the session) is **withdrawn**.
* **Node promotion is inert:** 0 `entity_merged` events across the seeded arm.
* **Tier 0 auto-merge was structurally impossible** — it looked for a casefold
  collision on `canonical_name`, which is UNIQUE. Replaced with `merge_key()`
  (20 real groups). ⚠ Do **not** sort tokens: sorting adds 11 groups of which two
  are converses, the entity-side twin of TRAPS #26.
* **Entity consolidation is human-gated at ~5/run against 1,094 candidates** —
  correct for one user, impossible for a product. [G50](ROADMAP.md#g50).

---

## 2026-08-17 — the first full re-count under the fixed metric, and three of five types cannot see their subsystem

`scripts/z1/score_typed.py --tag g48b-full-recount`, 372 probes, ~9 min, local
and deterministic (no API, no Ollama). Store unchanged from 2026-08-16: arm 1
`fixed-qwen3-4b-instruct`, **293 turns / 8,280 entities / 9,662 edges / 61
procedural patterns / 0 batch summaries**. Artifact:
`experiments/curation_files/score_runs/20260817T110843_g48b-full-recount.json`
(probe file sha256 `dcfcd0d39e2d1c87`). Baseline for comparison is
`20260815T125535_post-reseed-qwen3-4b-instruct.json` — **same store, same code,
pre-[G48b](ROADMAP.md#g48) crediting rule**.

| type | n | 08-15 (old metric) | 08-17 (G48b metric) | comparable? |
|---|---|---|---|---|
| episodic_lookup | 232 | 0.591 | **0.767** | **yes** — identical probes |
| codex_multihop | 89 → 41 | 0.538 | 0.317 | **no** — different probe population |
| procedural | 40 | 1.000 | 1.000 | yes, and meaningless (below) |
| summary_synthesis | 40 | 0.324 | 0.324 | yes |
| temporal | 19 | 0.211 | 0.211 | yes |

### The one clean number, and what it is NOT

**episodic_lookup 0.591 → 0.767** is the isolated G48b effect: identical 232
probes against an identical store, with only the crediting rule changed so that
codex/procedural fragments derived from the gold turn can be attributed to it.
Gold rank found on **191/232**.

⚑ **This is the ruler being fixed, not ICE improving.** Nothing in `src/`
differs between the two runs. Quote it as "the first honest episodic-class
number on this store", never as a recall gain.

⚠ **The other three unchanged numbers moved by zero, not by a rounding
margin** — G48b's provenance fix bought them nothing, each for its own reason.

### Three of the five types cannot currently see their subsystem

* **`procedural` = 1.000 is a presence test over a pool of one.** 61 patterns,
  **60 `is_active=false`** (activation needs `reinforcement_count >= 3`; 59 sit
  at 1, one at 2, one at 4). The leg's entire candidate pool is the single
  `reinforcement_count=4` row at confidence 0.8, and it is returned to **every**
  query in the store. Verified directly against the leg's own SQL: the nonsense
  string `zzzq wumpus glorbnax fleeb` returns that same fragment at cosine
  0.4147, as do `how do I cook rice` and `explain gradient descent`. The metric
  asks *"did any procedural fragment come back at all"*, so it reads **1.000 for
  gibberish**. See TRAPS #37 — the same defect scored **0.000** on arm 2.
* **`codex_multihop` = 0.317 is mostly a damaged probe file.** Only **12 of 41**
  surviving codex probes still carry `anchor_entity`, the field the anchor half
  of the metric reads; for the other 29 it is absent, so `anchor_via_graph` is
  False **by construction** and the achievable ceiling is 0.5, not 1.0.

  | | n | anchor via graph | turn coverage | score | ceiling |
  |---|---|---|---|---|---|
  | anchored | 12 | **9/12 (75%)** | 0.500 | 0.625 | 1.000 |
  | unanchored | 29 | 0/29 *by construction* | 0.379 | 0.190 | 0.500 |
  | as reported | 41 | 9/41 | 0.415 | **0.317** | — |

  The 08-15 baseline had essentially all 89 probes anchored (`anchor_anywhere`
  **86/89**) at **61/89 = 68.5%** via graph. ⇒ **On probes the metric can score,
  the graph went 68.5% → 75%. It did not regress.** The 0.538 → 0.317 is the
  [TRAPS #35](TRAPS.md) probe destruction, and specifically a casualty not
  recorded at the time: the rebuild recovered `question` and `gold_turns` but
  **dropped `anchor_entity` for 29 of 41 records**.
* **`summary_synthesis` = 0.324 is pure turn-coverage.** `batch_summaries` holds
  **0 rows**, so `summary_frags` was 0 on all 40 probes and the metric's designed
  right answer — *a summary covering the span counts* — **cannot fire on this
  store**. The number is a coverage score wearing a synthesis score's name.

`temporal` = 0.211 found the gold rank on **4/19** with `outranked_by_newer` 0 —
timeline provenance is still unwired, as recorded 2026-08-16.

### The scorer cannot answer "which leg earned the credit"

`score_typed.py` records `{"rank": …}` and nothing else for `episodic_lookup`.
So the obvious follow-up to the 0.591 → 0.767 move — *which leg supplied the
newly-credited fragments* — **is not answerable from disk** and needs a re-run.
This is exactly the gap the 2026-08-16 entry closed in `answer_probes.py` and
`harvest_probe_context.py`; `score_typed.py` was not included in that fix.

---

## 2026-08-17 (later) — G50 shipped, the probe set rebuilt, and two subsystems that produce but never arrive

### Probes rebuilt — 372 → 444, and the anchor half is scoreable again

`generate_typed_probes.py --types codex,temporal --workers 2`, **local Ollama
`qwen3.8:27b`** (endpoint overridden from `.env`, so no paid quota was spent).
Backed up first as `typed_probes.pre-regen-20260817T190153.json`.

| | before | after |
|---|---|---|
| total | 372 | **444** |
| `codex_multihop` | 41 | **104** — past the 89 lost in the [TRAPS #35](TRAPS.md) destruction |
| …carrying `anchor_entity` | **12** | **75** |
| `temporal` | 19 | **28** (13 with `superseded_by`) |

⚠ **The 29 legacy anchorless probes survive** (the generator merges on question
text). `score_typed.py` now scores those on **turn coverage alone** and reports
the two populations separately, instead of counting a missing field as an anchor
failure — the thing that made a 68.5% → 75% improvement read as a regression.

### Typed score on the rebuilt set (arm 1, store unchanged apart from summaries)

| type | 08-17 early | **08-17 late** | n |
|---|---|---|---|
| `codex_multihop` | 0.317 | **0.532** | 41 → 104 |
| `episodic_lookup` | 0.767 | 0.772 | 232 |
| `procedural` | 1.000 | 1.000 | 40 |
| `summary_synthesis` | 0.324 | **0.322** | 40 |
| `temporal` | 0.211 | 0.214 | 19 → 28 |

**Anchor via graph is 53/75 = 70.7%** on properly anchored probes. Artifact:
`score_runs/20260817T151302_post-summaries-444.json`.

### ⚑ TWO SUBSYSTEMS PRODUCE OUTPUT THAT NEVER REACHES THE PROMPT

The session's structural finding, arrived at twice independently.

**1. Batch summaries.** `batch_summarize()` was never broken — `seed_store` calls
it, the call failed **once, transiently**, inside a `try/except` that prints a
warning, and `batch_summaries` stayed **0** from then on. Running it drained the
backlog: **89 turns summarised**, 3 left and correctly skipped below the 5-turn
floor, and **164 turns are `lossless_flag=True`** and are never batch-summarised
**by design** ("memory is earned").

Also fixed: `max_tokens` was hardcoded **500** and truncated **2 of 3** summaries
mid-sentence (one ended `"...**The plan is"`, another cut a list at item 15)
while `bg_model_output_truncated` logged it every time. Now
`batch_summary_max_tokens` = 1200; no truncation at the new ceiling.

⚑ **And `summary_synthesis` still scores 0.322.** Summaries exist for 30 of the
40 probes' conversations. `_batch_summary_lookup` called directly returns **2
fragments at cosine 0.52 / 0.48**, 322 and 467 tokens — **the leg works.** They
are eliminated downstream in RRF/bonuses/budget, where `leg_budget_share` shows
**episodic taking 95–99%** of every request. ⇒ Not a summariser bug, not a metric
bug — a **budget** one, and leg-weight tuning is frozen under [G48](ROADMAP.md#g48).

**2. The procedural leg**, same shape, recorded earlier the same day: one active
pattern returned to every query, scoring 1.000 on a presence test.

⇒ **"The subsystem produces output" and "the output reaches the prompt" are
different claims, and this repo has now confirmed the gap twice in one day.**
Check the second before crediting the first.

### What a seed run does and does NOT exercise

Checked before committing to a two-arm re-seed, because a fixture's gaps become
findings otherwise.

**Real production path:** `evaluate_turn` drives density, grounded summary,
chunking, codex and procedural extraction. Real `resolve_session_id` — not the
script's own labels. Real bg model via `get_bg_model_name()`. Turns land in
**sittings**, so session-keyed features are not inert (an even spread once
produced 293 sessions of one turn each).

**Thin or absent:** `context_clusters` **2** · `conversation_summaries` **0** ·
`session_summaries` **0** · `decisions` **0**. Decay, reflection and the
maintenance agent **do not run during a seed at all**.

⇒ **A seeded store is not a lived-in store.** Any claim about a subsystem only
those jobs populate is **unmeasured, not negative**.

### G50 shipped — and its spec's own numbers were off the production path

Implementation: `difference_kind()` (`e951a4d`), write-time `merge_key` tier +
migration `a1c4e7b90d22` (`77b129f`), typed rejection at detection (`89c1b57`).
On the live store with the cap lifted: **51 merge · 59 defer · 46 rejected**
(35 digits, 5 gender, 4 tense, 1 wordnum, **1 permutation catching a real
converse**). Second run writes **0** new memos.

⚠ **The spec's §1 split (2,247 → 42/583/1,622) was measured with a hand-written
query omitting two filters the real detector applies** — `source='conversation'`
and `entity_type` equality. Production sees **1,793** pairs. Spec corrected under
the divergence protocol (`500c899`). **Third instance this session of a harness
measuring something adjacent to the system and reporting it under the system's
name**; the other two were the probe sampling and the batch-summary eligibility
count.

### Also settled

* **The NER/grounding line closed with nothing shipped, correctly.** Four
  candidate fixes tested and rejected on evidence; the permissive-whitelist bet
  ("the model discards the junk itself") **confirmed on the current pipeline** —
  8 indefensible NER entries against 1,390 produced terms, exactly **1** reaching
  a triplet. A9b stands; **A9c (retrain MicroNER) stays parked**.

### The extraction shape-rule A/B — a clean negative, and the sampling that hid it

`scripts/z1/ab_entity_shape_rule.py`, paired, `qwen3:4b-instruct`, real
extraction path, per-turn checkpointing. Metric is **superset rate** — the share
of subjects/objects grounding only via `_ground_triplets`' superset arm, i.e.
the mechanism itself, deterministic and needing no fragment lexicon.

| run | sample | superset rate | triplets | verdict |
|---|---|---|---|---|
| v1 | 30 turns, **25 from one conversation** | 0.090 → 0.1008 | 12.5 → 12.53 | **invalid sampling** |
| v3 | 24 turns, **8/8/8 across conversations** | **0.0858 → 0.1166** | **58.4 → 49.1 (−16%)** | **rule fails** |

⇒ **No precision gain, real recall cost.** `codex_extraction_entity_shape_rule`
ships **False** and stays that way as the record of a tested negative.

⚑ **And the re-read overturned the item's premise.** Of 266 superset hits across
the three conversations, the overwhelming majority are **legitimate**:
`gemma-4-e4b`, `nvidia nemotron 3 nano`, `qwen-coder-32b-q4`, `separate /boot
partition`, `central board of secondary education`, `object oriented
programming`. Genuine fragments (`in room`, `first thing`, `became too good`) are
**≈0.4% of extracted terms** — a hand-read of a sample, **not a measurement**,
flagged as such because a hand-written lexicon tried the same job and reported
10.8% while passing `get validation` and `to stress or trauma` as real links.

⇒ **Fragments are UNIQUE; real entities REPEAT.** 0.4% of extracted terms but
24.6% of *distinct* store entities — 89 superset hits collapse to 39 distinct
terms. **Store counts and extraction rates have different denominators**, and
conflating them is what made a 0.4% tail look like an epidemic. ⇒ Fragments are
**not** why the graph is 75% dead ends; those are real one-mention entities
(`gemma 4 31b`, `boot efi`, `soft skills`), which makes [G51](ROADMAP.md#g51)
*more* valuable and demotes its `junk` verdict to a sub-case.

⚠ **Run-to-run variance is ±60% and it lied at n=2**: a 2-turn smoke reported
triplets −33%; at 30 turns the delta was 0.0. Size runs accordingly — the A9b
comparison cannot be re-decided on 10 turns.
* **CoE AI Gateway** available as a third serving path (see [MODELS.md](MODELS.md)).
  **Judging stays on `deepseek-v4-flash`** so verdicts remain comparable.

---

## 2026-08-20 — the two-arm NER re-seed (A9b), and the first measurement of whether the codex graph is TRUE

**⚑ EVERY NUMBER BELOW LIVES ONLY HERE.** `experiments/curation_files/` and
`logs/` are both gitignored (they carry the corpus), and `docs/SESSION.md` is
gitignored and emptied at session end. A result that is not copied into this
file is lost when the working tree is cleaned — see the standing rule added to
[TRAPS.md](TRAPS.md) the same day, after an arm's seed log was destroyed by a
reboot because it had been written to `/tmp`.

### The design — one variable

Both arms: 293 turns from the same three conversations, `qwen3:4b-instruct` as
the background model, the six older extraction fixes, G50's write-time
`merge_key` tier, `CODEX_NODE_PROMOTION=true` (matching the `arm1-post-g50`
snapshot they are compared against). **The only difference is which NER confirms
entities for codex grounding:**

| arm | snapshot | codex-grounding NER | settings |
|---|---|---|---|
| A | `ner-a-micro` | micro-NER | `codex_extraction_ner_tier=preflight` |
| B | `ner-b-nuner` | NuNER Zero | `codex_extraction_ner_tier=background`, `codex_grounding_ner_extra_types=concept,object` |

Clustering and key-term extraction use NuNER in **both** arms (unchanged since
A9b, 2026-08-03); the pre-flight request path keeps the micro-NER in **both**
(A9c, parked). ⇒ this is not "NuNER everywhere vs micro-NER everywhere": one of
four call sites differs. Config asserted from each running process's
`/proc/<pid>/environ`, not from the driver.

### Store outcome

| | arm A (micro-NER) | arm B (NuNER + concept/object) |
|---|---|---|
| turns / post-flight failures | 293 / 0 | 293 / 0 |
| codex_entities | 8,470 | **6,271** (0.74×) |
| codex_edges | 10,239 | **10,228** (−0.1%) |
| edges/entity | 1.21 | **1.63** |
| procedural | 64 | 65 |
| batch_summaries | 3 | 3 |

**Arm B holds an essentially identical graph over 26% fewer entities.** That is a
count, not a quality claim.

### Retrieval, typed score, all 444 probes — ARM B

| type | n | arm B | arm 1 (2026-08-17, OLD pipeline) |
|---|---|---|---|
| `codex_multihop` | 104 | 0.531 | 0.532 |
| `episodic_lookup` | 232 | 0.698 | 0.772 |
| `procedural` | 40 | 1.000 | 1.000 — **a tautology**, pool of one (TRAPS #37) |
| `summary_synthesis` | 40 | 0.303 | 0.322 |
| `temporal` | 28 | **0.500** | 0.214 |

Anchor via graph 56/75 (74.7%) against arm 1's 53/75 (70.7%). ⚠ arm 1 is the OLD
pipeline, so these differences conflate the six fixes, G50 and the NER. **Arm A
is what separates them and is not yet scored.**

### ⚑ CODEX QUALITY — the first time this store's triplets were checked for TRUTH

`scripts/z1/judge_codex.py`, **deepseek-v4-flash**, n=200, arm B. Each triplet
judged against its own source turn (`codex_edges.source_batch` →
`episodic_memory.batch_id`, verified 1:1, 293 distinct ids for 293 turns), blind
to the arm and to the stored confidence tier. Grouped by source turn so the judge
sees a turn's triplets together. Categorical taxonomy, not a 1–5 rating, for the
same drift reason `judge_answers.py` gives.

| label | n | share |
|---|---|---|
| correct | 40 | **20.0%** |
| **reversed** (subject/object swapped) | 50 | **25.0%** |
| wrong | 74 | 37.0% |
| malformed | 25 | 12.5% |
| vacuous | 8 | 4.0% |
| unjudgeable | 3 | 1.5% |

**One in five stored triplets is true.**

**A quarter are merely BACKWARDS** — right entities, right relation, inverted
direction (`india --lives_in--> maharashtra`, `student paper --is_used_for-->
turnitin`). Nothing guards this: the converse guard (`codex_extractor.py:463`)
covers only a curated `_ANTONYM_PAIRS` list. A direction check would move a
quarter of the graph from wrong to right without touching the NER, the relation
vocabulary or the model.

**And `extraction_confidence` is INVERTED against truth:**

| tier | n | correct | reversed | wrong |
|---|---|---|---|---|
| grounded 0.9 | 107 | **15.0%** | 24.3% | 42.1% |
| rejected 0.35 | 92 | **25.0%** | 26.1% | 31.5% |

The tier retrieval trusts more is the one less often true. This does **not** mean
grounding is broken — grounding predicts whether the subject string is present in
the source turn at all, and there it works (**7.3%** of grounded subjects absent
from their source turn vs **22.9%** of rejected ones). It means **span presence
is not truth**, while `extraction_confidence` is consumed downstream as if it
were. A3's confidence seeding, and any retrieval gate keyed on that column, are
ranking by the wrong quantity.

⚠ **None of this separates the arms.** It is a statement about the extractor.
Arm A's identical run (same script, same seed, same n) is pending its restore.

### Graph shape — arm B

6,271 entities, 9,411 live edges. **64.2% of entities carry exactly one edge** —
a single triplet and nothing more; 0.5% isolated, 4.9% hubs (degree ≥ 10), median
degree 1, max 333. Fan-out among entities with any outgoing edge: mean 2.24,
median 1. ⇒ [G51](ROADMAP.md#g51)'s premise confirmed on real data: the store is
mostly disconnected pairs, not a graph. Top hubs mix real entities (`deepesh`
179, `orien` 156, `krishna` 112) with generic ones the wide label list admitted
(`person` 333, `story` 257, `people` 121, `student` 101).

Relation vocabulary has collapsed toward vacuous predicates: `have` 816, `in`
788, `are` 631, `uses` 594 — ~30% of all edges in four near-meaningless
relations.

### Batch summariser — fixed the same day, and it is why both arms are scoreable

The fixed-50-turn batch sent **37,359 tokens at a 32,768 window** and returned
400; because one `try` wrapped the whole pass, that killed the two later batches
that would have fitted, and the arm ended with **zero** summaries — recorded the
previous session as a transient failure it was not. Now token-budgeted (26,200
content tokens) with per-batch isolation. Arm A drained to 3 summaries covering
89 turns; arm B produced 3 during its own seed. **`summary_synthesis` (40 probes)
is scoreable on both arms only because of this.**

### Known asymmetry against the "before" snapshot — state it when reporting

Every arm A/B `context_payload` opens `Properties: merge_key: <its own name>`,
because G50 writes `merge_key` into `properties` and the payload builder
serialises all properties. **176,391 of 498,654 payload characters (35%)**, ~9
tokens per injected entity, restating a name already in the `[Entity: X]`
header. Payloads carrying the line: `fixed-qwen3-4b-instruct` **0**,
`arm1-post-g50` **0**, `ner-a-micro` **8,435** — the G50 migration backfilled the
property without regenerating payloads. ⇒ **arm A vs arm B is clean** (both carry
it); **arm A vs `arm1-post-g50` is not** — the new pipeline spends tokens the old
one did not, from the same budget the evidence block competes for. Left in place
deliberately for this run (user, 2026-08-20).

### ⚑ ARM A vs ARM B — retrieval, and the result is the OPPOSITE of the structural read

Typed score, all 444 probes, same probe set, same scorer, one run each.

| type | n | arm A (micro-NER) | arm B (NuNER + concept/object) |
|---|---|---|---|
| `codex_multihop` | 104 | **0.559** | 0.531 |
| `episodic_lookup` | 232 | **0.707** | 0.698 |
| `procedural` | 40 | 1.000 | 1.000 — tautology, pool of one (TRAPS #37) |
| `summary_synthesis` | 40 | **0.324** | 0.303 |
| `temporal` | 28 | **0.643** | 0.500 |
| anchor via graph | 75 | 57/75 (76.0%) | 56/75 (74.7%) |

**Arm A wins every non-tautological type.** And yet arm B has the structurally
better graph on every measure:

| | arm A | arm B |
|---|---|---|
| entities | 8,470 | 6,271 |
| live edges | 9,755 | 9,411 |
| edges/entity | 1.15 | **1.63** |
| single-edge entities | 5,783 (**68.3%**) | 4,029 (**64.2%**) |
| isolated | 59 (0.7%) | 31 (0.5%) |
| hubs (degree ≥ 10) | 252 (3.0%) | 307 (**4.9%**) |
| mean / max degree | 2.30 / 204 | **3.00** / 333 |
| fan-out mean (entities with out-edges) | 1.99 | **2.24** |

⇒ **The denser, less fragmented graph retrieves WORSE.** This is the opposite of
the premise A9b's swap rests on, and it is the central result of the run.

⚠ **What this is not.** One run per arm, no variance estimate, and three of the
four gaps are 0.01–0.03 — only `temporal` (0.643 vs 0.500) is a wide gap. The
answer-level judging and the per-arm codex-truth judging are what decide whether
arm B's graph is at least *truer*; a cleaner graph that retrieves slightly worse
but answers better would be a trade rather than a loss.

### ⚑ CODEX TRUTH, BOTH ARMS — better extraction bought WELL-FORMEDNESS, not TRUTH

`judge_codex.py`, deepseek-v4-flash, n=200 per arm, same seed (`20260820`), same
taxonomy, blind to arm and to stored confidence.

| label | arm A (micro-NER) | arm B (NuNER + concept/object) |
|---|---|---|
| correct | 18.0% | **20.0%** |
| reversed | 16.5% | **25.0%** |
| wrong | 38.0% | 37.0% |
| **malformed** | **25.0%** | **12.5%** |
| vacuous | 2.5% | 4.0% |
| unjudgeable | 0.0% | 1.5% |

**NuNER HALVED malformed triplets (25.0% → 12.5%)** — cleaner spans doing
exactly what a better entity source should do. But the recovered mass did not
become *correct*; it became **reversed** (16.5% → 25.0%). Correctness moved
**2 points** and `wrong` did not move at all (38.0% → 37.0%).

⇒ **The best available extraction change moved correctness from 18% to 20%.**
Meanwhile the cleanup-addressable share — `reversed` + `malformed`, both fixable
by post-processing without touching extraction — is **41.5%** (arm A) and
**37.5%** (arm B). The lever is cleanup, not extraction.

**And the confidence inversion REPRODUCES INDEPENDENTLY IN BOTH ARMS:**

| tier | arm A correct | arm B correct |
|---|---|---|
| grounded 0.9 | 14.3% | 15.0% |
| rejected 0.35 | **22.1%** | **25.0%** |

Two stores, two different NERs, same inversion — so it is a property of the
system, not of either entity source. `extraction_confidence` measures whether
the NER confirmed the subject SPAN, and span presence is not truth; every
consumer that reads that column as a truth prior is ranking by the wrong
quantity (A3's seeding, and any retrieval gate keyed on it).

### ⚑ ARE SINGLE-EDGE ENTITIES REAL? — and this is NuNER's clearest win

64–68% of each arm's entities carry exactly ONE edge. The question was whether
those are genuine one-mention facts or [G51](ROADMAP.md#g51) missed links. **They
are mostly neither: they are nodes that should not exist.**

Structural tests could not separate junk from missed links — "one edge + many
mentions" turned out to measure JUNK (`will` 138 turns, `enough` 88, `between`
70, all with a single edge; a genuinely important entity that common would have
accumulated edges), and a multi-word cut failed too (`it is`, `the one`, `to
build`, `will be`). So the strings were judged directly, deepseek-v4-flash,
n=150 per arm, seeded random over single-edge entities:

| single-edge entities are… | arm A (micro-NER) | arm B (NuNER + concept/object) |
|---|---|---|
| a real entity | 41.3% | **59.3%** |
| a sentence FRAGMENT | 42.0% | **22.7%** |
| a common word | 16.7% | 18.0% |
| **NOT an entity** | **58.7%** | **40.7%** |

**An 18-point gap at n=150 is ~4.4 SE — the clearest, most significant
difference between the arms.** Fragments HALVED (42.0% → 22.7%), independently
corroborating the codex judge's malformed halving (25.0% → 12.5%). Two unrelated
instruments, same conclusion: **NuNER's gain is well-formedness, and it is
large.**

Absolute junk-node load: arm A ~**3,400** of 5,783 single-edge entities; arm B
~**1,640** of 4,029. **Arm B carries less than half the junk.**

⇒ **This revises G51's sizing the way G50's was revised.** Its "5,487 missing
edges" backlog is majority JUNK in arm A and minority junk in arm B — a linking
pass run over arm A would spend most of its effort connecting nodes that should
have been dropped. **Deduplicate/prune before linking, not after.**

### ⚑ ANSWER JUDGING, ARM A vs ARM B — 120 probes, blind, paired

`judge_answers.py`, deepseek-v4-flash, same 120 stratified probes answered by
`gemma4:26b-a4b-it-q4_K_M` on each arm's own store, arm identity hidden and A/B
slot randomised per probe.

| type | arm A (micro-NER) | arm B (NuNER) | TIE |
|---|---|---|---|
| `codex_multihop` | 2 | **4** | 18 |
| `episodic_lookup` | **9** | 3 | 12 |
| `procedural` | 1 | **3** | 20 |
| `summary_synthesis` | 1 | 1 | 22 |
| `temporal` | **10** | 2 | 12 |
| **TOTAL** | **23** | 13 | 84 |

Reasons: **both_failed 70**, more_grounded 18, equivalent 14,
contradicts_source 9, more_complete 7, no_memory_used 2.

**⚑ THE HEADLINE IS NOT THE ARM COMPARISON. `both_failed` is 70 of 120 (58%) —
neither arm answered nearly six probes in ten.** The NER question is being asked
inside a system that cannot answer most of what is put to it, which bounds how
much any entity-source decision can matter.

**⚑ AND THE TOTAL HIDES OPPOSITE EFFECTS.** Arm B wins `codex_multihop` (4–2) —
the only type that actually tests the graph — and `procedural` (3–1). Arm A's
lead comes entirely from `temporal` (10–2, the only per-type result clearing
noise at p≈0.02) and `episodic_lookup` (9–3). ⇒ **the cleaner graph helps GRAPH
questions; the larger, junkier entity set helps LEXICAL recall.** That is the
signature of A4 grounded query expansion (`orchestrator.py:558`), which appends
matched entity names and aliases to the BM25 search prompt: arm A has 8,470
entities to arm B's 6,271, so it expands more. **Reading the 23–13 total as
"micro-NER is better" would invert the finding on the type the swap was for.**

⚠ Overall 23 vs 13 across 36 decisive verdicts is binomial p≈0.07 — marginal.
Per type, only `temporal` is individually significant.

### ⛔ RETRACTION — the 58% `both_failed` is largely a JUDGE ARTIFACT (found by the user, same day)

The judge is shown a **median 12.7%** of the gold material it is asked to verify
answers against. Two truncations compose:
`answer_probes.py:226` keeps at most **3 gold turns**, each cut to **1,200
chars**; `judge_answers.py:107` then cuts the result to 4,000.

| | |
|---|---|
| gold content per probe | mean **38,638** chars |
| what the judge SEES | mean **2,606** chars |
| coverage | mean 19.7% · **median 12.7%** |
| probes where judge sees <50% of gold | **111 of 120** |

**46 of the 120 probes have 14 gold turns.** The judge sees three.

**⚑ AND COVERAGE PREDICTS THE TIE RATE MONOTONICALLY ACROSS ALL FIVE TYPES:**

| type | gold coverage | TIE rate |
|---|---|---|
| `summary_synthesis` | 6.3% | 92% (22/24) |
| `procedural` | 6.7% | 83% (20/24) |
| `codex_multihop` | 15.8% | 75% (18/24) |
| `temporal` | 32.2% | 50% (12/24) |
| `episodic_lookup` | 37.5% | 50% (12/24) |

⇒ **"Memory failed on 58% of probes" is NOT a finding.** A correct answer drawn
from gold turn 7 of 14 is ruled unsupported because the judge was shown turns
1–3. The arm-vs-arm verdicts are less affected — both arms were judged against
the same truncated source, so the comparison is internally fair — but the
`both_failed` RATE, and any absolute claim about memory quality built on it, are
withdrawn.

**Fix before any further answer judging**, or every subsequent run reproduces
the artifact: raise the per-turn cap and the turn count so the judge sees the
gold set, or select the gold turns that the probe's answer actually depends on
rather than the first three.

### ⛔ SECOND, INDEPENDENT GROUND-TRUTH DEFECT — 21.7% of probes are UNPASSABLE

Distinct from the truncation above. That was the judge being shown too little of
the gold; **this is whether the gold is RIGHT AT ALL.** `verify_gold.py`,
deepseek-v4-flash, n=60, gold turns untruncated, no system under test — just the
probe's stated answer against the turns it was labelled with.

| verdict | n | share |
|---|---|---|
| supported | 44 | 73.3% |
| partial | 3 | 5.0% |
| **unsupported** | **13** | **21.7%** |
| unanswerable | 0 | 0.0% |

| type | supported | unsupported |
|---|---|---|
| `episodic_lookup` | **100.0%** | 0.0% |
| `codex_multihop` | 58.3% | **29.2%** |
| `procedural` | 50.0% | **50.0%** |

*(n=60 covered `codex_multihop`, `episodic_lookup` and half of `procedural`;
`summary_synthesis` and `temporal` are UNMEASURED.)*

**A probe whose own gold cannot support its own answer scores every arm as a
failure no matter how good retrieval is.** And it corrupts both metrics at once:
`score_typed` computes recall/coverage against those turn ids, and
`judge_answers` shows those turns to the judge as SOURCE.

⚠ **The damage is concentrated in exactly the types that showed the highest tie
rates**, so the two GT defects and the `both_failed` rate are not independent
observations — they are substantially the same artifact seen three ways.
`procedural` is now known to be broken in TWO ways: half its gold is unsupported,
AND its metric is a presence check that any procedural fragment satisfies
(TRAPS #37), which is why it reports a constant 1.000.

⇒ **Fix the gold before any further arm comparison, ablation or codex-probe
work.** Repair `gold_turns` or drop the probe, then re-score. Until then, only
`episodic_lookup` (100% supported) rests on sound ground truth.

### ⚑ RE-JUDGED ON FULL GOLD — the arms are a DEAD HEAT, and the earlier per-type story is WITHDRAWN

Same 120 probes, same answers, same judge. Only the SOURCE changed: rebuilt from
the store untruncated (mean 2,612 → **38,649 chars, 14.8×**, 0 fallbacks).

| | truncated gold | **full gold** |
|---|---|---|
| arm A (micro-NER) wins | 23 | **31** |
| arm B (NuNER) wins | 13 | **30** |
| TIE | 84 | 59 |
| **both_failed** | **70 (58%)** | **37 (31%)** |

| type | truncated | full gold |
|---|---|---|
| `codex_multihop` | B 4–2 | **A 7–3** |
| `episodic_lookup` | A 9–3 | **7–7** |
| `procedural` | B 3–1 | A 6–5 |
| `summary_synthesis` | 1–1 | **B 8–5** |
| `temporal` | **A 10–2** | B 7–6 |

**1. `both_failed` nearly halved (58% → 31%).** The truncation inflated it by
~27 points. 31% is the credible figure and is still an overstatement while
21.7% of probes carry gold that cannot support their own answer.

**2. The arms are statistically indistinguishable on answer quality: 31 vs 30
across 61 decisive verdicts.** The earlier 23–13 was an artifact.

**3. ⛔ EVERY PER-TYPE SIGNAL FROM THE TRUNCATED RUN FLIPPED OR VANISHED**, and
the interpretation built on them is withdrawn. That interpretation was: arm B
wins the graph-testing type while arm A wins lexical types via A4 query
expansion (8,470 entities vs 6,271 feeding `orchestrator.py:558`). With full
source, `codex_multihop` reverses to A 7–3 and `temporal` evens out. **The
expansion hypothesis may still be true — it simply has no evidence behind it
now**, and testing it is what the planned codex ablation is for.

**What survives the correction:** the arms differ measurably in FORM — arm B
carries ~1,640 junk nodes against arm A's ~3,400, halves malformed triplets
(25.0% → 12.5%) and fragment entities (42.0% → 22.7%), and yields a denser graph
(edges/entity 1.63 vs 1.15) — while being **indistinguishable in answer
OUTCOME**. Nothing measured so far shows that better-formed memory produces
better answers.

⚠ **Method note.** Three successive readings of this run reversed as the
instrument was corrected. The rule that would have saved the intermediate
claims: *do not interpret a comparison until the metric has been checked against
its own ground truth.*

### ⚑ CORRECTION — the ground truth is SOUND; "21.7% unpassable" was over-escalated

`check_gold_consistency.py` (deterministic, no model, no cost) checks each
probe's `gold_turns` against its own `evidence` field — unused by any scorer
until now, and present on **400 of 444** probes.

| type | consistent | broken | unchecked (no evidence) |
|---|---|---|---|
| `codex_multihop` | 74 | 1 | 29 |
| `episodic_lookup` | 226 | 3 | 3 |
| `procedural` | **40** | **0** | 0 |
| `summary_synthesis` | 40 | 0 | 0 |
| `temporal` | 13 | 0 | 15 |

**4 broken of 400 checkable — 1%, not 21.7%.**

**Why the two measurements disagree, and which one governs.** `verify_gold.py`
asks whether the probe's **stated `answer`** is supported by the gold; 21.7%
were `unsupported`. But **`unanswerable` was 0.0%** — the judge never once said a
QUESTION could not be answered from its gold. And neither scorer reads
`expected_answer`: `score_typed` scores coverage against `gold_turns`, and
`judge_answers` shows those turns as SOURCE and compares two answers. ⇒ **the
21.7% is a defect in a field nothing consumes.** The probes are passable; their
`answer` label over-claims.

⇒ **The gold does NOT block the codex ablation or any further comparison.** The
one real ground-truth defect this session was the SOURCE TRUNCATION, which is
fixed and re-run.

**⚠ AND THE CHECK ITSELF NEARLY DESTROYED THE PROBE SET.** `evidence` numbering
is **type-dependent and undocumented**: `codex_multihop` (gold width 4) uses
ABSOLUTE turn numbers, while `procedural` (gold width 14, windows starting 15,
29, 43…) uses an index RELATIVE to the window — `[1, 3, 14]` against gold
`[15..28]` means turns 15, 17, 28. Read as absolute it looks like the gold omits
every evidence turn, and the first version of the check reported **34 of 40
`procedural` probes as broken and would have dropped them.** The checker now
tries absolute first and falls back to relative.

### ⚑ CODEX ABLATION (retrieval level) — the leg is NET-NEGATIVE outside its own metric

Arm B store, all 444 probes, `score_typed --ablate`, deterministic, no model.
Three conditions; the middle one exists because the codex graph reaches the
prompt by TWO paths — as fragments, and as A4 grounded query expansion appending
matched entity names to the BM25 search prompt (`orchestrator.py:558`).

| type | full | fragments dropped (expansion KEPT) | codex fully OFF | codex's net worth |
|---|---|---|---|---|
| `codex_multihop` | 0.531 | 0.406 | 0.296 | +0.235 — **circular, discount** |
| `episodic_lookup` | 0.698 | 0.664 | **0.664** | **+0.034** |
| `procedural` | 1.000 | 1.000 | 1.000 | 0 — tautology |
| `summary_synthesis` | 0.303 | 0.303 | **0.336** | **−0.033** |
| `temporal` | 0.500 | 0.536 | **0.536** | **−0.036** |
| anchor via graph | 56/75 | 30/75 | **0/75** | |

**1. ⚑ GROUNDED QUERY EXPANSION (A4) CONTRIBUTES NOTHING.** The gap between
`fragments` and `all` IS the expansion contribution. `episodic_lookup` is
**0.664 vs 0.664** and `temporal` **0.536 vs 0.536** — identical. Expansion
slightly HURTS `summary_synthesis` (0.303 → 0.336 when removed). ⇒ the
hypothesis that arm A's larger entity set won via better BM25 expansion is
**dead on evidence**, not merely unsupported.

**2. ⚑ THE CODEX LEG IS NET-NEGATIVE ON THE TYPES THAT CAN JUDGE IT FAIRLY.**
Against fully-off it gains **+0.034** on `episodic_lookup` and loses **0.036**
(`temporal`) and **0.033** (`summary_synthesis`) — netting to roughly zero,
**while consuming 0.5–32% of the prompt budget** (`leg_budget_share`). The
`codex_multihop` gain is discounted because that metric's anchor half is DEFINED
as "the anchor entity appeared in a codex or timeline fragment", so disabling
codex zeroes it by construction (0/75) — the metric cannot be used to justify
the leg it is built from.

**3. UNDOCUMENTED COUPLING: THE TIMELINE LEG DEPENDS ON THE CODEX GRAPH.**
`anchor via graph` runs 56 → 30 → **0**: dropping codex fragments leaves 30
anchors supplied by TIMELINE fragments, but disabling the codex leg kills those
too. Nothing in the architecture notes records that timeline cannot function
without codex.

⇒ **Consequence for the fix queue.** The direction check, junk filter and
confidence recalibration were ranked by how much of the GRAPH they repair. This
says repairing the graph buys little at the retrieval level, because the leg
carrying it is already worth about zero. **Confirm at the answer level (stage 2)
before acting** — retrieval score is not answer quality, and `codex_multihop`
answers were the one place arm B beat arm A on truncated gold.

### ⚑⚑ CODEX ABLATION, ANSWER LEVEL — THE LEG IS NET-HARMFUL ON ITS OWN PROBE TYPE

Arm B store, **all 104 `codex_multihop` probes** — the only type where codex can
earn credit as codex. Three answer sets generated on identical probes with
`gemma4:26b-a4b-it-q4_K_M`, differing only in codex; judged pairwise and blind
by deepseek-v4-flash against FULL untruncated gold.

| comparison | full system | ablated | TIE | decisive | one-tailed p |
|---|---|---|---|---|---|
| full vs **codex fragments dropped** (expansion kept) | 14 | **25** | 65 | 39 | ≈ 0.055 |
| full vs **codex leg disabled** (budget reclaimed) | 17 | **36** | 51 | 53 | **≈ 0.007** |

`both_failed` falls **42 → 29** between the two comparisons: with codex fully
off, the pair collectively answers MORE probes.

**⚑ THE PROGRESSION IS THE RESULT.** Dropping codex TEXT helps (suggestive,
p≈0.11 two-tailed). Disabling the LEG so other legs reclaim its budget helps
MORE and significantly (p≈0.013 two-tailed). Fragment counts confirm the
mechanism: 20.1/probe full → 16.9 with fragments dropped → **18.4** with the leg
off, i.e. other legs recover ~1.5 of the freed slots. ⇒ the claim is not merely
"codex fragments are noise" but "**the budget codex consumes is worth more to
other legs**".

**Paired set: 102 of 104.** Two probes excluded — both `ReadTimeout` at
`answer_probes.py:219`'s 180 s cap, both in the `fragments` condition, both from
the longest-turn conversation. Excluding them is safe in the direction that
matters: `fragments` carries FEWER fragments per probe (16.9 vs 20.1) and hence
shorter prompts, so the timeouts cannot have been caused by the condition
inflating the prompt. Empty-answer counts are balanced across conditions
(2/1/2).

**FOUR INDEPENDENT MEASUREMENTS NOW AGREE:**
| measurement | verdict |
|---|---|
| retrieval ablation (444 probes) | codex nets ~zero; −0.036 `temporal`, −0.033 `summary_synthesis` |
| **answer ablation (104 codex probes)** | **codex loses 17–36 on its own type** |
| codex truth judge (n=200/arm) | 20% of triplets correct, 25% reversed |
| A9b arm comparison (293 turns) | better extraction moved form, not outcome |

⇒ **CONSEQUENCE FOR THE FIX QUEUE, WHICH THIS INVERTS.** The queue (direction
check, junk filter, `extraction_confidence` recalibration, G51 linking, vacuous
relation pruning) was ranked by how much of the GRAPH each repairs — the right
ranking for a leg worth improving. The leg is currently net-harmful, so the
first question is not which repair to make but **whether to gate the leg while
its quality is this low**. ⚠ Gating it would also disable the TIMELINE leg,
which depends on the codex graph (anchor-via-graph 56 → 30 → 0).

⚠ **Scope of the claim.** One store (arm B), one probe type, one answering
model, single run. It does NOT show codex is worthless in principle — it shows
that a graph measured at 20% triplet correctness costs more budget than it
returns. The prediction that follows, and the way to falsify all of this:
**repair the graph first (direction check alone would move ~25% of edges) and
re-run this exact ablation. If codex still loses, the design is wrong; if it
wins, the quality bar is simply higher than the current extractor clears.**

---

## 2026-08-20 (close) — what the day actually established, and the question it opened

**Read this before re-reading the individual entries above.** Several were
written and later corrected as instruments were fixed; this is the surviving
account.

### What is now measured, and how confident to be

| claim | evidence | confidence |
|---|---|---|
| NuNER halves malformed triplets and fragment-entities | 25.0%→12.5% (n=200/arm) · 58.7%→40.7% non-entities (n=150/arm), both ~4.5 SE | **high** |
| NuNER does NOT improve triplet correctness | 18.0%→20.0%, inside 1 SE at n=200 | **high** (a real null) |
| NuNER does NOT improve answers | full-gold judging 31–30 across 61 decisive verdicts | **high** (a real null) |
| Only ~20% of stored triplets are TRUE | n=200/arm, judged against each triplet's own source turn | **high** |
| ~25% of triplets are merely REVERSED | same run; a distinct, mechanically repairable class | **high** |
| `extraction_confidence` is inverted against truth | grounded 14–15% correct vs rejected 22–25%, **independently in both arms** | **high** |
| A4 grounded query expansion contributes nothing | two ablations identical on two types (0.664/0.664, 0.536/0.536) | **high** |
| The codex leg is net-harmful on its own probe type | disabling it wins 36–17, 53 decisive, two-tailed p≈0.013 | **medium-high** — one store, one probe type, one model, single run |
| 64–68% of entities carry exactly one edge | direct count, both arms | **high** |
| ~41–59% of those single-edge entities are not entities at all | n=150/arm | **high** |

### What is NOT established, and must not be inferred from the above

- **That codex is worthless in principle.** What is shown is that a graph at 20%
  triplet correctness costs more budget than it returns. The falsification test
  is stated and cheap: **repair direction (~25% of edges) and re-run the same
  ablation.**
- **That the other legs work.** `procedural` scores a constant 1.000 because its
  metric asks only whether any procedural fragment came back (TRAPS #37) — its
  contribution has **never been measured**. `batch_summary` sits at 0.303.
  `timeline` was found to depend entirely on codex. **A per-leg ablation was
  started the same day to answer this.**
- **That decay, reflection or the maintenance agent do anything.** None of them
  run during a seed: `decay_score < 1.0` is **0 rows** in this store. Every
  number here describes a store that has never aged.
- **Anything about the write path.** The density evaluator, the earned-lossless
  decision (**164 of 293 turns lossless, 129 summarised**), procedural
  extraction, the B2 retrieve/don't-retrieve gate and the context ledger were
  **not under test today**. The day's findings concern one read-path leg.

### The instrument record, which bounds all of it

**Seven measurement defects in one day**, none of which raised an exception
(TRAPS #41). Three interpretations were written and withdrawn — the answer
comparison alone reversed twice before its judge was shown more than a median
12.7% of the gold. ⇒ **Treat any number here that has not been reproduced by a
second, independent instrument as provisional.** The four claims marked *high*
above each have two: a deterministic count and a model judgement, or two
independent arms agreeing.

---

## 2026-08-20 — PER-LEG ABLATION: what each retrieval leg is actually worth

Arm B store, 444 probes per condition, `score_typed --ablate-leg <name>`,
deterministic (classifier + embedder + micro-NER only — **no generative model**,
so no temperature and no run-to-run variance). Baseline is the full-system arm B
run; each row disables ONE leg.

| leg disabled | `episodic_lookup` | `codex_multihop` | `summary_synthesis` | `temporal` |
|---|---|---|---|---|
| — (baseline) | 0.698 | 0.531 | 0.303 | 0.500 |
| `procedural` | **0.737** (+0.039) | 0.543 (+0.012) | 0.296 | **0.214 (−0.286)** |
| `batch_summary` | 0.698 (**0**) | 0.531 (**0**) | 0.303 (**0**) | 0.536 (+0.036) |
| `vector` | 0.608 (**−0.090**) | 0.404 (**−0.127**) | **0.046 (−0.257)** | 0.571 (+0.071) |
| `rrf` | **0.478 (−0.220)** | **0.349 (−0.182)** | 0.138 (**−0.165**) | 0.464 (−0.036) |
| `mera` (graph enumeration) | 0.698 (0) | 0.530 (−0.001) | 0.303 (0) | 0.500 (0) |

*(`procedural` scores 1.000 in every row but its own — the metric asks only
whether any procedural fragment returned, TRAPS #37. It is excluded from
comparison throughout.)*

### ⚑ WHAT WORKS IS THE HYBRID-RAG CORE; THE MEMORY-STRUCTURE LEGS DO NOT PAY

**`rrf` is the largest contributor in the system** (−0.220 / −0.182 / −0.165) and
**`vector` is second** (−0.257 on `summary_synthesis`). Semantic + lexical
retrieval fused by reciprocal rank is doing the work. The three legs that make
ICE *not* a RAG system — codex, procedural, batch summaries — are the three that
currently contribute nothing or less than nothing.

**This must not be read as "the design is wrong."** Each has a named, mechanical
defect and none has been repaired:

1. **`batch_summary` HAS NEVER BEEN IN A PROMPT.** Zero appearances in **1,925**
   `leg_budget_share` lines across three independent runs. Called directly the
   leg WORKS — it returns a real fragment (`score=0.234`, 367 tokens, correctly
   typed). **The cause is structural, not a bug or a missing weight:** a leg
   absent from `retrieval_leg_base_weights` defaults to **1.0** in RRF
   (`orchestrator.py:2438`, joint-highest), but RRF scores
   `weight / (k + rank)` **summed over every leg that found the fragment** — so a
   turn found by BOTH `bm25` (0.8) and `vector` (1.0) accumulates ~1.8/(k+r)
   while a summary, which no other leg can produce, gets 1.0/(k+0) once.
   ⇒ **A leg with no cross-leg partner cannot win RRF, however relevant its
   content.** Codex, procedural and timeline share the disadvantage; batch
   summary is the extreme case, at exactly zero. **This is a sharper statement of
   [G48](ROADMAP.md#g48) than "the budget favours episodic": leg-weight tuning
   alone cannot fix it — a partnerless leg needs a reserved slot or a fusion rule
   that does not reward agreement.**
2. **`codex` is net-harmful at 20% triplet correctness** (25% merely reversed).
   The falsification test — repair direction, re-run the same ablation — is
   unrun.
3. **`procedural` is fabricated by construction** (A12): `extract_procedural`
   asks ONE turn to reveal a RECURRING habit. It also **hurts** episodic
   retrieval (+0.039 when removed).

### ⚠ TWO KINDS OF ZERO, AND THEY MEAN OPPOSITE THINGS

`batch_summary` and `mera` both score 0.000 delta. They are not the same result
and must never be tabulated as one:

- **`batch_summary` PRODUCES and always LOSES.** Called directly it returns a
  real fragment; it reaches the prompt 0 times in 1,925 requests. That is a
  **structural defect** — a measured failure with a known mechanism.
- **`mera` (graph enumeration) NEVER TRIGGERS.** It is cue-gated — it fires only
  on an explicit "list all the X" prompt carrying a grounded tag/relation
  signal, and the 444-probe set contains no such prompt. That is **UNTESTED ON
  THIS CORPUS**, not a null. Recording it as "contributes nothing" would be a
  false negative about a feature that was never asked to run.

⇒ To measure enumeration at all, the probe set needs enumeration-shaped
questions. None of the five typed classes generates them.

⚠ **`mera` is also a stale NAME.** MERA as a subsystem was deleted by A4; the
flag survives only because it was re-homed onto the enumeration path
(`configurable_orchestrator.py:99` → `enable_enumeration`). See TRAPS #42.

### Two effects with unresolved mechanisms — do not report either as established

- **`procedural` OFF collapses `temporal` 0.500 → 0.214**, the largest single
  effect measured. It may be capability, or it may be provenance credit: G48's
  rule counts a fragment if the gold turn is among the turns it was DERIVED
  from, and **65 procedural rows carry `source_batch_ids` spanning 250 of 293
  turns**, with 5 procedural fragments returned on every probe. **The decisive
  test is unrun:** record the `source_type` of the fragment that earned the hit.
- **`vector` OFF IMPROVES `temporal` (+0.071).** Coherent mechanism: `temporal`
  scores recall PLUS the superseded turn not outranking the current one, and
  semantic similarity cannot distinguish a stale value from a fresh one — an old
  "my CGPA is X" embeds almost identically to the new one. Plausible, not proven.

⚠ **Scope.** Retrieval level only, one store, no generative model. It says what
reaches the prompt, never whether answers improved — and those two disagreed
repeatedly this session. **And it does not touch the WRITE path at all**: the
earned-lossless density decision (164 of 293 turns lossless, 129 summarised), the
B2 retrieve/don't-retrieve gate, decay, and the context ledger were not under
test. Every claim here concerns read-path legs.

---

## ⛔⛔ 2026-08-21 — EVERY RETRIEVAL NUMBER FROM 2026-08-20 WAS MEASURED OFF THE PRODUCTION PATH

**The harnesses pass `scope=None`; production passes a scope carrying
`conversation_id`. That single difference changes which legs run.**

`orchestrator.retrieve` derives its conversation filter from the SCOPE only:

```python
conv_id = None
if scope and "conversation_id" in scope:
    conv_id = scope["conversation_id"]
```

The `conversation_id` PARAMETER that `retrieve()` also receives is never used for
this. `score_typed.py` and `answer_probes.py` both call with `scope=None`, so
`conv_id` is None, and `_batch_summary_lookup`'s own-conversation branch — gated
behind `if conv_id:` — never runs. `src/services/retrieval_svc.py:152` passes
`scope=scope` with `conversation_id` populated.

**Measured side by side, same probe, same store, same orchestrator:**

| call | fragments returned |
|---|---|
| `scope=None` (both harnesses) | `{episodic: 11, codex: 1, procedural: 5}` |
| `scope={"conversation_id": …}` (production) | `{episodic: 6, **batch_summary: 2**, procedural: 2}` |

### What this retracts

- **"`batch_summary` never reaches the prompt — 0 of 1,925 budget lines."**
  FALSE as a statement about ICE. The leg works; the harness disabled it. All
  1,925 observations come from `scope=None` runs.
- **"A partnerless leg cannot win RRF."** That mechanism was inferred to explain
  a zero that had a different cause. Withdrawn — it may still be true, but
  nothing here is evidence for it.
- **`summary_synthesis` = 0.303** was measured with the summary leg switched
  off. It is not a measurement of summarisation.
- **The per-leg ablation's `batch_summary` row (0.000 delta)** compared "leg off"
  against "leg already off". It measured nothing.
- **⚠ AND IT REACHES FURTHER THAN batch_summary.** The whole fragment mix
  differs — codex 1 → 0, procedural 5 → 2, episodic 11 → 6. **Every retrieval
  measurement of 2026-08-20 — the per-leg ablation, the codex ablation, and both
  arms' typed scores — was taken on a configuration production does not use.**

### What SURVIVES

Comparisons where both sides shared the same defect remain internally fair:
- **arm A vs arm B** (both `scope=None`) — the A9b verdict stands.
- **the codex ablation's three conditions** (all `scope=None`) — the ordering
  between conditions stands; the ABSOLUTE claim "codex is net-harmful in ICE"
  does not, because production runs codex under a scope that changes what it
  returns.
- Everything not routed through the orchestrator: the codex truth judging (20%
  correct, 25% reversed), the entity-reality split, graph shape, gold
  consistency. Those read the store directly.

### The rule this breaks, verbatim from CLAUDE.md

> *"Is everything there? Did the harness call what the real path calls? A scorer
> skipping the budget setter measures something — just not ICE."*

Eighth instrument defect of the cycle (TRAPS #41), and the most expensive: it
did not corrupt one number, it corrupted a class of them, and it survived a
whole day of cross-checking because every harness shared it — so the harnesses
agreed with each other.

**Before ANY retrieval number is trusted again: give the harnesses the
production scope and re-run.** Until then the 2026-08-20 retrieval tables are
provisional and marked so.

---

## 2026-08-22 — the extractor fixes are a NULL on truth, and the reversals are generated

**⚑ THE HEADLINE IS A NULL, AND IT IS THE MOST USEFUL RESULT OF THE DAY.**

Six write-path defects were found and fixed (G51, G45, A8, G50, G57 ×2), all
verified to change the *mechanisms* they targeted. A full 293-turn re-seed on
identical inputs — same model (`qwen3:4b-instruct`), same NER tier
(`background`), same promotion flag, **only the code differs** — then judged by
the same judge (`deepseek-v4-flash`, n=200, seed 20260820) as arm B.

**Store-level mechanism changes, arm B → `ner-b-postfix` (rates, not counts):**

| | arm B | postfix |
|---|---|---|
| edges expired | **7.99%** | **1.93%** |
| negations stored as `negated=True` | **0.11%** | **6.04%** |
| relation `in` (copula rewritten as containment) | **7.70%** (the #2 relation) | **0.013%** (1 edge) |
| `bg_model_output_truncated` | 138 | 73 |
| relations canonicalised | 4,012 | 1,323 |

**Truth-judge outcome — nothing moved.** n=190 judged of 200 (10 unreturned):

| | arm B | postfix | z | |
|---|---|---|---|---|
| correct | 20.0% | 15.8% | −1.09 | noise |
| reversed | 25.0% | 27.9% | +0.65 | noise |
| wrong | 37.0% | 42.6% | +1.14 | noise |
| malformed | 12.5% | 8.9% | −1.14 | noise |

**Not one difference clears significance at n≈200.** Every mechanism fix
worked and the graph is no more TRUE than before.

**⚑ WHAT THE NULL RULES OUT, WHICH IS THE POINT.** The merge guard blocked
**1,611 of 4,012** real canonicalisation merges — including `is` → `in` ×942,
`can` → `cannot` ×18, `is_the_same_as` → `is_not_the_same_as` ×14 — every one
of them a direction or polarity change. **The reversal rate did not move.** So
reversals are **not** manufactured downstream by canonicalisation; they are
generated that way. That is a hypothesis eliminated by measurement rather than
by argument, and it redirects the work.

⇒ The extraction prompt had **no direction instruction at all**: nothing named
which argument goes in `subject`, all three examples were active SVO, and
`ALLOWED_RELATIONS` mixes voices inside a single category (`created` active
beside `founded_by`; `manufactured_by` passive-only). G59 adds the rule; the
A/B is running.

**`extraction_confidence` is inverted, and worse than recorded:**

| | grounded (0.9) | rejected (0.35) | gap |
|---|---|---|---|
| arm B | 15.0% correct | 25.0% | 10.0 pts backwards |
| postfix | **2.5%** correct | **18.1%** | **15.6 pts backwards** |

Grounded triplets are correct **1 time in 40**. The retrieval trust floor
admits ~100% of that tier and excludes 94% of the more accurate one. This is
not a weak signal to tune — it is anti-correlated, and it must stop being used
as a truth prior regardless of what any model comparison finds.

**⚠ AN UNATTRIBUTED 24% VOLUME DROP — do not read the counts.** The re-seed
extracted **8,208** triplets against arm B's **10,806** on identical turns
(50.0 vs 65.9 per turn), giving −24% entities and −28% edges. The cause is
NOT established. My merge guard compounds within a turn — `_known_rels` grows
as relations are accepted, so blocking one merge changes every later decision,
and a static replay predicted 2,401 surviving canonicalisations where only
1,323 occurred. But blocking merges should mean *less* dedup and therefore
*more* triplets, which is the opposite sign. **Reported as unexplained.** The
rate table above is normalised and unaffected; the absolute counts are not.

⇒ This is why the noise floor is being measured before any model sweep: if two
identical runs can differ by 24%, **A12's eight-model ranking — one run per
model — was partly noise**, on top of being scored by a circular metric
([TRAPS #45](TRAPS.md)) and settled by a single subagent read
([TRAPS #31b](TRAPS.md)).

**Artifacts:** `experiments/curation_files/judgements/codex_quality_ner-b-postfix.json`,
snapshot `ner-b-postfix`, `logs/reseed_ner-b-postfix.log`,
`logs/judge_codex_postfix.log`.

**What this does NOT show:** anything about retrieval or answers. This is
store-level only — the judge reads each stored triplet against its own source
turn. No retrieval ran, no answering model was involved.


---

## 2026-08-23 — ⛔ THE "extraction_confidence IS INVERTED" FINDING IS WITHDRAWN

**It was a small-sample artifact, and it was recorded as settled in three
places.** The claim — grounded-0.9 triplets are LESS often true than
rejected-0.35 ones — came from flat judge sampling that drew only 40 grounded
triplets. One correct in forty read as 2.5% and looked dramatic.

Re-measured with turn-stratified sampling (`--per-turn 3`, 124 distinct turns
per arm instead of 76), on TWO independent seeds of the same configuration:

| tier | `dir-true-run1` | `dir-true-run2` |
|---|---|---|
| grounded (0.9) | **22.3%** (n=94) | **12.2%** (n=115) |
| ungrounded (0.7) | 21.4% (n=14) | 23.1% (n=13) |
| rejected (0.35) | **15.0%** (n=260) | **15.0%** (n=240) |

**The two runs disagree on the DIRECTION.** Run 1 makes grounded look better,
run 2 makes it look worse, and `rejected` is identical at 15.0% both times.

⇒ **`extraction_confidence` carries no reliable signal about correctness — in
either direction.** Not inverted. Not working. Uninformative. The practical
advice is unchanged (do not use it as a truth prior) but the reason is
different, and the difference matters to anyone deciding what to do with the
field.

⚠ **What produced the error.** A 40-triplet subgroup was quoted as a finding
without an interval. At that size the 95% interval on a rate near 15% is about
±11 points, which spans every number in the table above. This is the same
failure the session was convened to fix, committed by the session fixing it.

### And the RUN-TO-RUN variance question is answered

Same configuration, two independent seeds, full turn coverage:

| | correct | interval |
|---|---|---|
| `dir-true-run1` | **17.1%** | ±6.6 |
| `dir-true-run2` | **14.4%** | ±6.2 |

**2.7 points apart, well inside either interval.** So the aggregate rate is
stable run to run; the wobble that made 20.4% and 10.0% look like different
results was SAMPLING, not the model's cross-process nondeterminism.

⇒ **No heavy bootstrap is needed.** One run per arm is adequate **provided
every run reports its interval and covers turns rather than triplets.** That
keeps the model sweep affordable.

**Current honest figure for graph correctness: 14–17%, ±6 points.** Not 20%,
not 11%, not 10% — one number, measured properly, for the first time.

---

## 2026-08-23 — ICE cannot reproduce itself, and three of the four causes are fixed

**Nobody had ever run the same seed twice and compared.** Every arm comparison,
ablation and model ranking assumed it. `scripts/z1/check_reproducible.sh` now
answers it in ~15 minutes and names the first divergent turn.

**Baseline (no fixes):** two identical 20-turn/conversation seeds — same
corpus, model, NER tier, config — diverged on **31 of 48 turns**, 2,108 edges
against 1,740 (**−17%**), starting at **turn 1**. **Not noise, and not
near-misses: the two runs held different subjects making different claims**, and
one run's were visibly worse. The triplets carry personal specifics, so they
live at **`[PRIVATE:repro-divergence-examples]`** in `docs/PRIVATE_CONTEXT.md`
(gitignored) — read them before concluding the divergence is harmless.

**Three causes found and fixed** (`f76b65c`):

| # | cause | effect of fixing it |
|---|---|---|
| 1 | the FIRST extraction call after Ollama loads a model differs — **633 chars cold vs 650 warm**, identical input, temperature 0 | edge gap −17% → **−2.9%** |
| 2 | `known_relations()` had **no `ORDER BY`**; Postgres row order shifts as the table grows, and `canonical_relation` takes an argmax over that list where real candidates sit thousandths apart (`has`/`have` 0.9469) | turns 1–19 reproduced **exactly**; divergence moved to turn 20 |
| 3 | three unordered reads in `get_or_create_entity` — alias lookup, the **many-to-one-by-design** merge_key tier, and the promotion scan | (see the caveat below) |

⚠ **Fix 3 did not help and may have hurt** — after it, divergence returned to
turn 1 and 31 of 48 turns. Ordering by `canonical_name` changed *which* entity
wins a merge group, which cascades differently. Recorded as applied-but-
unvalidated: the ordering is still correct in principle (an unordered `.first()`
over a many-row match is a defect regardless), but it is not what fixes
reproducibility.

### ⛔ THE FOURTH CAUSE IS NOT FIXABLE AT THIS LAYER

Minimal repro, 3 turns, 90 seconds: **9 raw model responses per pass, 6
identical, 3 different**, first divergence on call 1 with the model already
warm.

```
pass X: [{"object":"detroit","relation":"manufactured_by","subject":"ford"}]
pass Y: [{"object":"detroit","relation":"lives_in","subject":"ford"}, …]
```

Within ONE process, 12 alternating warm calls were byte-identical — which is
why an earlier test wrongly concluded the model was deterministic. **Across
processes it is not.** Temperature 0 fixes sampling, not logits: batch
composition and kernel selection differ per process, and two near-tied relation
words then resolve differently.

⇒ **Exact reproducibility is unreachable. The strategy changes from removing
variance to measuring it.**

### But the aggregate RATE is stable, which is what actually matters

Two independent seeds of one configuration, judged with full turn coverage:

| | correct | 95% interval |
|---|---|---|
| `dir-true-run1` | **17.1%** | ±6.6 (124 turns) |
| `dir-true-run2` | **14.4%** | ±6.2 (124 turns) |

**2.7 points apart, inside both intervals.** The model's cross-process
nondeterminism changes WHICH triplets exist without moving the rate much.

⇒ **No heavy bootstrap is needed.** One run per arm suffices **provided it
reports its interval and samples TURNS rather than triplets**. That keeps the
model sweep affordable, which was the open question.

**Artifacts:** `logs/reproducibility_check.log`, `logs/repro_after_*.log`,
`experiments/curation_files/fingerprints/`, judgements `*-perturn`.

**What this does NOT show:** anything about retrieval or answers. Store-level
only.

---

## 2026-08-23 — ⛔ THE DIRECTION RULE (G59) IS A NULL. "+9.4 pts" IS WITHDRAWN

> ## ⚠⚠ SUSPENDED THE SAME EVENING — DO NOT CITE THE NULL BELOW YET
>
> **The judge that produced every number in this entry cannot count reversals,
> and `reversed` is the exact label the direction rule targets.** Found hours
> later when the maintainer read a `wrong` verdict and recognised it as an
> inversion (`villainess --contains--> file 1`; the turn says File 1 contains
> the villainess). Three defects in the instrument, all measured:
>
> 1. **The source was truncated at 6,000 chars** — 40% of turns with a `wrong`
>    verdict are longer, **30% of all source text was never shown**, and 21
>    triplets were marked "not supported by the source" while the entity being
>    asked about sat past the cut. The identical cap had already been removed
>    from `judge_answers.py` and was never carried across.
> 2. **Batched calls silently dropped verdicts** — "include every number exactly
>    once" failed 6 times per arm.
> 3. **Reversals were labelled `wrong`** despite the rubric explicitly ordering
>    the opposite.
>
> Re-judged with one triplet per call, full turn, `muse-spark-1.2-contributor`
> (reasoning): **`reversed` is 46.1%, not 32%.** Nearly half the graph has the
> arrow backwards — the largest defect ICE has, and every prior measurement
> understated it.
>
> ⇒ The null may well survive — both arms ate the same defects, so it is
> symmetric — but **it was measured by an instrument blind to its own subject**
> and is not quotable until all four `dir-*` arms are re-judged.
>
> ⚠ Also do not substitute the CoE 35B-A3B numbers (`correct` 32–35%). That
> model is **systematically blind to direction**: on 50 sampled triplets it
> answered `correct` while its own written justification described the reverse
> (`structure --built--> creator` → *"the creator built the structure"*). It is
> a 3B-active MoE with no reasoning and is not a usable judge. See the
> 2026-08-23 judge-instrument entry below.

**The last intervention that looked like it moved correctness does not.**

G59 added rule 8 to the codex extraction prompt — an explicit instruction about
which argument goes in `subject`, plus the `_by` passive mirror case and a
read-back check. It was built because ~25–28% of stored triplets are REVERSED
(`india --lives_in--> maharashtra`) and blocking 1,611 direction-changing
canonicalisation merges had left that rate flat, which said reversals are
GENERATED rather than merged in — and the prompt had no direction instruction
at all while all three of its examples were active SVO.

Four stores, seeded 2026-08-22 with identical code and config, varying **only**
the `codex_extraction_direction_rule` flag; two seeds per arm. Judged
`deepseek-v4-flash`, seed `20260820`, `--per-turn 3` (full turn coverage),
blind to arm and to confidence tier.

| arm | rule | triplets | turns | correct | reversed |
|---|---|---|---|---|---|
| `dir-true-run1` | ON | 368 | 124 | 17.1% ±6.6 | 32.9% ±8.3 |
| `dir-true-run2` | ON | 368 | 124 | 14.4% ±6.2 | 32.3% ±8.2 |
| **treatment pooled** | ON | 736 | 248 | **15.8% ±4.5** | **32.6% ±5.8** |
| `dir-false-run1` | OFF | 365 | 124 | 16.7% ±6.6 | 31.5% ±8.2 |
| `dir-false-run2` | OFF | 365 | 124 | 14.2% ±6.2 | 33.7% ±8.3 |
| **control pooled** | OFF | 730 | 248 | **15.5% ±4.5** | **32.6% ±5.8** |

**Effect on correctness: +0.28 points, 95% CI [−6.1, +6.7], z = 0.09.**
**Effect on `reversed` — the label the rule was built to move: +0.01 points,
z = 0.001.** The rule changed the reversal rate by essentially nothing.

Intervals use `report_power`'s own formula (`se = sqrt(p(1−p)/n_turns)`, each
turn one effective observation) so this is the method the arms were reported
with, not a second one. **Smallest detectable effect at this design: ±6.4 pts.**
A real effect smaller than that would not be visible here — but +9.4 was, and
it is not there.

### Where "+9.4 pts" came from — sampling, on an unchanged store

`dir-false-run1` judged two ways, same store, same judge, same seed:

| sampler | triplets | turns | correct |
|---|---|---|---|
| flat `--n 200` | 191 | ~76 | **11.0%** |
| `--per-turn 3` | 365 | **124** | **16.7%** |

**A 5.7-point swing with nothing changed but which turns were sampled.** That
gap is the whole of the claimed effect. ⇒ [TRAPS #46](TRAPS.md) again: a figure
from one sampler compared against a figure from another.

### What this means, and what it does not

Two independent interventions on the extractor prompt — the six write-path
mechanism fixes (2026-08-22) and now the direction rule — **each verifiably
changed the mechanism and neither moved truth.** That is no longer a
disappointment; it is a result about location. Prompt-level instruction is not
where the 14–17% ceiling lives.

⇒ **The Z1 §2 item-2 small-model sweep loses its premise.** It was queued on the
theory that A12's eight models all failed identically *because* they ran on the
broken prompt. The prompt is now fixed in two separate ways and correctness did
not move, so "re-run the sweep on the fixed prompt" no longer predicts a
different outcome. Re-scope it before spending ~2h + judging.

**What this does NOT show:** nothing about retrieval, answers, or the other
labels — `wrong` (37.8%/39.7% control) is the largest bucket and is untouched by
this test. It does not show the rule is *harmful*; it shows the effect is
indistinguishable from zero at ±6.4 pts. It does not license deleting the flag
— that is a user decision, not an implication of this measurement.

**Run losses:** four judge turns failed on provider 5xx (run1 turns 58, 108;
run2 turns 8, 20), costing 6 triplets per arm — 1.6% of turns, symmetric across
arms, immaterial to the rate.

**Artifacts:** `experiments/curation_files/judgements/codex_quality_dir-false-run{1,2}-perturn.json`,
`logs/judge_dir-false-run{1,2}-perturn.log`,
`scripts/oneoff/g59_compare.py`.

---

## 2026-08-24 — ⚑ NuExtract3 vs ICE's extractor: +60 POINTS, AND ZERO REVERSALS

**The first intervention in this project that has moved graph correctness.**

20 random `lossless` turns (600–6,000 chars, seed `ab-nuner-20260824`) drawn from
the `dir-false-run1` store. Both extractors ran on the **same turns** with the
**same NuNER-confirmed entity list**. ICE side calls `extract_triplets()` — the
real production function, not a reimplementation. Flags: direction rule ON,
entity-shape rule OFF, open vocabulary ON, `max_tokens` 1200, NER tier
`background`.

Truth labels are the **maintainer's own, written blind** — the extractor was
hidden, facts from both were shuffled and paired by turn. This is the only human
ground truth the project has, and it outperformed every model judge tested.

| label | ICE `qwen3:4b-instruct` | `NuExtract3-Q8_0` |
|---|---:|---:|
| **correct** | **10%** | **70%** |
| **reversed** | **40%** | **0%** |
| wrong | 40% | 10% |
| vacuous | 10% | — |
| malformed | — | 20% |

**Δ correct = +60 pts, 95% CI [+26, +94]** (n=10 per side).
**Δ reversed = −40 pts. NuExtract3 emitted no reversal at all.**

For scale, every prior attempt on this number: six write-path mechanism fixes
(null) · the direction rule G59 (null) · eight background models 4B→26B (all
failed identically) · a binary direction-verification pass (57% against a 50%
coin flip). This is the first non-null.

### Structural counts over the same 20 turns (no judge involved)

| | ICE | NuExtract3 |
|---|---:|---:|
| facts | 842 (42/turn) | 224 (11/turn) |
| grounded by NuNER | 14.6% | **27.2%** |
| unusable entity names | 130 (15%) | **8 (3.6%)** |
| distinct relations | 381 | **118** |
| singleton relations | **64.8%** | 71.2% |
| sec/turn | 17.5 | **10.3** |
| turns failed | 0 | 1 |

### What this does NOT show

- **n=10 per side.** The effect clears zero; the *magnitude* does not. Read it
  as "large", never as "+60 points".
- **Pre-write-path, both sides.** No canonicalisation, merge keys, dedup or
  conflict resolution ran. ICE emitted the identical wrong fact twice
  (`person --is_centerpiece--> building`), which the write path would have
  merged. ⇒ **do not cross-quote these against the store's ~20%**; the store
  benefits from cleanup these numbers do not.
- **Nothing about answers.** Whether truer facts change what a user reads is
  [G66](ROADMAP.md#g66), still unmeasured.
- **Nothing about NuExtract3 in production.** It has no grounding of its own, no
  canonicalisation, and it emitted `nobody`/`no one`/`no body` as three subjects
  on one turn — three unconnected nodes. Its 20% malformed rate is real.

### The immediate follow-up

`codex_extraction_entity_shape_rule` (prompt rule 7) targets NuExtract3's one
measured weakness verbatim — *"a subject or object must be a NOUN PHRASE NAMING
A THING, never a clause"* — against the clause-subject and clause-relation
cases in `PRIVATE_CONTEXT.md` `[PRIVATE:g63-malformed-examples]`. It is
**built, OFF by default, and has
never been measured.** Cheapest available next win.

**Artifacts:** `experiments/curation_files/extractor_ab/head_to_head.json`
(1,066 facts), `BLIND_SHEET.md`, `BLIND_KEY.md`,
`logs/head_to_head_nuner.log`, `scripts/oneoff/extractor_head_to_head.py`,
`scripts/oneoff/build_extractor_blind_sheet.py`.

### 2026-08-24 (same day, later) — IT IS THE MODEL. The format alone does not transfer.

The entry above changed **two variables at once** — model *and* extraction path —
and I presented it as a model result. It was not cleanly one. The maintainer
caught it. Two follow-up runs on the **same 20 turns** fill the matrix:

| model | path | result |
|---|---|---|
| `qwen3:4b-instruct` | ICE's production path (9 rules, chunking, entity list, 1200 tok) | 10% correct · 40% reversed · 842 facts |
| `qwen3:4b-instruct` | NuExtract3's template, no rules, no entity list, whole turn | ⛔ **unusable** — 14/20 parsed, **43 facts total**, subjects and relations are clauses |
| `NuExtract3-Q8_0` | ICE's production path | ⛔ garbage — reversals and nonsense (`affordable education --offers--> europe`; more in `PRIVATE_CONTEXT.md` `[PRIVATE:g63-malformed-examples]`) |
| `NuExtract3-Q8_0` | its own template + entity list | ✅ **70% correct · 0% reversed** |

**Each model is usable ONLY in its own format, and neither survives the other's.**

qwen given the bare template stops extracting and starts writing analysis:
`the user's deep-seated doubt about their own suffering --is rooted in--> a fear
of not being allowed to exist`. Clause subject, clause relation, unusable as a
node.

⇒ **The +60 points is attributable to the MODEL, not to removing ICE's
machinery.** The hypothesis that ICE's guards were the problem was tested
directly and is **false**: strip them from qwen and it gets dramatically worse.

⇒ **⚑ THE REFRAME THAT MATTERS: ICE's extraction machinery is a workaround for
the wrong model.** The nine-rule prompt, the examples, the entity whitelist —
all of it compensates for a generalist that was never built for extraction.
NuExtract3 does not need the *shaping* because it is trained for the task. The
*checking* machinery keeps its value regardless — grounding, the entity-name
gate and canonicalisation, because NuExtract3's one measured weakness (20%
malformed) is exactly what those catch.

**What this does NOT show:** NuExtract3 without the entity list was never run —
that cell of the matrix is empty by decision, not oversight. And nothing here
touches whether any of it changes an ANSWER ([G66](ROADMAP.md#g66)).

**Artifacts:** `experiments/curation_files/extractor_ab/qwen_template.json`,
`logs/qwen_template_test.log`.

### 2026-08-24 — ⛔ THE RELATION VOCABULARY IS WHAT DESTROYS TRUTH. Isolated.

Two blind rounds by the maintainer, same protocol (arm hidden, facts shuffled,
paired by turn, full source inline), drawn from the 60-turn G63 sweep.

**Round A — three-way, 30 facts:**

| arm | correct | reversed | wrong |
|---|---:|---:|---:|
| `ice_baseline` | 20% | 20% | 40% |
| **`nu_ref`** (bare template + entity list) | **50%** | **0%** | 20% |
| `nu_combined` (+ vocabulary + canon rule + chunking) | 20% | 20% | 60% |

**Round B — each guard ISOLATED, 29 facts:**

| arm | correct | reversed | vs `nu_ref` pooled (60%) |
|---|---:|---:|---|
| **vocabulary only** | **22%** | 11% | **−38 pts, 95% CI [−72, −3] — CLEARS ZERO** |
| canonicalisation rule only | **80%** | 0% | +20, CI [−13, +53] — no drop |
| chunking only | **80%** | 0% | +20, CI [−13, +53] — no drop |

⇒ **The relation vocabulary is the cause. Canonicalisation and chunking are
innocent.** `nu_combined` (20%) ≈ vocabulary alone (22%), because the vocabulary
dominates the damage.

**The mechanism, visible in the labels:** given a list, the model reaches for a
listed word when no listed word fits.

```
MIT/Stanford/CMU --works_at--> Google India        wrong
MIT/Stanford/CMU --works_at--> OpenAI              wrong
University of Melbourne --employs--> IBM           reversed
authors --cites--> authors                         vacuous
AI/ML paper --writes--> AI/ML paper                vacuous
```

The last two glue the SAME entity to both ends of a dictionary verb. This is
[G45](ROADMAP.md#g45)'s 67.8%-out-of-vocabulary finding showing up as *wrong
facts* rather than as dropped ones.

### ⚑ Pooled headline, two independent rounds

| arm | round 1 | round 2 | pooled (n=20/side) |
|---|---:|---:|---:|
| ICE `qwen3:4b` | 10% | 20% | **15%** [−1, 31] |
| **NuExtract3 bare** | 70% | 50% | **60%** [39, 81] |

**Δ +45 pts, 95% CI [+18, +72] — clears zero.**
**Reversed: 0 of 20 for NuExtract3, 6 of 20 for ICE.**

### ⚠ What this does NOT show

- **The winning combination was never run.** Best config is bare template +
  entity list + canonicalisation rule + chunking + 3000 tokens — **no
  vocabulary**. `nu_combined` included the vocabulary, so that config is
  untested *as a combination*; its parts each tested at 80% and 80%.
- **n is 9–10 per arm.** Intervals are ±25–27 pts. The vocabulary drop clears
  zero; the canon/chunk "improvements" do not and must not be quoted as gains.
- ⚠ **A verdict was retracted getting here.** The vocabulary was first called a
  WIN on its own target metric (in-vocab 50.9% → 75.2%). **It hit its target and
  made the output false.** Hitting the metric you aimed at is not improving the
  thing. A concentration test run to check the jamming hypothesis found nothing
  (19.5% vs 18.2%) — because it assumed jamming concentrates on ONE word, while
  the real pattern spreads across many dictionary words. Wrong test, not
  exonerating evidence.
- Nothing here touches ANSWERS ([G66](ROADMAP.md#g66)).

**Artifacts:** `experiments/curation_files/extractor_ab/` — `g63_sweep.json`,
`THREEWAY_SHEET.md`/`_KEY.md`, `ISOLATE_SHEET.md`/`_KEY.md`.

### 2026-08-24 — Relation-merge safety, measured on the REAL vocabulary

The 0.90 canonicalisation threshold was calibrated on **30 hand-built pairs**
([FEATURE_INVENTORY](FEATURE_INVENTORY.md), moved 0.82 → 0.90). Re-measured
against the **700 distinct relations the 60-turn G63 sweep actually produced**
(`ice_baseline` + `nu_ref` + `nu_chunked`), encoded with the live embedder.

| | |
|---|---|
| pairs at or above 0.90 | **76** |
| blocked by `_is_inverse_pair` | **62 (82%)** |
| allowed to merge | **14** |
| of those, unsafe | **3** |

⇒ **Measured wrong-merge rate: 3 of 76 above-threshold pairs (~4%).**

**The 11 safe merges are inflection/spelling variants** — `attracts`/`attract`
(0.9699), `has`/`have` (0.9523), `participates_in`/`participated_in` (0.9350),
`makes`/`made` (0.9098). Exactly what canonicalisation exists to collapse.

**The 3 unsafe ones, all at the bottom of the band:**

| sim | pair | why it is not a merge |
|---|---|---|
| 0.9118 | `poststudy_work_visa` / `duration_of_post_study_work_visa` | "has a visa" vs "how long it lasts" |
| 0.9053 | `prioritises` / `can_prioritize` | **modal** — does vs can |
| 0.9043 | `has_good_job_opportunities` / `has_higher_job_prospects` | absolute vs comparative |

⚠ **Raising the threshold does not fix it.** All three sit in 0.904–0.912, and
so do legitimate merges (`did`/`does` 0.9174, `makes`/`made` 0.9098,
`compare`/`compares` 0.9089). Moving to 0.92 would block 3 bad merges and 5
good ones.

⇒ **The gap is structural, not numeric — and it is the same shape as a rule that
already exists.** `_is_inverse_pair` handles `can`/`cannot` deterministically
*because similarity cannot see polarity* (measured there: 0.9134).
`prioritises`/`can_prioritize` is the same class — a **modal changing the
claim** — and is not covered. Quantifier/comparative pairs
(`good`/`higher`) are a second uncovered class.

**What this does NOT show:** only pairs above 0.90 were examined, so nothing is
said about relations that SHOULD merge and score below it (the false-negative
side). And `_is_inverse_pair`'s own comment stands — *"a hand list cannot
enumerate an open vocabulary"* — so the 82% block rate is a property of this
corpus's relations, not a guarantee.

**Artifact:** computed from `experiments/curation_files/extractor_ab/g63_sweep.json`.

---

## 2026-08-26 — ⚑ THE SUMMARY TRUST GATE SELECTS *FOR* FABRICATION, and the background-model bake-off

**Run:** `scripts/z1/bg_model_bakeoff.py` (11 candidate models × 9 background
jobs) then `scripts/z1/judge_summaries.py` (faithfulness).
**Corpus:** `data/simulation/simulation_full.jsonl`, 30 dense turns sampled
deterministically (seed 20260826), median 3,572 chars. Store-backed jobs ran
against `dir-false-run1`.
**Artifacts:** `experiments/curation_files/bakeoff/` — `bakeoff_*.json`,
`judge_calibration_20260826T091214Z.json`,
`summary_verdicts_20260826T093810Z.json`. ⚠ gitignored.

### The headline, and it is not the model choice

`summary_coverage` is the gate deciding whether a stored summary **replaces the
raw turn** in the assembled prompt (`inject_raw`, threshold 0.7). Graded by a
judge that passed its own controls first — planted fabrications caught **15/16**,
verbatim copies of the source called faithful **16/16**:

| verdict | n | mean coverage | clears the 0.7 gate |
|---|---|---|---|
| faithful | 29 | 0.803 | 23/29 = 79% |
| **fabricated** | 13 | **0.914** | **13/13 = 100%** |

**Every invented summary cleared the gate; a fifth of the honest ones did not.**
Of everything the gate admits in place of the raw turn, **36% contains
invention.** The direction holds *inside* every model tested — fabricated
summaries out-score faithful ones on coverage: `qwen3:4b-instruct` 0.901 vs
0.729 · `gemma4:e4b` 0.891 vs 0.791 · `ministral-3:8b` 0.933 vs 0.912 — and
across models the fabrication rate tracks coverage monotonically (0.859→43%,
0.814→29%, 0.768→21%).

**Mechanism:** `_summary_llm_call` instructs *"every one of these MUST appear
verbatim"*; a model that cannot ground a must-term invents context to carry it,
and coverage scores it for having done so. The instruction manufactures the
defect the metric rewards — the same prompt/metric coupling as
[TRAPS #45](TRAPS.md), one layer down.

### Model results — 5 of 11 disqualified on deterministic evidence

Disqualified: `nemotron-mini:4b` (coverage 0.160, 59% of slicer output invented,
fold collapse), `granite4:tiny-h` (0.174, no prose on 24/30),
`granite4:micro` and `mistral-nemo` (no `Abstract:` line on 29/30 and 26/30),
`lfm2.5:8b` (prose at **95% of source length** — copying, not summarising — and
reconciler 0/9).

Finalists, weighted by how often each job actually fires
(`settings.maintenance_intervals` + `runtime.py:JOBS`): the turn summary and
procedural extraction run on **every turn**; doc-kind and the raw slicer fire
only if the user ingests documents; the reconciler fired **0 of 106** in
production (G62); the maintenance agent has never run (G67).

| model | cov | no-Abstract | procedural | fabricated | VRAM beside NuExtract3 |
|---|---|---|---|---|---|
| `gemma4:e4b` | 0.768 | 1/30 | 0.750 | **21%** | 14.8 G |
| `qwen3:4b-instruct` | 0.814 | **0/30** | **0.750** | 29% | **7.7 G** |
| `ministral-3:8b` | **0.859** | 2/30 | 0.625 | **43%** | 11.2 G |

⚠ **`ministral-3:8b` had the best coverage and the worst faithfulness** — a
direct consequence of the defect above, and a warning against reading the
coverage column as quality.

### What this does NOT show

- **n=14 per model for faithfulness.** 21% vs 29% is **not resolvable**;
  separating them at 95% confidence needs ~400 per arm. Only the gate finding
  and the disqualifications are robust at this size.
- **One judge**, `deepseek-v4-flash`, which missed 1 of 16 planted fabrications
  ⇒ the true fabrication rate is **at least** these numbers, not at most.
- **Synthetic corruption is a floor.** A spliced sentence is more obvious than a
  subtly wrong paraphrase; the judge's real-world sensitivity is likely lower.
- **Nothing here tests whether removing the must-preserve instruction helps.**
  That is the experiment the mechanism implies and it has not been run.
- The three store-backed jobs ran on 180 turns of `dir-false-run1`; `procedural`
  and `batch_summary` required clearing their own markers first, because both
  are idempotent and had already run.

## 2026-09-14 — v3 source-rendered graph and cold restoration

Validation: `uv run python tests/support/disposable_database.py -m pytest
 tests/smoke tests/test_codex_claims.py tests/test_retrieval_write_boundary.py
 tests/test_graph_retention.py tests/test_source_lifecycle.py -q --tb=short`:
283 passed. `uv run python tests/support/disposable_database.py
 tests/test_timescope.py`:61 passed. Disposable databases removed; synthetic
fixtures only. These exercise source-attributed graph lines, filtered cached-note
replacement, warm/cold hash checks, privacy/scope/deletion, original/NULL embedding
restoration without an encoder, and unknown timestamp provenance.

Initial temporal run58/61: one obsolete cached-payload anchor assertion and two
real restore failures from inserting NULL into required timestamp provenance.
Updated anchor lookup to rendered entity identity; fixed provenance to unknown.
No answer-quality, multilingual generalization or vector-baseline claim.

## 2026-09-19 — v3 uniform two-source conflict repair

One bounded set of12 synthetic cases, actual deployed `gemma4:e4b` via the
production background client/reconciler. Explicit replacement, negation and
move/style correction4/4; coexistence/proposal/denial/conditional/historical
controls8/8. Script `experiments/v3_repair/qualify_reconciliation.py`, artifacts
`results/reconciliation_two_sources.json` and `results/reconciliation_database.json`.
The second run uses a disposable database and the actual handle_triplet writer,
linked authoritative source claims and real model decisions:12/12 expected state
transitions. Not a population accuracy estimate, multilingual qualification,
full extractor benchmark or end-to-end answer gain. First database attempt10/12:
two pronoun-only subject fixtures were correctly rejected before reconciliation;
replaced with explicit synthetic entity names and reran, rather than weakening
the writer's existing entity rule. Original direct-model cases used pronouns;
this changes fixture reference resolution, not the intended correction/coexistence.

Mechanical coverage:310 smoke/source/conflict/claim/retention/lifecycle pytest
checks, plus45 standalone maintenance checks, disposable DBs. Controls include
older/same-time imports, different speakers/conversations, edited sources,
unknown clocks, full source input, all-candidate rollback after reject_new,
manual keep-edge choices and maintenance source-gate enforcement. Decision stubs
in these tests validate mechanics, not semantic model quality. Legacy standalone
write-path coverage recorded separately after updating unqualified-negation
expectations. No migration or historical graph rewrite.
Standalone `tests/test_codex_write_path.py` final32/32; run directly through the
disposable wrapper. An attempted pytest collection of this standalone script
exited early and is not included in the310 pytest count. Final suite commands
excluded it and ran it separately.

## 2026-09-19 — v3 turn summary source-support consumer

`experiments/v3_repair/qualify_summary_support.py`:12 synthetic complete dialogue
source/summary controls using canonical authoritative role quoting and the actual
pinned DeBERTa verifier at unchanged threshold0.95. Six supported summaries pass;
six reversed decisions/speaker swaps/negation flips/wrong quantities/quoted-denial
adoptions/conditional commitments cannot replace raw. Actual shared selector also
passes12/12. Artifact `experiments/v3_repair/results/summary_support.json` records
sources, verdict scores, hashes/model identity. No threshold sweep, corpus upload,
completeness estimate or long-source generalization claim.

288 smoke/SQL tests passed via disposable_database with tests/smoke,
test_representation_reads.py, test_representation_support.py, test_codex_claims.py,
and test_source_lifecycle.py.61 standalone temporal checks passed separately.
Writer controls execute post-flight with controlled summary/verifier responses,
then actual lexical SQL, chat assembly and MCP recent readers; they establish
wiring, not model quality. Stale-role/source/model, independent abstract support
and migration roundtrip covered. Initial failures were outdated eligibility
fixtures, a wrong test method name, and ORM fixture cleanup; final runs passed.
Working migration f3c8d5e02b19 applied from checked e2b7c4d91a08 baseline and column
verified. No legacy marker replay/backfill.


## 2026-09-20 — v3 independent-note source support

Script `scripts/oneoff/v3_independent_note_controls.py`, artifact
`experiments/v3_repair/independent_notes/controls.json`:8 synthetic source/note
pairs through actual `_source_note` and pinned DeBERTa verifier, threshold0.95,
float32. Four supported notes accepted; four altered claims rejected, with exact
original-source preservation. Cases cover negation, conditions, speaker swap and
late correction; no personal corpus, no threshold fitting, no answering model.
This is a bounded implementation control, not a quality-rate estimate or proof
that long sources compress. Generated candidates are controlled, not live LLM
outputs. Selected model/revision unchanged.467 smoke/SQL/settings checks and28
standalone conversation/slot checks passed; selections overlap prior runs.

Longer-input candidate: unchanged `qualify_nli.py --attribution`, model
`tasksource/ModernBERT-base-nli` revisionde4ab7e77845098b7fab7f6ab9d370ddff27b19c,
artifact `experiments/v3_repair/results/nli_modernbert_candidate.json`. Same30
controls, float32, no truncation, no threshold fit. At0.95:28/30, one false
admission (Hindi negation,0.99388) and one supported informal paraphrase withheld
(0.51189). Actual config2048 positions, not the family's advertised8192. Peak
allocated630525440bytes;0.87s after load. Candidate cached, **not promoted**;
this failure does not resolve or cancel long-source verification work.

Valid-manifest privacy control also verifies that a private turn in a public
conversation prevents cross-conversation overview retrieval while own context
remains accessible. This is separate from source-staleness rejection.


## 2026-09-21 — v3 summary-scope repair and long-input NLI candidate

Summary reader:478 smoke/SQL/settings checks passed, including the actual
retrieve→SQL path, closed empty scopes, explicit source batches, cluster exclusions,
active/search conversation identity separation, exact source credit, and orphan
batch withholding. The first broader run330passed/1failed caught the configurable
ablation wrapper signature drift; forwarding fixed before the final run. This is
instrument compatibility upkeep, not a redesigned experiment or benchmark run.

BGE NLI candidate `MoritzLaurer/bge-m3-zeroshot-v2.0`, revision
`9abf1c8aaeb82a2447809c20753ed0b106b76652`: unchanged30 controls, float32,
threshold0.95, artifact `experiments/v3_repair/results/nli_bge_candidate.json`.
29/30: all17 unsupported rejected,12/13 supported admitted; informal positive
entailment0.90026. Binary labels do not distinguish contradiction from neutrality.

Long-input script `scripts/oneoff/v3_long_support_controls.py`, artifact
`experiments/v3_repair/results/nli_bge_long_candidate.json`:24 synthetic pairs,
complete706–4577-token sources with unrelated middle material, four semantic
families (late correction, condition denial, speaker attribution, Hindi negation),
three lengths, supported/unsupported twins. No source truncation or threshold
fitting. All12 unsupported rejected but only1/12 supported admitted at0.95
(13/24 total decisions). Peak allocated2.317GiB. This would usually retain raw
instead of delivering useful compression. **Not promoted**: longer context alone
has not solved source-grounded compression. Production DeBERTa unchanged. Controls
are synthetic and are not natural-corpus or answer-quality estimates.

## 2026-09-24 — v3 Codex source-scope reader control

`tests/test_codex_source_scope.py` runs on a disposable PostgreSQL database.
One edge is first attributed to conversation A and independently observed in
conversation B; B is tested as both warm and cold storage. B-only graph and
enumeration reads render B's linked quote and credit B's batch, while A-only
reads credit A. Exclusion, private B, and a historical read before B's recorded
time withhold B. The focused suite passed 2/2 and the disposable smoke suite
passed 335/335; the combined source-scope/deletion suite passed 7/7. These are
source visibility and wiring controls, not a natural
conversation graph-recall or answer-quality result. The working pre-v3 graph
was not replayed or repaired by this reader change.

## 2026-09-25 — v3 development source-to-prompt trace (pre-containment baseline)

`scripts/z1/trace_v3_memory.py` on a disposable PostgreSQL database, source
`data/labeled/v2/icedev_stitched_dialogue.jsonl` rows 2885–2924 (20 consecutive
user/assistant pairs), output `logs/v3-memory-trace-20.json` and run log under
gitignored `logs/`. The source is personal; neither output nor dialogue text is
committed. This was run from `main` with local repair edits uncommitted,
`BACKGROUND_MODEL_NAME=gemma4:e4b`, classifier
`models/classifier/ice_classifier_v4_schema2.pt`, NuExtract3 Q8 extractor,
pinned DeBERTa source verifier and pinned Qwen3 0.6B reranker at the configured
defaults. The trace uses the production-parity preflight, actual hybrid
retrieval and prompt assembler, then imports the *recorded* assistant reply and
runs postflight. Each answer enters state only after its prompt. It does not
run periodic maintenance or generate/judge answers, so it is a development
diagnostic, not full ICE end-to-end or a v3 answer-quality score.

All 20 pairs completed. Across the 20 selected contexts: 560 attributed Codex
sentence excerpts, four graph-fact fragments and 54 episodic fragments; median
assembled prompt 5,873 tokens, maximum 8,829. Of the selected sentence excerpts,
236 were exact-text duplicates of selected episodic fragments, spending 14,600
claim-fragment tokens. This checks final selected text, not just candidate hits.
The Codex direct-claim path activates even with zero graph entity matches, but
these counts do not establish relevance, truth, answer use or improvement over
vector retrieval. The trace motivated exact same-source containment at budget
admission.

Same-window replay after containment: `logs/v3-memory-trace-20-dedup.json`,
same source rows/configuration and 20/20 completed. The two runs produced the
same new-edge/new-claim counts at every step and the same source questions;
the system clock in the prompt differed. Selected claim fragments fell
560→242 and episodic fragments rose 54→87; graph fragments were four→five.
Exact-text claim/episodic overlap fell 236→one (14,600→51 duplicate claim
tokens). Total selected evidence fell 64,918→62,065 tokens across all 20
prompts; total assembled prompt 114,519→111,584. This is a 2.6% aggregate
prompt-token reduction, with a much larger composition change because freed
space admitted other episodic sources. It does not prove those replacements are
relevant or improve answers. Both reports are private, ignored artifacts; no
held-out answerer or judge ran for these counts.

Paired development answer diagnostic:
`scripts/oneoff/v3_trace_answer_compare.py`, private artifact
`logs/v3-memory-answer-pairs.json`. Turns 2, 4, 13 and 20 of that same replay
were submitted before/after to OpenCode Go `gpt-5.6-luna` through its Responses
endpoint, with the system clock normalized and all non-evidence messages checked
identical within each pair. Maximum output was 1,200 tokens; there was one
completion per arm and no blind judge. One pair gave a more qualified distinction
of recency signals after containment, one after answer gave internally
inconsistent interval arithmetic, one command answer was equivalent in both,
and the script-producing pair exhausted the output cap in both arms. Hence no
paired answer-quality score or causal improvement claim is made. The artifact
contains private answers and stays ignored; this is not LME oracle or LSREP.

## 2026-09-25 — v3 three-arm source-to-answer development probe and B2 style check

The same 20-pair disposable source replay was run through
`scripts/z1/trace_v3_memory.py --probes` with three source-verified questions
whose source turns preceded the final prompt. Private input, prompt and answer
artifacts stay under ignored `logs/`: `v3-memory-probes.json`,
`v3-memory-probe-3arm.json`, `v3-memory-probe-answers-6luna.json`, and the
follow-up `v3-memory-b2-diagnostic.json`. Each recorded assistant reply entered
memory only after that turn's preflight; probe arms read the same final store
with read-time strengthening disabled. The arms were full hybrid retrieval,
graph-and-sentence-Codex disabled, and vector-only episodic retrieval. They
shared classification, scope, recent history, prompt assembly and context
budget. This trace did **not** run periodic maintenance or generate the 20
historical replies, so it is neither full ICE end-to-end nor a population test.

One historical-action question had `b2_retrieve=False` (`p_ltm=.2261`,
`p_need_mem=.3613`), so every arm selected zero evidence despite the answer
being in an earlier user source and absent from recent history. The other two
retrieved their supporting source in every arm. Full selected 14 and 13
fragments respectively, versus 8 and 10 without Codex; the evidence ceilings
were ~5,000 local-count tokens. `gpt-6-luna`, pinned through the OpenCode Go
Responses profile `opencode-luna6`, received the three arms for each question
with the system clock normalized and all non-evidence messages asserted equal.
One completion per arm, 768 maximum output tokens, no blind judge. All nine
answers contained the expected short value. For the no-retrieval question,
the value was common world knowledge and two replies explicitly disclaimed
verification of what happened in the conversation: that is **not memory
success**. The two source-backed questions were correct in all six arms, so
this probe establishes no Codex or hybrid-over-vector answer advantage.
Provider `input_tokens` and ICE's local prompt-token estimate use different
meters; no cross-meter cost delta is claimed.

On the same replayed store, the historical question and five meaning-preserving
paraphrases produced four retrieve and two no-retrieve decisions. The
referential-word bump fired on the four passing variants and neither miss;
three self-contained/general control questions stayed no-retrieve. A separate
read-only B2 candidate scoring pass used the existing 256-positive/655-negative
calibration corpus (`scripts/classifier/pipeline/tune_b2.py` classifier outputs,
then pure `decide_memory_retrieval` at the script's 2–4-turn operating points).
Shipped defaults: TP236, FP127, specificity .806. Replacing the referential
bump with `ltm_prior_bias +0.8` admitted all six style variants and kept the
three same-store controls out, but changed that larger set to TP241, FP153,
specificity .766. A +0.6 replacement gave TP240, FP138 and still missed one
variant. These calibration rows do **not** represent long-context traffic;
they are a negative control against a cost-free global-bias claim. Neither
candidate was promoted. No production B2 setting changed.

## 2026-09-25 — v3 maintenance-backed note usability diagnostic

The preceding 20-pair replay omitted periodic maintenance, so its answer
probe could not speak to rolling or batch-summary reads. The same recorded
source window was replayed into a new disposable database with each recorded
assistant reply stored only after that turn's preflight and postflight. Then
the production rolling and batch-summary jobs ran before the same three
source-specific questions. Private prompts and source text remain only in
ignored `logs/v3-memory-maintenance-probe.json` and its run log.

Maintenance reported one rolling root and two indexed notes, with zero batch
summaries. Both rolling notes were exact original-source fallback groups (13
and seven turns): complete-pair NLI exceeded its 512-token bound and returned
unknown. Six `conversation_note_no_fit` warnings followed. The 650-token own
note allowance admitted neither group, so zero of three full-arm prompts
included an own-conversation note. The four prepared arms (full, Codex-off,
vector-only and summary-off) had no summary-content difference. This is a
source-to-prompt result, **not** an answer-model comparison; no provider calls
were made on these four-arm prompts. It shows the safe write fallback was
unusable at the read boundary on this conversation, not that NLI or the
retriever produced an incorrect claim. A production-code repair now splits an
unsupported group into complete original-turn source parts and retains the
full originals. In a same-window rerun, the rolling writer created 20 indexed
source-turn notes. The full prompts selected three, two and two notes on the
three questions, respectively, versus none with the summary-off arm. For the
historical-action question, B2 still declined retrieval and both arms selected
zero retrieval fragments; the full arm nevertheless supplied the exact earlier
source through its own note. Its local prompt count rose 2,851→3,352 tokens.
The other two full prompts rose 6,745→7,391 and 6,722→7,374 relative to
summary-off, while retaining their retrieved fragments. This checks actual
prompt composition and source presence, not answer use.

Six pinned `gpt-6-luna` development calls compared full with summary-off on
those same three questions (`logs/v3-memory-maintenance-split-answers.json`,
ignored). One completion per arm, 768 maximum output tokens, no blind judge.
Both arms gave the expected short values for all three questions. On the
historical-action question, the summary-off reply said it could not see the
earlier command and offered the usual command; the full reply gave the
recorded command directly. This is one source-grounding improvement, not a
three-question accuracy gain or an estimate of population effect. On the two
other questions, answers were effectively equivalent. The provider's input
token counts differ from ICE's local meter; within-provider costs rose with
the note as expected. The no-Codex/vector arms were prepared but not sent to
the answerer in this follow-up. Batch summarization created no batch summary
on this source window, so this result speaks to rolling notes only.

## 2026-09-25 — v3 background NuNER model-word boundary

The 20-pair maintenance replay warned 11 times that the installed GLiNER
processor truncated inputs above its 384-model-word `config.max_len`; one
piece counted 622 model words despite ICE's 250-whitespace-word pre-chunk.
The `words_splitter` in the installed model's processor is also what
`predict_entities` uses, so the background caller now further windows coarse
pieces at that model boundary with overlap and exact character offsets.
Missing bounds produce a warning and micro-NER fallback rather than an
unchecked background call. Neither model, label set nor threshold changed.

Three synthetic caller controls passed, including punctuation-heavy long
text with a late entity and a missing-bound fallback. With actual cached
`numind/NuNER_Zero` on CUDA, 444-whitespace-word synthetic prose produced
zero truncation warnings and the tail city was detected. The same first three
recorded source pairs previously produced two truncation warnings; in a fresh
three-pair disposable preflight/postflight trace they produced zero, with zero
background failures and all three pairs complete. Reports and source text
stay in ignored `logs/v3-memory-ner-boundary-3*`. This demonstrates input
coverage and operational parity on that span, not better graph truth or
answer quality. A larger run is unnecessary for the bounded truncation claim.

## 2026-09-25 — v3 G51 containment recovery NO-GO

Question: can the v3 Codex maintenance pass recover a missing, source-backed
category relation between names that share words, without inventing edges?
All texts here are authored public controls, not the maintainer's corpus.
The local writer prototype was **off by default** and was removed before
commit; no production writer was enabled. It located a current user-attributed
`CodexClaim`, passed a bounded pair to the pinned NuExtract3-Q8_0 specialist,
checked its relation against the pinned DeBERTa source-support NLI at 0.95,
and used the existing Codex edge/claim transaction. Six disposable SQL/model
controls passed after the unsafe candidate was removed, including current
source, idempotency, rejected relation, real model link and scoped retrieval.

The mechanically successful source, “Emotional validation is a form of
validation,” was **already extracted by ordinary Codex** as
`emotional validation --is_a_form_of--> validation`; it cannot demonstrate
incremental recovery. In a true ordinary-extraction miss, “I use emotional
validation as my preferred kind of validation,” the ordinary extractor made
only `I --use--> emotional validation` and the pair-specialist proposed `is`.
NLI scored `emotional validation is validation` at 0.949, below the existing
0.95 floor, so the prototype left the edge absent. A fixed `is_a_kind_of`
candidate scored 0.998 and was briefly tried in the disposable writer. The
matched negative “I track emotional validation in the model, and validation
matters to me” scored 0.991 for that candidate and **wrote a false edge**;
the candidate was removed and the negative SQL control passed. Five other
source controls (direct, definition, hypothetical, denial, former relation)
helped diagnose the issue but did not substitute for the matched negative.

For a single local typed-choice shadow, `laya==0.3.20` was installed with
`--no-deps` under `/tmp/ice-laya-shadow`, so ICE's dependency lock was not
changed. The `convaiinnovations/laya-typed-decisions` checkpoint ran on CUDA
with `source_sentence`, subject, candidate relation and object as state and
four choices: asserted, not stated, denied, hypothetical. It selected
`asserted` on the three supported sources and also on the unrelated,
hypothetical and former-relation negatives; `denied` was correct on the direct
denial. The loader warned that a saved choice calibration temperature was
outside its valid range and clamped it; probabilities are unqualified. No
threshold or production adapter is justified by this seven-case probe. Model
card accuracy is for four other workflows, not ICE source-explicit support.

No cloud answer calls were made for G51. The successful positive graph read
was redundant with ordinary extraction and a source sentence claim, so there
is no supported answer-per-token delta to report. The v3 decision is to keep
G51 open but skip it until an explicit-source judge passes opposing pairs and
a fresh conversation shows incremental answer value beyond current readers.

## 2026-09-25 — v3 G28/B2 style and self-containedness starter

`scripts/classifier/pipeline/style_variants.py` is an eval-only authored
instrument run through `tests/support/disposable_database.py` with a fresh
five-turn synthetic conversation. Two source facts (an invented GPU command and
port) occur before three recent filler turns, so the live classifier's
last-three-turn prefix cannot already answer the historical questions. The
script calls `PyTorchClassifier.classify(prompt, conversation_id=...)`, the
current timescope detector and `decide_memory_retrieval` for every style
variant. This is the production decision logic with a disposable store; it
does not run the downstream retriever or answerer. The frozen operating point
is five turns and about 73 locally estimated history tokens, so length
pressure is neutral. The 24 authored rows are four meaning groups (historical
GPU command, historical indexer port, general GPU command and a current
message that itself states the indexer port), each in six punctuation, order,
casual and typo forms. They were not trained on or used to tune a knob.

Shipped v3 checkpoint `ice_classifier_v4_schema2.pt` plus default B2:
historical GPU 5/6 correct with one decision flip; historical port 6/6;
general GPU 6/6; self-contained port **0/6**. Overall 17/24, one of four
groups flips. The self-contained prompt has its answer in the current message
yet `p_ltm` stayed 0.812–0.905 and B2 retrieved in every form. The original
source-specific command miss from the recorded 20-pair trace remains a
separate, private case. This starter identifies a semantic boundary problem;
it is too small and authored to estimate the population false-retrieval rate.

The isolated local `convaiinnovations/laya-typed-decisions` shadow read each
latest prompt with a two-way criterion “older unseen memory required” versus
“current message or general knowledge suffices.” It classified all 12
historical prompts as needing memory, but gave 4/6 false-memory calls to the
general GPU group and 6/6 to the self-contained port group: **14/24 correct**.
The checkpoint's invalid-temperature warning still applies to displayed
probabilities. This input/model is not qualified as a replacement. The next
design step is to separate in-prompt answerability from historical-reference
need and qualify it on independent positive/negative controls, not add a flat
B2 bias or promote Laya from this shadow.

A single unpromoted head-row candidate was trained after freezing the 24
evaluation rows. The scratch trainer `/tmp/ice_g28_candidate.py` used fixed
seed 2801, 120 authored development rows from 12 domains unrelated to GPU
commands/indexer ports (four earlier-fact, four self-contained-answer, two
general forms per domain), a three-turn recent context, the live Qwen
embedding/template, and 1,800 sampled original labeled training rows per epoch
for 12 epochs. It froze the encoder, classifier trunk and other output labels;
only the `Needs_Memory` row of the context head received gradients, with 0.25
squared drift regularization. The candidate `/tmp/ice-g28-candidate.pt` is not
a live or versioned artifact. Original validation Needs_Memory BCE improved
0.25766→0.23206, while the same disposable production-path held-out probe
fell from 17/24 to **14/24**: historical GPU 5/6→2/6 and self-contained port
remained 0/6. The candidate failed the first qualification, so no broader
calibration run or answer test was justified. Live v3 weights and gate are
unchanged. This is a concrete case where a better old-label score does not
imply a better source-need decision.


## 2026-09-27 — v3 source-need specialization NO-GO

All candidates were development-only shadows under ignored `logs/g28_candidate/`;
no live classifier, gate, lockfile or runtime integration changed. The prior
pooled-head prototype used 448 authored training rows /112 domain-separated
dev /112 holdout with baseline-logit rehearsal. Its first recent-source fixture
incorrectly contained four exchanges instead of production's three; those
artifacts were invalidated. The corrected holdout improved 49/112→93/112, but
the actual 24-row classify→timescope→B2 starter scored 18/24 while historical
recall fell 11/12→6/12. That candidate was not promoted.

Pinned `gpt-6-luna` (`opencode-luna6`) generated 64 invented source/question/answer
seeds in four families: actions, preferences/relations, temporal changes and
plans/reasons/constraints. Seed-grouped splits were 48 train /8 dev /8 holdout;
all forms of a seed stayed together. The source-location transformations made
the same question depend on an unseen source or have its answer in the prompt
or three visible recent exchanges. A later field audit found three non-temporal
`current_distractor` values were old values, incorrectly labeled memory-needed
when presented as current for a current-value question. The binary candidate
trained on nine such bad rows: its authored 78/78 and starter 16/24 are not
clean semantic qualification. The first partial three-way run was interrupted
and invalidated; revised old-value distractors use only reviewed temporal seeds.

The corrected three-way run separates `visible_evidence`, `general_knowledge`
and `older_memory`. It adds matched general controls and source-first, source-last,
Given and casual supplied evidence. Generated general variants are same-class
controls, not a strict meaning-preserving invariance benchmark. Original public
training-data rehearsal retained 256 negatives with a partial visible/general
label and 91 memory positives after full-input filtering. Counts: **1,391 train
/174 dev /174 holdout**. Base is `convaiinnovations/laya-typed-decisions` revision
`1a793eb568e6718f15941d08f85432581df534e3`, isolated package 0.3.20, ModernBERT-large
421M. Complete serialized input must fit 1,024 tokens; no silent truncation.
Four epochs of weighted supervised CE (not upstream RLCD) used encoder LR
2.5e-5, head LR1e-4, AdamW, bf16, microbatch4/accumulation4 and gradient/head
checkpointing. Best dev-CE epoch2; temperature **1.4713**, fitted only on authored
dev, does not establish general probability calibration. Peak allocated training
VRAM **7.78 GiB**, not whole-stack footprint. Trainer, data, reports and weights
remain ignored and unpromoted.

Authored holdout: **174/174**. The unchanged disposable production decision
probe: **21/24**, versus live v3 **17/24**; historical GPU6/6, historical port6/6,
general GPU4/6, supplied port5/6. Wrong older-memory probabilities were **.837**
for a casual general command query, **.998** for the terse general query, and
**.979** for an inverted prompt that supplied the port itself. The predeclared
all-24 starter gate failed. Larger 256-positive/655-negative regression calibration
and downstream answer quality were **not run**. Neither threshold adjustment
nor authored aggregate accuracy qualifies this candidate. The next repair work
is independent source/evidence and diverse general supervision, preserving
conversation splits and keeping final LME oracle/semi-LSREP inputs untouched.

## 2026-09-27 — v3 source-qualified Laya and native source refinement

The next Laya shadow used the same pinned typed-decisions base/package and four
weighted supervised-CE epochs, not RLCD. Complete input limit1024, encoder
LR2.5e-5/head1e-4, bf16, microbatch4/accumulation4, seed280927. Counts:
2565train/390dev/306holdout. Best dev-CE epoch1, dev-only temperature1.0093946,
305/306 grouped holdout,7.7876GiB peak training allocation,283.33s training.
The actual corrected classifier→timescope→B2 starter gave20/24: historical
12/12, general6/6, supplied2/6. Four supplied-answer false retrievals included
probabilities.994/1.0/1.0/.462 (the last lifted by existing B2 nudges).
No promotion, runtime dependency or live checkpoint change followed.

Data qualification added118 reviewed LoCoMo QA/source blocks, split60/36/22 by
whole conversation after126 teacher acceptances and8 further manual exclusions.
Official revision `3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376`; JSON SHA256
`79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`.
These generated dialogues are not human-chat observations. CC BY-NC4.0 adapted
data/weights remain ignored research artifacts, not a LoCoMo benchmark.
Public rehearsal excluded369 reused-v1 rows without traceable parent
conversations; fresh sources exclude original validation/test conversations.
An independent128 public panel and later64 disjoint inputs were frozen before
teacher/model calls. The latter had only13 fresh originally positive rows,
not the proposed16;13+51 was frozen before results. Teacher labels are not
unquestioned gold, and substring answers do not validate event-date/tense claims.

The starter instrument itself now stores six original turns across two
authoritative sittings with a neutral bridge. The real recent reader must
exclude both historical answers. Live17/24 still reproduces. The old five-turn
fixture only established absence from the classifier prefix and did not prove
absence from the answerer's larger recent view.

Existing local `gemma4:e4b` source-plan prototypes used four decisions with a
short required-information field and exact quote membership. An initial
independent198 panel gave165/198, then179/198 and195/198 after prompt revisions;
these later figures are DEVELOPMENT results. Controlled prefix/B2149/198 gave
49 gains/3 regressions against the last prototype. The same targeted58 rows
gave e4b55/58 versus12b51/58; larger model was not promoted. A fresh64 source
panel gave53/63 determinate decisions, including partial-source errors and
invalid/completion failures. Therefore no wholesale B2 replacement is qualified.
[Primary source-sufficiency research](https://research.google/blog/deeper-insights-into-retrieval-augmented-generation-the-role-of-sufficient-context/)
motivated separating answering evidence from related topics; its scores do
not transfer to ICE.

Native integration implements a narrower recall floor: current-message binary
proof may suppress an existing positive; negative rescue first reads the full
fitted baseline and then needs a quote in final surviving retrieved evidence.
No enum becomes a fabricated probability. Native Ollama owns num_ctx32768,
num_predict256, think:false and keep_alive:0; conservative complete-input caps
reject overlength instead of cutting evidence. Ordinary short cold calls were
about3–3.5s, not a qualified whole-pipeline latency or cost saving. Fitting
standing slots/bookmarks/notes/constraints remain present. Admission precedes
episodic retention/cold restoration; graph truth is not strengthened by reading.

Actual native eight-control disposable trace passed8/8 before the final binary
positive-proof task; three cases forced baseline decisions to isolate recall
preservation. Fixed8192 answer window and real scoped retrieval/budget/reranker/
final preparation were used, not extraction or maintenance. Four paired
`gpt-6-luna`/OpenCode Go answers recovered the invented old GPU command
447→711 prompt tokens; the supplied-port pair stayed correct at716→452.
These are local-tokenizer prompt counts, not provider usage equivalence or
population answer quality. An earlier six-case compatible prototype trace
included a misnamed passing terse case; the formal command question was the
real miss. Its slot fixture initially lacked required updated_by; only that
control was rerun after fixing the fixture.

The native four-choice full-context starter passed22/24; a current-only
four-choice view passed18/24 by calling every supplied fact general_knowledge.
Overlapping source categories caused suppression to fail. A separate binary
complete-current-evidence task with three unrelated examples then passed24/24
through actual shared preparation, zero group flips. This is DEVELOPMENT
qualification after inspecting the failures, not independent heldout accuracy.
Focused parser/preparation/actual-chat-handler tests passed25/25 with controlled
verdicts; full disposable smoke passed366/366. These tests qualify wiring and
preservation, not model semantics. The native panel finished113 controls: binary current proof22/22 supplied,
22/22 missing and6/6 current-versus-old; the negative task got general34/36,
visible18/19 and older2/8. These are policy change masks against reviewed teacher
labels, not universal four-way accuracy: unknown preserves a negative and is
not credited as a correct semantic class. Fallbacks: six unsupported quotes,
three incomplete outputs and two genuinely ambiguous outputs. Reused inputs
are development qualification after prior prototype inspection.

A subsequent paired source-admission panel used22 original source blocks and
22 same-speaker other-event blocks. Decoys were manually inspected for missing
requested material, not validated solely by gold-string absence. Native quote
admission accepted21/22 supported sources but also two of22 unrelated sources:
an inspiring planned collaboration became a cause for earlier work, and one
speaker's positive description became a shared agreement. A supplied recording
date plus an explicit yesterday relation was conservatively missed. Thus the
negative-rescue setting remains OFF and its semantic defect remains open.
Current-source proof alone passed50/50 easy controls and the actual shared
development starter passed23/24, versus baseline17/24, with all six supplied
forms fixed and the old historical command miss retained. Before committing
activation, the same22 manually reviewed unrelated blocks were supplied in the
current user message:7/22 falsely suppressed an existing positive, including
question-as-evidence quotes. Both switches therefore remain OFF. A provisional
default activation was reversed uncommitted;23/24 is not shipped behaviour. The full-rescue
24/24 starter is an unpromoted development arm, not current default behaviour. Artifacts, exact inputs, responses and
cloud usage remain under ignored `logs/g28_candidate/`; final oracle and
semi-LSREP questions have not been used.


Classifier source authority was a separate genuine consumer bypass: its prefix
reader preferred summary_text directly, without current support eligibility.
It now calls choose_representation before existing prefix budgets; no fresh NLI
at classification. Five disposable SQL→classify→render→encoder tests use a
controlled head/encoder across supported,contradicted,unknown,stale,legacy states.
Four additional actual loaded classifier/current pinned NLI controls captured
the encoded template and passed4/4 (supported,contradicted,stale,legacy). This
qualifies source authority, not label accuracy. Full disposable smoke passed
372/372 and focused caller controls31/31 before the uncommitted switch reversal;
final default-OFF regression also passed372/372 before commit. No source or paper corpus
was regenerated and no final campaign has started.


Answer-claim/source development qualification: a complete declarative claim plus
exact source quote and unchanged full-source DeBERTa NLI rejected22/22 manually
reviewed same-speaker unrelated excerpts, accepted18/22 intended positives and
3/3 synthetic supplied facts, and rejected2/2 missing-source controls. The four
positive misses were inspected rather than treated as unexplained model noise:
one answer added unnecessary chronology; two involved explicit relative timing
or group attribution; a purported October hobby onset was not actually asserted
by the complete source ("recently" plus an October recording date is insufficient).
The latter label is corrected as an unsupported date qualifier in subsequent
DEVELOPMENT qualification; the original report is retained. A generic command
control's supplied personal fact was correctly entailed: source sufficiency is
not the same target as private-memory intent and must not independently authorize
public-task rescue. Minimal claims for the digestive issue and shared goal
scored>.998 entailment; explicit relative-date resolution scored.897 and remains
unknown at the unchanged.95 threshold. No runtime claim integration/default
activation at this checkpoint.

[QAFactEval](https://aclanthology.org/2022.naacl-main.187/) and
[Q²](https://aclanthology.org/2021.emnlp-main.619/) support combining question/answer
consistency with entailment rather than treating either signal as complete.
This motivates the bounded answer-claim qualification; their reported gains
are not ICE measurements.


Minimal-answer prompt DEVELOPMENT revision did not qualify:17/21 audited
supported cases admitted;1/22 unrelated source and the unsupported onset-month
case falsely admitted. In the latter, the generated claim dropped October
entirely, so NLI correctly entailed a weaker claim which did not establish the
question's requested timing. Complete question coverage is an independent
requirement, not a property guaranteed by entailment. One output also altered
its quote with an added escaped quote character and was structurally rejected.
Both original and revised reports remain ignored, and both runtime switches OFF.

The native local model reports a thinking capability through /api/show; an
isolated candidate uses the ORIGINAL answer-claim prompt with thinking=True
and2048 total output tokens, retaining stop/complete-output checks, unchanged
source NLI and corrected audited targets. This checks the semantic reasoning
task separately from the deliberately non-thinking background generators.
Completion, input/output counts and nonempty thinking-channel status are
recorded; no global background/client or production model policy has changed.
[Gemma thinking documentation](https://ai.google.dev/gemma/docs/capabilities/thinking)
permits this mode but does not establish that it improves ICE.


Final shared-preparation regression after fixture cleanup and two additional
prior-preservation/exposure controls passed374/374. Disabled refinement makes
no source-model call, preserves the baseline positive and standing blocks;
evicted positive candidates receive no retention/cold-restoration credit.
Actual-route fixtures delete their own turns/conversation even on failure.
Local concern commits: e65dd9f classifier support consumer,09e7a1b shared
preparation/exposure with BOTH candidate switches OFF,8c333f0 source-boundary
and final-stage instruments. No push and no whole G28 completion claimed.


Reasoning-mode source-claim DEVELOPMENT panel completed50/50 with stop finish
and nonempty thinking channels. Audited supported sources20/21 admitted,
three supplied controls3/3, sourced public fact1/1, missing2/2 rejected and
unsupported onset-month1/1 rejected. Explicit relative-date resolution stayed
unknown(.897 entailment), at unchanged.95 threshold. Against the retained
opposing labels,20/22 were rejected: a future-collaboration claim was entailed
but did not establish inspiration for recent music; the other broad agreement
question could permit a different source-grounded collaboration answer. The
latter is ambiguous gold, not a clean binary opposing control. Retain the
original report/count, exclude it from later clean coverage scoring; the earlier
manual-inspection statement was too strong. Gold-string absence never proves
no valid answer, including after manual review.

The next bounded DEVELOPMENT check compares a source-blind question+claim
coverage decision with existing source entailment, separately. It receives no
source and assumes the claim true: preserve subjects/events/relationships,
requested time/status and all requested parts. Generic pinned Laya typed
choices and local E4B reasoning are compared on26 reasoned/NLI-admitted
candidates plus12 authored qualifier controls; one ambiguous agreement is
unscored. This is38 total/37 scorable controls, no fresh independent accuracy
claim, new training or live integration. Both source switches remain OFF.


Separate source-blind coverage DEVELOPMENT check completed: generic Laya24/37
scorable, with one false complete verdict on an omitted explicit date;
local E4B reasoning35/37, with one false complete on a future collaboration
instead of inspiration for recent music and one false rejection requiring an
unrequested specific person's name. Unknown on a good claim is a failed
coverage classification, not an accuracy credit. These checks do not qualify
a live coverage guard, and no new weights/dependency are promoted.

A five-pair unchanged-NLI diagnostic instead bound the hypothesis to the exact
question: recent-music inspiration entailed.99896 on its correct source but
.00371 on the future-collaboration source; explicit October hobby onset.06330
versus the previously accepted weaker recent-hobby claim.999. An explicit
healing-knee qualifier scored.03810: the three-turn source describes PT and
exercising "it" without independently identifying that body part. Original
teacher/manual qualification also missed this antecedent gap. Its weaker
watercolor claim is supported but cannot ground every question qualifier.
Thus subsequent development must retain uncertain full-source labels rather
than treating all teacher-approved blocks as exact-question positives.

[QA2D](https://arxiv.org/abs/1809.02922) transforms question/answer pairs into
declaratives; [Can NLI Models Verify QA Systems' Predictions?](https://aclanthology.org/2021.findings-emnlp.324/)
studies this use of NLI for QA verification. A question-first declarative frame
can bind the requested event/time before source reading; source filling may
supply only the answer slot. This is the next bounded candidate, not yet
production integration or evidence of broad ICE improvement.


Question-first prototype with a fixed value slot passed12/13 policy-admission
controls after removing an instrument-only rejection of informational frame
reasons. Raw responses now persist before validation; the initial abort did not
retain its response and is an instrument mistake. Cached valid frames and the
two completed news-source calls were reused, not silently replaced. Its semantic
failure retained date/event but dropped the requested ANSWER CATEGORY: the
digestive-issue question became "Sam experienced {{answer}} lately", so phone
frustration filled the slot and was genuinely entailed. The positive also filled
a vague health scare rather than the explicit named condition; binary admission
alone concealed wrong answer-value quality. Next typed-attribute frames retain
the category outside the slot and fill only its most-specific explicit source
value. Separate ignored native13-control candidate running; no activation.


Typed-attribute question-first DEVELOPMENT controls again passed12/13; value
quality now correctly returned the named digestive condition and rejected phone
frustration, but the unsupported October onset was admitted. The full hypothesis
DID retain October: unchanged DeBERTa gave.99827 to the attribute/relative-clause
form versus.06330 to the equivalent direct event assertion. This is verifier
form sensitivity, not a reason to lower the threshold or delete date metadata.
A paired-hypothesis candidate now freezes both a typed-attribute and direct
assertion from the question, fills one common value from the complete source,
and requires both unchanged.95 judgments. Both pairs are batched; the second
form adds no generative call. Native same13 development controls are running;
no live integration or independent accuracy claim. Global summary/graph source
policy has not changed from this QA-specific finding.


Paired-question-hypothesis native DEVELOPMENT panel completed13/13 admission
controls with complete outputs, correct specific digestive answer and all three
supplied-port forms. The missing-month native filler returned null, so its
control alone does not demonstrate that the second NLI form changes admission.
The separately retained wrong photography fill is injected only for an isolated
landed-signal diagnostic; the candidate itself never receives gold answers.
These are development controls after inspected failures, not independent source
accuracy, source-gate default activation or final chat-path qualification.

**Actual combined-current boundary and disabled integration, 2026-09-27.**
The paired-form landed-signal diagnostic rejected the retained false onset
fill: typed form.99894 versus direct.11366; requiring both changed admission.
However, native `source_proof.py` over the COMPLETE joined source+question
passed only10/13 reused developmental admission controls. The question's date
and body-part presuppositions contaminated the full NLI premise, admitting both
unsupported qualifiers. A supplied-port variant also generated malformed
frames. Actual calls own32768 context,2048 output, temperature0, thinking ON,
keep_alive0, no input clipping; model pin unchanged. Every original response
is preserved under ignored `logs/g28_candidate/joined-source-proof-native.jsonl`.
Artifact/report: `joined-source-proof-qualification.json`. This supersedes the
scope of the earlier detached-source13/13; neither is heldout accuracy.

An isolated unchanged-output NLI comparison added exact-quote premises. It
rejected both unsupported qualifiers but also three true named-speaker/date
claims after dropping their context. Native revised intact-citation/grammatical
instructions passed11/13 (`evidence-local-source-proof-qualification.json`):
all opposing/missing controls rejected, dated sharing and one supplied-port
variant retained B2. Reusing these saved native frame/fill outputs through the
actual production proof with original prefix through citation end also passed
11/13 (`cited-prefix-proof-qualification.json`), not a qualified promotion. No
additional generation, lowered threshold or training data changed that arm.
The FULL original remains independently bound-checked/scored; cited leading
context is an evidence alternative, never clipping a long input to pass NLI.
The classifier and original evidence remain unchanged; misses preserve B2.

Shared final preparation and actual-route controlled tests now call the new
factual proof only on final complete original episodic turns for rescue;
derived/partial/evicted fragments cannot self-verify or receive exposure.
Current-only reads the complete latest request. Old quote-only binary/native
and post-search quote paths are superseded. Both flags remain OFF. Controlled
checks:41/41 focused disposable tests after cited-context integration; the prior
full attributed-span version388/388 disposable smoke. Final full-prefix and
real24-style shared-path qualification are pending, not credited here.

This failure is consistent with published distinctions between entailment and
projecting presuppositions; it is an inference explaining a measured ICE v3
failure, not an imported gain. Primary references:
[IMPPRES](https://aclanthology.org/2020.acl-main.768/),
[presupposition verification for QA](https://arxiv.org/abs/2101.00391),
[Q² source-answer verification](https://aclanthology.org/2021.emnlp-main.619/).
No final LME oracle/semi-LSREP, answer-generation repeat, runtime model promotion,
dependency change, personal corpus regeneration or push occurred.

**Final shared-path starter completed, same candidate settings.** Actual v3
classifier→B2→full preparation→retrieval/reranker→proof→budget path at controlled
8192 window, explicit source gate/rescue ON only in the disposable instrument,
retention writes OFF:22/24, two of four style groups still flip. Historical
command5/6, historical port6/6, public command6/6, supplied port5/6. Original
prior-only starter17/24 and prior quote-only23/24/full-rescue24/24 are different
arms, not current defaults. Artifact `cited-prefix-final-style.log`; no answer
generation or extraction/maintenance, so22/24 is retrieval-decision quality,
not supported-answer quality. Final full default-OFF regression389/389 in
18.44s (`cited-prefix-final-smoke.log`);41 focused actual-route/preparation/proof
checks also pass. No branch activated. Next isolate source-intent reasoning
using the ORIGINAL63 full-panel native requests, with only thinking/output
changed in the ignored instrument; do not fit another lexical bump.

**Source-intent reasoning-only candidate not promoted.** The same ORIGINAL63
complete source-intent requests, original instructions/schema, native caller
with only thinking ON/output2048 in the ignored probe completed63 responses.
Binary search-decision agreement: general32/36, supplied15/19, old-source5/8,
total52/63. Original non-thinking/256:34/36,18/19,2/8 =54/63. Improved missed-source
recall cost five additional needless searches, three recovered old requests;
no net qualification or runtime change. This binary result does NOT measure
four-way label accuracy (general versus visible can differ without a search).
Artifacts `reasoned-source-need-qualification.json`, native requests/responses
`reasoned-source-need-native.jsonl`; same reused development panel, no clean
holdout claim. Do not promote reasoning everywhere or abandon memory-need
repair: contextual-material utility is different from a single factual proof.

**Frozen question/repacking mechanics.** Sources now share one request-local
immutable interpretation; a different request cannot reuse it. Two attempted
sources need three native calls rather than four. After a complete original
proves the factual answer, only it is repacked and credited, with actual final
fit/eviction rechecked. Standing context survives.44 focused disposable tests
pass, including real route and a rejected unrelated source followed by a
supported source; no real model/corpus answer-quality gain claimed from them.
Final full disposable smoke392/392 in16.80s (shared-question-proof-smoke.log). Both defaults remain OFF.

**Missed-command diagnostic instrument correction.** A copied legacy narrowed
trace failed to explicitly enable rescue; it made ZERO native calls and tested
the default baseline twice. It also reused the ignored old
`narrow-source-gate-framing-trace.json` path, overwriting that aggregate summary;
old raw/native responses and its log survive, but the aggregate is marked
UNUSABLE and not reconstructed from another arm. Misconfigured trace saved
separately. Corrected instrument explicitly enables both flags and uses new
`frozen-missed-*` paths; actual private command still withheld. Captured native
output shows why: source intent correctly selects older memory and filling
finds the exact original command, but the QUESTION frames append an unrequested
`list` after the answer slot. NLI correctly rejects that malformed proposition
(.01015/.00783). Shared framing made one question call plus six fills rather
than six question calls; no speed/answer win is credited from the failed task.
Next ignored positive-grammatical-example frame candidate reuses complete17
controls (all six supplied styles and actual scoped command), with same source
binding/NLI policy; no new label, threshold or runtime prompt change.

**Fluent frame candidate rejected.** Positive grammatical examples, native
original bound/scorer,17 inspected development controls:13/17. Three positives
(dated sharing and two supplied styles) failed; an absent-source private-command
question received NULL frames, falsely treating missing facts as unframeability.
Artifact `fluent-frame-proof-qualification.json` plus full native responses.
No runtime prompt edit or new generative answer. Stop iterating this prompt
into production. The installed `gemma4:12b` (native thinking capability confirmed
with `/api/show`) tested ONLY question framing on the three diagnosed
failures, with original runtime prompt, E4B filling and unchanged NLI/bounds.
All3 ended unknown from incomplete native responses:0/3 correct admissions,
no promotion. Artifacts larger-frame-proof-qualification.json and native/log
companions remain ignored. The probe had already finished when the user's
VRAM concern arrived; no process remained to interrupt. Subsequent APIps was
empty and nvidia-smi showed no compute process,71MiB used of24463MiB total.
This is an idle/unloaded check, not whole-stack peak or real-time fit evidence.

## 2026-09-27 — v3 best-current source refinement activation

The user explicitly requests the strongest complete version already measured
be implemented, rather than reverting to the morning baseline or continuing
an open-ended model/prompt search. Selected the E4B question-first paired
full-source/cited-leading-context mechanism: actual final-preparation
development22/24 versus original17/24, not the earlier apparent24/24 quote-only
arm invalidated by false suppression. Both feature defaults nowTrue. Existing
B2 is the uncertainty fallback; provisional negative search admits only its
proven original after final repacking/eviction. No model, checkpoint or
dependency added. E4B native calls keep keep_alive=0. Source-intent reasoning,
Laya and larger framing candidates remain unpromoted.

Request-time proof uses the same pinned float32 DeBERTa onCPU so proof does
not temporarily load another GPU verifier. replay_final_proof_cpu.py reused
the exact13 saved native frame/fill sequences through actual production
proof/NLI:13/13 admission decisions match the previousGPU-scored replay,
semantic correctness remains11/13. No new LLM generation or threshold change.
Artifacts final-proof-cpu-replay.json/.log remain ignored. Default-enabled
actual-handler/focused controls44/44 passed; full disposable smoke392/392
in16.39s, five existing warnings. These counts overlap and establish mechanics
and backend continuity, not population accuracy or better answers per token.

Two starter style misses remain, and older-command framing, contextual-source
utility, long-source limits and extra native inference latency are declared
limitations. The source-gate candidate search is concluded under the user's
best-current decision; the whole invariance item is not marked done. Next use
existingG4/G32 for residency gaps already present, not another model candidate:
NuNER release helper is already inventoried as uncalled; general drain release
does not release NuExtract; clustering'sCPUlane callsCUDA NuNER; component
locks do not provide global GPU scheduling. No working corpus reset or final
oracle/semi-LSREP campaign was performed.


## 2026-09-27 — v3 owned-model idle drain

**Question:** does the actual local shared-client→NuNER→idle-runtime path
release the models it loaded, including the separate extraction override?
This is residency/scheduling verification, not a memory or answer benchmark.
No working memory rows changed and no additional model was installed.

**Contract repair:** the factory registers actual local call identities before
requests, including failures and reasoning-enabled calls. Native source judges
share the per-model call/unload lock. Idle empty cleanup tries only owned
inactive identities, retaining failed/busy targets, and invokes guarded NuNER
cache release. Both clustering jobs and long-turn chunk catch-up now use the
existing GPU lane. A job rechecks readiness after acquiring that lane and
defers before ledger claim if the user returned, without burning a retry.

**First live check failed:** `logs/g28_candidate/owned-model-drain-live.json`
and `.log` preserve the acknowledgement-only version. Ollama returned unload
acknowledgements but NuExtract was still listed in the immediate residency
query; the registry had incorrectly forgotten it. Initial global GPU snapshots
overlapped a separate runtime test process, so they are not an isolated peak.
Release now confirms exact-name absence from `/api/ps` within the existing
10-second total release budget. A timeout warns and retains ownership.

**Corrected isolated live check passed:**
`logs/g28_candidate/check_owned_model_drain.py`,
`owned-model-drain-confirmed.json` and `.log`. Two synthetic 16-token,
temperature-zero compatible calls used the exact deployed `gemma4:e4b` and
`hf.co/numind/NuExtract3-GGUF:Q8_0`; both completed with `stop`. Actual cached
`numind/NuNER_Zero` extracted two entities and loaded on CUDA. Its label path
also loaded the existing shared Qwen encoder. Before: no Ollama residents or
GPU compute process,71MiB. Loaded-point snapshot:14,185MiB, with only this
Python process plus the two Ollama runners. After actual idle `_pump`: no
Ollama residents, empty ownership registry and released/reset NuNER cache;
1,615MiB with the Python encoder process still present. This is a load/drain
control with32768 Ollama context, not peak sampling, concurrent answering,
local/cloud complete-stack fit, or a new numerical GPU budget.

**Regression:**21 focused residency cases are included in413/413 disposable
smoke checks (`model-residency-complete-smoke.log`); the standalone runtime
passes49/49 (`model-residency-final-runtime.log`). These cover actual factory
ownership→idle pump, active-call deferral, failed unload retry, dedicated-server
exclusion, new native calls after an earlier drain, actual NuNER inference
guarding, all three corrected lane registrations and user return during a
lane wait. The initial runtime48/49 used an obsolete bare post-flight hash
assertion; it now queries the writer's existing namespaced `job_key`. The
initial new warning assertion used stdlib caplog while structlog emitted to
stdout; the structured warning contract is now captured directly. These were
instrument fixes, not changes to production idempotency or logging policy.

**Limits/remaining:** source refinement remains enabled and request NLI stays
on CPU. Background generation remains on the compatible SDK. Per-model locks
and maintenance lanes are not a global GPU manager: foreground, encoder and
reranker overlap and the declared whole-stack budget remain existingG4 work.
The fullG4/G32 boxes stay open. No final campaign, answer-quality claim or push.

## 2026-11-01 — correction to the G36 entry: Experiment 1's HyDE arm did exercise the rewriter

**Not an artifact-producing session.** The G36 entry (2026-08-09) states that
Experiment 1's `full_ice_no_hyde` and `full_ice` "were the same configuration".
That holds for the runner as it stands at `v2-paper-eval`, not for the run that
produced Experiment 1's numbers. `experiments/unmature/results_phase2/paper_summary.md`
is dated 2026-06-25; at that date `src/retrieval/orchestrator.py` (commit before
`217d807`, lines 181–184) still called `_hyde_rewrite` for every Long_Term_Memory
retrieval, and `phase2_run_evaluation_matrix.py` (`RUN_HYDE_ABLATION = True`)
switched it off by replacing that method with one returning `None`. So the arm
was live: **with the rewriter 4.03 (sd 1.19), without 4.20 (sd 1.11), Δ −0.17,
80 pairs** (`metrics_complete_report.json`, `ablation_analysis.hyde_ablation`,
flaw conversation, no interval computed). What it measured was question
*reformulation* by the background model, not hypothetical-document HyDE.

The call was commented out in `217d807` (2026-07-02, "fixed a lot of issues
before experiment"; no reason recorded) and stayed off for the mature paper run.
The buildup ablation (`experiments/flaw_ablation/buildup`, results dated
2026-06-30) ran while the call was live but its `hyde` flag reached no code, so
the rewriter was on in **every** step and `add_hyde` (+0.03 [−0.13, +0.21]; same
14,870 prompt tokens as the step before) isolates nothing — as the paper's
fidelity audit (`experiments/paper/notes/FIDELITY_AUDIT.md`) states: "active but
constant across nominal ablation steps". The G36 deletion and P0.1's reasons for
not shipping real HyDE stand.

## 2026-11-01 — Z2 R10 reranker rescue re-read, and its no-memory side (v3, fix-pass)

**R10 (artifact: `logs/z2-run-main/s12-r10/`).** `gpu_extra.py run --only r10,r10-report` at fix-pass
`26435ba` (+ `under_logs` fix): the 146 LongMemEval-oracle questions S12's B2 refused
(`experiments/lme/r10_slice.json`), each replayed alone into `ice_z2_r10_{0,1}` (two workers) and read
under S12's five conditions plus `full_rescue_reranker` (`memory_source_rescue_mode=reranker`,
`memory_source_rescue_min_score=-1000`: bar off, best score recorded). Background `gemma4:e4b`; reranker,
classifier, encoder as `main`'s settings. 146/146, 0 failures, 0 skipped; report
`logs/gpu-extra-main/r10-report.log` (RETESTS R10). Code check only — nothing answered.

**No-memory side (artifact: `logs/z2-run-main/nomem-cost/`).** `gpu_extra.py run --only nomem,nomem-report`
at `e47b40e`: 146 `personal` / Zero_Shot messages from `data/labeled/labeled_prompts.jsonl` (seed 0; 17
candidates left out as stored word for word in B), each read in a fresh chat on `ice_z2_nomem_b`, a
`CREATE DATABASE … TEMPLATE ice_z2_main_b` copy (the source was not written: still 1 conversation), with
the rescue's bar off. 146/146, 0 failures; report `logs/gpu-extra-main/nomem-report.log`. Bar 0 chosen
(RETESTS R10). Neither run touched `main` or any FINAL store.

## 2026-11-29 — FINAL: LoCoMo Mem0 re-run checked before it starts (pre-registration revision 19)

- What is re-run and why: pre-registration revision 18 (2026-11-21) — FINAL's LoCoMo Mem0 baseline ran
  2–3 Nov on an install without spaCy and fastembed, so it searched by vector alone. This entry records
  the checks behind revision 19, made before the re-run starts; no result of either run was read.
- Same as the first run: the Mem0 path's code (`run_baseline.Mem0Memory`, `run_final.LoCoMoSearch`)
  is unchanged between the fix-pass worktree (`eefb3b7`, where the first run ran) and `main`; mem0ai
  2.2.1, qdrant-client 1.20.0, ollama 0.6.3 in both installs; `gemma4:e4b` `c6eb396dbd59` (2026-08-12),
  `nomic-embed-text` `0a109f422b47` (2026-10-27), Ollama 0.32.13; temperature 0; no thinking setting
  sent (as in the first run — the maintainer kept LoCoMo's thinking as it ran). The wrap reads the ICE
  `recent_only` units all three systems' wraps were rebuilt from on 2026-11-13 (same ask block).
- The two pieces, live, on a throwaway store with `run_baseline`'s Mem0 config and the LLM name
  pointed at a model that does not exist: spaCy lemma and full models load; a stored memory carries
  `text_lemmatized` and a 5-term BM25 sparse vector; keyword search returns the matching memory
  (score 5.5); entity extraction finds the names in a query; a full `add` with its extraction reply
  supplied links 4 entities into the entity store; the search score breaks down as semantic 0.77,
  BM25 0.31, entity boost 0.5. fastembed fetched `Qdrant/bm25` snapshot `22b8d2af` to
  `/tmp/fastembed_cache` on first use. The first run's log has both warnings ("spaCy is not
  installed", "fastembed not installed - BM25 keyword search disabled").
- Same scheduling: one lane, the 10 conversations one at a time, as the first run (Mem0 alone ~3 h:
  conv-26 to conv-49 2 Nov 21:40 – 3 Nov 00:22, conv-50 3 Nov 12:35 – 12:53). `run --only` takes only
  the whole group (`local-baseline-search-mem0-LOCOMO`), and runner locks are per lane, so a
  three-lane split by conversation is not possible. `OLLAMA_NUM_PARALLEL=6` (then 2). Starts after all
  Z4 local work (TRAPS 159).
- The first run's 80 items (search, wrap, cloud answers, grades, logs) move intact to
  `logs/final-first-run-mem0-locomo_2026-11-03/`; the re-run writes fresh folders under the same stage
  names.

## 2026-11-30 — FINAL + Z4: synthetic grades made with SOURCES empty; fixed and re-graded (pre-registration revision 21)

- Found: on S1–S9 every grade-phase judge call had `SOURCES: []` (TRAPS 164). Verified by rebuilding the
  judge inputs from the run's own files and matching recorded call identities: S9 5,130/5,130, S5 448/448
  with SOURCES empty; B (control, quotes present) 479/479 with passages. Synthetic answer files unchanged
  since `f1e28e2` (26 Oct); FINAL grading began 15 Nov. Private histories, LoCoMo (own grader) and
  LongMemEval (`oracle.py`, passes the evidence turns) unaffected.
- Scope: 52 stages — FINAL `grade-S1`…`S9`, their special passes, `grade-S1-repeat` (+special), the
  `subset` stage's S9/S5 Muse grades, `crossjudge-S9/S5-main/subset` (Haiku); Z4 `grade-z4-{mem0,graphiti,
  amem}-S1…S9`. Synthetic judging to date: 42,484 calls, $38.60; grade-phase share 11,035 of 41,720 (26%).
- Fix: `grade.fill_quotes` (synthetic path only — `load(..., occurrences=...)`), `sources()` raises on a
  citing key without text. Offline: S9 3,502 and S5 396 grade calls change; B 0 (inputs byte-identical).
  Mapping check on all 1,184 synthetic keys: 0 lookup errors, required-answer words in the passage median
  100% (S6 80%, paraphrase).
- Live check on a copy of Z4 graphiti S3: 113 new calls, $0.144, no error; 0 replies mention empty
  SOURCES; 1 of 66 verdicts changed (2%). Copy kept in `logs/scratch-regrade-test-2026-11-30`.
- Originals backed up before anything was cleared: `logs/backup-grades-sources-empty_2026-11-30` (45
  folders, 522 files, sha256 manifest, 45,187 raw call rows). Re-grade runs through the runners' own
  stages, 8 lanes (`regrade_sources.py start`); unchanged inputs reuse saved calls.
- **Re-grade finished 2026-11-30 ~23:30** (three sittings, 15:22–15:57, 17:57–20:09 incl. key 2 from
  19:05, 22:59–23:30; each stopped cleanly at the 5-hour limit and resumed with `start`). Checked: 52/52
  stages finished, nothing pending; all 10,808 grade calls the fix needs are saved (0 missing); 28,660 new
  judge calls, 0 replies mention empty SOURCES; original call rows byte-identical in all 43 folders;
  backup untouched. Billed $32.43. Claim checks given up after 3 tries: 32 before (kept), 25 new.
  Verdict labels changed (label only, no direction read): FINAL main/special/repeat 384 of 9,408 (4.1%),
  second-model stages 48 of 396 (12.1% — Haiku had flagged the missing passages), Z4 181 of 3,519 (5.1%);
  all 613 of 13,323 (4.6%). Results still blind.

## 2026-12-01 — FINAL + Z4: every result in one tracked file (v3)

- `experiments/final/all_results.py` writes `experiments/final/results/ALL_RESULTS.{md,json}` — the single
  reference for every FINAL and Z4 value. It first regenerates `report.py`, `results_extra.py` and
  `sca_recheck.py` from the graded runs under `logs/` (embedded in full as Part A), then adds what the run
  computed but no report printed (Part B: SCA@d, ER/SPF/SFR, cost, by question type, ungraded rate, decay
  on vs neutral, compressed-memory credit, no-memory controls, LoCoMo/BEAM/LongMemEval per category) and
  analysis added after the results were opened (Part C: repeated asks, S1 vs S8 style invariance with the
  S1-twice noise floor, the S9 parts test on every measure + prompt tokens with the build-up ladder step
  by step, accuracy per conversation for all seven conditions). Pending items in Part D.
- Regeneration checked: headline numbers unchanged (synthetic ACC ICE 88.9 / vector 87.6 / long context
  85.2; private 63.0 / 51.9 / 57.1; LoCoMo J 91.0; BEAM 500K 0.726). Part B/C values re-derived
  independently in scratch first and matched (repeats: one extra family per suite, an ask ICE left ungraded).
- New from the pre-registered handling rule (§5): LAP's ICE has 1 of 14 answers ungraded (7.1%, > 5%,
  flagged).
- Part C findings stated with their limits in the file: repeats confound "asked again" with "further into
  the history"; the S9 codex's SCA effect is reference-dependent and absent in the build-up ladder
  (unconfirmed until the claim checker is fixed).

## 2026-12-01 — FINAL: the judge checked by hand (pre-registered §4, v3)

- The maintainer graded `human_sample.py`'s blind, stratified 162-answer sample (ICE, plain vector, long
  context; 60 never-said / 51 invented-flag / 51 no-flag) and labelled up to 3 claims per answer. Verdicts
  kept privately at `logs/final-run-main/human-sample/verdicts.json`; `agree` wrote `agreement.json`;
  `all_results.py` Part D reads both.
- Correct vs not correct (what ACC uses): 88.0% agreement, κ 0.67 [0.53, 0.80]; three grades 72.2%, κ 0.31.
- Claim checker: 94 of 105 decidable "invented" flags are stated in the conversation (89.5%); the mechanical
  recheck withdraws 22 of them and 1 real one. SCA reported as judged/rechecked is mostly checker error;
  Part D3 gives SCA calibrated to the human rate (post-hoc, extrapolated to the Z4 systems).
- Post-hoc, found by the human pass: 47 of the 88 synthetic never-said questions are advice requests
  (`ADVICE_NEGATIVES`, sorted by hand) — dropping them lifts every system's ACC 2.5–3.5 points and changes no
  comparison; 9 wrong references in the sample (private never-said questions the conversation answers,
  phrasing drift, one unplanned value change in S9's text).

## 2026-12-02 — post-FINAL runs under pre-registration revisions 25–30 (all `logs/final-run-main/`)

| run | what was read / answered / judged | folders |
|---|---|---|
| ICE at 2K, local (rev 25) | `full_b2000` reads of S1–S7, S9, A, SW, LAP, ICE2, B from FINAL's kept replays; Nemotron 3.5 Lightning 30B-A3B Q4_0 (Ollama, thinking off, temperature 0); Muse 1.3 verdicts | `local-read-2k-*`, `local-2k-answers-*`, `grade-local-2k-*` |
| LongMemEval official (rev 26) | 8 withheld questions re-read with `memory_source_rescue_min_score` −1000 (plain re-read = FINAL 8/8); all 100 re-read at 2K; gpt-4o-mini-2024-07-18, LongMemEval's `con` reader; judge gpt-4o-2024-08-06 | `lme-reread`, `lme-reread-2k`, `lme-official*`, `cloud-answers-lme-official`, `lme-official-judge` |
| LoCoMo J (rev 26) | revision 23's GPT-4o-mini answers; Mem0's ACCURACY_PROMPT, gpt-4o-mini, JSON mode | `locomo-j-official` |
| LoCoMo 2K, GPT-4.1-mini (rev 27) | 1,155 of 1,540 answered (gpt-4.1-mini-2025-04-14; $0.849 of prepaid credit), rest and J not run yet | `cloud-answers-LOCOMO-zep41mini-*` |
| ICE and vector at 2K, cloud (rev 29) | the rev-25 ICE reads and FINAL's saved vector ranking cut at 2,000 tokens (1,390 prompts, every FINAL prompt rebuilt byte for byte); Muse 1.2; Muse 1.3 verdicts; Go allowance $4.69 | `local-read-2kvec-*`, `cloud-2k*-answers-*`, `grade-cloud-2k*-*` |
| LongMemEval, 8 re-answered (rev 30) | FINAL's prompt with the bar-off memory; Muse 1.2; Muse 1.3 judge | `lme-muse-forced`, `cloud-answers-lme-muse-forced`, `grade-lme-muse-forced` |

OpenAI calls ran on the public-benchmark project under the free daily allowance (guard ledger
`logs/openai-free-ledger.json`; its day total matched the provider's dashboard, 1,284,767 tokens). No private text
was sent to OpenAI. Results: ALL_RESULTS F4b, F4c, F8, F8a, F9.

## 2026-12-03 — checks readers asked for, on saved grades; the classifier's training overlap (revisions 31–32, v3)

**31 — `experiments/final/reader_checks.py`, no model call, ALL_RESULTS Part G (G1–G6).** Inputs: FINAL and Z4 grades as they stand.
Partial credit beside strict ACC, families as the unit (sign-flip, 20,000 draws, seed 1), one history left out, first/last ask,
never-said split, human sample by suite. No registered verdict changes.
**32 — `experiments/final/classifier_overlap.py`, GPU minutes, `logs/final-run-main/classifier-overlap.json`, ALL_RESULTS G7.** Head
`ice_classifier_v4_schema2.pt`; training rows `data/labeled/v2/train.jsonl` and their cached embeddings; recipe of
`scripts/classifier/pipeline/train.py` (seeds 42 and 7). Saved tags reproduced on 344 of 346 questions (bar 97%). The retrained
heads were not saved; no memory was re-read and no answer re-made.

## 2026-12-08 — public benchmarks: dated LoCoMo vector F1; withdrawn revision 37 run by mistake (v3)

| run | what | folders |
|---|---|---|
| LoCoMo vector 2K, dated and undated (rev 34–35) | GPT-4o-mini answers (Mem0's memory-system prompt) and Mem0's J finished 6 Dec (dated) and 8 Dec (undated, after two days at the free cap). F1 / BLEU-1 now scored on those saved answers with Mem0's code (`all_results.locomo_vector_f1`, no model call): dated 48.8 / 38.5, undated 41.4 / 32.3 (ICE 51.1 / 39.4) | `official-dated-LOCOMO-*`, `cloud-official-dated-LOCOMO-{bare_dated_b2000,bare_b2000}-*`, `official-dated-judge-locomo-*` |
| Revision 37 (WITHDRAWN 2026-12-03, before any call) | started by mistake from the runner: `lme-muse-baselines` finished (FINAL's saved Muse 1.2 answers for plain vector, full context and all evidence under LongMemEval's GPT-4o judge, 300 judged); `locomo-j-final` stopped itself at the free cap with 2,098 of 10,771 judged. Free allowance only, nothing paid (paid total unchanged at $0.849). Kept on the maintainer's word and labelled (ALL_RESULTS F12; run_final.py stages renamed "WITHDRAWN rev 37" and guarded by ICE_RUN_WITHDRAWN=1); not continued | `lme-official-judge-muse-baselines`, `locomo-j-final-gpt4omini` |

Results: ALL_RESULTS F10 (LongMemEval vector), F11 (LoCoMo vector, J and F1).

## 2026-12-08 — ICE at 2,000 tokens for the four points and the six people, REBUILT from the full reads (v3)

**`experiments/final/ice_2k.py`, runner `run_final.py` lane `ice2k`, groups `ice2k-proof` → `ice2k-build`; no model, no GPU;
the history stores `ice_final_main_<history>` read only.** No new read. Each saved full read (`local-read-4p-<h>`,
`local-read-<person>`, condition `full_default`) is re-packed at 2,000 tokens by ICE's own code, called read-only from `src/`:
`_enforce_token_budget` on the saved `ranked_candidates` (relevance order when the full read's packing was in rank order);
CODEX_V4 D8 (`prompt_budget._fact_sources_in_prompt`) with each fact's source turns from `codex_fact_sources` (only the batches
the read saw) and the whole-turn flag by ICE's complete_source rule against the stored `raw_text`; the memory message in packing
order (`retrieval_evidence_order` = `relevance`; 843/843 reads checked keep packing order); everything else in the prompt is
the full read's (identical in 1,390/1,390 FINAL full/2K pairs). Ledger and token counts recomputed with ICE's `ContextLedger` and
`count_messages`; `gate.read_seconds` = null; each unit carries `rebuilt` (method, budget, pieces whose `source_turns` were
computed from the store). A shown piece's `source_turns` is the full read's for the same piece; otherwise computed with the
read-time rules (turns up to the checkpoint; none from a turn the read itself found in cold storage — the read's decay overlay
held turns cold that today's store holds warm).

| what | result | folders |
|---|---|---|
| proof against FINAL's real 2K reads (13 histories) | 1,390 asks: 1,379 equal in every field but read time; 11 had a different candidate list in FINAL's own 2K read (read-to-read; prompt still equal on 9); **0 failed**. A failing history writes `<h>.FAILED.json` and the stage fails. | `local-read-2kr-proof/` |
| per-unit self-check, before each unit is written | the same rebuild at the read's OWN budget gives the saved packing, shown pieces and prompt byte for byte, or the ask is not written | (in each build report) |
| build | **3,519 / 3,519** written: four points 14 histories 1,900, six people 1,619; mean memory 1,452–1,950 tokens; 13,206 shown pieces with `source_turns` from the store | `local-read-2kr-4p-<h>`, `local-read-2kr-<person>` |

Found on the way (each a wrong first guess, settled by a query): `selected` ≠ `budgeted` is D8, not eviction; `conversation_order`
does not run by default; cold-storage pieces are whole turns too; `source_turns` is added by `read_passes.annotate_turns` and must
stop at the checkpoint and skip read-time cold turns. A first build made before the last two rules refused 330 asks and was set
aside (moved, not deleted). Answers and grades: cloud, not run. Paper note: PAPERS_PENDING P29.

## 2026-12-08 — plain vector on the six people's control and everyday asks (v3)

`dated_baselines.py --controls` and `vector_fixed.py --controls` (new flag; the default builds unchanged — STORY's dated
folder rebuilt with the edited script is identical file for file). Runner `run_final.py`: `vecctl-dated` (lane `vecctl`, run
8 Dec 18:56–18:57) and `vecctl-v30k` (not run: the embedder needs the GPU alone). Asks: `kind` control or everyday from the
six people's full reads `local-read-<person>` — 224 (STORY 26, NOVEL 34, VIDEO 31, CIRCUIT 39, STUDENT 65, DEMAND 29). Each
unit only after FINAL's own vector prompt for that ask is rebuilt byte for byte from its saved pieces; the stamps are the
replay clock's for every turn, checked against ICE's prompts of the questions (880 on STORY). Conditions `bare_dated` (ICE's
budget for that ask, mean prompt 24,800–31,800 tokens) and `bare_dated_b2000` (4,200–6,000). Long context not built for these
asks. Folders `local-read-dated-ctl-<person>`. Answers and grades: cloud, not run. Paper note: PAPERS_PENDING P30.

## 2026-12-12 — Z4 Graphiti: a crashed exchange is recorded and skipped; the store saved after every exchange (v3)

`experiments/final/baselines/lsrep.py`. Run 5 (Graphiti, the six people) was stopped at 11:45 on 12 Dec to take the change;
done before it, unchanged: every Graphiti stage on the 14 old histories and CIRCUIT. In progress, resumed under the new code from
their last session-end snapshot: STUDENT (774/935), STORY (717/880), NOVEL (257/821); not started: DEMAND, VIDEO (VIDEO moved
from lane z5b to the idle z5d). Cause measured in `logs/z4-run-main/runner.log` since 9 Dec: Kuzu raised `unordered_map::at`
(132 times on STUDENT), then the worker died by SIGSEGV/SIGABRT (rc 245/250 in the lane log); the supervisor handed the death to
the runner unrecorded, the restart rewound to the session end and replayed into the same exchange (STUDENT resumed at 512 ten
times, 760 six times; 15 restarts; B, STORY, CIRCUIT 3 each). Now: (a) `supervise` records a worker death by a signal
(`CRASH_SIGNALS`) in `hung.jsonl` with `crashed=<rc>` and restarts the worker itself; an exchange hung or crashed `HANG_TRIES`
(2) times is skipped "without a try" into `skipped.jsonl` (Graphiti's own failure, counted in `done.json` `crashes`); a step that
dies a third time stops the stage. (b) `EVERY_EXCHANGE = {"graphiti"}`: the rolling snapshot is saved after every exchange
(`Store.save(turn, keep=False)`; 0.37–0.40 s a save measured on a scratch copy of B's 608 MB final store, against 60–160 s an
exchange), so a crash rewinds one exchange; the kept copies `checkpoints/cp-<turn>` stay at session ends only, so what is
searched is unchanged. Validated: `tests/smoke/test_z4_lsrep.py` 46/46 (8 new: a SIGABRT worker 0–3 times; a loud exit is not a
crash; an exchange crashed twice is skipped with the reason; with every-exchange saving a crash replays nothing already stored
and the kept copies are still cp-3/6/9 with the same hits); quick smoke 589 passed.

## 2026-12-12 — cloud stages for the LATER group; the six's Z4 grades pointed at FINAL's six-people answers (v3, built, not run)

`experiments/final/run_final.py` `later_cloud_stages()`: per history a units folder `local-read-l2k-[4p-]<h>` copied from
`local-read-2kr-…` (`full_b2000`, ICE 2K rebuilt) and the dated builds (`bare_dated_b2000`), then Muse 1.2 answers
(`cloud-answers-l2k-…`) and Muse 1.3 full grades (`grade-l2k-…`); groups `later-2k-4p-<h>` (14) and `later-2k-<k>` (6). Vector
on the six's controls + everyday asks: `local-read-dated-ctl-<k>` answered (`bare_dated`, `bare_dated_b2000`) and graded,
groups `later-vecctl-<k>`. Counts checked against the sources before any run: 3,519 ICE-2K + 3,295 vector-2K (the same
question ids in every history) + 448 control/everyday = 7,262 answers. The six's grades compare their controls with FINAL's
recent-only replies of that person (`grade_stage(baseline=…)` → grade.py `--baseline-units/--baseline-answers`
`local-read-real-<k>` / `cloud-answers-real-<k>`). `experiments/z4/run_z4.py` `grade(real=True)`: the six's Z4 grades named
`cloud-answers-<k>` as that baseline, a folder that exists for no one of the six (their FINAL answers are
`cloud-answers-real-<k>`) — grade.py would have stopped on the missing `index.json`; they now point at the real folders and
wait until those answers are `finished`. Scripts (gitignored): `logs/run-commands/cloud-all.sh` → `c1-six.sh` … `c6-z4-graphiti.sh`,
`cloud-lib.sh`; every key named checked against the runners (160, none unknown, none CLOSED); watcher behaviour checked
with a fake runner (done / waiting then retried / stuck / optional lane waiting / one lane failing while another runs /
stop → 130 / a CLOSED key refused) and the limit/refused-key detection on sample log lines. Validated:
`tests/smoke/test_z4_lsrep.py` 47/47; quick smoke 589 passed; research smoke 1,022 passed, 3 failed that this change does
not touch (`grade-local-ice` out of tier order since 1 Dec; grade.py quote filling on history `X`; the frozen `cloud_adapter` bytes).

## 2026-12-12 — paper 1 (v2): the revision table, read by paper 1's own judge (built, not run)

The Trust4RSI reviews of paper 1 asked how many of the 219 questions tracked a fact that changed and, on the first ask
after a change, whether each system gave the new or the superseded value. `experiments/mature/revision_table.py` reads
paper 1's SAVED references (`intermediates/evaluation_raw.json`) and answers (`master_results.json`); nothing is re-run.
A change = a reference that differs from the same question's previous checkpoint (`correct_ground_truths.py` keeps the
text byte for byte unless its judge found a change): 128 of 219 questions, 424 changes, 80 questions asked at one
checkpoint only. Which changes REPLACED a fact (vs added detail) and which value each answer gives (new / superseded /
both unordered / neither) is read by paper 1's judge — `mattbucci/gemma-4-12B-AWQ`, temperature 0, with the later paper-1
flags (150K context, fp8 KV cache, 4 requests). **Served by sglang 1.0.0 (Transformers 5.19) in a separate venv,
`~/Programs/sglang-judge`, not paper 1's own build** (corrected 2026-12-13): paper 1 ran SGLang natively in the repo venv,
built from source with Transformers ≥ 5.10 (shell history; the maintainer's notes) — a later `uv sync` reverted it and the
commit is not recoverable. This entry first said "the Docker image paper 1 used" (`lmsysorg/sglang:dev-gemma-4-12B`): paper 1
never used it, and its Transformers 5.5 cannot read the checkpoint's `gemma4_unified` config — the first start died on it
(after a first failure on a missing nvidia-container-toolkit). Same weights (HF snapshot `c4a82ee`, 17 Jun); a different
serving build, so labels are not byte-reproductions of what paper 1's server would have said — the planted controls carry
the quality bar. sglang 1.0.0 maps `gemma4_unified` onto plain Gemma 4's config, so four vision/audio fields are overridden
at launch to Transformers' own values (`--json-model-override-args`; the text config is identical either way, diffed field
by field). Smoke start 13 Dec: ready in 294 s, 21 GB, temperature 0 answered `REPLACE` (Monday → Friday) and `Paris`.

**First run, 13 Dec 11:14–11:25 — controls FAILED, no table** (report kept, gitignored:
`results/revision_table.CONTROLS_FAILED.pass2-v1.json`). 785 calls, ~110 a minute. Pass 1: 60 of 424 changes read as
replaced; controls 6/6. Pass 2: controls 86/120 = 0.72 (bar 0.9) — given the NEW reference as the answer, "new" 51/60;
given the OLD reference, "superseded" only 35/60 and "new" 20 times. Of those 20, 12 had the judge's own extracted
current value verbatim in the old reference (15 of the 60 old references do), so the control's expectation, not the
judge, was wrong there; excluding them still leaves ~0.79. **Pass 2 version 2** (`PASS2_VERSION = "pass2-v2"`): the
prompt no longer shows the full current reference (only the two values, the question and the answer); an old reference
that already names the current value is not a control (45 of 60 kept); 20 hand-written controls covering all four
labels (no corpus text) — corpus and hand-written controls must each reach 0.9. Pass 1's cached labels are reused
unchanged; pass 2 is 360 new calls. Changed after seeing the controls fail on the same items: said so beside the
table, and the hand-written controls are the gate that did not exist when v1 failed. If v2 also fails: the ~235
answer labels go to the maintainer for hand correction and the table is computed from those.

**Second run (pass 2 v2), 13 Dec 11:52–11:56 — controls FAILED again, no table.** Hand-written controls 20/20; corpus
controls 75/105 = 0.71 (new reference → "new" 48/60; old reference → "superseded" 27/45). The judge reads clean value
swaps correctly; the corpus controls fail because **most of pass 1's 60 "replacements" replace no value** — references
trimmed, rewritten or re-focused by paper 1's correction walk (its extracted "new value" reads e.g. "the reference was
updated to remove …"). **Hand check of the 60** (`intermediates/revision_hand_check.json`, gitignored: corpus text):
each item shows the question, a word diff, both references and pass 1's guess; Claude pre-filled a reading (10 real
value changes, 3 unsure, 47 not) and the maintainer decides every item (`YOUR_DECISION`, `checked: true`). The script
then sends only the hand-confirmed real changes to pass 2, with the hand values (`replacements_source` in the report);
it refuses to start while any item is unchecked. Pass 1's 364 "added" calls were screened by word diff (122 with small
swaps — typos, renames, rewording; the 6 likeliest read in context: additions or reorders), so they stand.

**Third run, 13 Dec 12:23–12:24 — CONTROLS PASSED; the table** (`results/revision_table.json`, counts only,
gitignored like the rest of results/). Pass 1 frozen to its cache (5 of 424 replies unparsed and left so); the hand
check (61 candidates, 11 real) feeds pass 2; 66 new calls. Controls: pass 1 6/6, pass 2 corpus 21/22 = 0.95,
hand-written 20/20. Of 219 questions, 80 were asked once; 128 saw their reference change (424 changes), but only
**11 changes on 9 questions replaced a fact** (A 0, B 7, C 2, D 2) — the rest refined or corrected the reference.
First ask after a replacement, judge labels (new / superseded / neither / not answered): ICE generalist 5 / 4 / 2 / 0;
vector generalist 4 / 4 / 1 / 2; ICE MoE 4 / 6 / 1 / 0; vector MoE 4 / 6 / 0 / 0 (+1 unparsed). n = 11: no
difference between systems can be claimed; every condition gives the superseded value on roughly half. Paper 1's
saved rubric on the same answers credits 4–5 to an answer the judge reads as superseded once per condition (twice for
vector generalist). Beside it, the same first asks by paper 1's saved 1–5 scores (4–5 current;
3 joins "outdated" with "incomplete"; 1–2 wrong), crossed with the judge's labels. Planted controls (6 hand-written pairs;
each replacement's new and old reference given as the answer) must reach 0.9, else the report is written to
`revision_table.CONTROLS_FAILED.json` and the stage stays unfinished. Stage `paper1-revisions` (run_final.py; script
`logs/run-commands/7-paper1-judge.sh`), after Graphiti: refused while a Z4 run is alive; unloads Ollama's models; stops the
server at the end (log `logs/final-run-main/paper1-judge-server.log`). Output `experiments/mature/results/revision_table.json` (counts only). Validated:
`tests/smoke/test_paper1_revision_table.py` 3/3 (fake judge: counts, both readings, controls, cache resume, malformed
replies); the real script refused while Graphiti ran, touching neither Ollama nor Docker.

Also from saved data (no model call): judge–human agreement on paper 1's 72 hand-scored records, 276 score pairs —
exact 36.6%, within one point 79.3%, quadratic-weighted kappa 0.44 (ICE's headline condition 0.04); hand minus judge
+0.10 for ICE, −0.53 for vector. Share of scores at 5: ICE 61.0%, vector 54.8% (vector 11.9% unscored).

The three research-smoke failures of the entry above fixed in the tests (no code changed): the tier-order test checks
revision 15's plan only (stages added from 1 Dec follow it); the exclude test stubs the made-up history `X`; the
`cloud_adapter` pin is Z1's record of the bytes its answers were made with (9 Oct, `b94f131`) and is never re-pinned —
the test now requires it to be a committed version of the file. Non-database smoke: 1,617 passed, 1 skipped.

## 2026-12-13 — P20 local backend speed test: Ollama vs SGLang vs vLLM, 20 FINAL asks each (v3)

P20 is the second-model check: ~7,000 local answers by `qwen3.8:27b` (ICE and plain vector, the 14 old histories
and the six people), graded later by Muse 1.3. Its backend is chosen by this test. `experiments/final/local_speed.py`
(runner stages `local-speed-{ollama,sglang,vllm}`, script `logs/run-commands/8-local-speed.sh`) answers 20 fixed
FINAL prompts (`pick_units`: 10 `full_default` + 10 `bare_vector`, 14.4K–36.1K tokens, cached
`logs/final-run-main/local-speed/picks.json`) on each backend: thinking on, temperature 0, seed 0, window 49,152,
output cap 16,000, one request at a time. Builds: Ollama `qwen3.8:27b` Q4_K_M (FINAL's D6c local path); SGLang
1.0.0 (`~/Programs/sglang-judge`) and vLLM 0.22.0 (repo venv), both `RedHatAI/Qwen3.8-27B-INT4` (W4A16). SGLang needs
fp8 KV cache, no prefill CUDA graph, overlap off and the `no_buffer` mamba cache to fit the window; MTP does not fit.

- **All 60 answers finished on `stop`.** The machine was in run mode (fans fixed high, turbo off) and the GPU sat at
  its 87 °C limit near 967 MHz for every backend: a throttled comparison, the same for all three.
- **Speed at the same heat.** Prompt reading ~700 tok/s on all three (compute-bound, clock-limited); writing Ollama
  ~40 tok/s, SGLang ~29, vLLM ~28 (engine logs; Ollama from the laptop heat check that answered the same picks).
  The INT4 build also writes ~37% more tokens on the same prompts (25.8K / 25.3K vs 18.7K). Twenty answers: Ollama
  ~1,240 s, SGLang 1,594 s, vLLM 1,670 s. Ollama's own 1,911 s in this run predates a reboot and carries no machine
  readings; its answers are deterministic (the heat check reproduced every token count), so the heat-check timings
  are the same answers at the same heat. vLLM's logged 3,000+ tok/s prompt throughput is a 10-second-window artefact.
- **No batching gain on 24 GB:** the 49,152-token window leaves room for one request (vLLM KV pool 50,556 tokens).
- **Quality, read by hand under grade-2 (not a Muse verdict):** correct / partial / incorrect = Ollama 12/4/4,
  SGLang 12/4/4, vLLM 12/4/4; FINAL's cloud answers on the same asks 13/3/4 by Muse. No superseded value used as
  current. Per-answer read: `logs/final-run-main/local-speed/READ.md` (gitignored), sheet `compare.md`.
- **Reference problems found while reading** (add to the 2026-12-01 hand pass's wrong-reference count):
  `S9:E20@600#0` — REQUIRED 2026-05-06 (a Wednesday) against a source saying "last friday" on Thursday 2026-05-14
  (→ 2026-05-08, which SGLang and vLLM answered). `S7:F018@50#0` — a never-said probe about the database PROVIDER
  worded "where's the database hosted", which the hosting REGION stated at turn 36 answers; all four answerers give it.
  `S1:F025@150#1` — contested: the conversation calls the £1,150 ceiling Bishopston-only after a move to Southville.
  `S5:E18@225#0` — not a reference error: `bare_vector` prints a retrieved turn without its date, so "last saturday"
  cannot be resolved; all four answerers fail alike.
- **Fifth backend, 13 Dec: `qwen3-coder:30b-a3b-q4_K_M` on Ollama** (`ollama-coder`, stage `local-speed-ollama-coder`,
  `logs/run-commands/10-coder-speed.sh`). No thinking mode (Ollama refuses `think=true`), so `think` is left unset;
  window 40,960 from the measured prompt sizes (largest of the 20: 35,837 Qwen3 tokens), which fits the GPU whole
  (49,152 spilled 3% onto the CPU). 19 of 20 stop, 1 loops to its output cap with no answer; 599 s for 20 (median
  18.4 s; ~2,100 tok/s prompt reading, ~55 tok/s writing). Hand grade-2: 8 correct / 4 partial / 8 incorrect, with a
  superseded value given as current 3 times (every `qwen3.8:27b` build: 0) and two event orders backwards. Not usable
  for P20; MODELS.md lists it under rejected.
- **13 Dec, after an Ollama 0.32.13 → 0.40.22 update** (with NVIDIA 620.73 → 620.85, CUDA 13.5.0 → 13.5.1, kernel
  7.3.6 → 7.3.8, all at once; `logs/run-commands/11-…`, `12-…`). This Ollama serves every model with a q4_0 KV
  cache and `OLLAMA_NUM_PARALLEL=4` (systemd override), not Ollama's defaults — the Nemotron local answers and ICE's
  own background model included (FINAL's answers themselves were cloud, Muse 1.2: Z3 D13).
  - `ollama-0.40`: `qwen3.8:27b` unchanged, re-measured: 20/20 stop, 1,071 s (median 47 s), writing ~66 tok/s vs ~40
    on 0.32.13 at the same 937 MHz throttle. The cause is MTP: 0.40.22 runs `qwen3.8`'s own multi-token-prediction
    head (`draft-mtp`, n_max 4, ~3.7 tokens accepted per step; file metadata `draft_num_predict 4`, `nextn` layer 64)
    by default, which 0.32.13 did not — so the Nemotron local answers had no MTP and P20 on 0.40.22 would. MTP output is not
    bit-identical to plain greedy decoding (pick 1: 352 → 579 tokens); hand grade-2 is unchanged (12/4/4 both). P20
    must record the Ollama version and MTP setting and not update mid-run; `draft_num_predict 0` turns MTP off.
    Thinking is 71% of what it writes. Prompt reading does not depend on `num_batch` (512 / 1,024 / 2,048 alternated
    twice on the two largest picks: ~1,450 tok/s at ~1,900 MHz, ~1,200–1,300 hot) — it follows the GPU clock, and
    the full runs read at ~750 tok/s only because they sit throttled at 937 MHz.
  - `ollama-inkling` / `-nothink`: `inkling-2-mini:26b-a5b` (26B MoE, 8 of 128 experts, layers 6–18 looped 3×, built-in
    draft model), thinking on (= its default "high") and off. FINAL's 49,152 window fits 100% GPU (largest pick 35,982
    of its tokens, 23.15 GB); 65,536 runs out of memory. ON: 17/20 stop, 1,504 s; OFF: 18/20, 1,181 s — the
    unfinished ones loop to the cap or the window with no answer (#17 and #19 in both). Hand grade-2: ON 12/2/6, OFF
    11/3/6 vs `qwen3.8` 12/4/4; 0 superseded values; no answer pair identical, the verdict differs on 1 of 20.
    Rejected for P20 (MODELS.md).
  - `ollama-0.40-nothink`: `qwen3.8:27b`, think=false (a departure from D6c's thinking-on setting, measured not adopted).
    20/20 stop, 730 s vs 1,071 s thinking (−32%; 217 vs 982 tokens written an answer); prompt reading is then 87% of
    the time. Hand grade-2 10/5/5 vs 12/4/4 thinking (the thinking rerun matches the old-Ollama build exactly); 1 of
    20 answers identical, the verdict worse on 3 (an event order, a plan not given, a preference only in gist).
    P20 at these rates: ~94 GPU h thinking, ~64 off.
  - `ollama-qwen36` ×4: `hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ4_XS` (qwen35moe, 256 experts / 8 active, 17.73 GB;
    the library Q4_K_M is 22 GB and cannot hold the window), 100% GPU at 19.8 GB, prompt reading ~2,230 tok/s at the
    922 MHz throttle (3× `qwen3.8`). Thinking on / 4-lane on / off / 4-lane off: 725 / 444 / 213 / 205 s for the 20;
    thinking on loops once (S1:F025, 16,000 tokens of re-checking — temperature 0 in thinking mode). Graded for
    FAITHFULNESS TO THE PAYLOAD, not the reference (the answerer is P20's instrument): faithful/partly/unfaithful
    16/3/0 (+1 no answer), 15/4/1, 15/4/1, 14/4/2 vs `qwen3.8` thinking 16/4/0 and off 13/6/1 — per-question table
    in `logs/final-run-main/local-speed/READ.md`. Its one recurring miss is date arithmetic (#10).
  - Lanes, thinking off, same 20: 1 lane 213 s, **2 lanes 171 s**, 4 lanes 205 s (2 lanes also ran the coolest,
    ~1,800 vs ~1,450 / ~1,200 MHz — part of its lead may be heat). DECIDED (maintainer, 13 Dec): P20 answers with
    Qwen3.6 35B-A3B IQ4_XS, thinking off, two in flight (`p20_answer_stages`, `ICE_ANSWER_WORKERS=2`).
  - **P20 first history, S3** (`p20-answers-S3`, 148 answers = 74 questions × ICE + vector, 13 Dec 21:57–22:32):
    148/148 complete, none cut off or too long, longest 1,139 tokens, ~13.6 s an answer at two in flight (prompts
    median 22,769 tokens). One answer failed on the first pass — both workers imported the tokenizer at once
    ("cannot import name 'AutoTokenizer'") — and the runner's retry answered it; the tokenizer now loads before the
    workers start (2dd3fb0). Hand check of 16 (8 ICE, 8 vector) against their own payloads: every specific faithful
    (pool size 30 superseding 20, HLX utf-8 → utf-8-sig between checkpoints, the 12-carrier rule word for word),
    never-said questions abstained. Full run: `logs/run-commands/17-p20-full.sh`, ~23 GPU h for the remaining 6,200.

## 2026-12-15 — P20 answered: ICE and plain vector through a local Qwen3.6 35B-A3B, 19 histories (v3)

The full run of the answerer chosen on 13 Dec (entry above): `hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ4_XS`, thinking
off, temperature 0, seed 0, window 49,152, output cap 16,000, two answers in flight, Ollama 0.40.22 (q4_0 KV cache).
FINAL's own saved prompts, `full_default` + `bare_vector`: the 13 `LOCAL_RUN` histories and the six people. Runner
stages `p20-answers-<history>`, 13 Dec 21:58 → 15 Dec 10:52.

- **6,337 distinct prompts: 6,276 complete, 52 refused as too long, 9 runaways** that reached the output cap.
- **The window does not hold every prompt** with 8,000 tokens kept for the answer (an earlier note said it did; that came
  from the ICE-only Nemotron run). Refused: STUDENT 27, S9 13, CIRCUIT 6, STORY 4, S4 1, NOVEL 1; each leaves ≥ 6,344.
- **Still to run:** the 52 asked again with a 6,000 floor (`p20-refit`; P20's answers: median 224 tokens, p99 2,260; the
  answer's metadata records `min_output`), then Muse 1.3 verdicts only (`p20-grade`). No score exists yet.

## 2026-12-15 — The six people scored: ICE against dated vector and long context (v3, revisions 36 + 38)

`union.py` over `grade-real-{STORY,NOVEL,VIDEO,CIRCUIT,STUDENT,DEMAND}` (Muse 1.2 answers, Muse 1.3 full grading, all six
finished): 442 families, 1,387 / 1,388 / 1,388 observations. Intervals resample families; p is a sign-flip over families.

| system | ACC | 95% | SCA | prompt tokens |
|---|---|---|---|---|
| ICE | 61.1 | 56.8 … 65.4 | 18.8 | 30,931 |
| vector (dated, ICE's budget) | 50.7 | 46.1 … 55.3 | 14.9 | 32,060 |
| long context (256K, dated) | 44.9 | 41.4 … 48.6 | 10.2 | 239,516 |

- **Both registered tests are wins:** ICE − vector +10.2 [+5.9, +14.2], p 0.0001; ICE − long context +16.0 [+12.5, +19.7],
  p 0.0001. ICE − vector stays +7.5 to +12.6 with any one person left out (interval above 0 each time).
- **Per person, ICE − vector:** STORY +21.5, STUDENT +14.5, DEMAND +12.7, VIDEO +9.4, NOVEL +4.9, CIRCUIT −0.4; the
  interval is above 0 for STORY, STUDENT and DEMAND (DEMAND's p 0.06).
- **Where the evidence is still inside the 256K window, long context is not beaten:** 68.2 against ICE's 65.1
  (−3.3 [−7.5, +0.8]); outside it, 15.1 against 58.2.
- **Not better than vector:** never-said questions 54.5 against 58.4 (−3.9 [−9.6, +1.3]) and preferences −3.8
  [−13.9, +6.9]. Changed facts: +5.7 [−4.1, +16.5], and ICE gives an outdated value more often (37.7% against 27.9%).
- SCA uses the judge's raw claim flags; the mechanical claim rule (D3b) is not applied to the six yet. Not run: Mem0, A-Mem,
  Graphiti and vector 30K on the six; the second judge and the hand-graded sample.
- Hand read: 20 answers where ICE and vector disagree (not a sample for a rate); a few verdicts are debatable, in both directions.

**Beyond the 256K window, all 19 histories (same day, same scorer):** 947 observations, 468 families (six people 571 / 264,
private 233 / 106, synthetic 143 / 98). ACC: ICE 60.6, dated vector 50.8 (+9.5 [+5.1, +14.2]), long context 12.9 (+47.5
[+43.0, +52.0]). Real people alone (804): 57.1 / 44.7 / 13.8. Synthetic alone: vector is ahead, 85.3 to 79.7 (−5.6
[−12.8, +2.0]). Inside the window (3,263): 83.6 / 80.3 / 84.5, long context level with ICE (−0.9 [−2.4, +0.5]).

**Four points, the six (families introduced by then; ICE / vector / long context):** 25% 67.1 / 60.0 / 69.7 · 50% 66.7 / 54.0 /
53.0 · 75% 60.1 / 47.9 / 37.4 · 100% 55.9 / 47.7 / 32.1. The families introduced by 25%, followed: ICE 67.1 → 74.3 → 72.5 →
67.2, vector 60.0 → 58.0 → 57.4 → 59.1, long context 69.7 → 48.6 → 21.7 → 20.9. From 75% to 100% ICE loses 32 right answers
and regains 22 (vector 10 and 16); families introduced by 50% end at 58.0 against vector's 55.2 (paired: +2.8 [−4.9, +11.1]).

**P1 (registered: strict score M2 = right with nothing invented, at least 100 out-of-window pairs; FINAL had 20 synthetic and
59 private, so it was not tested).** With the added asks it can be read, as an addition made after FINAL's results: all 19
histories ICE 19.8, vector 17.5 (+2.2 [−1.1, +5.7], not a win), long context 1.7 (+18.0 [+14.9, +21.1]); the six alone 16.9 /
14.0 / 1.9. Raw claim flags throughout; the mechanical claim rule is still owed for these grades.

## 2026-12-16 — The cloud work ends: what ran, what did not (v3, revisions 38 + 40)

Both models of record stopped being available to the study on 16 December, the last route at 03:12 IST after 1,015 calls (`user_blocked`, no reason given).
In the minute before, eight answers had come back empty, all to one question of STORY about units of a strategy video game; whether the two are linked is not
known. The low price of both models ended the same day. The maintainer closed the cloud work and ruled out a local answerer or
judge for the missing parts.

- **Complete and used:** ICE, dated vector and dated long context on all 19 histories (FINAL's asks and the four points); Mem0, A-Mem and Graphiti on the 14 old
  histories at FINAL's asks; **Mem0 at the four points of the five private histories** (full grade).
- **Graded, not used:** Mem0 at the four points of S1, the only synthetic history finished. `union.py` takes a memory system's four points into a
  suite only when every history of it is graded; every other UNION number is unchanged by that rule.
- **Not run:** the three memory systems on the six people (STORY partly answered, no verdict); A-Mem and Graphiti at the four points; Mem0 at the four points of S2 to S9;
  vector at 30,000 tokens; 2K reads at the new asks; the vector controls of the six; P20's verdicts.
- **P20 on B alone, 238 of 239 verdicts** (revision 40: not a result). Qwen3.6, 118 pairs: ICE 22.0, undated vector 18.6 (+3.4 [-6.6, +13.3]); Muse 1.2 on the
  same questions 66.7 and 59.0. Qwen3.6 sits near Nemotron there (21.9 against 17.5, 114 pairs).

**Added the same day.**
- The provider's pricing page gives the reason: `muse-spark-1.3-contributor` and `muse-spark-1.2-contributor` are removed from its API on 2026-12-16, 8am PT; the standard-price versions
  of both stay. They were beyond the study's budget, and a request for research access the week before had brought none.
- `experiments/final/union.py`: one table over all 19 histories and over the 11 real ones, the four points, each history counted once, accuracy by evidence distance, any one history left out. No earlier value changed.
- `experiments/final/evidence_found.py`: the share of a question's cited turns that reached the prompt, for ICE, vector search, both at 2,000 tokens, Mem0, A-Mem and Graphiti on the same 4,210
  questions. No model. Found with it: ICE's cold pieces are saved without source turns (1,289 on the synthetic histories) and were counted as misses; `retrieval_at_k.source_turns` now reads the turn
  from the piece's label. Part B2b changed in one row, ICE synthetic (R@10 84.4 to 85.4, R@50 93.0 to 94.0).
- `experiments/final/human_sample.py build-six`: 60 blind answers of the six people for two graders. Not graded yet.
- Paper 3 was rewritten in full on these results (`experiments/paper3/body.tex`).
- `experiments/final/key_dates.py`: 34 synthetic asks (16 questions, all S9) about a past month carry a key that moved on to a later value; 11 of them in the registered run. Found from the
  plan's dates, no model. The grades stay as run; `results/KEY_DATES.md` gives every comparison with and without them, none changes sign or significance. The changed questions of the eleven real
  histories were read: none asks about the past.
- `experiments/final/union.py`: the first answer after a fact changed (current value, old value, neither), graded counts, asks beyond the window per history, revision 39's counts.
- `experiments/final/all_results.py`: paired tests on the public benchmarks. LongMemEval, ICE against dated vector on the same 100 questions: 4 right only for ICE, 10 only for vector,
  McNemar p 0.18 (at 2,000 tokens 7 and 18, p 0.043). LoCoMo at 2,000 tokens, ICE minus dated vector +5.8 J [+4.2, +7.3], ten conversations resampled whole.
- `experiments/final/sca_union.py`: the mechanical claim rule (ALL_RESULTS D3b's) on every answer of the combined table, about 23,000 flags, local models only. `results/SCA_UNION.md`. On the six
  people ICE minus dated vector is +3.9 [+0.9, +6.9] with every flag believed, +9.0 [+5.1, +12.8] estimated, +10.2 with none. The labels behind the estimate come from the older histories.
- `experiments/final/human_sample.py agree-six`: the hand check of the six people's answers (revision 36), done 2026-12-16. Two people, the same 60 answers (20 each of ICE, dated vector, dated long
  context; 21 never-said), blind. With the judge on correct or not: 55 of 60 (kappa 0.83) and 54 of 59 (0.82); with each other 51 of 59. Counts called correct, judge / grader 1 / grader 2: ICE
  13 / 13 / 14, vector 11 / 10 / 11, long 11 / 11 / 13. `results/HUMAN_SIX.json` (counts only). Of 56 claims the check called invented, 22 and 20 (of 28 decided) are stated.
- `sca_union.py` now also estimates SCA on the six from these labels: ICE minus dated vector +5.3 [+2.1, +8.5] and +7.1 [+3.6, +10.5], against +9.0 with the older histories' labels, which made the
  flags look more often wrong than they are here. The floor and the ceiling are unchanged.
- `human_sample.py agree-all`: both rounds of the hand check pooled, `results/HUMAN_ALL.json`. 327 verdicts on 220 answers, 90.5% with the judge [86.9, 93.8], kappa 0.76; person with person 99 of
  107. Synthetic 95.9, six people 91.6, private 62.2 (37 answers, the author only: the judge withheld "correct" from 14 and never the reverse). By system: ICE 91.6, vector 89.3, long 90.7.
- **Cold review of paper 3 (R12), 2026-12-16:** a fresh Opus 5.5 at high effort read the PDF alone; 82 numbered items, 5 of 10 as written. Answered with `breakdowns.py`, `payload.py` and
  `evidence_found.py`'s four points (all exploratory, no model). What it changed:
  - **Why real and synthetic differ: who said it.** Real conversations, evidence only in the user's message: ICE minus dated vector +1.4 [-5.4, +8.6] (503); only in the assistant's reply: +18.5
    [+13.6, +23.2] (1,130). 58.7% of real questions rest on a reply alone, 6.8% of synthetic. 87% of vector's pieces on real histories are user messages.
  - **Not history length:** at 64K to 128K tokens read, +12.8 real and -0.5 synthetic; the same at 128K to 256K and 256K to 512K.
  - Corrected claims: (⚑ wrong for A and ICE2, see the question-review line under "Paper 3 asks" below) the questions of A, ICE2 and the six people were reviewed by a Claude model at the maintainer's request, not by the maintainer; the repeated-question check was run by MiMo, one of the
    two key-writing families, not a third; dates were compared with the registered result on another weighting (now +5.7 to +0.4 and +8.4 to +9.2, both per different question).
  - The followed questions are now one set for all three systems at all four points (251 of 277).

## 2026-12-16 — Paper 3 asks what a memory score measures: one change at a time, and why answers are wrong (v3)
No model call; saved prompts, answers and grades only. Exploratory.
- `experiments/final/score_moves.py` → `results/SCORE_MOVES.{json,md}`: the same memory with one thing changed, paired per question. Prompt: LoCoMo F1 44.0 → 59.6; answering model: LoCoMo J 77.3 → 86.0, F1 51.2 → 59.6; judge: LongMemEval 88.0 → 91.0 (not firm);
  dates: LongMemEval 76.0 → 90.0, LoCoMo J 64.3 → 71.9. A-Mem minus Mem0: −4.6 on LoCoMo, +4.8 on LSREP synthetic, +21.7 private, all firm. Vector minus long context, real: −15.1 inside the window, +31.1 beyond.
- `experiments/final/why_wrong.py` → `results/WHY_WRONG.{json,md}`: was the turn with the right value in the prompt? Real conversations: all of it was there for 64 % of ICE's wrong answers, 44 % of vector search's, 33 % of long context's. Old value given as current: 147 times by the three, the new value's turn in the prompt in 113.
  Mem0, A-Mem and Graphiti on synthetic histories: 52 old values, the new turn there in 7.
- `experiments/final/who_is_asked.py` → `results/WHO_IS_ASKED.json`: LongMemEval's evidence is the assistant's alone in 10.7 % of 479 marked questions; median words user / assistant: real 34 / 426, our synthetic 127 / 76, LongMemEval 42 / 356, LoCoMo 20 either way. Vector search finds 96–100 % of the evidence in replies under 400 words, 67 % at 400–800, 58 % above.
- Read from the systems' own papers (arXiv 2504.19413, 2502.12110, 2501.13956): LongMemEval is only in Zep's, BEAM in none. Overall F1 is computed from their printed categories; they print none.
- LoCoMo's category names differ between Mem0's and A-Mem's tables (TRAPS #178). Paper 2's `locomo_published` table and the sentence built on it still use Mem0's names: to correct when paper 2 is rewritten.
- **Who reviewed the questions, from the exchanges themselves (2026-12-16):** the maintainer ran the review of all five of their own histories' original questions: drop lists for SW and LAP (28 Oct) and findings for B (19 Oct), applied; for A and ICE2 (4 Nov) three separate drop lists, which disagreed, and a Claude model checked each
  disputed question against the conversation and decided. A Claude model alone reviewed the six people's questions and the repeats at the four points that a check had flagged. Paper 3 now says this.
- `experiments/final/what_is_asked.py` → `results/WHAT_IS_ASKED.json`: counts of the test itself. 4,539 questions asked, 1,320 different, each asked 3.4 times on average (at most 9); a key requires 1.3 items and cites 1.4 turns (means); 28 % cite more than one turn.
- The 2,000-token cut, read across benchmarks (no new run): LoCoMo J 77.2 → 77.7 with GPT-4o-mini, 91.0 → 88.4 in this study's own set-up; LSREP −3.4 [−5.1, −1.7] synthetic and −12.6 [−17.8, −7.5] on the maintainer's histories.

## 2026-12-16 — The second-model checks read as one table, and one question traced through ICE (v3)
No model call; FINAL's saved grades and prompts.
- `experiments/final/subset_check.py` → `results/SUBSET_CHECK.json`: 63 questions (S5, S9, B) under two answering models (Muse Spark 1.2, GPT-6 Luna) and two judges (Muse Spark 1.3, Claude Haiku 5.5). ICE minus vector search
  without dates: +7.9 [+1.6, +15.2], +4.8, +1.6, -1.6; only the first is firm. ICE minus long context: +12.7, +12.7, +11.1 (firm), +4.8 (not). Changing the judge moves at most 3 answers of 63. The script checks its totals against FINAL's own report.
  ⚑ Both papers said the subset showed no difference; that holds per history, not for long context over the three together.
- `experiments/final/trace_example.py` → `results/TRACE_EXAMPLE.json`: S4, "Which poet do I admire most?", turn 1175. The meaning search missed the exchange among 102 results; keywords had it sixth, facts first; the reranker put it first of 171.

## 2026-12-16 — A judge for the second answering model, tested against people (v3, revisions 41 to 43)
`experiments/final/mini_judge.py` → `logs/final-run-main/mini-judge-test/`, `results/MINI_JUDGE.json`. Five small OpenAI models graded the 220 answers people had graded (327 verdicts, LSREP's
prompt unchanged), on the free daily allowance (2.5M group, Build tier; nothing paid). Agreement, correct or not: Muse 1.3 90.5%; GPT-4o-mini 80.7; GPT-4.1-mini 78.3; GPT-5.4-mini 84.1; GPT-5.6-luna 88.9; GPT-5.6-terra 90.8.
- Round 1 (the first two) failed: GPT-4.1-mini called 209 of 220 answers correct, 43 times accepting an answer to a never-said question that people rejected. Round 2's rule was written before its grades. Chosen: `gpt-5.6-terra`.
- Terra's errors are Muse's kind: stricter than people (27 times, looser 3), and no firm tilt between ICE and vector search (-5.7 points [-14.8, +3.9]).
- Private text (37 answers, then the author's histories in the run) goes to OpenAI with the maintainer's word, for this run only.
- The run: `logs/run-commands/19-second-model.sh`; started as a two-minute trial on 16 December (182 verdicts saved), then left to the maintainer.
- P20's local vector answers were to the prompts WITHOUT dates, found only when the comparison was designed. The maintainer decided against answering again (revision 43): the run grades the saved
  answers, and is read on all questions and without those about time. A second trial the same evening graded 400 more (S1 to S3) and met the day's free cap; it stopped asking, and nothing was billed.

## 2026-12-16 — Paper 3 after a cold review: the window read from the prompts, both layers counted, the question mix weighed (v3)
No model call; saved prompts, answers and grades only. Exploratory. Prompted by an independent review of paper 3's PDF.
- **CORRECTION, the window split.** `experiments/final/long_window.py` → `results/LONG_WINDOW.json`: the first turn long context's saved prompt holds, per question. The dated prompts had been split by distance (at most 256,000 tokens of conversation back), but printed dates make every turn longer, so 82 of 3,263 questions called "inside" had
  evidence the prompt did not hold, and counted against long context. `union.py` and `evidence_found.py` now read the file. ICE minus long context inside the window: real −2.3 [−5.7, +1.2] → **−3.5 [−7.0, −0.1]**, synthetic −0.2 → **−1.7 [−2.9, −0.6]**, all 19 −0.9 [−2.3, +0.4] → **−2.4 [−3.8, −1.0]**. "No firm difference inside the window" is withdrawn.
  The registered run is untouched (its undated prompts were already split by their packed turns).
- `why_wrong.py`, both layers: every replaced value of a real key is one fact-ledger entry word for word, so the old value's turn is now known for all 212 asks after a change (70 before). Of 147 old values given as current on real histories, **both turns were in the prompt in 100** (ICE 53 of 61; six people 82 of 108). Long context's all / part / none is now real (31 / 12 / 57 %).
- `found_kept_read.py` → `results/FOUND_KEPT_READ.json`, the same questions for all six systems (315 private, 923 synthetic with evidence). Right once everything needed was found, private: A-Mem 79.5 %, ICE 76.0, long context 70.1, vector 67.4, Mem0 29.4, Graphiti 12.6. Old values given on 155 synthetic asks after a change: extracted memories 52, the update in the prompt in 7; raw text 11, in 9.
- `question_mix.py` → `results/QUESTION_MIX.json`. Real questions on one side's words: ICE minus dated vector +13.2 [+9.2, +17.3]; weighted as the synthetic suite (6.9 % about replies) +2.6 [−3.8, +9.1]; the two kinds differ by 17.1 [+8.7, +25.7]. Vector search reaches 67.8 % of the turns behind questions about replies but only 35.4 % of the replies themselves.
  People against the judge, weighted to the suites' mix of answers: 85.0 % (90.5 % on the stratified sample); the author gave 218 of 327 verdicts. LongMemEval, ICE minus dated vector: −6.0 [−13, +1], at 2K −11.1 [−21.2, −2.0] (n 99).
- `breakdowns.building`: WORLD's ledger was in the development records after all (8,513 facts, 6,927 agreed); questions dropped in review now count only those the code had passed.

## 2026-12-19 — Where each memory loses what an answer needs: the systems' audit (v3, Added, exploratory)

`experiments/final/baselines/dump_stores.py` read every final store of Mem0, A-Mem and Graphiti with their own formats (19 LSREP
histories, 57 stores, every record traced to its exchanges, none unmapped; `--locomo`: the ten LoCoMo conversations, every record
with its session, none missing). `experiments/final/systems_audit.py` -> `results/SYSTEMS_AUDIT.{json,md}`. Saved data, no model.
Same questions for all five systems within a suite; a question is placed at the first step it fails.

**LSREP, every cited turn (written / returned / in the first ten pieces / the key's quoted words in the prompt):**

| six people, 1,236 | written | returned | first ten | words kept |
|---|---|---|---|---|
| ICE | by design | 82.1 | 48.7 | 70.6 |
| plain vector | by design | 62.9 | 29.2 | 46.3 |
| A-Mem | 100.0 | 40.2 | 35.0 | 36.7 |
| Mem0 | 94.1 | 41.9 | 41.9 | 0.8 |
| Graphiti | 63.3 | 22.5 | 22.5 | 0.2 |

The author's (688): written A-Mem 100, Mem0 92.9, Graphiti 88.4; returned ICE 82.3, vector 64.1, A-Mem 39.1, Mem0 40.3,
Graphiti 30.2; right 64.5 / 50.5 / 40.7 / 17.9 / 9.0. Synthetic (2,286, keys without quotes): returned 94.4 / 97.3 / 73.0 / 65.6 / 60.7.
- **For all three the largest loss is the search, not the writing:** written but not returned, six people: A-Mem 59.8%, Mem0 52.2%,
  Graphiti 40.9% of questions. Mem0 writes 94% and returns 42%. EvalMem finds the same on LoCoMo (2609.22231).
- **Mem0 and Graphiti keep almost none of the words** (under 1%), by design: they write short statements. Where Mem0 returned the
  turn without the words, it was right 27.9% on the author's (ICE in the same cell 37.2%).
- **Graphiti wrote no fact from 16 to 60% of the six people's exchanges** (DEMAND 60%, NOVEL 44%); the harness skipped 0 to 4 each,
  so most are empty extractions: on DEMAND 57% of its model calls returned 10 tokens or fewer, no errors. With the shared local model.
- Hand-checked: two Mem0 "written, not returned" questions (both turns written; it returned the neighbouring turns) and one
  "words not kept" (the record is a rewrite of the turn).

**LoCoMo, 1,492 questions (every evidence session returned / by chance / every evidence turn / right; Muse 1.2 and 1.3):**
ICE 95.6 / 95.3 / 90.2 / 91.3; ICE 2K 89.5 / 34.2 / 81.6 / 88.5; vector (undated) 97.0 / 97.0 / 96.9 / 80.0; A-Mem 82.4 / 37.5 /
61.1 / 69.0; Mem0 77.1 / 24.7 / — / 74.0; Graphiti 71.0 / 23.1 / — / 55.8. Right when the evidence session was returned / not:
ICE 2K 92.0 / 58.6, A-Mem 77.1 / 31.3, Mem0 85.6 / 35.1, Graphiti 67.1 / 28.2.
- At their own budget ICE and vector hold nearly the whole LoCoMo conversation (the session chance is 95 to 97%), so ICE 2K is the
  fair row beside the three. Every returned Mem0 and Graphiti piece (48,919) and every A-Mem note checked (11,253) traced to a record.
- **The answer's words are a weak measure:** another question's answer is in vector's memory 70.5% of the time, ICE's 51.2%. P50's
  first look (words) is replaced by these rows.
- **Limits:** found is not right; session is coarse (Mem0 and Graphiti cannot be traced to the turn); the three return their search's
  first ten; one shared local model wrote every memory; exploratory.
- **Added the same day: where the evidence session sits, and by question type** (same 1,492 questions). Every evidence session within
  the first 1 / 3 / 5 / 10 pieces: ICE 63.2 / 78.3 / 82.5 / 87.1; ICE 2K 62.3 / 78.0 / 82.4 / 86.8; vector 47.2 / 65.1 / 69.8 / 78.8;
  A-Mem 40.6 / 51.8 / 57.3 / 68.4 (its notes, in its order); Mem0 41.0 / 56.6 / 62.9 / 69.6; Graphiti 40.1 / 58.1 / 63.7 / 71.0. By type,
  multi-hop (263) is where the three lose most: ICE 2K 68.8, A-Mem 57.4, Mem0 46.8, Graphiti 36.9 (single-hop, 833: 97.0 / 89.7 /
  85.6 / 79.6). These measure only what was returned, so they are the same in every LoCoMo answer setup.

## 2026-12-19 — Evidence found at real budgets, re-packed from saved reads (v3, exploratory; no model; TRAPS 186)
parts_budget.py: ice_2k.py's rebuild (ICE's own budget code, proven against FINAL's real 2K reads) at 500-16,000 tokens for every parts
version; every read passes ice_2k's own-budget check first (six people 380/380 each; LoCoMo 1,530/1,532, 2 fail and are left out).
Whole ICE at 2K = 56.7, equal to its real 2K read. Six people, whole ICE minus nothing / the small version (meaning + keywords + reranker)
minus whole ICE: 500 -26.2, 1K -22.1, 2K -15.0, 4K -11.6, 8K -7.8, 16K -4.2 (all firm). LoCoMo: the small version level with whole ICE
at every budget (-0.4 to +0.9). The old cut-based curve ("within two points from 4,000") is withdrawn. Meaning without the reranker
(read tonight, six people): 9.4 at 2K against 41.0 reranked.

## 2026-12-19 — Reviews 2 and 3: real 2K reads, and S9's reranker row (v3, exploratory; no model; TRAPS 186, 187)
- "In 2K" as a cut understates ICE: 380 six-people questions, cut 43.3 vs FINAL's real 2K read 56.7 (vector 29.8 both). Real 2K reads,
  plain vector minus whole ICE (parts_* `real2k_plain_minus_whole`; vector's cut stands for its read): six people -26.9 [-31.6, -22.0]
  (user's words -16.7, assistant's -32.3), LoCoMo -1.7 [-3.1, -0.2], LongMemEval +25.1 [+17.7, +32.4]. Paper 3's flip now uses these.
  The build-up versions' 2K and the budget curve are still cuts (no real reads at those budgets).
- S9 without the reranker (s9_gate.py): 21 questions newly without memory (20 right with whole ICE, 3 without); -8.2 [-12.5, -4.4] on all,
  -2.0 [-5.3, +0.8] on those that kept memory.

## 2026-12-19 — After paper 2's first review: without WORLD, budget curves, exact empties (v3, exploratory; no model)
Saved grades and prompts only.
- `without_world.py` -> results/WITHOUT_WORLD.json: the author's four histories without WORLD: ICE minus vector +12.8 [+6.5, +19.6]
  (512 questions; with WORLD +11.9), at 2K +25.7 [+17.8, +34.1] (with WORLD +20.2). Development reading of WORLD does not inflate the lead.
- parts_real / parts_locomo `curve`: found in the first 500-16,000 tokens (ICE's greedy packing on each version's order). Six people:
  whole ICE 23.8 / 35.9 at 500 / 1,000 against meaning + keywords, reranked 16.3 / 29.1; within two points from 4,000. LoCoMo: level at
  every size; plain vector passes both above 4,000; ICE with a real 2K budget = its full prompt cut at 2K (86.4).
- `switched_off`: reranker-off empties 49 of 380 (six people), 696 of 1,532 (LoCoMo).

## 2026-12-19 — CORRECTION: "meaning alone" was reranked (v3; TRAPS 185)
The build-up's first version `warm_vector` (run 21, run 22, the S9 parts test, and Z2's development build-up) is ICE's meaning search
ORDERED BY THE RERANKING MODEL (arm `vector_only`: other legs off, reranker on; saved units carry reranker scores). Its next step
`add_1_bm25` adds keyword search and switches the reranker off. Labels fixed in parts_real/parts_lme/parts_locomo ("meaning, reranked";
"meaning + keywords, not reranked") and dev_evidence (first step "keyword search in, reranker off"; keys dv-*-add-keywordsearchinrerankeroff).
No number changes. What changes: the entries below that say "meaning alone", "adding keyword search without the reranker makes it worse"
and "keyword search +10.4 on WORLD" read as "one reranked search vs two searches fused without the reranker". A meaning search with no
reranker was never run in any build-up.

## 2026-12-20 — Deferred runs on OpenRouter: six people's five systems, parts at a real 2K, S9's fixed reranker row (v3, Z4, Added)

**Set-up of its own, never mixed with FINAL's.** Reader `or-qwen4a3b-low` (qwen/qwen4-35b-a3b, reasoning effort low, output cap 16,000);
judge `or-glm53flash-low` (z-ai/glm-5.3-flash, reasoning effort low; thinking off is refused by the provider), right/wrong only
(`grade.py --verdicts-only`: no claim checks, no controls). Judge chosen on the human verdicts (`mini_judge.py` round 4,
`results/MINI_JUDGE_GLM.json`: 92.1% agreement, kappa 0.79, inside the 5-point bar).
- **Runs:** `logs/run-commands/26-answers-only.sh` (lane `deferred`, answers only) and `28-verdicts.sh` (lane `vgrade`), 19-20 Dec;
  every stage done, 0 pending errors in all 31 grade folders. Stages `run_final.answers_only_stages()` / `verdict_stages()`.
  Answers in `dfr-answers-*`, verdicts in `vgrade-*` (logs/final-run-main). The night's GLM-default full grades (`grade-dfr-*`) are kept
  apart: STORY and NOVEL feed only the claims side table (`claims_side.py`).
- **What was answered:** six people x ICE, dated vector, Mem0, A-Mem, Graphiti at FINAL's prompts (~7,960 answers); the vector controls
  (answered, not graded); ICE's ten parts versions re-packed at 2,000 tokens by `parts_2k.py` (ice_2k.unit_at_2k; 2,628 answers); S9 whole
  ICE + `loo_rerank_fetch` (`s9_fix.py`: the 27 empty reranker-off prompts read again with memory always fetched; 542 answers).
- **Spend:** OpenRouter ledger $33.69 at the end (it overcounts slightly); the last answering + grading pass $1.59. Earlier in the night a
  full grading with GLM default thinking cost ~$13.8: ~10% of calls ran to the 16,000 cap, came back empty and were re-asked each pass.
- **Results:** `experiments/final/results/DEFERRED_QWEN_GLM.{json,md}` (`deferred_results.py`), ALL_RESULTS Part H. Six people: ICE 60.1,
  vector 47.4, A-Mem 42.4, Mem0 30.7, Graphiti 16.1 (% correct); ICE − vector +12.5 [+8.7, +16.5] on the asks Muse/Muse gave +10.3. Parts
  at 2K: the reranker +20.6 on meaning search; nothing past the small version firm. S9 fixed row − whole ICE +0.0 [−4.0, +3.9].
- **Later the same day** (`logs/run-commands/29-last-accuracy.sh`, lane `last`, `run_final.last_stages`): ICE at 2K (ice_2k rebuild,
  `local-read-l2k-<h>`) + dated vector at 2K on every six-people ask (3,009 answers), and the no-memory floor (`floor_assemble`: the read's
  own recent_only question units, `local-read-floor-<h>`; 1,392 answers); verdicts only, GLM low. 12 grade folders, 0 pending; judge
  replies unparseable on 46 (~1.1%, ungraded). Balance $5.21 -> $1.65 ($3.56). Results: DEFERRED_QWEN_GLM §6.
- **Not run:** the memory systems at four points on the 14 original histories (L2); ICE/vector 2K at the four points of the 14 (L3's
  other half). The controls ran after (below).

### 2026-12-20, last — the six people's no-memory controls; the classifier checked against the six (v3, Z4, Added / exploratory)
- **Controls:** `logs/run-commands/30-controls.sh` (lane `last`, stages `last-controls-*` of `run_final.last_stages()`), one pass,
  every stage done. For each of the six people's 199 prompts that need no memory, each memory's reply (ICE, dated vector, A-Mem,
  Mem0, Graphiti, ICE at 2K, vector at 2K) against the same reader's recent-turns-only reply, blind, both orders, judge GLM 5.3 Flash
  low (`grade.py --controls-only`; a verdict counts when both orders agree). Grade folders `ctl-<step>-<person>`. The judge was
  checked by people on right/wrong verdicts only, not on this comparison. Spend ~$0.62 (balance $1.65 -> $1.03).
- **Results:** DEFERRED_QWEN_GLM §8 (`deferred_results.controls()`). Net (better - worse, points): ICE +10.3, A-Mem +8.6, vector
  +1.5, Mem0 -5.1, ICE 2K -5.1, vector 2K -7.7, none firm; Graphiti -22.4 [-33.2, -11.7]. Paired: ICE - Graphiti +33.5, ICE - Mem0
  +15.5, both firm. ICE fetched memory on 152 of 199. Read beside the synthetic suite's Muse controls (ICE worse on 53.4%), never
  subtracted from them.
- **Determinism:** `deferred_results.cluster_interval` now sorts the families (TRAPS 184 again, in a new script); two runs are
  byte-identical. The replication intervals moved by up to 0.3 points.
- **Classifier and the six people** (`experiments/final/classifier_overlap_six.py` -> `results/CLASSIFIER_SIX_OVERLAP.json`, no
  model call): 0 of the six people's 4,003 user turns over 25 characters are in the 33,197 labelled rows (train, validation, test);
  2 of their 663 questions and control prompts match a row, of 6 and 8 words, from the synthetic and LMSYS sources. The training set's
  23,756 rows: 14,856 public logs (ShareGPT 4,981, LMSYS 4,866, WildChat 5,009), 7,971 the author's chats, 929 synthetic and hand-written.
- **Built, not run (for 21 Dec): the classifier re-read** (`experiments/final/classifier_reread.py`; `run_final.py` stages `clf-reread-train`
  and `clf-reread-<without|same>-<h>`; `logs/run-commands/31-classifier-reread.sh`, lane `clf`). Asked by an outside review: the
  revision-32 check covers the fetch decision, not the intent tags that weight the searches. Two heads retrained by
  `classifier_overlap.py --save-heads logs/final-run-main/clf-reread` (without the test conversations; on every row as noise), checked
  against the published fetch-decision changes before any read; ICE as tested reads FINAL's 408 asks of the five histories again from
  FINAL's saved stores with each head (`CLASSIFIER_MODEL_PATH` set for the reading child only). Evidence only; stores not rebuilt.
  Report `--report` -> `results/CLASSIFIER_REREAD.{json,md}`, void if no classifier probability moved. Dry-tested on the saved reads:
  408 asks paired; identical reads give +0.0 and are refused as not swapped.

## 2026-12-19 — ICE's parts on LoCoMo and LongMemEval, the reranker fix, intervals made order-proof, development recomputed (v3, Added)

**Runs** (`logs/run-commands/22-parts-more.sh`, runner lane `parts_locomo`, 19 Dec 13:44 to 17:10; every stage done, no failures).
Evidence found, nothing answered. Each version fills the budget ICE sets itself; whole ICE, ICE at 2K and plain vector are the saved FINAL reads.
- **The reranker fix** (`live_loo_rerank_fetch` = without the reranker, memory always fetched; TRAPS 183): read only where the switched-off
  version returned nothing, plus 3 checks a history. Where ICE fetched anyway the fixed version is identical: 18 of 18 (six people), 30 of 30
  (LoCoMo). Without the fix the reranker-off version fetched nothing on 49 of 380 six-people questions and 696 of 1,532 LoCoMo questions (45%).
- **Six people** (380, `results/PARTS_REAL.md`): without the reranker, fetched, found 65.2 (whole 85.5, plain vector 64.0); in 2,000 tokens 31.2.
- **LongMemEval-S** (95 of FINAL's 100 with evidence, `parts_lme.py`, `results/PARTS_LME.md`; read with the LIVE decay overlay, not neutral,
  stated in the script): found / in ten / in 2,000 tokens — whole ICE 90.9 / 85.5 / 74.4; meaning + keywords + reranker 96.7 / 92.3 / 77.8;
  without reranker, fetched 90.1 / 81.3 / 61.4; ICE's own 2K reads 70.8; plain vector 99.3 / 88.4 / 95.9 (2,000 tokens, minus whole ICE
  +21.5 [+14.0, +29.1]).
- **LoCoMo** (1,532, ten conversations, `parts_locomo.py`, `results/PARTS_LOCOMO.md`): whole ICE 92.9 / 83.5 / 86.4; meaning alone
  82.1 / 76.2 / 78.0; meaning + keywords 93.5 / 46.9 / 55.7; + reranker 93.5 / 84.4 / 86.9; without reranker, fetched 94.3 / 45.6 / 53.9;
  plain vector (undated; dates do not change what is found) 97.3 / 67.4 / 84.8 (2,000 tokens, minus whole ICE -1.6 [-3.1, -0.2]).
- Plain vector minus whole ICE in the first 2,000 tokens, three tests, no model: LongMemEval +21.5, LoCoMo -1.6, six people -13.6 [-18.1, -8.7].

**Intervals made order-proof.** `parts.paired` collected questions from a set (`a.keys() & b.keys()`), and `who_is_asked.by_reply_length`
looped over a set: Python's string hashing changes the order per process, so the seeded resampling drew different families each run
and interval edges moved (TRAPS 184). Both now sort. Checked by running every interval-making report (19 scripts and `all_results.py`)
under PYTHONHASHSEED 11 and 22: every output identical, ALL_RESULTS's content unchanged (date, commit and the order of two keys only).
Moved once: PARTS.json (58 values; interval edges at most 0.46 points, p-values in the third decimal; no p crosses 0.05, no interval
crosses 0) and WHO_IS_ASKED.json (reply-length intervals). 40 paper keys changed, all interval edges. BREAKDOWNS.md caught up with
53ec790's counting (it had not been regenerated).

**Development evidence recomputed from the raw runs** (`experiments/final/dev_evidence.py` -> `results/DEV_EVIDENCE.{json,md}`; the
generator registers 533 `dv-*` keys). Development, not FINAL: WORLD (B) and C, which ICE was tuned on. Checked against the old notes
(FINDINGS F13/F16, RETESTS R4/R7, P52), row by row in the gitignored PAPERS_PENDING P63:
- Reproduced exactly: Z2's build-up per point (vector leg 48.6 -> keywords 59.2 -> reranker 64.2 ...; plain 60.7), R4's and R7's
  accuracies, R5's judge check (per-point rescoring agrees with grade-2 on 208/230 B, 48/52 C), A12's clusters (19 of 108 answer turns
  out of scope), the codex arms (101/101/102 of 108; 54,767 vs 2,981 tokens), S8's audit.
- Not reproduced: R4's note interval for summaries off (+7.0 [0.0, +13.9]); FINAL's way gives +7.0 [+0.0, +13.8] per question, and
  per family +6.0 [-0.2, +12.6]: borderline. R7's note numbers were per-family means; FINAL's way gives B +12.1 [+5.7, +19.6].
- **The two development histories disagree** on the parts added: keywords B +10.4 [+2.2, +18.6] / C -5.4; facts 0.0 / C -5.3 [-11.2, -1.3];
  turn summaries -5.8 / +6.7. The old "peak after three parts, then down" is B's alone, and part of B's fall is the F1 fault (fixed later).
- Not usable: "disabling the graph won 36 to 17" (20 Aug; withdrawn by the 21 Aug entry: off the production path); "entity names in the
  query changed nothing" (no source found).

## 2026-12-18 — ICE's simpler versions on the six people: evidence found (v3, Added; run 21)

`parts_real.py`, stages `parts-real-<h>`, 17 Dec 21:02 to 18 Dec 20:39 (stopped once at 00:30 in CIRCUIT and
resumed; every unit present). 380 questions, each different question once at its last point; each version fills
the budget ICE sets itself (about 31,000 tokens). Whole ICE and plain vector are the saved FINAL reads.
Report `experiments/final/results/PARTS_REAL.{json,md}`. Evidence found, nothing answered.

| version | found | in its first ten pieces | in its first 2,000 tokens |
|---|---|---|---|
| whole ICE | 85.5 | 51.9 | 43.3 |
| meaning alone | 70.1 | 54.4 | 40.6 |
| meaning + keywords | 52.4 | 35.3 | 14.0 |
| **meaning + keywords + reranker** | **82.5** (-2.9 [-5.4, -0.7]) | **61.4** (+9.5 [+6.0, +13.1]) | 41.0 (-2.3 [-6.0, +1.7]) |
| whole ICE without its reranker | 57.0 | 29.6 | 27.9 |
| plain vector search, messages (dated) | 64.0 | 28.0 | 29.8 |

- **Two searches and the reranker come within 3 points of whole ICE** in what reaches the prompt, and put more of it
  at the top. The rest of ICE (facts, the fetch rule, fading, time search, standing notes) adds 2.9 points, firm and small.
- **Adding keyword search WITHOUT the reranker makes it worse** (70.1 to 52.4): fusion puts first the long exchanges
  both searches find, so a piece's median size doubles (528 to 1,083 tokens) and half as many fit (47 to 22). The
  reranker repairs it (median 561 tokens, 39 pieces). The same in whole ICE: without its reranker 57.0.
- Per person, simple against whole: NOVEL -4.3, STUDENT -9.1 (partly Arabic), DEMAND +1.3, STORY -4.5, CIRCUIT +1.2,
  VIDEO -3.3. The user's words: 79.0 against 78.3; the assistant's: 84.0 against 88.3 (-4.4 [-7.8, -1.2]).
- Agrees with S9's answered parts test (+ reranker 91.5, whole 90.3, not firm), now on real chats, as found evidence.
- **Limits:** found evidence, not right answers; one reranker (ICE's own); fixed order of adding parts.

## 2026-12-17 — Plain search by messages, windows and whole exchanges, with and without ICE's reranker (v3, Added)

`search_unit.py`, stages `search-unit-<h>` and `search-rerank-<h>`, finished 17 Dec 20:59; report
`experiments/final/results/SEARCH_UNIT.{json,md}`. The same encoder, questions and budgets as the saved reads; found
evidence only, nothing answered. Two measures: cited turns reached, and the key's quoted words present in the prompt.
Reranked on the real histories only, not the synthetic ones; windows are not reranked.

**Real histories, 11, 1,924 questions, ICE's own budget (turns / quoted words; ICE minus it in words):**
ICE 89.2 / 80.9 · messages 71.4 / 55.8 · messages reranked 71.2 / 59.5 (+21.5 [+17.6, +25.2]) · 400-word windows
81.2 / 59.0 · exchanges 54.8 / 59.6 · **exchanges reranked 71.8 / 75.9 (+5.0 [+2.3, +7.9])**; in turns ICE is
+17.4 [+14.6, +20.2] ahead of it.

- **Keeping the reply with its question AND reranking closes most of the gap in words** (four fifths: 55.8 to 75.9 of
  80.9); either alone closes 15%. The six people 77.3 against 81.0 (+3.7 [+0.3, +7.2]); the author's 73.4 against
  80.8 (+7.4 [+2.4, +12.4]).
- **The assistant's words:** messages 43.7, exchanges reranked 74.1, ICE 80.7 (+6.6 [+2.7, +10.8]). The user's words:
  77.8 against 82.3 (+4.5 [-0.5, +9.4]).
- **At 2,000 tokens** ICE stays further ahead of reranked exchanges (47.6 against 37.3, +10.3 [+7.1, +13.6]), but for the
  user's own words short pieces beat ICE: messages reranked 61.3 against 46.4 (-14.8 [-22.8, -7.0]).
- **Synthetic, 8, 2,286 questions (turns only):** ICE 94.7, messages 97.8, exchanges 95.7; plain messages are ahead
  (-3.0 [-4.4, -1.8]).
- **Limits:** found evidence, not right answers; "quoted words there" counts a shortened copy as missing. The reranker is ICE's own.
  Reranked messages fill less of the budget (six people: 23,351 tokens against about 29,000), so their row is a little low.

## 2026-12-17 — Paper 2 after a cold review: how ICE reads, and what its reranker is worth (v3)
No model call; saved reads and grades only. Exploratory. `experiments/final/ice_read.py` → `results/ICE_READ.json`.
- **Time before an answer, never reported before:** ICE's whole read took a median of 6.6 s on synthetic histories, 18.9 s on the maintainer's and 45.8 s on the six people's (history medians 3.5 to 80.8 s), one RTX 5090 laptop GPU, other jobs beside it at times. The reranker alone reads 11 to 21 pieces a second there (four samples of 128).
- **The fetch rule alone** said yes to 99.7 % of the questions on the maintainer's histories, whose messages are in the classifier's training set, and to 78.6 % on the six people's; the reranker's check let 20.1 points of the rest through, 1.3 % got no memory. One wider vector search replaced the four in 1 of 4,933 reads.
- 90 % [75, 111] of ICE's lead over dated vector search on real conversations comes from questions answered by the assistant's words alone (net 208 of 230 answers, n 2,131).
- **The reranker, read both ways (PARTS.json):** taking it out of ICE costs 8.9 points; adding it to search by meaning and keywords gives +1.9 [−0.8, +4.6]. ICE without it (81.5) is 8.1 points below those two searches alone (89.6), so ICE's own merging and facts lower the order and the reranker repairs it. Paper 2 had said "only the reranking model moves accuracy".
- The fetch rule of the paper's traced question: p 4.7 %, 45 % after the length term, 62 % with the creative-topic bump. The length alone did not decide, as paper 2 had said.
- `search_unit.py` (runner stages `search-unit-<h>`, `search-rerank-<h>`): plain vector search with whole exchanges, 400-word windows, and the 100 nearest reranked; evidence found only. Control: the saved baseline rebuilt, same evidence found (STORY 59.73 and 59.73). Side finding: the saved dated baseline was cut after its pieces were chosen without dates, so up to 20 % of its budget stayed empty on long messages. Run by the maintainer from 2026-12-16; results to follow.

### 2026-12-17, later — two checks asked for by the joint review (v3; saved prompts and grades, no model call; Exploratory)
`experiments/final/found_kept_read.py` (extended) → `results/FOUND_KEPT_READ.json`, keys `pairs`, `old_rate`, `wrong`, `wrong_all_found`.
- **Outdated answers, with a base rate.** Both values' turns were in the prompt in 100 of the 147 outdated answers of the three raw-text systems on real histories, but also on 425 of all 636 questions after a change. Old value given: 23.5 % with both shown, 22.3 % otherwise (+1.2 [−8.6, +10.9]). Six people alone 33.9 against 21.0 (+12.9 [+1.0, +25.0]), ICE there +23.8 [+2.5, +45.9]. So "both layers were there" is true as a count and is not shown to be the cause; paper 3 now says so.
- **Right once found, on the same questions.** Author's histories: A-Mem against ICE 80.8 and 77.6 (n 125, +3.2 [−5.0, +11.7]); Mem0 against ICE 29.6 and 78.4 (n 125); Mem0 against A-Mem 26.2 and 78.8 (n 80).
- **"Mem0 and Graphiti find the turn" was wrong** in both papers: only 89 of Mem0's 258 and 97 of Graphiti's 286 wrong answers had everything found. All three systems miss about half or more; two also lose the detail of what they find.
- The script's resampling ran over a set, so interval ends moved by up to 0.6 points between runs; it is sorted now and two runs are byte-identical. No count or share changed.


## 2026-12-21 — plain vector search with ICE's reranker at 2K, answered (the review's missing corner)

- **What ran:** `vector_rerank_2k.py` (built 20 Dec, CPU only, saved embeddings and reranker scores) then runner lane `last`, stages
  `vrr2k-*` (`logs/run-commands/32-vector-rerank.sh`): 380 prompts, the six people's last-point questions; Qwen4 35B A3B low answers,
  GLM 5.3 Flash low right/wrong verdicts; OpenRouter, capped at $0.90 over the ledger. 0 ungraded.
- **Controls (all six):** each saved vector 2K prompt rebuilt word for word from its pieces (380/380); the re-derived cosine order finds
  the same evidence as the saved prompts (STORY +1.5, CIRCUIT +1.0, the rest 0.0; identical pieces 93-96%, near-ties swap because the
  cached embeddings came from other batches); the reranked selection finds exactly search_unit.py's recorded evidence (380/380).
- **Result (DEFERRED_QWEN_GLM 4b, % correct at 2K):** messages not reranked 20.9 (377), reranked 33.2; exchanges not reranked 14.0,
  reranked 34.6. Reranker on messages +12.5 [+8.2, +16.7]; on exchanges +20.6 [+15.8, +25.3]. Exchanges minus messages: unreranked -6.9
  [-11.4, -2.6], reranked +1.3 [-3.7, +6.3]. Whole ICE minus reranked messages +6.0 [+1.1, +11.1]; small version +5.0 [+0.0, +10.3].
  **Reading:** the reranker carries the gain on either unit; the exchange unit adds nothing to answers once reranked (it still finds more
  evidence, SEARCH_UNIT). The paper's "a reranker over whole exchanges" claim was narrowed to "a reranker".
- Also 20 Dec (late), fixed and recorded: TRAPS 188 (per-person gaps in points read as fractions) and 189 (four points from a tag only
  added asks carry; now points-map.json). LongMemEval ICE-vector paired interval -6.0 [-13.0, +1.0] added.

## 2026-12-21 — the author's histories read again with a classifier head never trained on them (v3; evidence only; Exploratory)

- **What ran:** `classifier_reread.py --train` (both heads retrained with classifier_overlap.py's recipe: *without* every row of the five
  test conversations; *same*, every row, as the retraining noise), then runner lane `clf` (`logs/run-commands/31-classifier-reread.sh`),
  stages `clf-reread-<head>-<h>`: ICE as tested (`full_default`) reads FINAL's asks of A, SW, LAP, ICE2 and B again from FINAL's saved
  stores with each head; `--report` → `results/CLASSIFIER_REREAD.{json,md}`. No answering model, no judge. Stores NOT rebuilt (written
  with the shipped head); only the read path's classifier is swapped.
- **Control:** the classifier probability differs from the shipped read on 408/408 asks for both heads (the swapped head did the reading).
- **Result (without / noise):** fetch decision changed 4 / 0 (all on A: two questions shipped-fetch to no-fetch, one of them never-said;
  two no-memory controls no-fetch to fetch); selected pieces differ on 161 / 58 of 408; evidence changed on 1 / 0 of 322 asks with
  evidence (A:fam024@275, found 1.0 → 0.0: the retrained head would not fetch; classifier p 0.555 → 0.025). Evidence found −0.3
  [−1.0, +0.0], in ten −0.3, in the first 2K +0.0.
- **Reading:** the classifier's training on the author's chats moves ICE's search weights (intent tags) and so which pieces fill the
  prompt, but not whether the cited turns reach it: one question of 322. It cannot account for ICE's lead on the author's histories
  (+11.9 points ACC). Answers were not re-graded; the write path (stores, facts) used the shipped head and was not redone.
- **Paper:** appendix B's "not read again" sentence replaced by the result (keys `cr-*`, generate_numbers from CLASSIFIER_REREAD.json);
  Limitations now cites 1 of 322. `classifier_reread.py` report gained fetch flips by direction and the evidence-changed count.

## 2026-12-21 — run 19 read out without Muse's six-people grades; the same Muse answers under two judges (v3; Registered, revisions 41–43)

- **What ran:** runner lane `second_judge` (stages `second-qwen-{syn,priv,six}`, `second-muse-{syn,priv}` done; `second-muse-six` at
  103/2,770, OpenAI free allowance, ~3 more mornings), judge GPT-5.6 Terra (`gpt56terra`, chosen by `mini_judge.py`, revision 42).
  Read-out `second_model.py` → `results/SECOND_MODEL.{json,md}`; no model call. New in it: `two_judges()`, Muse 1.2's answers on the 13
  older histories graded by Muse 1.3 (the registered run, `grade-<h>/grades.json`, `full_default` and `bare_vector`) and by Terra.
- **Result:** Qwen3.6 ICE − vector (no dates): synthetic −0.5 [−3.1, +2.1], author's +7.3 [+2.3, +12.5], six people +5.3 [+2.3, +8.4],
  all 11 real +5.7 [+3.1, +8.4]. Same questions, Muse: synthetic +1.3, author's +13.1 [+6.5, +19.8]; change −6.0 [−13.0, +1.0], without
  questions about time −9.1 [−16.7, −1.4]. Two judges on Muse's answers: agreement synthetic 94.6/95.4% (ICE/vector), author's
  89.7/87.1%; Terra stricter on every system; ICE − vector synthetic +1.3 under both, author's +11.1 (own) vs +13.2 (Terra), change
  +2.1 [−2.6, +6.7]. Judge test (MINI_JUDGE): agreement with people 80.7 / 78.3 / 84.1 / 88.9 / 90.8% (4o-mini, 4.1-mini, 5.4-mini,
  5.6 Luna, 5.6 Terra) against Muse 1.3's 90.5%; Terra's ICE−vector tilt −5.7 [−14.8, +3.9].
- **Reading:** ICE's lead on real histories holds with a second answering model and an outside judge; it is smaller with the weaker
  answerer on the author's histories without time questions. The answering model's own-family judge does not favour ICE.
- **Paper:** appendix A tab:run19 + two-judges paragraph (keys `s19-*`, `s19j-*`); appendix I the judge test (`mj2-*`); revisions
  41–43 in the log; tab:second (GPT-6 Luna subset) removed. Muse's six-people cells read "being graded" until `second-muse-six` ends:
  then rerun `second_model.py`, `generate_numbers.py`, build.

## 2026-12-21 — the single paper's public release: GitHub, Zenodo, Hugging Face (v3; no model call)

- **What was released:** GitHub release `rashomon-v1` (paper PDF whole and split at the appendix, the v3 classifier
  `ice_v3_classifier.pt` = `models/classifier/ice_classifier_v4_schema2.pt`, sha256 `532474db…462c`, `SHA256SUMS`), archived
  by Zenodo as version DOI `10.5281/zenodo.25495599`. Hugging Face collection "Rashomon Recall (ICE v3)":
  - `Deepnar/ice-v3-classifier` — the checkpoint byte for byte, `label_schema.json`, `config.json`, and a standalone
    `inference.py` (V2 template verbatim, `Qwen/Qwen3-Embedding-0.6B` at revision `97b0c614…`); checked against ICE's own
    classifier at `v3-z3-freeze` on 5 prompts: maximum probability difference 0, tags identical.
  - `Deepnar/lsrep` — 118 files, 65 MB: S1–S9 (plan, conversation `logs/final-synth/<S>/originals.json`, asks, keys
    `<S>.final-occurrences.json`, ledger, families, controls, the four-point asks and keys) and the six public histories
    (conversation `logs/final-real/<h>/originals.json`, ledger, families, asks and keys from `logs/final-fourpoint/<h>/*-union.json`,
    never-said), `real_people/MANIFEST.json`, `DERIVED.sha256`. 4,900 + 4,319 turns; 1,174 + 1,494 synthetic keys, 1,390 six-people keys.
  - `Deepnar/rashomon-recall-runs` — every run file of those 15 histories: from `logs/final-run-main` the folder-level
    `answers.jsonl`, `grades.json`, `index.json`, `status.json` and every `units/**/*.json`; from `logs/z4-run-main` Mem0, A-Mem
    and Graphiti's `local-z4-wrap*` units and prompt sets, `cloud-answers-z4*` answers and `grade-z4*` grades. 80,063 files,
    59.4 GB, packed one `tar.zst` per history (zstd -12, 2.0 GB); `FOLDERS.json` maps 677 folders (412 with the runner's title).
    Local copy: `logs/hf-release/runs/`.
- **Checks:** each repo created private, every file's SHA-256 compared with the local copy after upload (0 mismatches), then
  made public and fetched anonymously (HTTP 200). Scans before publishing: no API-key, token or home-path pattern; the only
  email address in the run archives is a public trade-show address inside a six-people conversation; every question id in
  the run files belongs to one of the 15 histories; masked names (`logs/real-people/names.json`) not published. Not
  released: the author's histories, memory stores, the public-benchmark runs.

## 2026-12-23 — run 19 complete: Muse's six-people answers under the outside judge (v3; Registered, revisions 41–43)

- **What ran:** `second-muse-six`, the last stage of runner lane `second_judge`: Muse Spark 1.2's saved answers on the six people, ICE
  (`full_default`) and vector search with dates (`bare_dated`), 2,770 verdicts to give, judge GPT-5.6 Terra, prompt policy
  `ice-z2-ledger-merge-2` as in the rest of the run. 21 to 23 December; free allowance, then about $5 of credits.
  `second_model.py` now also reads the two judges on the six people (own judge: `grade-real-<h>`).
- **Result, same questions for all four cells:**

  | histories | questions | Qwen3.6: ICE − vector | Muse: ICE − vector | change |
  |---|---|---|---|---|
  | six people | 1,342 | +5.1 [+2.1, +8.2] | +10.4 [+6.4, +14.5] | −5.3 [−9.2, −1.4] |
  | without questions about time (the one to quote, revision 43) | 1,153 | +6.0 [+2.5, +9.5] | +11.0 [+6.6, +15.6] | −5.0 [−9.2, −0.9] |
  | all 11 real | 1,678 | +5.5 [+2.9, +8.2] | +11.0 [+7.5, +14.5] | −5.4 [−8.8, −2.0] |
  | without questions about time | 1,429 | +6.3 [+3.3, +9.4] | +12.1 [+8.4, +16.0] | −5.8 [−9.5, −2.2] |

  Two judges on Muse's six-people answers, 1,381 questions: agreement 89.7% (ICE), 92.0% (vector); ICE − vector +10.1 [+6.1, +14.3] under
  Muse's own judge, +10.8 [+6.9, +14.8] under Terra, change +0.7 [−1.6, +3.0].
- **Checked before it went into the paper:** all four cells recomputed from the grade files by separate code (another seed, 20,000 draws):
  the same points, interval ends within 0.2; no duplicate verdict, every stage finished, one prompt policy; ICE ahead for each of the six
  under both answering models; alone, firm under both only for STORY. Left out: 4 vector verdicts of this stage that could not be read (0.3 points at
  most) and the questions whose Qwen vector prompt was too long (24 on STUDENT).
- **What it does not show:** on the six people the answering model is not the only difference, since Muse's vector search had dates and
  Qwen3.6's none; hence the reading without questions about time.
- **Reading:** the lead on real histories holds with a second answering model and an outside judge, at about half its size with the weaker model.
- **Paper (v2):** tab:run19 filled, its paragraph, the two-judges paragraph and the sentence in sec:trust rewritten, the row in tab:notrun removed.

## 2026-12-23 — every sampled answer judged by two people: the pooled numbers in the paper, and a script that missed them (v3; Added)

- **What:** the second grader's verdicts on the 110 answers only the author had judged (22 December, `second-rest-verdicts.json`) reach the
  paper: 437 verdicts on 220 answers, 90.2% [86.5, 93.4] with the judge (v1: 327, 90.5%); the two people agree on 200 of 217.
- **Fault found and fixed:** `question_mix.py::agreement` (the share weighted to the suites' mix) read only the second grader's first file, so it
  stayed on 327 verdicts. It now takes `human_sample.second_verdicts()`, every file: **86.3%** weighted (85.0% before).
- **New:** `HUMAN_ALL.json` `private_by_person`: on the 37 answers about the author's histories the author agrees with the judge on 23 (judge
  stricter 14, looser 0), the second person on 28 (8, 1). The judge's strictness there is not only the author's view.
- **Paper (v2):** "the author alone graded" and "never erring the other way" were no longer true and are gone; the author gave half of the verdicts
  (218 of 437), not two thirds; how both graders searched the passages is said in appendix I. The judge tests (MINI_JUDGE and the Qwen
  set-up's) keep the verdicts they were chosen on (327 and 290).

## 2026-12-23 — 50 of ICE's 1,619 reads for the six people went out unranked (v3; found while testing fading, R3)

**What happened.** On 8 December the reranker ran out of GPU memory during the reads of CIRCUIT, VIDEO and STORY
(`retrieval_rerank_degraded reason=OutOfMemoryError` in `local-read-<H>.log`). ICE then kept the fused order, as it is built to,
and logged a warning; the read counted as done. Reads affected: CIRCUIT 35 of 301, VIDEO 13 of 235, STORY 2 of 293. The 2K reads
were rebuilt from the same rankings, so the same 50 are affected there. Not affected: the author's and the synthetic histories
(0 of 3,598 at full size, 0 of 3,290 at 2K) and LongMemEval's reads (0 of 92 with memory; its 184 warnings fell in the replay).

**What it does to the published numbers** (`experiments/final/unranked_reads.py`, saved grades, no model; 47 of the 50 have both grades):

| ICE minus vector search, six people | all reads | without the unranked | only the unranked |
|---|--:|--:|--:|
| 2K, Qwen4 and GLM | +17.4 [+13.5, +21.4] | +17.9 [+13.8, +22.0] | +4.3 [-10.2, +19.1] |
| full size, Qwen4 and GLM | +12.7 [+8.8, +16.7] | +13.3 [+9.3, +17.4] | -4.3 [-17.0, +6.5] |
| full size, Muse | +10.2 [+6.0, +14.3] | +11.2 [+7.0, +15.4] | -19.1 [-32.0, -6.5] |

The fault ran against ICE; no conclusion changes. **What this does not show:** what the 47 would have scored ranked (they were not
read again), nor that the 50 are a fair sample (dense histories with long replies are where memory ran out). Every other table built on ICE's
reads of these three people (evidence found, whose words, parts) contains them and was not recomputed.

## 2026-12-23 — five rules for fading, by evidence found (ICE v4 decision, on v3 stores; R3 step 3; Exploratory)

**Run.** `logs/ice-work-2026-12-22/fade.py` (results `fade-<H>.json`, summary `fade-sum.py`): each history's last FINAL checkpoint restored into its own
database, every exchange's score recalculated from the replay's event log under a rule (`experiments/z2/decay_overlay.py`; the shipped rule
reproduced all six stores exactly), the same questions read again. 240 questions with cited turns, 40 a history: S4, S9, VIDEO, STUDENT, CIRCUIT, DEMAND.
Lift: +0.02 a use, at most +0.10. Reranker: the same model through `ice-server`'s batching. Intervals resample question families. No answering model, no judge.

**Result.** No fading minus fading: found +3.0 [+1.0, +5.4] (12 better, 3 worse), first 8K +4.8 [+1.9, +7.8], first 2K +7.0 [+4.0, +10.3]; needed turns
over 300 exchanges old +4.5 [+1.4, +7.9] (146 questions). Lift that fades minus no fading: +0.2 [0.0, +0.7]; +0.2 [-1.0, +1.5] at 2K. The table is in ROADMAP R3.

**Checks.** The shipped rule against FINAL's saved reads: the same share found on S4, S9, STUDENT and DEMAND; VIDEO 79.2 against 78.0 and CIRCUIT 78.4 against 74.6,
where FINAL's reads were partly unranked (entry above). A second round first started on a store the first had changed; its reads were dropped and it was rerun from restored checkpoints.

**What this does not show.** Whether answers improve on the six people (not answered); anything beyond a year; another size of lift.

## 2026-12-26 — the person's exact words in place of a fact, counted; and how much of the running chat a prompt holds (ICE v4 work, on v3 stores; R3 steps 4 and 4b; Exploratory)

**Exact words, run.** `logs/ice-work-2026-12-22/exact.py` (reads), `exactsum.py` (counting), `exactshow.py` (table). 150 questions of the six WildChat people. Each stored fact is shown as today, or replaced by the passage it was
taken from, with who said it, when, and whether it was replaced still in front. Same ranking, same memory size. A fact whose exchange is shown whole beside it is left out. No model.

**Result**, share of the words of the needed passages that are in the memory:

| Shown | first 2K | 4K | 8K | 16K |
|---|--:|--:|--:|--:|
| the fact, as today | 36.0 | 46.1 | 57.5 | 66.5 |
| no facts at all | 36.5 | 47.2 | 57.5 | 65.8 |
| its exact quote instead | 43.0 | 50.2 | 59.3 | 68.1 |
| the quote with two sentences either side | 43.7 | 50.1 | 60.1 | 69.2 |
| the quote with 300 tokens either side | 42.4 | 50.0 | 57.6 | 68.9 |
| the fact and its quote | 41.6 | 50.2 | 58.4 | 67.6 |

Joining passages of one exchange (`m1`, `m2`, `m4`) did no better than two plain sentences either side.

**What this does not show.** Whether answers improve. The count looks for the original words, so a fact that says the same in other words earns nothing: it favours the quote by construction. No intervals were computed. 300 answers
(fact against two sentences, 4K, Qwen3.6 35B-A3B, `exq.json`) are written and wait for the free judge.

**The running chat, run.** `window2.py`, 60 random messages from each of the six people, classification left out. ICE keeps 3.5K to 5.3K tokens for the chat itself, one exchange at most 35% of that. The exchange just before the message was
whole in the prompt for 251 of 360 messages (STORY 49, NOVEL 54, VIDEO 33, CIRCUIT 28, STUDENT 49, DEMAND 38 of 60 each), the whole sitting for 100 of 360. A shortened exchange was also left out of the search, so its missing part could not come back.
**What this does not show:** that the shortened part was needed. 204 answers with and without 16,000 tokens of the chat word for word (`hyread.json`, 102 cases) wait for the same judge.

## 2026-12-26 — decisions noticed without fixed phrases, and the model that plays the coding agent (ICE v4; R3 2.2 and 2.3; Exploratory)

**Decisions, run.** `decide23.py`, `decide23b.py`, `other23.py` (log `decide-c.txt`), gemma4:e4b, temperature 0, one pass. Two sets written for this: the 20 earlier exchanges of the test project in `ice-server`'s `tests/coding` (13 settle something), and
18 others (another project, German, commit messages, one rule said in three ways), written before any wording was tried.

| | noticed | a rule where nothing was settled |
|---|--:|--:|
| about 40 fixed English phrases, as before (first set, whole pipeline) | 0 of 13 | 0 of 7 |
| the model says first what kind of exchange it was, then the rules | 12 of 13 and 8 of 9 | 2 of 7 and 1 of 9 |

0.75 s an exchange. The same model asked for the rules straight away made some up in 9 of the 16.
**Corrected after reading:** the log says 9 of 10 and 0 of 8 for the second set. "Maybe we should move to TypeScript at some point" was marked as settling something and does not, so it is counted here on the other side.
**What this does not show.** Real coding sessions: both sets are written by us, 38 exchanges. The wording was chosen on the first set. Whether an agent works better for it is the coding test's question.

**The agent's model, run.** `pick22.sh`, four tasks of `tests/coding` with the notes in `AGENTS.md`, one try each, in Codex: `inkling-2-mini:26b-a5b` 4 of 4 (36 to 75 s), Qwen3.6-35B-A3B 2 of 4 (6 to 26 s); `gpt-oss` breaks its tool calls in Ollama.
Four tasks choose a model for the test; they do not rank the models. Inkling had looped on LSREP answers in December ([MODELS.md](MODELS.md)): this is another job.

**Followed the same evening: the wording had been tried outside ICE's own path.** In the real store the rule about one file was missing, twice, though the trial found it. ICE's shared model call puts "You output exactly one JSON object and nothing else." in front; the trial had not.
A third set of 24 exchanges (12 repairs that taught something, 12 that settle nothing) was written before anything was changed (`third23.py`), and all three sets then run through ICE's own function (`decide23c.py`):

| through ICE's own function | rules noticed, of 35 | a rule where nothing was settled, of 27 |
|---|--:|--:|
| as written in the afternoon | 24 | 1 |
| without that sentence (the schema forces the form anyway) | 30 | 5 |
| and "a repair showed something that is still true afterwards" added: **kept** | 31 | 4 |

A rule read out of an exchange may say "the file" and not which. Asking the model to name it: no change. A field of its own for what the rule is about: names it, but one rule of 31 came back turned round. Kept instead: each rule is shown under the beginning of what the person said then.
**What this does not show.** All three sets are written by us; the four extra rules are counted, not judged.

## 2026-12-26 — finding a passage in a project's own documents (ICE v4; R3 2.5; Exploratory)

**Run.** `pick25.py` drew passages at random (seed 25) from the documents of Pi (43 files), T3 Code (89) and `ice-server` (5); a question in other words was written for each usable one before any search had run; `find25.py` cut, embedded and searched them (Qwen3-Embedding-0.6B, words and meaning, then ICE's reranker). 34 questions, 1,394 passages at 350 tokens.
Right is only the one passage the question was written from.

| passages of about | among the 20 looked at | within the first 1,000 / 2,000 / 4,000 tokens after the reranker |
|---|--:|--:|
| 200 tokens | 23 | 18 / 21 / 22 |
| **350 tokens: kept** | 26 | 18 / 22 / 24 |
| 550 tokens | 27 | 15 / 17 / 22 |

By words alone 17, by meaning alone 26 at 350. About 100 passages a second on the card, 6 ms a search, half a second to rerank twenty.
**What this does not show.** Whether another passage answers as well: some of the eight misses have the right file first. Whether answers get better. 34 questions do not separate 26 from 27.

## 2026-12-26 — does ICE's memory help a coding agent (ICE v4; R3 2.2 and 2.3; Exploratory)

**Run.** `tests/coding` in `ice-server`: 20 earlier exchanges of a small made-up shop project go into ICE through its own path, then 12 tasks in Codex with `inkling-2-mini:26b-a5b`, shut in a box, new home folder each time, checked by hidden tests. Nine tasks need something said earlier, three do not.
Four situations: no memory; the agent may ask ICE; ICE's memory put in front of the task; all rules written by hand into `AGENTS.md`. `chain22.sh`, `chain26.sh`.

| | right | tokens read, mean | seconds, mean |
|---|--:|--:|--:|
| no memory | 6 of 24 | 113,061 | 86 |
| asks ICE, decisions by fixed phrases | 11 of 12 | 118,078 | 76 |
| asks ICE, decisions by the model | 22 of 24 | 127,005 | 72 |
| the same with the final wording and the project's documents | 12 of 12 | 123,604 | 64 |
| memory in front, decisions by fixed phrases | 11 of 12 | 83,281 | 45 |
| memory in front, decisions by the model | 21 of 24 | 80,876 | 50 |
| the same with the final wording and the project's documents | 11 of 12 | 77,197 | 49 |
| rules written by hand | 24 of 24 | 88,348 | 43 |

**Decided from it.** A hook does not put memory in front of the message: it was not more often right, and ICE stays quiet where an agent works. It would read about a third fewer tokens, so it stays worth another look.
**Open fault.** `accountant` with the memory in front was wrong in all three tries of the new way. In the last one the rule was there, but the older fact "she wants tabs so that she can paste it" stood beside it as the person's own word, and the agent followed that.
**What this does not show.** One small project written by us, one local model, one or two tries a task: the ways of using ICE are not told apart, only memory from no memory. The agent had written three notes into ICE itself during the 24 tries; two were deleted after the first round of twelve had passed them.
