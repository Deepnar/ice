# Z4 — the published memory systems through LSREP (paper 3's protocol)

> **Closed 2026-12-21 — a record now, not a plan:** Z4 ran on the synthetic suite and the five private histories; on the six public histories and at the four points only in part. The experiments are finished; results in
> `experiments/final/results/ALL_RESULTS.md`, the run record in [PROVENANCE](../PROVENANCE.md), the paper in `experiments/paper_single/`.

**Status: SEALED 2026-11-14 by the maintainer — before any Z4 exchange was ingested** (drafted
2026-11-07; Z4 confirmed 2026-11-14; §8's decisions answered, the pre-seal audit of §6 done on the real
inputs). From here it changes only by **numbered revisions**, each recorded below with its date and
reason, as FINAL's pre-registration. The live slice (§8) is a check of the sealed protocol, not a change
to it. Roadmap: [Z4](../ROADMAP.md#z4).
Version: **v3**. Z4 measures Graphiti, Mem0 and A-Mem, not ICE; ICE's numbers come from FINAL
(`v3-z3-freeze`) and are not re-run.

## 1. What Z4 is

**Paper 3 is an evaluation paper about LSREP — not a competition (maintainer, 2026-11-14).** Its
subject is the protocol: what checkpointed questions with an evolving answer key, no-memory controls
and source-grounded grading reveal about a memory system that other benchmarks do not. Graphiti, Mem0,
A-Mem (and ICE, from FINAL) are the systems LSREP is demonstrated on, not rivals to beat. Every choice
gives each system its best fair footing and holds everything but the memory fixed; results are reported
as what LSREP shows about each system, in neutral words — no "ICE beats X" framing, in the paper, the
spec or any session's summary. (Paper 2, ICE v3, cites these numbers; it is ICE's paper, not paper 3.)

LSREP is a **protocol**, not ICE's way of doing anything. Each memory system keeps its memory **its
own way**: it ingests the conversation and searches its store as its own documentation says. Everything
else is the protocol's, done by the runner, identically for every system and identically to FINAL:

| The protocol's (runner, same for all) | The system's (its own way) |
|---|---|
| which conversations, in what order, on what clock | how a turn becomes memory (extraction, notes, graph) |
| when a question is asked (its checkpoint) and what may be known then | how its store is searched for a question |
| the questions, repeats and no-memory controls | which memories it returns (top 10, as in FINAL's LoCoMo) |
| the answer prompt, the answerer, the judges, the measures | its own LLM calls, on FINAL's background model, at temperature 0 (§4) |

One set of numbers, reported identically in paper 2 (ICE v3) and paper 3 (LSREP); paper 2 cites paper 3.

## 2. Data — exactly FINAL's

- **Synthetic:** S1–S9 (`logs/final-synth/<id>/originals.json`, 4,900 exchanges). S9 stays in as a normal
  conversation; the synthetic headline is reported **with and without S9**.
- **Private:** B, A, SW, LAP, ICE2 (`experiments/z2/histories.py` paths, 1,969 exchanges, ~2.5M tokens).
  Results are on the originals, which are not released (roadmap Z4: verification under a
  confidentiality agreement; the redacted release is re-scored after paper 3).
- **Questions:** the very files FINAL read — `logs/final-questions/B/asks.json` for B,
  `HISTORIES[h].path("asks")` for the rest: the same questions, repeats and no-memory controls, the
  same answer-key-defect drops. Nothing is re-derived for Z4.
- **Clock:** `experiments/z2/clock.table()` — the same sessions and turn times FINAL's replay used,
  so every checkpoint lands on the same session end.

## 3. The checkpoint rule (the protocol's core)

At checkpoint *T* (a session's last turn) a system's store holds **exactly turns 1..T**, ingested in
order, each at its declared time. Every ask whose `checkpoint_turn` is *T* is searched **before turn
T+1 is ingested**. This is what FINAL's ICE store saw at `cp-T` (`experiments/z2/replay.py`), and it
is LSREP's evolving answer key: a question asked twice at two checkpoints may have two right answers.

## 4. Each system, its own way

- **Model:** FINAL's background model `gemma4:e4b`, temperature 0 **for every system** (Graphiti's
  library default is 1 and its config set none — Z4 sets 0, `lsrep.TEMPERATURE`; decided 2026-11-14: the
  model is already substituted, so decoding is held fixed like ICE's own calls and only the memory differs),
  through Ollama, with its context
  window set **explicitly to its full 131,072 tokens** (an Ollama tag `gemma4-e4b-z4` with
  `PARAMETER num_ctx 131072`, same weights) and recorded. Ollama's default here is 32,768, and Ollama
  **cuts an over-window prompt silently** — so the setting is ours to fix, never left to the server.
- **Thinking.** Gemma 4 thinks before answering unless a call turns it off, and decides per prompt
  whether to. ICE's background calls and Graphiti's calls set `reasoning_effort: "none"`
  (`lsrep.GRAPHITI_REASONING_EFFORT`); A-Mem's call path (LiteLLM → `/api/generate`) elicits none.
  Mem0's own Ollama client passes no thinking setting (Mem0 2.2.1's `reasoning_effort` option is not
  sent to Ollama), so its first Z4 run thought on every call (PROVENANCE 2026-11-26). **Re-run with
  thinking off (maintainer, 2026-11-28):** its client's chat call gets `think=False`
  (`lsrep.MEM0_THINK`), Ollama's own switch — so every system's model work is thinking-off, as ICE's.
  The thinking-on run is kept aside, not used. (PROVENANCE 2026-11-28.)
- **Embedders:** each system's own documented local one (Graphiti, Mem0: `nomic-embed-text` via
  Ollama; A-Mem: `all-MiniLM-L6-v2` on CPU), as in FINAL's LoCoMo run. Library versions: the
  `experiments/final/baselines/uv.lock` pins.
- **Unit of ingest: one exchange** (the user's message and the assistant's reply), at the time it
  happened — how each system is fed in live use. Graphiti: one `add_episode` per exchange
  (`EpisodeType.message`, `user:` / `assistant:` lines, `reference_time` = the exchange's time);
  Mem0: one `add` per exchange, the person as its `user_id` (it remembers facts about its user);
  A-Mem: one note per message, as in FINAL's LoCoMo run. *Why not whole sessions (FINAL's LoCoMo
  unit):* an LSREP session is 25 exchanges on the declared clock — our construction — and in ICE2
  averages ~82K tokens, so some sessions alone exceed the window; no single exchange in any private
  history does (rough count, characters ÷ 4). LoCoMo keeps its FINAL unit (sessions ≤ ~1,650 tokens).
- **Search:** each system's own search with the raw question, its top 10 (`MEMORIES`), as in FINAL's
  LoCoMo run. Mem0's date patch (`session_clock`) and Graphiti's counted list repair carry over
  unchanged from `run_baseline.py`.

## 5. Failures are results, never fixed for a system

- An exchange a system cannot ingest is retried 3 times, then **recorded as skipped with its reason**;
  ingestion continues. Reported per system and history: exchanges ingested / skipped / cut.
- **A hang is a failure too** (maintainer, 2026-11-28). A step that runs 20 min with no model reply
  and no step finished is ended from outside: the search runs in a worker process under a supervisor,
  which kills it, records the step (`hung.jsonl`) and restarts it from the last snapshot. A step hung
  twice is not tried again — an exchange is recorded as skipped (`hung: …`), a search is saved as an
  empty hit marked `failed` (graded as retrieved nothing). Reported per history in `done.json`
  (`hangs`, `searches_hung`). A hung store open or snapshot save cannot be skipped: it stops the
  stage. (PROVENANCE 2026-11-28; TRAPS 163.)
- **Cuts are counted, not assumed absent:** the runner captures the Ollama server log for the whole
  run (the journal keeps ~30 minutes here) and counts requests logged `truncated = 1` per stage; each
  exchange's size is also counted before it is handed over.
- Counted repairs and fallbacks (Graphiti's wrapped list, A-Mem's empty-JSON fallbacks) are reported
  as in FINAL. No other change to any system's code or prompts.

## 6. Answer, grade, measure — FINAL's path

- **Answer prompt:** FINAL's `recent_only` unit for the same ask (`logs/final-run-main/local-read-<h>`,
  found through `read_passes.unit_path`), with the system's memories in the evidence position —
  exactly as plain search (`bare_vector`) and FINAL's LoCoMo baselines. ICE and each system then differ
  **only in the memory**.
- **Checked on the real inputs (2026-11-14, before sealing):** Z4 reads the same asks files as FINAL's
  reads (byte-identical, 14 histories), 1,698 asks, every one on a session end of FINAL's clock and every
  one with FINAL's `recent_only` frame; on 70 sampled asks a wrapped prompt equals FINAL's `bare_vector`
  prompt in every message but the evidence text (same position, same header and acknowledgement).
  Answerer Muse 1.2 and judge Muse 1.3, as FINAL.
- **No-memory controls (fixed 2026-11-14):** a system's folder holds only its own replies, so grade.py's
  controls had no `recent_only` reply to compare with and would have come out **empty** for every system
  while ICE has them. grade.py now takes `--baseline-units/--baseline-answers` (FINAL's read and answers of
  the history): FINAL's recent-only control replies join the controls and their planned count, nothing
  else — the comparison ICE's conditions get, and FINAL's LoCoMo baselines already get. All 178 control
  asks have a complete FINAL recent-only reply.
- Answerer, grading (grade-2), judges, cloud streaming: FINAL's — **LSREP's grader**, unchanged but
  for one list: its memory check (do the retrieved pieces carry the answer; context precision) now
  names the three systems beside plain search.
- **Each piece carries its source turns, from the system's OWN record** (read at search time, nothing
  in a system changed): Graphiti — the episodes each fact lists (exact, often several); Mem0 — its own
  ADD/UPDATE history, stamped at the exchange's time on FINAL's clock (every exchange's time is unique
  in all 14 histories, so a stamp names one exchange); A-Mem — the note each piece is, one note per
  message (its search block cut at its own note boundaries; joined, the pieces are exactly its block).
  Piece tokens are characters ÷ 4 — precision is a share within one system, so the scale cancels.
- Measures: FINAL pre-registration §2's LSREP measures, and revision 12's SCA parts, per system,
  beside ICE's and plain search's from FINAL. No new primary test is claimed for ICE here; the systems
  are comparisons (FINAL §4's standing).

## 7. Running it

- `experiments/z4/run_z4.py` on the runner framework (`run --only`, `status --watch`): per system and
  history a local **search** stage (ingest + checkpoint searches), a **wrap** stage (needs FINAL's
  read of that history), then cloud answers and grades through `run_final`'s stages.
- **Stop is safe anywhere.** The store is saved after each checkpoint's questions are searched; a stop
  goes back to the last saved checkpoint and continues from its next turn — never one turn twice into
  one store. Saved hits are kept.
- **GPU (revised by the maintainer 2026-11-14):** Z4's local part may run **beside FINAL's LongMemEval-S
  once BEAM 500K's replay and read are done** — in BEAM's place, the same trade FINAL already makes
  (three model clients share the GPU; more work done in total). It never starts while BEAM runs. Before
  the Z4 tag is first loaded: at least 8 GB of GPU memory free (measured 2026-11-14: Ollama 4.95 GB,
  BEAM 3.3 GB, each LongMemEval worker 3.4 GB of 24.5 GB; ~11 GB free once BEAM ends; the tag's 2 ×
  131,072-token q4 cache estimated at ~5–6 GB with its weights). After loading: FINAL's `gemma4:e4b`
  still loaded, at least 2 GB free (a LongMemEval worker restarted without room puts its embedder on the
  CPU — FINAL's 14 Nov Wi-Fi incident), and LongMemEval's turn meter still moving. If any fails, the tag
  is unloaded (`keep_alive` 0) and Z4 waits for LongMemEval to finish. Only the local part runs then:
  `experiments/z4/part.py --part local` lists it.
- **Cloud order (FINAL revision 15):** Z4's answers and grades are tier 3 — after FINAL's main results
  and its special cases, before the second-model checks (`part.py --part cloud`). The one exception is
  the live slice's few calls below. Cost sized 2026-11-14 from FINAL's billed price ($0.10 / 1M input,
  $0.20 / 1M output): ~5,094 answers, ~$6–13, and their grades ~$10–14 — ~$16–27 in all.
- Before the full
  run: one live slice (the first checkpoints of S3) through the runner's own command, **every phase**
  (search, wrap, answer, grade) — TRAPS 154, 157 — and its timing sizes the run. LoCoMo's 2,951 short
  exchanges took Graphiti 6.5 h, A-Mem 6.0 h, Mem0 3.0 h; Z4 is ~2.3× the exchanges and far more text.
- Health checks by hand, as FINAL's revision 11.

## 8. Decided, and still open

**Decided (maintainer, 2026-11-07):** LSREP is the protocol and the memory is each system's own (§1);
ingest is **one exchange at a time** (§4). **Run order** (left to the implementer): one system through
every history before the next — Mem0, A-Mem, Graphiti (LoCoMo's ingest times, fastest first) — and
within a system the shortest history first, so a failure shows early and cheaply.

**Built (branch `z4-lsrep-baselines`, 2026-11-07):** `experiments/final/baselines/lsrep.py` (the
checkpoint loop over `run_baseline.py`'s plugs), `experiments/z4/run_z4.py` (the runner),
`tests/smoke/test_z4_lsrep.py`, `experiments/final/baselines/check_sources.py`. Only the three systems
run: plain search, recent-only and long context are FINAL's and are not repeated. Checked on the real inputs: all 14 histories' 1,698 asks land on
session ends of FINAL's clock (6,869 exchanges; B's 154 asks = FINAL's).

**Decided (maintainer, 2026-11-14):** Graphiti at **temperature 0** in Z4, as every other system and
ICE. FINAL's LoCoMo Graphiti run went at the library default 1 and is **kept as run, not redone** — FINAL
pre-registration revision 16 records it; paper 2's LoCoMo table says so beside the cited Z4 numbers.

**Run from the worktree:** its `logs` is a link to main's `logs` (FINAL's reads, the asks, the backup), and
`experiments/final/baselines/.venv` a link to main's baselines environment; both are git-excluded. The
"keep it under logs/" privacy checks compared a resolved path with the unresolved `logs`, so they refused
paths under the linked `logs`; **Z4's cloud answers did use one** (`answers.py`, found by the slice
2026-11-21 — the earlier "no Z4 code path uses that guard" was wrong). Fixed for every such check and
`private_logs.under_logs` (both sides resolved; outside paths and `..` still refused); 16 older v3
tests still fail in the worktree on paths printed relative to the checkout, pass in main.

**Open before the full run:**
1. The live slice (§7), every phase, through `run_z4.py run --limit`; its rates replace the meter's
   30 s/step guess.
2. **Grading a system's units.** Decided (maintainer, 2026-11-07): LSREP's grader, with each system's own
   source record (§6). Built and checked on the installed libraries (`check_sources.py`) and through the
   grader's own memory-check code (fakes). Still owed: the whole grader on a system's units in the
   slice, every phase, before `GRADE_CHECKED` is set.
3. S9's asks (`experiments/synth/plans/S9.asks.json`) are derived and gitignored: the runner reads
   them from main's checkout, where FINAL's prep wrote them.
