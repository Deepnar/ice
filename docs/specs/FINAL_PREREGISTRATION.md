# FINAL — pre-registration, revision 2 (APPROVED by the maintainer, 2026-10-26)

> **Closed 2026-12-21 — a record now, not a plan:** FINAL ran under this pre-registration (its last revision is the one in force). The experiments are finished; results in
> `experiments/final/results/ALL_RESULTS.md`, the run record in [PROVENANCE](../PROVENANCE.md), the paper in `experiments/paper_single/`.

**Status: revision 2 approved 2026-10-26** (revision 1 used the judge's 1–5 score as the headline;
replaced before anything ran — 1–5 saturates: most answers in every condition score 4–5).
Amended before anything ran, 2026-10-27: models (§1, Z3 D13) and paper 1's measures (§4).
Fixed before FINAL runs; nothing here changes after the first FINAL answer is graded. A change
after that is a new revision, reported beside the first (Z3 D11 item 3).
Roster and machinery: [FINAL_experiments.md](FINAL_experiments.md) §2.1, [Z3_DECISIONS.md](Z3_DECISIONS.md).

**Revision 3 — APPROVED by the maintainer 2026-10-29, from Z2's evidence, before any FINAL answer** ([Z2 FINDINGS](../../experiments/z2/results/FINDINGS.md) F12, [RETESTS](../../experiments/z2/results/RETESTS.md)):
- **Judge rubric grade-2.** M1's definition is unchanged — the judge's *correct* — but the
  rubric now defines it: every REQUIRED item present with SOURCES' values and no superseded value
  as current; details beyond REQUIRED never lower the grade (they go to the claim check, which
  feeds M2). SOURCES carry each passage's date. Z2 showed grade-1 marking 65% of partials and
  206 "incorrect" answers down with every required point covered — over half of ICE's gap to
  plain search on B.
- **A judge check gates FINAL's grading** (RETESTS R5): planted panel, a 250-answer sample graded
  by both rubrics, invariance to a true extra detail; a rubric defect found there is fixed before
  anything is graded.
- **The freeze (§1) waits for RETESTS R7** — the fix pass measured on B and C under grade-2 —
  and records the defaults of the switches built from Z2's findings (`retrieval_rerank_candidates`
  / `retrieval_rerank_keep_unranked`, `retrieval_evidence_order`, `retrieval_rerank_original_margin`).

**Revision 4 — APPROVED by the maintainer 2026-10-31, before any FINAL answer:** **ICE2 joins
LSREP private** — the 331-pair chat that continues C's project (the next chat after C hit its
context limit; ~1.09M tokens, the same shape as C's 1.13M — long pasted specifications and code,
15 user turns over 2,000 words), replayed alone into its own store like every private history.
Why: it is a human-written, paste-heavy technical history, a kind the synthetic set cannot
reproduce, and of C's type without being C — C itself stays out (Z2 measured and fixed against
it). No conversation is repeated: every ICE2 question is asked of ICE2's own store, and none of
its turns appears in C. Disclosed plainly: **it was added after Z2's results on C were seen**;
it was never used for tuning, Z2 or any fix; its first 17 pairs were in paper 1's corpus file
(the earlier export held only those) but in none of paper 1's evaluated histories. It partly
reverses the 2026-10-26 drop of the *stitched* ICE chat: one chat, not the stitched series, at
~$1 of ground-truth work rather than ~4.8M tokens of ledger. Its ground truth goes through the
same chain and the maintainer's review as A, SW and LAP. The private suite's detectable
difference moves from 6.4 to ≈5.4 points (§3 table).

**Revision 5 — APPROVED by the maintainer 2026-11-01, before any FINAL answer:** **the memory
decision is measured, and LoCoMo is never dropped.** Why: ICE's gate exists to skip memory when a
message needs none, and FINAL measured neither side of that choice. Z2 (v3) found both sides failing:
the gate withheld memory from about a third of LongMemEval's questions (FINDINGS F4; R10's reranker
rescue answers it), and inside running chats it fetched on 33 of 34 of B's no-memory controls (median
~17K memory tokens) and on 1,118 of 1,119 of B's replayed turns. Added:
- **Four named measures** (§2 table): **MDM** misses, **MDF** false alarms, **NMH** no-memory harm,
  **POS** the position contrast (paper 1's token-crossover table, extended).
- **No-memory questions everywhere ICE's own data allows:** the private histories keep their
  controls (`questions.py` control prompts — one per checkpoint, four kinds: general knowledge, a
  self-contained task, small talk, a follow-up answerable from the recent turns; written in the
  history's style, checked by the other writer family); **S1–S8 get the same controls** (S9 keeps
  its gate questions); the synthetic plans' quiet turns (~10%, `no_memory_turns`) give MDF on turns
  from the replay's per-turn gate record. Sized from measured calls before generating (TRAPS 148).
- **Public suites** (LongMemEval-S, BEAM, LoCoMo): every question needs memory (an abstention
  question too — knowing a thing was never said takes memory), so they report MDM only, split by
  each benchmark's own question types, in a table of its own; their own scores are untouched.
- **The memory systems on no-memory messages:** ~10 controls per LoCoMo conversation (~100), made
  by the same machine; ICE (full and 2K), Graphiti, Mem0 and A-Mem each answer them; reported: the
  memory tokens each hands the model, MDF for ICE (the others always search) and NMH for all. A
  separate table; Mem0's-protocol LoCoMo scores are unchanged.
- **Metadata on every read:** the gate's breakdown (each term — classifier prior, bias, length
  pressure, word list, creative, low confidence, timescope, coding) and the memory read's wall
  seconds, beside the prompt and memory tokens already recorded.
- **LoCoMo leaves the drop order (§5):** it is the benchmark the other memory systems are compared
  on, and the one most memory papers report.

**Revision 6 — APPROVED by the maintainer 2026-11-03, before any FINAL answer** ([Z2 FINDINGS](../../experiments/z2/results/FINDINGS.md) F27):
- **The claim check sees dates; a minute-dated claim is decided by the clock, then on that turn only**
  (run 1, 2026-11-03: the batched check still got ~1 dated claim in 4 wrong, both ways). Code
  decides whether a turn exists at the claim's minute (none: invented); the judge then reads only
  that turn and judges content. Its passages carry the date the system saw (UTC), a claim naming
  a turn's time is shown that turn, and a date is supported only by a passage of that date stating
  the claim. SCA's "nothing invented", ICR and the hallucination non-inferiority test (§3) rest on
  it; on B the undated check could not tell a true dated claim from a real date on the wrong content (run 1: of ICE's 49 minute-dated claims, 7 true, 33 misattached).
- **The no-memory judge (NMH) is told the assistant has a memory it cannot see**: a mention of the
  user's past is never counted as invented; it counts against a reply only when it is unrelated to
  the message, crowds out the answer or lengthens it without adding to it. NMH's definition (worse
  than recent-only, blind, both orders) is unchanged.
- Both are checked in Z3 judging run 1 with planted cases before FINAL grades anything (RETESTS R5).

**Revision 7 — APPROVED by the maintainer 2026-11-03, before any FINAL answer** ([Z2 FINDINGS](../../experiments/z2/results/FINDINGS.md) F27):
- **BEAM is judged by BEAM's own protocol, verbatim** (its repository's prompt, one rubric nugget per
  call; event ordering by normalised tau-b, as BEAM's report counts it), FINAL's judge labelled
  non-official — as LoCoMo uses Mem0's prompt. It replaces this pre-registration's paraphrase.
- **Context precision (§4) is a share of prompt memory tokens**, not of pieces: the share of
  tokens in pieces carrying a required item (and carrying a wrong or outdated one), for ICE and
  `bare_vector` alike — "independent of fragment length" as §4 states it; piece shares reported beside.
- **The fidelity audit sees each source turn once, with its recorded time**; a statement a part
  reply leaves without a verdict is not judged, never unsupported.
- BEAM's judge is checked on planted answers in Z3 judging run 1 before FINAL grades anything.

**Revision 8 — APPROVED by the maintainer 2026-11-04, before any FINAL answer** (RETESTS R3/R4 result):
- **The claim check, the never-said check and the forward walk read every message whole**, as
  overlapping 1,500-character passages (`questions.passage_index`). They had searched messages by
  their opening and shown them cut (3,000 / 1,500 characters): shown the claim's own passage, the
  judge found 25–36% of the "invented" claims stated. The claim search also ranks passages by shared
  words beside meaning, and **both claim judges require every specific detail to match** (numbers,
  names, titles, who said or did it): with "meaning, not wording" alone they accepted 15 of 30 true
  claims with one detail changed; now 25 of 30 rejected, 2 of 60 true claims wrongly rejected (B).
  Hallucination numbers before this revision are not comparable with FINAL's.
- **Recall@k and precision@k are reported as supplementary columns**, computed afterwards from the
  saved ranked lists (no new run): the share of an answer's cited turns among the first k ranked
  pieces (k = 5, 10, 20), for ICE and `bare_vector`. Stated beside them, in their own words: ICE fills
  a token budget with pieces of very different sizes (a one-line fact, a whole message), so "the
  first k" differs between systems; the primary retrieval measure stays evidence recall at the
  budget (§4).
- **Parts switched off at the freeze leave S9's parts test** (Z3_DECISIONS D9 rule 4): turn summaries
  in reads (R4), the fold and batch summaries, procedures (D9) — off by default, their leave-one-out
  and build-up steps would read exactly the step before. Leave-one-out keeps bm25, reranker, codex,
  gate, temporal, maintenance; the build-up bm25 → reranker → codex → gate → temporal.
- **Turn summaries are read back on beside full ICE on S9** (`addback_summaries`, one read per S9
  question) — not a build-up step: full ICE stays the system without them. Its effect is the add-back
  minus full ICE, signed like a leave-one-out (positive = showing summaries helps), reported in the
  fidelity table as "off in full ICE; added back". It tests R4's choice (B +7.0, C +2.7, in-sample) on a
  history nothing was tuned on. The fold, batch summaries and procedures are not read back: their
  writers are off in FINAL's replay, so S9's store holds none.

**Revision 9 — APPROVED by the maintainer 2026-11-05, before any FINAL answer:** **FINAL's local phase
starts right after the freeze, during the research briefing's feedback window; the briefing gates the cloud
phase instead of the local one.** The GPU would otherwise sit idle that week; feedback can still change
anything, at the cost of a re-run.
- **Nothing FINAL produces is looked at until the window closes** — no answers or grades, and no read
  output either (evidence coverage, prompt sizes, memory-gate decisions): only the runner's counts (turns
  replayed, contexts read). Any change the feedback brings is then made blind to FINAL's data.
- **The cloud is held** — no answer, no grade, no Go Plus — until the window closes. Preparation's cloud
  calls (writing the synthetic no-memory messages) make inputs, not results, and may run.
- **Feedback that changes the design:** a change to ICE restarts the local phase from scratch; a change to
  questions, measures, conditions or baselines re-runs only the stages it touches (replays, most of the GPU
  time, usually survive). Each is recorded as a revision here.
- **The window** closes 14 days after the briefing is sent, or earlier once every reply is in; FINAL then
  goes on with what came in.
- Commands: local `experiments/final/local_lanes.py --lanes 2` (preparation, then replays and reads in two
  GPU lanes); cloud `experiments/final/stream_cloud.py` once the window closes — it catches up on every
  checkpoint already read.

**Revision 10 — APPROVED by the maintainer 2026-11-05, before any FINAL answer** (RETESTS R7): **S9 reads full
ICE once more with a memory-use sentence in its system prompt** (`instr_relevance`; `memory_use_instruction=
"relevance"`, off in the frozen system): use the remembered context only where it bears on the message; when
the message needs none, answer without it; if asked about something the history and context do not contain,
say plainly it was not discussed or unknown rather than guess. R7 found memory answering never-said questions
(B 53% vs 80% with no memory) and intruding into messages that need none, and ICE's prompt asks for answers
"in deep detail, drawing on the given context" with no such sentence. Scored like the summaries add-back
(sentence on minus full ICE, positive = helps) on S9's questions, its never-said questions and its no-memory
messages; an ablation that is reported, not adopted. S9's parts test: 15 reads a question.

**Revision 11 — APPROVED by the maintainer 2026-11-05, before any FINAL answer:** **blind integrity checks
during the local phase.** Counts alone cannot show a stage writing broken output (empty prompts, a background
model failing on every turn, a read missing its question), and the local phase runs about two weeks before
anything is graded. So the run is checked by hand — never by the runner — whenever the maintainer asks:
`experiments/final/health.py` plus a manual look at the same plumbing. It reports **PASS/FAIL per rule and
operational counts only**: runner processes alive and logs moving; stored turns = replayed turns; every
stored turn embedded; switched-off parts wrote nothing; facts being written; failure-type warnings ≤ 2% of
turns; every read unit parses, has a prompt, holds its ask, ran with the frozen settings, and every ask was
read under the same conditions; GPU and background model up. **Never reported**, by the script or by hand:
evidence coverage, prompt sizes, memory-gate rates, fragment counts, answers or grades (revision 9's sealed
set). A FAIL is traced in that stage's log: a runner or harness bug re-runs the stages it touched; a bug in
ICE itself restarts the local phase from scratch (revision 9). The check was shown to fail on planted
breakage (a corrupt unit, a prompt without its ask, a wrong rescue setting, a missing condition, a missing
store) before its first use on FINAL.

**Revision 12 — APPROVED by the maintainer 2026-11-06, before any FINAL answer** (external feedback on the
research briefing, the first reply of the feedback window): **reporting and judge validation only; nothing
read or replayed changes.**
- **SCA's parts are reported beside SCA.** Per suite and condition, the share of answers failing SCA for
  each reason — judged not correct, an outdated value, an invented claim, no decline on a never-said
  question — with an answer counted under every reason it fails (rows can overlap; the combined SCA is
  unchanged). This shows where a system succeeds or fails, which one combined score hides.
- **The blind human check of the judge is stratified, never-said first.** The judge-vs-maintainer sample
  (§4) draws, blind to condition: at least 50 answers to never-said questions (all of them if fewer),
  50 answers whose claim check found an invented claim and 50 where it found none, spread evenly over
  `full_default`, `bare_vector` and `long_context`. Agreement (exact, kappa, 95% interval) is reported per
  stratum, never pooled away. Disagreement on never-said answers is reported as a limit of NSR and SCA, not
  corrected after the fact. Human grades still never enter an aggregate.

**Revision 13 — APPROVED by the maintainer 2026-11-09, before any FINAL answer:** **cloud answers may start
before the feedback window closes; grading, and any look at what FINAL produced, still wait for it.** The
cloud plan (Go Plus) is metered in 5-hour, weekly and monthly allowances: a week's unused allowance is lost,
and the monthly one resets about 4 December. Holding all cloud work until the window closes leaves about two
and a half weekly allowances before that reset instead of three and a half, and answering — the long-context
prompts above all — is most of FINAL's cloud tokens. Revision 9's hold is narrowed to grading:
- **What may start, from 13 November:** only the answer stages (`cloud-answers-<history>`) of histories whose
  read passes are complete, run by name in their own lane
  (`run_final.py run --name main --lane cloud --only cloud-answers-…`). Not `stream_cloud.py`, which grades
  as it answers.
- **Still held until the window closes:** every grade stage (correctness, claims, controls, ranking, context
  credit), the audits, the cloud-answerer subset and the cross-family judge, and `stream_cloud.py`.
- **Blindness is unchanged** (revisions 9 and 11): no answer is read — by the maintainer or an assistant —
  until the window closes; checks report counts only (answers written, failures), never content.
- **Feedback still changes the experiment.** A reply before the window closes that changes a question, a
  condition, a prompt frame, the answerer or a baseline discards and re-answers exactly the stages it touches,
  recorded as a revision; the allowance spent on discarded answers is an accepted cost. A change to measures,
  judging or reporting costs nothing, since nothing is graded yet.
- **The window itself is unchanged:** it closes on 20 November — the date the briefing gave its readers — or
  earlier once every reply is in. One reply so far (revision 12).

**Revision 14 — APPROVED by the maintainer 2026-11-14, before any LongMemEval-S answer:** **all 100
LongMemEval-S questions are replayed; a question asked on its history's last day is asked just after the
replayed history.** The replay dropped as "never replayable" any question whose time was not after the
replayed history's end — 23 of the pinned 100 (11 of the 26 temporal-reasoning), found 2026-11-13 when the
stage was first metered in turns; §1's "100 instances" was not being met, and the stage could never have
finished. All 23 are asked on the same calendar day as their last session: in 9 the question comes minutes
after that session starts and the 2-minute turn spacing pushed the session past it; in 14 LongMemEval dates
1–44 same-day sessions after the question (some of them answer sessions). From now on:
- A question on its history's last day is asked 2 minutes after the replayed history's last turn — always
  on its own date (median move 268 minutes, at most 1,283; 2 not moved). Where the 2-minute spacing would
  carry that past midnight, the question's turns are spaced 60, 30 or 10 seconds apart instead (6 of the
  23); `done.json` records `question_time_moved_minutes` and `turn_gap_seconds` for every question.
- The 77 questions already replayable are unchanged byte for byte (layouts compared old vs new); none is
  re-run. A history reaching a later day than its question stays never-replayable (none in the slice).
- Reported per question type with the moved questions marked, so a reader can drop them.

**Revision 15 — APPROVED by the maintainer 2026-11-14:** **the cloud work runs in a fixed order of
importance; nothing is dropped.** The plan's allowance is metered (revision 13), and the remaining FINAL
work was sized at ~$45–65 against $22 left in the month, so what runs first is a decision:
1. **Main results** — the answers to every main condition, then the background audits and the grades.
2. **Special cases, at the end of FINAL** — the long/full-context conditions (`long_context`,
   LongMemEval-S's `full_context` and `all_evidence`) and the BEAM full-history upper bound: their answers
   go into the same answer folders afterwards, and a second grading pass scores only them, into the same
   reports (each grader takes `--exclude-conditions` on the first pass; a rerun scores only what is
   missing). Where these answers already exist (our histories; part of BEAM 128K) they are graded in the
   second pass.
3. **Z4** (paper 3's memory systems through LSREP) — confirmed by the maintainer the same day.
4. **Second-model checks, last** — the cloud-answerer subset and the cross-family judge. They test the
   main result's dependence on one model family; they are not the main result.
Results, conditions, judges and measures are unchanged. `experiments/final/cloud_tier.py --tier` lists each
tier's runnable stages; revision 13's answer list (`ready_answers.py`) now offers tier 1 only.

**Revision 16 — recorded 2026-11-14, maintainer's decision: a deviation found, kept as run.** §4 (the
LoCoMo baselines) states each system's model calls run at temperature 0. **Graphiti's did not**: its
`LLMConfig` set no temperature, so graphiti-core 0.31.2 used its default, **1**, for the whole LoCoMo
ingest and search (Mem0 and A-Mem did run at 0). Found 2026-11-14 while auditing Z4, before any LoCoMo
baseline answer. The maintainer's decision: **not re-run** — FINAL and Z4 are different papers' setups.
Graphiti's LoCoMo numbers are reported as run, with this sentence beside them: "Graphiti ran at its
library's default temperature (1); Mem0, A-Mem and ICE at 0." Z4 (paper 3) runs Graphiti at 0, so where
paper 2 cites Z4 beside this LoCoMo table, the note says the two differ in this one setting.

**Revision 17 — APPROVED by the maintainer 2026-11-15, before any FINAL grade:** **the feedback window
closes when the cloud has no answer left to run, if that comes before 20 November; answering runs before
grading.** One reply came in (revision 12); the maintainer expects no further replies, and holding the
grades to 20 November would leave the cloud idle once the answers run out. Revision 13's hold and
revision 15's order change only this far:
- **Order of the cloud work:** every answer stage that can run comes first — the main answers (revision
  15 tier 1), then the special-case answers whose reads exist (BEAM 128K and 500K and LoCoMo long/full
  context, the BEAM full-history upper bound: build, then answers). LongMemEval-S's answers (main and
  special) run when its replay finishes; they are not split to answer finished questions early.
- **Grading starts when no answer stage is runnable** (or on 20 November, whichever is first), in
  revision 15's order: audits and main grades, then the special grades; Z4 and the second-model checks
  keep their places.
- **Blindness still holds until 20 November** (or until every reply is in): grades are written, but no
  answer, grade or report is read — by the maintainer or an assistant — before then; checks report counts
  and failures only. So a late reply still lands on an unseen experiment.
- **A late reply still changes the experiment**, as revision 13 says: a change to a question, condition,
  prompt frame, answerer or baseline re-answers and re-grades exactly the stages it touches; a change to
  measures, judging or reporting re-grades them. The cost of grades redone is accepted.
Results, conditions, judges and measures are unchanged; only when grading starts moves.

**Revision 18 — APPROVED by the maintainer 2026-11-21: a setup fault found, the baseline re-run.** §4's
LoCoMo Mem0 baseline ran on an install missing two optional pieces mem0ai 2.2.1 uses when present:
**spaCy** (`mem0ai[nlp]`) — without it Mem0 extracts no entities and does not lemmatize its keyword
text — and **fastembed**, its BM25 encoder — without it Mem0's keyword search is disabled. So the
LoCoMo Mem0 run searched by vector alone; its own logs said so ("fastembed not installed - BM25 keyword
search disabled"). Found 2026-11-21 in Z4's live slice, from those log lines; the decision rests on the
cause, not on any result. Unlike revision 16's one setting, a whole search leg was off, which weakens
the baseline in ICE's favour. **Decision: re-run Mem0's LoCoMo baseline in full** (ingest and search,
the wrap, answers, grades) on the completed install — mem0ai 2.2.1 unchanged, plus spaCy 3.8 with
`en_core_web_sm` 3.8.0 and fastembed, no other package changed — after Z4's local runs. The re-run is
the reported Mem0 result; the first run is kept, never deleted or overwritten (the re-run writes new
folders), and reported beside it — a sentence, or its own column in the LoCoMo table.
Graphiti stays as revision 16 recorded it. Before Z4's full run, A-Mem and Graphiti get the same check
(every optional piece, fallback and disabled feature in their logs and installs); anything found is
recorded as its own revision.

**Revision 19 — recorded 2026-11-29 at the maintainer's request, before the re-run starts: how revision
18's Mem0 re-run is run, and what was checked first.** No result of either run has been read.
- **Identical to the first run (2–3 Nov), checked against its code, install and logs:** the Mem0 path
  is the same code — `run_baseline.Mem0Memory` (config, ingest, search) and the `LoCoMoSearch` stage
  are unchanged since the first run (it ran from the fix-pass worktree at `eefb3b7`; `main` differs
  only in other systems' code and in tooling). Same packages: mem0ai 2.2.1, qdrant-client 1.20.0,
  ollama 0.6.3. Same models and server: `gemma4:e4b` (digest `c6eb396dbd59`, unchanged since
  2026-08-12), `nomic-embed-text` (`0a109f422b47`, since 2026-10-27), Ollama 0.32.13. Mem0's calls at
  temperature 0. **Thinking as in the first run**: Mem0's Ollama client sends no thinking setting on
  LoCoMo, so Gemma decides per prompt, as it did (maintainer, 2026-11-29: LoCoMo is re-run as it ran;
  only Z4's Mem0 turns thinking off, Z4 spec §4 — so the two Mem0 runs differ in this one setting,
  and a note says so where paper 2 cites Z4 beside LoCoMo). The wrap reads the same ICE `recent_only`
  units the first run's wraps were built from (all three systems' wraps rebuilt 2026-11-13).
- **The only change, the two missing pieces, checked working (2026-11-29)** with `run_baseline`'s own
  Mem0 config on a throwaway store, the LLM pointed at a model that does not exist so no model ran:
  spaCy lemmatizes stored text and queries; fastembed's BM25 encoder (`Qdrant/bm25`, snapshot
  `22b8d2af`, fetched by fastembed on first use) loads, every insert carries a BM25 sparse vector, and
  keyword search returns the matching memory; a full `add` (its extraction reply supplied in the test)
  links spaCy's entities (4 for 2 facts) into Mem0's entity store, and one search's score carries all
  three signals (semantic 0.77, BM25 0.31, entity boost 0.5). The first run's log shows both pieces
  missing ("spaCy is not installed", "BM25 keyword search disabled"); its search was semantic only.
- **Scheduling is the same too:** one lane takes the 10 conversations one at a time, as the first run
  did (Mem0 alone ~3 h: conv-26 to conv-49 on 2 Nov 21:40 – 3 Nov 00:22, conv-50 on 3 Nov 12:35 –
  12:53). The runner's `--only` names only the whole LoCoMo group, and its lock is per lane, not per
  conversation, so lanes cannot split one group. Ollama's `OLLAMA_NUM_PARALLEL` is 6 (it was 2); one
  lane sends one model request at a time. It starts only after Z4's local runs (TRAPS 159: one Ollama cannot
  hold `gemma4:e4b` and Z4's tag together).
- **The first run is kept intact** — its search, wrap, cloud answer and grade folders and logs for all
  10 conversations (80 items) — in `logs/final-first-run-mem0-locomo_2026-11-03/`, so the re-run
  writes fresh folders under the stage names and the first run stays beside it for revision 18's
  report. The re-run's answers and grades are cloud work and wait for the cloud to resume.

**Revision 20 — DECIDED by the maintainer 2026-11-30, before any second-model call: the two models of
the second-model checks (§6), on the cloud.** No second-model answer or verdict exists yet.
- **Cloud, not local.** The local plan (a Nemotron answerer, a Qwen judge) is not used for FINAL; a
  local version may run later, beside the redacted-release re-run.
- **Answerer of the cloud-answerer subset: GPT-6 Luna** (`gpt-6-luna`, OpenAI family; OpenCode Go
  Responses API; the existing `luna` role, `SUBSET_ANSWERER = "cloud:luna"`). Its answer settings are
  the role's own from Z2 (D7: 4,000-token output reserve, reasoning included), unchanged. The 225
  contexts are as designed (25 asks each from S9, B, S5 × full ICE, plain vector, long context); its
  1,050,000-token window holds every long-context prompt (B's average 219K). Graded by Muse 1.3 like
  the main answers.
- **Cross-family judge: Claude Haiku 5.5** (`claude-haiku-5-5`, Anthropic family; OpenCode Go chat
  completions; role `haiku`, `CROSS_JUDGE = "haiku"`). No temperature is sent — the model refuses one
  (both models answered one test call on 2026-11-30). Its thinking is left at the provider's default.
  It gives verdicts only, on ~450 answers (Muse 1.2's and Luna's on the 225 contexts).
- **Haiku is deliberately NOT qualified on ICE's planted controls** (Z2 D6a, which §6 said the judge
  would pass first). The maintainer's reason: the second judge is there to be independent of the
  instrument it cross-checks; qualifying it against our own controls would make it agree with our
  judge by construction. Its agreement with Muse 1.3 is reported as measured, never tuned.
- **Order:** these stages run alongside the remaining cloud work instead of last. Revision 15 ordered
  the cloud tiers for budget; the whole remainder now prices at ~$15–25, so the order no longer
  protects anything.

**Revision 21 — DECIDED by the maintainer 2026-11-30: a grading fault found; every synthetic-history grade
is redone with the evidence passages.** Results are still blind; no score was read to find or size this.
- **The fault:** the synthetic answer keys (S1–S9) cite their passages by turn and role, without the text,
  and the grader passes the judge only citations that carry text — so every grade-phase judge call on S1–S9
  went out with SOURCES empty (TRAPS 164). The judge still had REQUIRED (the facts a correct answer holds)
  and graded from it; what it could not do was check a value or a date against the conversation. Every
  condition and system was graded the same way. Shown by rebuilding the judge inputs and matching the
  recorded call identities (S9 5,130/5,130); the private histories' grades carried their passages (B
  479/479) and are unaffected, as are LoCoMo (its own grader) and LongMemEval.
- **The fix:** each turn-only citation is given that side of that turn from the history itself; a key that
  cites passages can no longer reach the judge without them (the grader stops instead).
- **Re-graded, nothing else changed:** the same answers, judges (Muse 1.3; Claude Haiku 5.5 for the
  cross-family checks), prompts and settings, on 52 stages — FINAL's S1–S9 main, special and repeat
  grades, the second-model checks on S9 and S5, and Z4's three memory systems on S1–S9. Calls whose input
  did not change are reused. A 66-answer check changed 1 verdict (2%).
- **The first grades are kept** — every affected folder, sha256-checked, in
  `logs/backup-grades-sources-empty_2026-11-30` — and the papers report the re-graded numbers, with this
  revision and the measured size of the change beside them.
- **Done 2026-11-30:** all 52 stages re-graded, nothing pending, no judge reply reports empty SOURCES;
  613 of 13,323 verdicts (4.6%) changed label — FINAL 4.1%, Z4 5.1%, second-model checks 12.1%
  (PROVENANCE 2026-11-30).

**Revision 22 — DECIDED by the maintainer 2026-12-01, AFTER the results were opened: a claim-check fault
found by §4's human check; the flagged claims are checked again.** Post-hoc, and said so wherever it is used.
- **The fault:** the claim check (behind SCA's "nothing invented" and ICR) shows its judge one pool of at
  most 36 passages per answer, shared by all of that answer's claims (~8), so the passage stating a claim
  is often never shown and "not found" is recorded as invented. In §4's blind sample the maintainer found
  94 of 105 decidable "confirmed invented" flags stated in the conversation; accepted claims were stated
  250 times of 251 (ALL_RESULTS D2). Every condition and system was checked the same way.
- **The fix, one variable — the evidence shown (option 3, decided 2026-12-01 before any re-check call):**
  the same judge (Muse 1.3, both cloud keys) and the same claim prompt, word for word, asked again about
  the flagged claims only, at most 4 a call, each with its 8 nearest ledger entries, and shown **what the
  answerer saw, as the original conversation**: every turn the answer's prompt carried anything from —
  the recent turns it was given and every retrieved piece's source turns — each as its passage nearest
  the claims (a long paste is not shown whole), up to 120 passages. A model-written piece (an ICE codex
  fact; a Mem0, A-Mem or Graphiti memory) is never shown itself, only the turn it came from, so a claim
  copied from a wrong note is still checked against what was said; text with no source turn (ICE's two
  persistent-context slots) is left out — the strict direction. **Long context** saw ~143k tokens of raw
  conversation per answer, so its claims are shown instead the turns its context pieces point to (up to
  4 passages) and their 12 nearest passages. Whole conversations were ruled out (ICE2 and B run to ~1M
  tokens); so was a cheaper decision model (Jev 1.14), dropped by the maintainer. Minute-dated claims
  (decided by code, not the passage cap) and accepted claims are left as they are; answers and grades are
  unchanged (`experiments/final/claim_recheck.py`, policy `ice-final-claim-recheck-2`).
- **Validated first, against a bar fixed before any re-check call:** on the human sample it must clear
  at least two thirds of the flags the maintainer marked stated and at most 3 of the 11 marked not stated;
  the full re-check (8,457 calls, FINAL + Z4 LSREP) runs only after a pass (runner stages
  `recheck-claims-sample`, then `recheck-claims`).
- **Result, 2026-12-01 — the validation FAILED; the full re-check did not run.** On the human sample
  (107 calls, all finished, none given up) it cleared **18 of the 94** flags the maintainer marked stated
  (bar: ≥63) and **0 of the 11** marked not stated. Rebuilt prompts show two causes: the evidence often
  lacked the proof (33 of the 77 still-flagged stated claims were long context, searched rather than shown
  its 143k-token view; only 9 had ≥70% of their word pairs in what the judge saw, against 27 in the whole
  conversation), and where it was shown the judge still often rejected a paraphrase under "every detail
  must match". Its "found" verdicts were all right (0 real inventions cleared). Per this revision, SCA is
  reported as the human-calibrated range (ALL_RESULTS D3); the failed validation is reported with it.
- **Decision, maintainer 2026-12-01 — the re-check is closed; SCA is reported as a band.** Claims the check
  accepted count as supported (stated 250 times of 251 in the human labels). Each flagged claim is judged
  by mechanical rules over all ~15,600 flags (`experiments/final/sca_mechanical.py`: names and numbers,
  word pairs, word pairs with GLiNER entities, NLI entailment, and their safe union), each rule validated
  on the human labels; SCA is given from "every flag real" (judged) through each rule to "no flag real"
  (core), with one estimate — each flag counted real with the probability the labels give for its
  stratum — and its interval. That a judge shown the answerer's whole view still failed is reported as a
  finding about LLM-judged claim checks.
- **Both reported:** the first claim verdicts stay in every grades.json; the re-checked ones sit beside them
  (`claims-recheck.json`). Papers give SCA and ICR re-checked, with the judged values, this revision and
  the validation result beside them. If it does not pass, SCA is reported as the human-calibrated range
  (ALL_RESULTS D3) instead.

**Revision 23 — DECIDED by the maintainer 2026-12-02, AFTER the results were opened: ICE on LoCoMo
with Mem0's short-answer protocol, an external reference point.** Post-hoc, ICE only, and said so
wherever it is used.
- **Why:** FINAL answered LoCoMo with LSREP's answer prompt (one prompt for every condition), so answers
  run a median of 286 words against the key's 3 and Mem0's word-overlap scores (F1, BLEU-1) are near zero
  for every system (ALL_RESULTS, LoCoMo; papers 2 and 3). Mem0's own evaluation asks the answerer for the
  shortest possible answer (mem0ai/mem0 evaluation, commit aae5989). A short-answer F1 is the one LoCoMo
  number scored the way published numbers are.
- **What runs:** FINAL's saved ICE retrievals (no replay, no re-retrieval), conditions `full_default` and
  `full_b2000`, categories 1–4, re-answered by the answerer of record (Muse Spark 1.2, temperature 0) with
  Mem0's plain-retrieval request verbatim (`evaluation/src/rag.py`: its system message and prompt; checked
  byte for byte against the source); the context is ICE's retrieved evidence block as FINAL gave it.
  Scored by Mem0's F1 and BLEU-1 code (`experiments/locomo/grade.py`), no judge. Runner stages
  `prep-locomo-short`, `cloud-answers-LOCOMO-short`, `score-locomo-short`
  (`experiments/final/locomo_short.py`); new folders only.
- **Why ICE only:** the comparison with Mem0, A-Mem and Graphiti stays FINAL's matched LoCoMo run (J,
  every system answered the same way). This run gives ICE a number comparable *in scoring and data* with
  published LoCoMo F1, not in answering model (published runs used their own), so it is reported as a
  reference point beside published numbers, never as a ranking.
- **Second run (decided 2026-12-02 AFTER the first run's results, said so wherever used):** the first
  run used rag.py's prompt; its temporal answers were correct but relative ("yesterday (2023-07-05)" for
  "5 July 2023"; J on the same questions 91.0), and rag.py's prompt is not the one Mem0's published
  Table 1 gave its memory systems (`evaluation/src/zep/search.py`: ANSWER_PROMPT_ZEP; memzero and langmem:
  ANSWER_PROMPT — both convert relative dates). Re-answered with ANSWER_PROMPT_ZEP (one memory block,
  as ICE hands over), verbatim and pinned, one system message, temperature 0; stages `prep-locomo-zep`,
  `cloud-answers-LOCOMO-zep`, `score-locomo-zep`. Both runs are reported (ALL_RESULTS F5, F6); the
  second is the one set beside the published table, because its prompt is the published systems'.
- **Third run (decided 2026-12-02, after the second run's results, BEFORE any of its own):** the second run's
  prompts, byte for byte, answered by GPT-4o-mini (`gpt-4o-mini` on OpenAI's API, temperature 0, output cap
  2,000; the served snapshot recorded per answer) — the answering model the 2025–26 LoCoMo literature
  reports with (Mem0's paper names it for Mem0; Zero-Mem, Membox, Mem++ and 2611.19199 use it). Why: a
  search of current LoCoMo results found many systems above Mem0 under GPT-4o-mini (F1 up to ~59), so the
  bar is the current literature, and ICE's 59.6 came from a stronger, reasoning answerer. A 10-question paid
  dry run first (`dry-locomo-4omini`), checked before the full run (`cloud-answers-LOCOMO-zep4omini`,
  `score-locomo-zep4omini`). Public LoCoMo text only goes to OpenAI. Still a reference point: the cited
  papers' own answer prompts are mostly unstated, and prompts move LoCoMo scores (2611.19199).

**Revision 24 — recorded 2026-12-02 for the maintainer's decision of 2026-12-01, AFTER FINAL's results were
opened and BEFORE this run's: ICE answered locally, exploratory.** ICE's saved FINAL prompts
(`full_default`, every LSREP history) answered by NVIDIA Nemotron 3.5 Lightning 30B-A3B (GGUF Q4_0, local
Ollama, num_ctx 49,152, thinking off — it looped at temperature 0 with thinking on — temperature 0) and
graded by the judge of record, verdicts only (ACC; no claim check). Runner stages `local-ice-answers`,
`grade-local-ice`. Reported beside FINAL's cloud answers on the same questions (ALL_RESULTS F4); same
memory, different answerer; never a primary test.

**Revision 25 — DECIDED by the maintainer 2026-12-02, BEFORE any of its results: ICE at a 2K memory
budget, answered locally, exploratory.** Why: revision 24's local answerer lost 18.5 ACC points
(synthetic) and 33.3 (private) against the cloud answerer on the same prompts; on LoCoMo, ICE at a 2K
memory budget lost little. Does less, better-chosen memory narrow the local gap? What runs: every
LSREP history read again at `full_b2000` (ICE as it runs, memory budget fixed at 2,000 tokens,
questions only) from FINAL's kept replay databases (no replay), into new folders; answered by
revision 24's local model and settings; graded by the judge of record, verdicts only. Reported beside
the full-budget local and cloud answers on the same questions (ALL_RESULTS F4); never a primary test.
Runner stages `local-read-2k`, `local-2k-answers`, `grade-local-2k`. Checked on LAP before the run:
memory ~2,000 tokens, prompts ~4K instead of ~16K.

**Revision 26 — DECIDED by the maintainer 2026-12-02, BEFORE any of its results: official-protocol
checks on the public benchmarks, ICE only, external reference points.** Why: FINAL's LongMemEval run
answered with ICE's own prompt frame and ran LongMemEval's judge prompts on FINAL's judge, so its 88.0
cannot sit beside published LongMemEval numbers; LoCoMo J was likewise judged by FINAL's model.
What runs (`experiments/final/official_judges.py`; runner groups `lme-reread`, `dry-official`,
`lme-official`, `locomo-j`): **LongMemEval-S**, FINAL's 100-question slice — one lane: LongMemEval's
own recommended reader prompt (`con`, step by step) verbatim, history slot = ICE's retrieved memory as
FINAL built it, answered by gpt-4o-mini (temperature 0, max 800 tokens, one user message), judged by
the official judge (gpt-4o-2024-08-06, its prompts verbatim, temperature 0, max 10 tokens). The
official reader always sees history, so every question whose memory ICE's last check withheld in
FINAL (8 of 100, `rescue_withheld`: retrieved and budgeted, then held back because the reranker's
best score fell under the bar) is read again from FINAL's kept store with that bar off (R10's
designed override, `memory_source_rescue_min_score` −1000) — one rule for every withheld question,
never chosen by question type; the same read without the override is taken beside it and must
reproduce FINAL's decision. Those questions are also answered with the empty history ICE gave, and
both scores are reported ("official prompt, memory forced where withheld" / "as ICE decided"). The
same at a 2K memory budget (every question read again at the LSREP 2K preset, same rule), if the
day's free allowance holds it. **LoCoMo**: Mem0's J (its judge prompt verbatim, gpt-4o-mini, JSON
mode, temperature 0) over revision 23's GPT-4o-mini short answers — nothing re-answered. Both are
reference points, never primary tests; FINAL's own LongMemEval and LoCoMo numbers stand unchanged.
OpenAI calls run on the maintainer's public-benchmark project only (no private text) and pause at
85% of the free daily allowance (raised to 90% after the dry run, before any main-run call, so
LoCoMo J fits the same day; the dry run billed $0.00; then to 98% once the provider's dashboard showed the guard's ledger exact
— 1,284,767 tokens on both, 2026-12-02). A dry run (3 LongMemEval answers and judgements, 5 J calls) comes
first, its cost checked on the provider's dashboard before the full run.

**Revision 27 — DECIDED by the maintainer 2026-12-02, BEFORE any of its results: ICE on LoCoMo answered
and judged by GPT-4.1-mini, ICE only, an external reference point.** Why: the 2026 LoCoMo rows near or
above 90 J answer with GPT-4.1-mini (EverMemOS, MemMachine; also Mem++ and Nemori's second blocks),
while revision 26 measured ICE with GPT-4o-mini (J 77.2 / 77.7). What runs (runner groups
`dry-locomo-41mini`, `locomo-41mini`): revision 23's zep prompts at the 2K memory budget, byte for byte
(1,540 questions, categories 1–4), answered by gpt-4.1-mini-2025-04-14 (temperature 0, one system
message, as for GPT-4o-mini), then Mem0's J (its prompt verbatim, JSON mode, temperature 0) judged by
the same gpt-4.1-mini snapshot. The full budget is not run (~24M tokens). The judge differs from
revision 26's (GPT-4o-mini), so the score moves with both the answering model and the judge; it is
reported as such. Free allowance only (the guard pauses at each UTC day's cap): it spans the reset.

**Revision 28 — DECIDED by the maintainer 2026-12-02, BEFORE any of its results: Muse 1.2's LoCoMo
short answers judged by GPT-4o-mini.** Why: revision 23's second run (Muse 1.2 answering Mem0's
memory-system prompt over ICE's saved retrievals, F1 59.6) was never judged; with revision 26's judge
(Mem0's J, GPT-4o-mini, JSON mode, temperature 0) it gives ICE's J under the same memory, prompt and
judge with Muse instead of GPT-4o-mini answering — the answering model's share of the score. Both
conditions, categories 1–4. Runner group `locomo-j-muse`, after revision 27. Revision 27 may spend up to
$0.85 of the maintainer's prepaid credit past the free cap (ICE_OPENAI_PAID_USD), decided the same day.

**Revision 29 — DECIDED by the maintainer 2026-12-02, AFTER FINAL's results were opened and BEFORE any of
its own results: ICE and plain vector search at the same 2,000-token memory budget, cloud answers,
exploratory.** Why: at FINAL's budgets the prompts hold ~27–28K tokens, and a strong answering model can find
an answer in 25K tokens of anything; at 2,000 tokens the choice of memory carries it. Comparing ICE at 2K with
vector at its full budget would be unfair, so vector gets the same cap. What runs: ICE — revision 25's saved
`full_b2000` prompts (the ones the local model answered); vector — FINAL's own saved ranking cut at 2,000
tokens by the same greedy rule, in FINAL's prompt (`experiments/final/vector_2k.py`; every question's FINAL
prompt is first rebuilt byte for byte), S1–S7, S9, A, SW, LAP, ICE2, B, 1,390 questions each, answered by Muse
1.2 and graded by Muse 1.3, verdicts only (accuracy; no claim check). Reported: ICE − vector at 2K (paired,
family-bootstrap 95% interval, McNemar) per suite, each system's 2K − full, recent turns only as the floor,
and mean prompt tokens, whatever they show; never a primary test. Known at the time: the 2,000-token cap was
LoCoMo's condition from the start, not chosen on these questions; at 2K, ICE packs about 1,700–1,900 tokens
and vector about 1,960–2,000, so vector reads slightly more; vector keeps FINAL's whole-message pieces.

**Revision 30 — DECIDED by the maintainer 2026-12-02, BEFORE any of its results: LongMemEval-S with Muse 1.2
answering in ICE's own prompt, judged officially.** Why: published systems mostly use their own reader under
the benchmark's judge; FINAL's 88.0 was judged by Muse. What runs: the 8 questions ICE's last check withheld in
FINAL answered again by Muse 1.2 in FINAL's own prompt with that memory shown (the bar-off re-read of revision
26; the plain re-read is FINAL's prompt byte for byte), judged by Muse 1.3 as FINAL's were; then FINAL's 100
answers and those 8 judged by the official judge (gpt-4o-2024-08-06, revision 26's settings). Two scores:
memory shown (the 8 replaced) and as ICE decided (FINAL's 100 as they are). FINAL's 88.0 stands unchanged.
Runner groups `lme-muse-forced`, `lme-muse-official`.

**Revision 31 — 2026-12-02, AFTER every result was open: checks on the saved grades, no model call
(`experiments/final/reader_checks.py`, ALL_RESULTS Part G).** Why: readers of the drafts asked whether partial
answers, repeated asks of one family, and the last-ask-only view change a comparison. What is computed: ACC
counting 'partial' as correct beside the registered ACC; the primary comparisons tested with whole families
sign-flipped; one history left out; first-ask-only and last-ask-only ACC; never-said questions split by whether
the fact is never in the conversation or not yet said; the human sample by suite; ACC on questions asked after a
change. Exploratory: the registered numbers and verdicts stand unchanged.

**Revision 32 — 2026-12-03, AFTER every result was open: what the classifier head had been trained on
(`experiments/final/classifier_overlap.py`, ALL_RESULTS G7).** Found when a reader asked: the shipped head's training
prompts include most of the private test histories' own user turns (never an evaluation question; the labels are
topic, intent and context tags, not answers). What is measured: the overlap, and how many of the head's decisions on
the private questions and turns change when it is retrained without the test conversations, beside retraining noise.
Nothing is re-read or re-answered here. The registered numbers stand, with the overlap stated beside them.

**Revision 33 — DECIDED by the maintainer 2026-12-03, BEFORE any of its results: the baselines with dates.** Why: FINAL's
plain vector and long-context pieces carry turn numbers and ICE's carry the recorded date (TRAPS 172); on time questions that is most of
the difference. Known when decided: without time questions ICE's synthetic lead over long context is +1.4 [-0.3, +3.2] and over vector
-1.1 [-2.6, +0.3]; on LoCoMo 91.0 / 91.3 / 92.8. What runs: FINAL's saved vector ranking and its long-context construction with the stamp ICE's
prompts show (same label, replay-clock time) in front of every piece, the stamp counted in the same budget; the same ranking at 2,000
tokens; on LoCoMo and LongMemEval also the undated 2,000-token cut. Muse 1.2 answers, Muse 1.3 grades (verdicts; LoCoMo and LongMemEval by
their own graders). Proved before any call: every undated prompt rebuilt byte for byte, every ICE stamp equal to the one used.
Reported whatever it shows: ICE minus each dated baseline on every suite, all questions and without time questions, per question with families
resampled whole, and sign-flip p over families; the dated baselines stand beside FINAL's registered ones, which do not change. On the
private histories the stamps are the replay's declared clock (3 minutes a turn, days between sessions), not real dates — as in ICE's prompts.
Paper 2's abstract and section 5.1 are rewritten on this result either way.
Order (2026-12-03): the vector conditions' TIME questions may run first (runner groups `dated-time-*`), the full run then
starts from those answers; the full run is the result, the first part is reported as the part it is.

**Revision 34 — DECIDED by the maintainer 2026-12-03, BEFORE any of its results: the 47 synthetic advice questions scored as everyday
questions** (`experiments/final/everyday.py`). Why: they were written as never-said questions and graded as failed abstentions when answered
(D4); a person asks them in passing and wants help that fits. They leave abstention wherever ACC is shown without them; the registered ACC
stays as it is. What is scored: FINAL's saved replies (ICE, plain vector search, long context, recent only, A-Mem, Mem0, Graphiti) and
revision 29's ICE and vector search at 2,000 tokens; no new answer. The key — the plan's facts, as they hold at the question's turn, that a good reply must
respect — is proposed by two local models of different families that neither answered nor judged, decided by the maintainer, and locked
by hash before any reply is scored. Muse 1.3 judges each reply blind to its system: answers; consistent (contradicts no fact);
fits (answers, consistent, every key fact respected). Reported for every system whatever it shows; exploratory. Known when decided: who
answered which of these questions with a decline, and a few replies read during the loss audit (S6, S9), none scored.
Key locked 2026-12-03: the maintainer's certain picks (76 facts) and 6 of their 25 uncertain ones, kept when ignoring the fact would make the reply
wrong, unsuitable or less useful; sha256 in key.json.

**Revision 35 — DECIDED by the maintainer 2026-12-03, BEFORE any of its results: the vector baselines under the official readers and
judges, with and without dates** (`experiments/final/official_dated.py`). Why: the published comparisons use GPT-4o-mini reading and an official judge, and
both benchmarks' keys rest on session dates that FINAL's vector pieces did not show (checked 2026-12-03: 251 of LoCoMo's 321 temporal answers carry a date
absent from the cited turn; 21 of 25 LongMemEval ones). Official on LongMemEval-S's 100 questions (LongMemEval's reader prompt, GPT-4o-mini; GPT-4o official judge):
vector at full budget and at 2,000 tokens, each with and without the stamp. Official on LoCoMo (Mem0's prompt, GPT-4o-mini answers and J): vector at 2,000 tokens, with and
without. The LSREP part of revision 33 stays with Muse (its answering model of record; private text does not go to OpenAI). Reported whatever it shows.

**Revision 36 — DECIDED by the maintainer 2026-12-03, BEFORE any system has read these conversations: an add-on to LSREP, six other real
people** (`experiments/real_people/build.py`, its docstring is the building rule, `MANIFEST.json` the hashes). Why: the private histories are one person's, and that
person built ICE. FINAL is not re-run; nothing in ICE changes (src as frozen). An addition, reported beside FINAL, never pooled into its registered tests.
Who: STORY (invented universe), NOVEL (science fiction), VIDEO (a story-to-video tool), CIRCUIT (circuit design by learning), STUDENT (thesis, computer build, videos),
DEMAND (a company's demand forecasts): 4,319 pairs, 489K to 897K tokens each, all past the 256K window; WildChat-1M and -4.8M (ODC-BY), a person = one hashed IP address from one country.
How chosen: 1M and 4.8M users grouped by topic, then read in date order for a project that goes on and changes; kinds and densities like the private ones (B, A: STORY, NOVEL;
ICE2: CIRCUIT, VIDEO; LAP: STUDENT; SW: DEMAND). Three automatic change scores were tried and dropped: each failed to order the private histories by their confirmed
changes. Left out: people whose text held access keys, sexual or medical content, third parties' names; homework and one-off requests. A seventh (trading, the densest) was
dropped when its 800K tokens covered three days. Repeats: no text shared with the classifier's training rows, paper 1's data, LongMemEval, LoCoMo, BEAM, the synthetic or private
histories (48-character pieces of every message; only error messages and stock phrases match). Known when decided: the messages read to choose; no ICE, vector or other read.
Clock: the turns' own dates; a session is a run of turns without a six-hour gap, each session end a checkpoint (as for BEAM and LoCoMo). One person's separate chats are
replayed as one conversation in date order.
Swap rule: a history whose ledger confirms fewer than 40 changes, or whose questions the maintainer finds weak, is replaced BEFORE any answer by the next spare
(hashed IPs c9bfef0a6b, f6dfe319f3), which is replayed the same way; a swap is recorded here.
Questions (through FINAL's private chain: two writer models, code compares, the maintainer reviews; no answering- or judging-family model in the key): 40 families a history, at
least 20 of them asked when every current evidence turn is older than the newest 256K tokens; REQUIRED holds only what the question asks (FINAL's loss audit found over-demanding keys); types by FINAL's
shares. Plus 5 everyday questions a history scored by revision 34's three verdicts. Counts confirmed by the maintainer before the first question is written.
Conditions, every piece dated (revision 33's stamp): ICE as it runs, ICE at 2,000 tokens, vector search at ICE's budget and at 2,000 tokens, long context (256K), recent
turns only; Mem0, A-Mem and Graphiti last, if time allows, reported as run or not run. Muse 1.2 answers. Graded in full, as FINAL's private histories are: verdicts, M1 and the claim check (with the mechanical rule), outdated values, never-said questions,
no-memory controls and the decision's MDM, MDF and NMH, evidence recall, repeated asks, exact prompt tokens; Muse 1.3 judges, partial credit shown beside strict
(full grading added 2026-12-03 on the maintainer's word, before any question).
Tests, over the six histories together, per question, families resampled whole, 95% interval and sign-flip p over families: (1) ICE minus dated vector search at ICE's budget,
(2) ICE minus dated long context; a win needs the interval above 0. Reported beside them whatever they show: the beyond-window questions alone, each history alone, questions whose
answer changed, prompt tokens and tokens per correct answer, ICE minus vector at 2,000 tokens. People: the maintainer and the second grader each judge 60 of the answers blind.

**Revision 36's counts amended — DECIDED by the maintainer 2026-12-07, BEFORE any question of the six is written** (their ledgers not yet built).
Why: 40 families a person is half of what FINAL's other histories hold, and FINAL's thin question types stay thin. Rule: as many as the average of FINAL's
fourteen other histories (82 families: 69 memory questions + 13 controls), in the mix FINAL's private histories kept (the six are real chats like them;
the synthetic-only types, attribution and hypothetical, do not apply), the thin types topped up within a cap and past it only where FINAL's totals are
really low. Per person, out of 70 memory questions: fact recall 12, update 10, temporal 8, never-said 9, procedure advice 6, messy variant 6,
cumulative 6, multi-hop 5, aggregation 5, preference 3 (FINAL in all: aggregation 8, multi-hop 15, cumulative 19 families); then +2 from fact recall
toward what each conversation is about (DEMAND aggregation and cumulative; STORY and NOVEL temporal and multi-hop; CIRCUIT and STUDENT procedure
advice; VIDEO preference). 95 families are planned so that about 70 survive the checks and the maintainer's review (A kept 64 of 87); a type whose
candidates run short is not refilled. Controls as FINAL. Everyday questions: 8 a person (was 5). Beyond the window: at least half of the memory
questions asked when every current evidence turn is older than the newest 256K tokens (was 20 of 40), measured when the questions are built and
before the review. Code: `experiments/z2/questions.py` HISTORY_QUOTAS, `experiments/z2/histories.py` (target 143 asks = 95 families x 1.5).
*Amended 2026-12-07 by the maintainer, before any question of the six is written:* the beyond-window share is **measured and
reported, not enforced** in selection. Why: the rule existed to reach P1's 100 out-of-window pairs, and revision 38's four points
alone reach 294 (scorer's rule: ICE2 103, S4 87, B 64, S9 35, A 5), with FINAL's 79 beside them. Estimated from the six's
ledgers before any question (pools only, no model): 52% (NOVEL), 63% (DEMAND), 79% (CIRCUIT) of memory candidates at the last
checkpoint — cumulative and aggregation questions rarely qualify, because a running list keeps a recent piece.
*Also 2026-12-07, before any question of the six is written — how the 8 everyday questions are made:* FINAL's 47 were
synthetic never-said asks found after the run to be help requests; the six's are written on purpose (`questions.py
everyday`): two at each of the four points (25/50/75/100%), a help request the person might send in passing, written by
the chain's writers from what is known of the person then (ledger facts, decisions, preferences, plans and events
holding at that turn — not advice given), kept only when the writer names a fact a good reply depends on and the other
writer family finds no passage where the chat already gave that help. They are read and answered with the rest
(`kind="everyday"`), reviewed by the maintainer with the six's questions, keyed and graded as FINAL's 47
(`everyday.py --real`: draft, page, lock, grade — answers / consistent / fits), never by the memory grader.

**Revision 37 — DECIDED by the maintainer 2026-12-03, BEFORE any of its results: every Muse answer FINAL saved on LongMemEval-S and LoCoMo under the
official or the field's judge** (`official_judges.py lme-muse-baselines`, `locomo-j --setup final`). Why: revision 30 sent only ICE's LongMemEval answers to the official judge and
revision 28 judges only ICE's, so the model of record's numbers have no baseline beside them. Checked at the sources: neither benchmark names an official reader;
LongMemEval's judge is gpt-4o-2024-08-06; LoCoMo's own metric is F1 and it has no LLM judge (J is Mem0's protocol). What runs: LongMemEval's official judge over FINAL's Muse 1.2 answers for plain
vector search, full context and the answer-sessions oracle (300 judgements); Mem0's J (GPT-4o-mini) over FINAL's Muse 1.2 LoCoMo answers for ICE, ICE at
2,000 tokens, plain vector search, long context, Mem0, Graphiti and A-Mem (FINAL's own prompts, not the short-answer ones; about 10,770 judgements, 9.6M tokens). FINAL's vector and
long-context pieces carry no dates (revision 33). Which number leads: the model of record under the benchmark's official judge (LongMemEval) and under Mem0's J (LoCoMo), the same reader for
every row of its table; the table beside published systems keeps the reader they used (GPT-4o-mini). Both are shown. Reported whatever it shows.
**Withdrawn 2026-12-03 by the maintainer, before any call (revision 37 is built and not run).** One reader per public benchmark: GPT-4o-mini, the one most papers report, leads on both
(LongMemEval: its own prompt and the official GPT-4o judge; LoCoMo: Mem0's prompt, F1 and J). The model of record's public-benchmark numbers stay in an appendix, not compared. Revision 33's
Muse dated answers for LongMemEval and LoCoMo are not run either; revision 35's GPT-4o-mini dated and undated vector rows are.

**Revision 38 — DECIDED by the maintainer 2026-12-04: every question asked again at four points of the history, as LSREP's first paper asked every
question at every later checkpoint; and a vector baseline with a fixed budget.** Decided AFTER FINAL's results are known for the private and synthetic
histories (so the papers say they were added after; FINAL's registered tests are kept in the results), and BEFORE any question of the six people
(revision 36) is written, whose asks follow it from the start.
Why: LSREP's first paper asks a question at every later checkpoint once it is introduced. Z2 D4 (2026-10-15), which FINAL ran, asks a fact-like family first, once
>= 150 turns later, and about 30% a third time; a changing family once before and once after its change; never-said questions once. 142 of 233 private and 367 of 645 synthetic
families (S8 not counted) were asked once. FINAL's scores stand: each ask was graded against the key of its own checkpoint, the same asks for every system.
Points: the session end nearest to 25%, 50%, 75% and 100% of the history's turns (a checkpoint is a session end, so the share is not exact):
A 75/150/225/290, SW 25/75/100/128, LAP 25/50/75/101, ICE2 75/175/250/331, B 275/550/850/1119, S1 and S8 100/200/300/400, S2 and S6 75/150/225/300,
S3 50/100/150/200, S4 300/600/900/1200, S5 125/250/375/500, S7 150/300/450/600, S9 250/500/750/1000; STORY 187/434/705/880, NOVEL 202/403/624/821,
VIDEO 170/288/422/575, CIRCUIT 160/333/509/661, STUDENT 233/485/701/935, DEMAND 111/214/331/447.
What is asked: at each point every family introduced (first asked) by then, changed facts included, in the words of its FIRST ask (the synthetic asks of one family are
worded differently each time in FINAL; the private ones never are). An ask already made at that exact checkpoint in those words, or a first ask at most 5% of
the history before the point, stands for the point and is not asked again. New asks: 417 private, 1,494 synthetic (none asked by this rule yet).
Checkpoints: none is added anywhere. Every history keeps the checkpoints it has (its session ends: FINAL's declared sessions for the private and synthetic histories, the six
people's real sessions, a new one after six hours without a turn), and a point is always the existing one nearest to the share.
One design for every history: the old histories have FINAL's asks (Z2 D4's schedule: first ask, >= 150 turns later, some a third; a change asked before and after) PLUS the four
points. The six get the same two sets: their questions are scheduled by the same D4 code, and then the four points. No history asks at every checkpoint.
How results are counted, as LSREP's first paper counted them (its 1,211 observations repeat 219 probes and all enter the aggregate): an observation is one family asked at one
checkpoint, one answer, one score. **The main result of both papers is every observation: FINAL's asks and the four points' asks together, each family at each checkpoint
once, every system on the same observations, the same for old and new histories.** Intervals and p values resample whole families (the first paper's probe-clustered
interval), so repeats add observations, not independent evidence; the count of families is printed beside the count of observations.
FINAL's registered tables and tests, on FINAL's asks alone and with the undated baselines, stay in the released results file; which of them the papers print, and where, is decided when the
papers are written; the main text says once that the four points, the dates and the 30,000 vector were added
after FINAL's results were known.
The change over time is a separate figure and table (the first paper's score by turn position and token cost by position), from the four points only, per system: (a) score at
each point, all questions introduced by then; (b) the same questions followed, those introduced by the 25% point and those by the 50% point, at every later point, because new questions enter
at each point and change what (a) measures; (c) right answers kept, lost and regained from one point to the next; (d) prompt tokens at each point and the history's length
there; (e) score at each point by question type (fact, changed fact, temporal, procedure or advice, preference, cumulative or aggregation, never said), drawn only where the
point has enough families to read.
S8 (S1's style twin) is asked too and reported beside S1, outside the synthetic totals, as in FINAL.
Dates: in the union every answer of vector search and long context is dated, old asks and new. The old asks' dated answers are revision 33's run (private finished, 2,251
of 4,161 answers saved; the rest resumes unchanged, S8's vector and long-context asks added to it); the undated ones stay FINAL's registered numbers. ICE, Mem0, Graphiti and A-Mem already
show their own dates and are not answered again. The four points and the six have no undated version.
Key: computed as of the point, as FINAL's are (ledger or plan); a family whose fact has ended by the point is not asked there. Before any answer: every private key at a new
point goes through the forward walk (walk_audit.py: a third-family verifier reads the turns between the evidence and the point) and a family it disagrees on is
reviewed or dropped at that point; never-said questions are searched again up to each new point. Checked already, without a model: every saved key
reproduced (private 322 of 322, synthetic 1,007 of 1,007); all citations of the 392 new private keys resolve; every turn of S1-S9 passed its writer's
verification (4,900 of 4,900); no synthetic value is said early enough to change a key at any checkpoint.
Conditions: ICE as it runs, vector search at ICE's budget, **vector search at a fixed 30,000 tokens** (dated whole messages, cosine, the same embedder and recent turns; the budget does
not depend on ICE or the history's length), long context (256K), Mem0, A-Mem, Graphiti. Vector and long context dated (revision 33). ICE at 2,000, vector at 2,000 and
recent turns only are not asked at the four points; recent turns only answers the no-memory controls, which MDM and NMH need. This replaces
revision 36's condition list for the six. The 30,000 vector also answers FINAL's own private and synthetic asks, so it has the same asks as the others.
Budgets stated: FINAL's plain vector search has ICE's own ceiling at each question (about 11,750 tokens at turn 25, 19,500 at turn 100, 28,500 at turn 400,
34,300 from about turn 600) whether or not ICE fills it; ICE at its running budget has the same ceiling.
Memory systems at past points: Z4 kept one store per system and history. Mem0's stores hold only additions (all 14 histories); Graphiti's facts carry the time they were
made and ended; A-Mem's log holds every model decision it made. Each is rebuilt as of a point from these, with no model call, and used only if it returns FINAL's saved
searches: Mem0 16,980 of 16,980 saved hits are in the final store unchanged and created by their checkpoint; Graphiti 15,615 of 15,644 saved facts are rebuilt with
the same text; A-Mem's rebuild returns the saved searches exactly on all 14 histories (1,698 of 1,698 searches, every piece and source the same). Mem0's and Graphiti's own searches are repeated on
their rebuilt stores (they need the embedder) before any of this is used; a system that does not match keeps its FINAL asks only. From now on every store is kept at every checkpoint.
Grading: in full, as FINAL's private histories (the registered judge, verdicts, M1, the claim check, outdated values, never-said, repeated asks). Reported: accuracy at each of the
four points, the share of right answers kept, lost and regained between points, by tokens since the evidence, and by type; ICE minus each
baseline per point with family-resampled 95% intervals. Order: the six people; the 30,000 vector; the private histories; the synthetic histories; the memory systems last, on all of them.

**Revision 39 — DECIDED by the maintainer 2026-12-06, BEFORE any of its results: a question asked again checks what it now refers to.**
Why: revision 38 asks a family again in the words of its first ask. The forward walk (walk_audit.py) checks whether anything between the key's evidence
and the ask CHANGES the answer, and its temporal-anchor rule says a different, later event of the same kind is not a change. So a question whose words come
to fit a newer event or item (a second trip, a second time someone left school) keeps the first one's key: an answer about the newer one is graded wrong and
an answer stuck on the old one right, the opposite of what a memory test should reward. Not supersession (nothing was replaced): the question's referent moved.
The check (experiments/z2/referent.py): for each ask after a family's first, the original messages between the first ask and this one most similar to the
QUESTION alone (the 12 nearest by meaning, plus up to 6 sharing its rarer words, each marked with the channel that found it), and a verifier of a family that writes no ground truth (MiMo, as the walk) answers: asked now, does it most naturally mean a newer
thing of the same kind? Its quote is checked against the originals.
- no: the key stands.
- yes: the key becomes the newer thing (the ledger entry citing that message when one does; else the verifier's answer, its checked quote the citation). The
  old key's values are kept as `earlier` and NOT as superseded, so the grader (unchanged) does not count naming both as an error; naming only the old one does
  not satisfy the key. Marked `referent_moved`; the family keeps its type for the per-type tables, and moved asks are also reported in a row of their own.
- ambiguous (the words fit both, nothing decides), or a quote not found: held at that point, logged, not graded.
Where: every new private four-point ask, before release; the six people's own repeated asks (Z2 D4's schedule) and their four points, before their read, from
the start; FINAL's private histories' repeated asks are MEASURED (referent-final.json) and not changed — FINAL's keys stay as graded, and the count says how
often FINAL's own repeats were exposed. Synthetic keys come from the plan: no model; a plan check that no other planted fact or event fits a question better
before its point replaces it.
Proved first on A (the history most likely to have it: 100 four-point checks, 25 of FINAL's repeats) with LAP as the control (10 checks; few or none should
move), before any other history. Judging is unchanged: the same grader, prompt and Muse 1.3, in full.

**Revision 40 — DECIDED by the maintainer 2026-12-16, BEFORE any of its results: the memory systems' remaining answers graded right or wrong only, bought
from Meta directly.** Why: the provider used until then (OpenCode Go) stopped being available to the study on 16 December, with Mem0 graded at six of the fourteen histories' four points, and Meta ends the
low price of both models the same day. What changes: (1) the provider: the same two models under the same names (`muse-spark-1.2-contributor` answers,
`muse-spark-1.3-contributor` judges), same prompts, temperature and output caps, now at `api.meta.ai`, or through OpenRouter pinned to Meta as the only server (`experiments/z2/meta_route.py`); each answer's row
records its provider. (2) The grade: the judge's verdict alone, by the same prompt as the full grade, so ACC compares with every other LSREP number. No claim
check, so **no SCA, invented or controls figures** for: Mem0, A-Mem and Graphiti on the six people; A-Mem and Graphiti at the four points; Mem0 at the four
points of S2–S9 (A, B, ICE2, LAP, S1 and SW have the full grade); P20's local answers, as planned. (3) P20 is graded without waiting for its 52 prompts
refused as too long; they stay ungraded unless answered first. Order: the six people and P20, then the four points. The run stops at a spending limit
(Rs 2,500) or at 21:25 India time. If it stops early, a system's history whose answers are not all graded is reported as not run, never as a partial score.
Tests: none added; these are comparisons beside the registered ones. Reported whatever they show.

**Revision 41 — DECIDED by the maintainer 2026-12-16, BEFORE any of its grades: a second answering model on every LSREP history, graded by an OpenAI judge.**
Why: every graded comparison of ICE with vector search on LSREP has one answering model (Muse 1.2) and one judge (Muse 1.3), of one family; revision 20's checks
of both covered subsets only. Does ICE's lead hold when neither the answers nor the grades come from that family, and when the answering model runs on a laptop?
- **Answers.** Qwen3.6 35B-A3B (UD-IQ4_XS), thinking off, temperature 0, on this machine. ICE (`full_default`) on all 19 histories: answered 13–15 December.
  Vector search **with dates** (`bare_dated`, revision 33's and 36's saved prompts): still to be answered. The December run had only answered the vector prompts
  without dates (`bare_vector`); those are kept as a second comparison, graded last, synthetic and the author's histories only.
- **Judge.** GPT-4o-mini or GPT-4.1-mini (`gpt-4.1-mini-2025-04-14`), temperature 0, JSON mode, LSREP's grading prompt unchanged, verdicts only; ACC counts `correct`.
  Chosen by a test first: both grade every answer people have graded (FINAL's sample and the six people's). A candidate passes if it agrees with the people, correct
  or not, at most 5 points less often than Muse 1.3 does on the same verdicts. GPT-4o-mini is used if it passes, as the judge most LoCoMo papers use; else GPT-4.1-mini
  if it passes; if neither does, the run is not graded and the papers say so.
- **The same judge grades both answering models:** Qwen's and Muse 1.2's answers to the same questions, ICE and vector search with dates. Scores of different judges are never compared.
- **Read-out.** ICE minus vector search with dates under each answering model, same questions, families resampled whole, for the synthetic suite, the author's, the six
  people, and the eleven real histories together; and how far that difference moves between the two answering models. Qwen's level against Muse's is reported, not tested.
- **Order:** synthetic, then the author's, then the six people, each reported when complete. A suite whose grades are not complete is reported as not finished.
- **Provider.** OpenAI's free daily allowance, which shares the text with OpenAI; the maintainer allows their own histories to be sent there for this run (16 December).
No registered test changes. Reported whatever it shows.

**Revision 42 — 2026-12-16, AFTER revision 41's judge test and BEFORE any grade of the run itself: a second round of judge candidates.** Round 1: neither passed. Over
220 answers with 327 human verdicts Muse 1.3 agrees with the people on 90.5%, GPT-4o-mini on 80.7% and GPT-4.1-mini on 78.3%. Both misread never-said questions
(GPT-4.1-mini accepts answers that make something up), and both were more generous to vector search than to ICE. Neither grades anything.
- **Round 2:** the newer small models in the same free allowance: GPT-5.4-mini (`gpt-5.4-mini-2026-03-17`), GPT-5.6-luna and GPT-5.6-terra, thinking at the provider's
  default, on the same answers with the same prompt.
- **Rule:** the same margin (at most 5 points below Muse 1.3's agreement with the people), and no detectable tilt: the judge's generosity against the people, ICE minus vector
  search, must have a 95% interval that includes zero. Of those that pass, the one that agrees best with the people. If none passes, the run is not graded.
- Three candidates are tried on one sample, so the winner's agreement is slightly flattered; the papers report all five. Everything else in revision 41 stands.

**Revision 43 — DECIDED by the maintainer 2026-12-17 (night of the 16th), BEFORE any vector answer of the run was graded: no new local answers.** 182 grades existed, all of ICE's answers on
S1 from a trial of the command. The maintainer will not answer vector search's prompts again on the laptop, so revisions 41 and 42 change as follows:
- **Qwen's vector search is the one without dates** (`bare_vector`, answered in December), on all 19 histories. Muse's is also without dates on the 13 older histories (the registered answers)
  and with dates on the six people, where no other exists.
- **What dates are worth there is known for Muse:** +2.7 points [+1.1, +4.3] on the synthetic suite, -1.2 [-4.8, +2.4] on the author's. They help on questions about time, so every comparison is
  read twice: on all questions, and without the questions of type `temporal`. For the six people the second is the one to quote.
- A vector prompt too long for the local window (48 questions) has no answer; its question is left out for both systems.
- **Order:** Qwen's answers first (ICE and vector search; synthetic, the author's, the six people), then Muse's under the same judge. Qwen's part is reported alone when it is complete.

## 1. The system and the data are frozen
- ICE at the commit recorded at freeze (after Z2's fix pass and the D9 simplification pass).
- Datasets (how they are reported: §3, revised 2026-10-28): LSREP private — A, SW, LAP, ICE2 (held out; ICE2 added in revision 4)
  and B — stated plainly: Z2 used B to test the system and find bugs, and those findings shaped
  fix-pass changes, but no hyper-parameter sweep ran on it, and its FINAL questions are sealed
  families never shown or used; D, the v3 hyper-parameter tuning history, is dropped from FINAL
  (maintainer, 2026-10-28); LSREP synthetic S1–S9; public benchmarks, each
  in its own scoring — BEAM 128K tier (20) + 500K tier (5 of the 10 drawn; the 1M tier dropped
  2026-10-28; MANIFEST seed 20261026, trim seed 20261028), LongMemEval-S (100 instances,
  final_slice.json), LoCoMo (10 conversations, extra table).
- Answerer Muse Spark 1.2, judge Muse Spark 1.3 (Z2 D6d; Z3 D13) — or the closest available
  models at freeze if either is retired, recorded here before the first answer. The shared
  family is measured, not assumed away: a cross-family judge re-grades ~450 answers (§4) and the
  blind human sample is reported per condition; Muse writes none of the ground truth.
  No tuning on any FINAL data.
- **What runs where (maintainer, 2026-10-28) — our data may combine anything; each public
  benchmark runs the way its own field runs it, in its own scoring, never mixed with ours (BEAM,
  built for long conversations, is the one place long context and full history meet ICE):**

  | data | conditions answered | scored by |
  |---|---|---|
  | **our data** — synthetic S1–S9, private B, A, SW, LAP, ICE2 | ICE frozen as it runs (`full_default`, every part on, decay live); plain vector search (`bare_vector`, ICE's own token budget); long context (`long_context`, the newest **256K** tokens — a window many providers offer, a quarter of the answerer's 1M — read **in time order**: older history, then the recent turns, then the question; every question at a checkpoint starts at the same turn, so the provider serves that start from its cache (2026-10-28)); recent turns only (the no-memory floor) | the judge's verdict (§2) |
  | **S9 only** — the parts test | ICE with decay neutral (`full`), each part switched off one at a time, parts added one at a time | the judge's verdict, on the questions built for each part |
  | **BEAM** — 128K tier (20) + 500K tier (5) | ICE, plain vector search, long context (256K); full history on the 500K tier (§4) | BEAM's own nugget score |
  | **LongMemEval-S** — 100 instances | ICE, plain vector search, full context (every haystack session, ~115K tokens), LongMemEval's own oracle setting (only the answer sessions) | LongMemEval's own judge (its prompts, yes/no) — nothing else |
  | **LoCoMo** — 10 conversations | ICE, ICE at a 2K-token memory budget, plain vector search, full context (each conversation fits 256K whole), Graphiti, Mem0, A-Mem | Mem0's protocol, as most memory papers report it: J (LLM judge, its prompt verbatim), F1, BLEU-1; categories 1–4 (category 5 excluded) |

  Warm vector (ICE's own vector search alone) appears only inside S9's parts test. On the public
  benchmarks `recent_only` is read — it is the prompt frame plain vector search and long context
  are built in — but never answered.

## 2. The claim, and the three headline measures

**The claim.** ICE gives the answering model a small, curated working context so it behaves as if
it had the whole history: answers stay **correct, current and honest** as the conversation grows
far past what any window holds — at a fraction of the tokens of stuffing the window.

Three headline measures, each covering what the others miss. The judge (Muse, fixed prompt,
published) gives one verdict per answer: correct / partial / incorrect, plus whether the answer
used an outdated value, made an unsupported claim, or abstained.

**M1 — Accuracy (comparable with the field).** An answer counts when the judge calls it
*correct* (partial counts as wrong; the judge's *uncertain* is never credited and its rate is
reported), as LongMemEval, LoCoMo-J, Zep and Mem0 report it; per dataset
and question type. The **public benchmarks are headlined in their own scoring** — BEAM's nugget
mean (Kendall tau-b for ordering), LongMemEval's own judge, LoCoMo by Mem0's protocol (J, F1, BLEU-1) — because each
was built to show its own point of view, and memory papers report them that way (§1's table;
2026-10-28: nothing of ours is added to them). ICE's own claim (M2 by distance, P1) is tested on
LSREP's suites. *Misses:* whether a
correct answer also carried an invented or outdated claim, and how hard the question was.

**M2 — Supported current accuracy against distance (the paper's measure; LSREP- and
ICE-native).** An answer counts only if it is **correct as of the moment it was asked** (LSREP's
evolving answer key), uses **no outdated value**, makes **no invented claim** (an unsupported
claim the claim chain finds in neither the ledger nor the originals), and **declines** when the
thing was never said. Reported as a curve over **how far the evidence lies from the question** —
the history's tokens between the farthest turn holding the *current* evidence and the question (a
superseded value's turn is not evidence): < 32K · 32K–128K · 128K–512K · > 512K — and split
**in-window / out-of-window**: exactly, from the turns `long_context`'s prompt held; where no
`long_context` read exists, distance > 256,000 tokens (its prompt budget). The split is a property
of the question, applied to every condition. *This replaces Z2's 1–5 scoring for FINAL.*
*Misses:* cost. Implementation: `experiments/z2/scoring.py`.

**M3 — Cost per correct answer.** Prompt tokens per answer and per M1-correct answer, beside
write-time cost per turn (replay wall seconds per turn; model calls per turn are not in the replay
trace and are reported as not measured). A system can buy accuracy by
filling the window; M3 shows the price. *Misses:* quality — it is read beside M1/M2, never alone.

**The named measures (2026-10-28)** — the names the paper uses, so each can be cited; two keep paper
1's names with new, sounder definitions (paper 1's were ratios of a 1–5 score):

| name | what it counts | lineage |
|---|---|---|
| **ACC** — accuracy | share of answers the judge calls fully correct (= M1) | the field's standard |
| **SCA** — supported current accuracy | correct, no outdated value, nothing invented, declines when never said (= M2) | new: LSREP's headline |
| **SCA-BW** — SCA beyond the window | SCA on questions whose evidence lies beyond the long-context window (P1) | new |
| **SCA@d** — SCA by evidence distance | SCA in bins of < 32K · 32K–128K · 128K–512K · > 512K tokens back | replaces paper 1's Recency Δ |
| **UA** — update accuracy | SCA on questions whose answer changed | new: LSREP's evolving key |
| **TUR** — token utility ratio | correct answers per 1,000 prompt tokens (M3) | paper 1's TUR, now on a yes/no outcome |
| **SPF** — supporting-fragment precision | share of prompt fragments that carry a needed fact | paper 1's SPF, made length-free |
| **SFR** — stale-fragment rate | share of prompt fragments that carry a wrong or outdated one | new |
| **ER** — evidence recall | share of questions whose cited evidence reached the prompt | new |
| **MDM** — memory-decision misses | share of questions needing memory whose prompt got none (the final decision, after any rescue); per suite and per each benchmark's question type (revision 5) | new |
| **MDF** — memory-decision false alarms | share of no-memory controls (and synthetic quiet turns) where ICE fetched memory, with the memory tokens added and the read's seconds (revision 5) | new |
| **NMH** — no-memory harm | on no-memory controls, share of answers judged worse than the recent-only answer, blind, both orders (revision 5) | new |
| **POS** — position contrast | per question, prompt tokens ICE − `bare_vector` and ICE − `long_context` in the first vs last quarter of each history (paired, bootstrapped 95% interval, share where ICE is cheaper), with SCA, MDM and MDF per quarter; synthetic and private only (benchmark questions all come at the end); observational — query mix and state vary with position (revision 5) | paper 1's token-crossover table |
| **ICR · NSR · OVR · AER** — the hallucination profile | invented-claim rate · never-said answer rate (confident answers about things never said) · outdated-value rate · attribution-error rate (who said what) | paper 1's Hallucination %, split in four |
| **MFA** — mechanism fidelity audit | per part: did it run, is its output faithful, does it reach a prompt, does switching it off lower SCA (S9) | paper 1's fidelity audit |

Dropped from paper 1: Win rate (the ranking), Recency Δ (SCA@d replaces it), the 1–5 score as a
headline (kept as a descriptive column).

## 3. Primary tests (decided before any result)
- **The tests (revised 2026-10-28):** ICE as it runs (`full_default`) against `long_context` and
  `bare_vector` (budget-matched retrieval): **M1 on all questions** and **M2 on all questions** —
  with a 256K window the long-context model often reads the whole conversation, so the question
  is whether ICE matches it, stays current (that model sees every old value beside the new one)
  and invents nothing, at a fraction of the tokens (M3 beside) — and **P1, M2 on out-of-window
  questions**, tested only where a suite has at least 100 paired questions whose evidence lies
  beyond 256K (B, the longest synthetic chats); otherwise reported as too few, with the count.
- **Per suite, pooled (revised 2026-10-28):** the headline is each suite — **LSREP synthetic
  carries the claims** (S1–S9; S8, S1's style twin, counted once through S1; plans, questions,
  answer keys and conversations released, so anyone can inspect them); **LSREP private is the
  real-world check** (A, SW, LAP, ICE2 and B, with B's role disclosed as above; not releasable — it
  supports the claims, never carries one alone) — with its histories' questions pooled
  (`scoring.pool`; families resampled within their history). Each question is a paired yes/no
  outcome across conditions: McNemar's exact test and a bootstrap interval over question families
  (10,000 resamples, seed 0); Holm–Bonferroni across a suite's primary tests. A win = interval
  excludes 0 in ICE's favour after correction; a loss is reported as plainly. **No per-conversation
  verdicts:** each conversation is then a deep dive under the aspect it was built to test (S4
  retention by distance, S8 style invariance, S9 ablations, the laptop decision thread, …).
- **Detectable difference:** each dataset states, before running, the smallest difference its
  question count can detect (≈ 6–8 points at ~300 paired questions); smaller differences are
  reported as "no detectable difference", never as a tie. Stated 2026-10-27 (McNemar, 80% power,
  5% two-sided, 20% of pairs assumed to disagree; `scoring.detectable`), in points:

  | suite (the verdicts) | questions | all (P2) | Holm-worst (4 tests) | out-of-window, if 60% (P1) |
  |---|---|---|---|---|
  | **LSREP private (A, SW, LAP, ICE2, B)** | ≈530 (≈381 before ICE2, revision 4) | 5.4 | 6.5 | 7.0 |
  | **LSREP synthetic (S1–S9, S8 once)** | 1,044 | 3.9 | 4.6 | 5.0 |
  | *per conversation (deep dives; no verdict)* | | | | |
  | B (sealed: 64 families; seal not opened, ≈2.3 asks each) | ≈147 | 10.2 | 12.2 | 13.2 |
  | A (planned) | ≈131 | 10.8 | 12.9 | 14.0 |
  | SW / LAP (planned) | ≈58 / ≈45 | 16.1 / 18.2 | 19.1 / >20 | >20 / >20 |
  | ICE2 (planned) | ≈149 | 10.2 | 12.1 | 13.1 |
  | synthetic S1–S9 (S8 is S1's twin, not counted) | 1,044 | 3.9 | 4.6 | 5.0 |
  | BEAM (128K 400 · 500K 100; own scoring) | 500 | 5.6 | 6.7 | 7.2 |
  | LongMemEval-S | 100 | 12.4 | 14.7 | 15.9 |
  | LoCoMo, categories 1–4 (no out-of-window questions) | 1,540 | 3.2 | 3.8 | — |

  Recomputed from the real counts (and the real out-of-window share) before the first answer;
  private counts follow their question chain. (The 2026-10-27 proposal — no verdict above 15
  points — is moot: verdicts are per suite, and every suite detects ≤ 8.2 points.)
- **Hallucination non-inferiority:** ICE's rates of (i) unsupported claims, (ii) confident answers
  to never-said questions, (iii) outdated values, (iv) attribution mix-ups are not worse than
  `bare_vector`'s by more than 2 points (upper interval bound).

## 4. Comparisons and diagnostics (reported, no win/loss claim beyond §3)
- **Full history vs long context vs ICE (revised 2026-10-28):** on BEAM's 500K tier (5
  conversations, ~320K–857K tokens) the answerer itself, Muse 1.2, answers from the **entire**
  conversation within its own 1,048,576-token window; ICE and long context (256K) answer the same
  questions with the same model, so the three compare memory, not answerers, in BEAM's own
  scoring. On the 128K tier (≤ 225K tokens) long context already holds the whole conversation, so
  there it *is* full history. 100 questions: reported, no verdict. Full history is laid out like long
  context, in time order from the first turn, so a conversation's questions share one cached start.
- **Other memory systems,** run by us in the same setup (same answerer, judge, data):
  Graphiti (Zep), Mem0, A-Mem — **on LoCoMo only**, the benchmark all three report on (maintainer,
  2026-10-28). Each ingests through its own write path with FINAL's background model (gemma4:e4b)
  at temperature 0 and its own documented embedder, is searched with the raw question, and its top
  10 results sit in exactly bare_vector's evidence position. LoCoMo's two speakers reach each
  system as its own LoCoMo evaluation fed them: Graphiti and A-Mem read every message with its
  speaker's name; Mem0 keeps one memory per speaker, that speaker as its "user", and searches both
  (each memory labelled with whose it is). A-Mem is the memory layer its paper evaluated (pinned in
  `experiments/final/baselines/AMEM.json`) — its library package skips note construction; its
  fallback rate (a failed model call becoming an empty note analysis) is reported. Each system gets
  every session's date: Graphiti and A-Mem through their own options; open-source Mem0 has none (its
  date option is platform-only), so it ingests each session with its clock set to that session's
  date, as if run live that day — its code and prompts unchanged; otherwise it would date a 2023
  event to the run day (amended before any FINAL answer, 2026-10-31). Graphiti's entity-merge step sometimes receives its answer as a bare list instead of the object its schema asks for (gemma4:e4b on Ollama, despite constrained output), which crashes Graphiti's own code; the adapter wraps such a list back into that object — the answer unchanged — and reports the number of repairs per step beside Graphiti's score (amended before any FINAL answer, 2026-11-02).
- **LoCoMo** as a small, clearly labelled extra table (its known answer-key errors — ~6% — and
  lenient common judge stated; every conversation fits a 256K window, so it cannot show
  out-of-window behaviour), conditions and scoring as in §1 — Mem0's protocol (J, F1, BLEU-1) on
  categories 1–4, category 5 excluded, as memory papers do; J is judged by FINAL's model, so it is
  labelled non-official. **Each system's prompt size and its share of the conversation are
  shown beside its score** — a short conversation can be "remembered" by reading most of it —
  and ICE also answers at a 2K-token memory budget, the size the memory systems hand the model.
  LoCoMo's first speaker is always ICE's user side and the second its assistant side (124 of its
  272 sessions open with the second speaker; pairing by position would swap them). Such an
  opening line rides the user side with the first speaker's reply, names kept: ICE embeds a turn's
  user half, and an empty one could not be found (156 questions cite such a line). It is the
  common ground of most memory papers.
- **Evidence recall (turn-cited):** is every current cited turn a prompt fragment's source or
  inside the recent window? Separates "memory did not find it" from "the model misread it".
  Literal by design — a summary or fact carrying the content without citing every turn is not
  credited here (TRAPS #32); context precision, read by the judge, credits it.
- **Paper 1's measures, kept only where they add something (2026-10-27):**
  *update accuracy* — M2 on the questions whose answer changed, asked after the change
  (LSREP's evolving key: did the system follow the update?); *context precision* — the share
  of prompt fragments that carry a required item, and the share that carry a wrong or outdated
  one, for ICE and `bare_vector` (paper 1's SPF, made independent of fragment length: it
  separates "memory served stale evidence" from "the model chose the old value"); M3 is
  reported as **TUR** — correct answers per 1,000 prompt tokens (paper 1's ratio, now on a
  yes/no outcome, so it is a real rate); the **fidelity audit** — per component: did it run, is
  its output faithful (background-content audit, on B and S9), does it reach the prompt, and (S9
  only) does switching it off lower M2 → *defective / unexercised / contributing / no measurable
  effect*; the judge's 1–5 score and per-type tables as descriptive columns.
  *Dropped:* the multi-answer ranking (win rate) — M1/M2 already compare conditions question
  by question, and a preference ranking is where a same-family judge is most exposed;
  recency Δ (the distance curve replaces it); ordinal net superiority (McNemar replaces it).
  Human grades never enter an aggregate (paper 1 merged 72 of them); they are agreement only.
- **The memory decision (revision 5):** MDM, MDF and NMH per suite, beside the tokens and seconds a
  skipped read saves. On LSREP: from the controls, the synthetic quiet turns and every question's
  gate record. On the benchmarks: MDM by their own question types. On LoCoMo's controls: the same
  no-memory messages through ICE and the three memory systems. POS on the synthetic and private
  histories. Reported as measured, whichever way it falls: a gate that fetches on almost everything
  saves nothing, and a gate that withholds from needed questions costs answers.
- **Retention (S4)** by distance; **style invariance** S1 vs S8; **the parts test** — on S9 only
  (B's run dropped 2026-10-28): each part switched off one at a time, parts added one at a time (a
  group earns its place when switching it off lowers M2 on the
  questions planned for it, interval excluding 0); **run-to-run variance** (S1 replayed twice);
  **answerer sensitivity** — the cloud-answerer subset: 25 asks from each of S9, B, S5 under ICE,
  plain vector search and long context (225 contexts) answered by a non-Meta model and graded the
  same way: does ICE keep its margin?; the **cross-family judge check** — a fresh non-Meta model picked at the time — local or a cheap cloud model — run as the last pass — gives
  verdicts on those 225 contexts' Muse 1.2 answers and on the subset's answers (~450 calls); the
  family effect is Muse 1.3's leniency against that judge on Muse 1.2's answers minus its leniency
  on the non-Meta answers, with a 95% interval over question families (reported, with agreement and
  kappa on each side); **judge vs the maintainer** (exact, kappa).

## 5. Handling rules
- An answer cut at its output cap is **ungraded**, never wrong; the ungraded rate is reported per
  condition, and a condition with >5% ungraded is flagged.
- Questions a history's review dropped stay dropped. Controls (no-memory questions) are reported
  apart.
- If time runs short, the drop order is fixed in advance: A-Mem; LongMemEval-S 100 → 50; the S9 build-up. Never dropped: the
  primary tests, the hallucination measures, the full-history upper bound, the private and
  synthetic main runs, LoCoMo (the memory systems' comparison; revision 5).

## 6. Left open by design (approved as such)
- The cross-family judge — **recorded 2026-11-30 (revision 20): Claude Haiku 5.5, not qualified on the controls**: a fresh non-Meta model picked at the time — a local model or a cheap
  cloud one — qualified on the planted controls before use, run as the last pass; recorded here
  (and in `CROSS_JUDGE`, run_final.py, whose stages wait until it is set).
- The cloud-answerer subset's model — **recorded 2026-11-30 (revision 20): GPT-6 Luna** — picked at the time from a non-Meta family (default
  LongCat-2.0); recorded here before use.
- ~~The full-history model, picked at the time~~ — **recorded 2026-10-28:** Muse 1.2 itself
  (models.dev: a 1,048,576-token window, $0.10/M input, $0.002/M cached — list price matched the
  measured allowance), within its own window (`UPPER_BOUND` in experiments/final/run_final.py); a
  prompt that would not fit is reported, never cut. The long-context window is fixed: 256K (§1).
