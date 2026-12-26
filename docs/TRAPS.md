# Traps — mistakes this project has actually made, and how each was caught

**Why this file exists.** These were carried in the session handoff note for
weeks, growing one entry at a time. That made them fragile: a handoff that got
trimmed, or a session that ended badly, would lose them. They are hard-won and
several have re-occurred, so they belong in the tree.

**How to use it:** read it once at the start of a session. Each entry is a
*failure mode*, not a rule — the point is to recognise the shape when you are
inside it.

**How to add:** when something bites, add it here in the same session, with the
concrete case. An entry with no worked example is a platitude.

---

### 1. Two eval scripts cannot see a change to the pre-classifier path
`score_hard_probes.py` and `eval_probes.py` both call `load_checkpoint` and
never run `classify()`. A change upstream of the head is invisible to both, so
a green run means nothing about it.

**Re-earned 2026-10-15 (G68 check):** a harness called `extract_triplets` on the
joined `User:/Assistant:` text with no `source_sentences`, so the incomplete-fact
tolerance production gets was off — it reported 23/30 C turns failing. Called
per source unit with a sentence list, as `extract_codex` does: 0 failures.

### 2. A spec can contradict itself, or go stale
`docs/specs/README.md` rule 12: stop, verify against current code, record the
divergence in the entry, fix the spec first, then code. Never improvise past a
mismatch — that is what the specs exist to prevent.

### 3. Measuring is not permission
A designed seam that measures useless is **evidence**, not authorisation to
delete it. Ask the user — and first explain what the thing was *meant* to do.
Applied repeatedly: `growth_cap` was kept despite coverage superseding it,
because deleting it before coverage is measured to bind makes ICE *more*
expensive.

### 4. Test the direction you didn't think of
The C12a suite passed `runtime=None` at every call site, so 48 green checks
never touched the path where a runtime *is* passed — which was the only path
any live surface uses, and it was completely broken.

### 5. A two-sided assertion, or it proves nothing — and check the negative side isn't vacuous
A tight-budget check once passed on three-word fixtures that fit *any* budget.
A knee assertion asserted the wrong thing (`-1` means "no cut", which trivially
satisfies "never cuts below min_keep").
**Re-earned 2026-08-03:** the first negation assertions in
`test_codex_write_path.py` were wrong about the design — negation does not just
delete, it expires the positive edge **and** writes an active `negated=True`
edge, so "we decided against X" stays retrievable. An absence-only check would
have passed if negation had written nothing at all. Also: assert on **sections**,
not bare substrings — `"Negations: NOT uses → x"` legitimately contains
`"uses → x"`.

### 6. A crashed or leaky test leaves rows behind, and they fail a *different* test later
**Re-earned 2026-09-13 — cleanup is not isolation.** The temporal suite cleaned
its own rows but called whole-store `apply_decay()` twice. Running it on the
working store changed 180 unrelated seeded scores. Each was verified as exactly
two cycles from 1.0 and those identifiable score changes were restored. The
suite now refuses the working database and runs through
`tests/support/disposable_database.py`, which creates and removes an isolated
PostgreSQL database. Audit every worker a test calls, not just its INSERT/DELETE
statements; snapshots and tuning arms must isolate writes as well as fixtures.

`test_documents`' cleanup once selected its rows from a hardcoded filename
allow-list, so every new fixture leaked.
**Re-earned 2026-08-03, and this time it broke an unrelated suite:** two orphan
conversations (one `kind='document'`) left by a run killed mid-flight made
`test_session_scoping` fail 39/40 — `_apply_document_visibility` adds every
non-enabled document conversation to `exclude_conversation_ids`, and the
assertion compares that list exactly. `test_documents` does **not** leak on a
clean run; the residue came from the killed one.
**⇒ If a scoping or retrieval test fails oddly, check the store for orphan rows
BEFORE debugging the code.**
**Re-earned a THIRD time, 2026-08-08 — and this time the residue was partly
self-inflicted.** Two live turns driven through the proxy to validate G5, plus
an orphan `kind='document'` conversation, took `test_session_scoping` to 39/40
on exactly the check named above. The rule held: the store was inspected first
(all rows were empty shells — 0 turns, 0 `documents`), they were deleted, and
40/40 returned with no code touched.
**⚠ But the CAUSE was then misdiagnosed, which is the more useful half.** The
orphan was a *document* conversation, so `test_documents` was blamed — with no
evidence beyond the matching vocabulary. Bisecting suite-by-suite against a
cleaned store showed `test_documents` leaks **nothing** (53/53, 0 rows, and
`test_session_scoping` passes right after it); the leaker is
**`tests/test_longevity.py`**, whose `doc_conv` fixture has no cleanup.
Three additions to the habit: **(a)** end-to-end validation against the live
stack is itself a source of residue — clean up after it in the same session;
**(b)** **bisect before naming a suite** — one `for` loop over the suites with
a row count after each is cheaper than the wrong docs it saves you writing;
**(c)** a cleanup that verifies "0 rows remaining" scoped to its *own* recorded
ids cannot catch a row it created but never recorded.

### 7. A dead test can be promoted to load-bearing, and an import check will never notice
Re-check retired tests by **running** them. Corollary: do not write a test that
pins ground a scheduled item is about to change — flag it instead.
(`test_codex_2_0.py` was deliberately left unreplaced for exactly this reason,
and was rebuilt as `test_codex_write_path.py` once A9b/A12 had settled.)

### 8. Inserting a parameter mid-signature breaks positional callers silently
`_cold_lookup` started receiving a scope dict where an embedding was expected.
Related and reassuring: G23's fail-loud guard refused an unregistered vector
column and `test_longevity` caught a missing `store_meta` stamp — both were the
system telling the truth. **Do not route around a guard that fires.**

### 9. A benchmark harness that forgets `model_override` benchmarks the default model
Identical medians across "two different models" is what gave it away.
**Always print the resolved model name.** Two companions from the same session:
`pgrep -f <pattern>` matches the **waiter shells** whose own command line
contains the pattern (four wait-loops reported RUNNING for a process that had
already died — use `[a]9b_...`); and a harness that writes results only at the
end loses everything when a later arm crashes, so write after each arm.
**The `pkill` half re-earned 2026-08-08, and it is worse than `pgrep`:**
`pkill -f 'uvicorn src.api.main:app'` inside a shell command whose own text
contains that string **kills the shell running it** (exit 144), taking the rest
of the compound command with it. The bracket trick is not optional here —
`pgrep -f '[u]vicorn ...' | xargs -r kill`.

### 10. Running from the wrong directory silently changes what the system IS
Model paths in `src/` are CWD-relative (roadmap **G31**). Outside the repo root
the micro-NER falls back to a capitalized-word regex and `load_registry()`
returns `{}`, so `get_fallback_model()` drops to `default_fallback_model` —
which is a model measured to produce word salad. Both fired accidentally on
2026-08-03 and **both produced results that looked like findings** until the
working directory was checked. **Run scripts from the repo root.**

### 11. A silent fallback hides an outage
**The standing rule, and its worked example** (was a CLAUDE.md section until
2026-08-09; the rule stays there in one line, the evidence lives here).

The measured case: **every background LLM call in ICE was returning nothing**,
and the system looked fine. Reasoning models spend the whole `max_tokens`
budget inside a hidden thinking block, so Ollama returns `content=""` — and
every caller had a default. `clustering._generate_cluster_name` returned
`"Unnamed Cluster"`. `detect_blob_kind` returned `document` via its
`blob_kind_unparsed` branch. `post_flight` turned the empty summary into `None`
and let raw text win. Each of those defaults is individually *correct*
engineering. Together they made a dead subsystem indistinguishable from a
working one, for an unknown length of time.

⇒ **A fallback must be observable.** When a component substitutes a default for
a real answer, it emits at WARNING with the reason — **every time, not on the
first occurrence**. A fallback that fires on 100% of calls is not resilience,
it is an outage wearing resilience as a costume.

Two corollaries, both earned the same day. **(1)** Check the *rate*, not the
existence: `ner_utils` has a regex fallback whose own docstring says it is
"log-worthy if this fires in normal operation" — and there was no log line, so
nobody could have known it fires whenever the process starts outside the repo
root. **(2)** When a subsystem produces plausible-but-thin output, **verify the
model was actually called before tuning anything about it** — the first
explanation is usually "it never ran".

**Swept through retrieval by G36 (2026-08-09):** 22 silent `except` handlers in
`orchestrator.py` now report through one `retrieval_leg_failed` event. The
measured firing rate before shipping was zero across 476 checks, which is what
makes the line meaningful — see #13b for why that check is not optional.

**v3 research capture audit,2026-10-10:** a warning/degraded counter can still
lose the useful diagnosis. `WorkerRecovery` keeps500 message characters and no
stack/chain; an outer dispatcher cannot reconstruct internally swallowed errors.
The private full-fault observer now preserves complete sanitized exception/context
receipts before existing recovery catches them. Final provider/dispatcher/internal
catch hooks remain to wire; old truncated details stay unknown. Never claim full
fault observability from a helper test or change a pause policy just to finish.

### 12. `git log` on `main` cannot verify a history rewrite
A rewrite must rewrite **tags**. `refs/tags/v2-paper-eval` pointed into
pre-filter history and a plain `git clone` served ~5,700 personal prompts from a
public repo for two days. Verification is
`scripts/git/check_history_clean.sh --clone`, which checks what the remote
actually hands out. Also: **never resolve a tag mismatch by forcing one side to
win without first asking which side predates the rewrite** — doing exactly that
is what overwrote the good local tag with the bad remote one.
**Closed 2026-08-04:** re-pointing the tag fixed reachability, but GitHub keeps
unreachable objects fetchable by direct SHA until it garbage collects, so a
Support ticket was needed for the server-side sweep. Confirmed done — the
pre-filter commit and tag object now return 422 while the good tag target still
returns 200 (the control that stops the check passing vacuously).
⇒ **Re-pointing a ref is not deletion.** After any history rewrite on a hosted
remote, the objects survive until the host GCs them, and only the host can do
that.

### 13. A hand-authored probe set grades the author's imagination, not the system
The relation-matching ladder scored **24/24, zero errors** on 31 probes written
by the same session that designed it. On 1,152 real out-of-vocabulary relations
harvested from 300 turns, the identical cascade scored **5.7%**. The probes
tested the failures the author *expected* — space-vs-underscore, typos, helper
verbs — and the model's actual failure is **inventing new concepts**
(`is_exam_of`, `exists_in`, `has_task`), which no string method can map. The
top three real misses were `is`, `has`, `includes`: ordinary English the
197-word vocabulary simply lacks.
⇒ **Before a hand-built probe set is allowed to decide anything, harvest the
real distribution and check the probes look like it.** A probe set authored
alongside the solution is a mirror, and it will agree with you.

### 13b. …and the same trap fires on the fixtures you write for a bugfix
Same shape as #13, one week later, caught only because a live run happened.
G5's new SSE parser was validated by 8 hand-written fixtures, all green. The
first real turn through the proxy then logged `dropped=1, lines=14` on a
**perfectly healthy stream**: the terminal usage chunk carries
`"choices": []`, which raises `IndexError`, and the parser counted that as
damage. So the brand-new "this fallback is now observable" warning would have
fired on **100% of turns** — noise that trains everyone to ignore it, which is
the exact failure the logging was added to prevent.
The fixtures missed it because their author wrote what a *damaged* stream
looks like and never pasted in what a *healthy* one actually contains.
⇒ **A bugfix's own test fixtures are hand-authored probes too.** Before
trusting them, capture one real sample of the thing being parsed and put it in
the suite verbatim. And for any new warning, ask what fraction of NORMAL
traffic trips it — a fallback that always fires is not observability.

### 13c. A same-second, same-size edit is silently ignored (stale `.pyc`)
Python invalidates cached bytecode by comparing the source's **mtime at
one-second granularity and its size** against the header in
`__pycache__/*.pyc`. Change `1.2` to `1.3` — identical byte count — within the
same second as a previous run, and the interpreter serves the **old** module.
No error, no warning.
It bit twice inside one command during G9, in both directions: a negative
control that nudged a leg weight **passed when it should have failed** (the
edit never loaded), and the freeze suite then **failed after the file was
restored** (the pre-restore value was still cached). Both results were
believed for several minutes, and one of them was about to be written up as a
real finding.
The tell is the pair `stat -c '%y %s' <file>` against `ls -la
__pycache__/*.pyc` showing the same second. The fix is
`find src tests -name __pycache__ -type d -exec rm -rf {} +` between edit and
run.
⇒ **This is aimed squarely at Z1.** Its sweep is a loop of "edit one constant,
re-run, record the score" — same file, same size, fast iterations. A sweep that
does not clear bytecode between arms will silently record **the previous arm's
number** for the current arm's label, which looks exactly like a knob measuring
`plateau`. Clear the cache per arm, or mutate `settings` in-process rather than
editing files.

### 14. `alembic --autogenerate` proposes deleting every index the models don't declare
Adding one table generated a migration that also emitted **20 `drop_index`
calls and five `alter_column`s loosening NOT NULL** — including all seven
`idx_*_embedding` HNSW indexes G23 created. None of it was drift: those indexes
were made by earlier migrations and raw SQL rather than declared on the ORM
models, so autogenerate cannot see them and reads their presence as something
to remove. Applying it unread would have dropped every vector index in the
database, and retrieval would have silently gone from indexed to sequential
scan — slower, but still *correct*, so no test would fail.
⇒ **Read every autogenerated migration and delete everything that is not the
change you asked for.** Verify after applying:
`SELECT count(*) FROM pg_indexes WHERE indexname LIKE 'idx_%_embedding'` (8).

### 15. A deterministic id is not evidence of a test fixture
Cleaning residue on 2026-08-09, an empty `conversations` row with a **UUID
version 5** id was classified as test leakage — the reasoning being that only
`test_ingestion` computes uuid5s — and deleted. It was
`services/bookmarks.py::NOTES_CONVERSATION_ID`, the fixed conversation
`ice_remember` writes MCP notes into, created by **production** code. Cost was
nil (the row was an empty shell, the id is derived from a constant string, and
the service does get-or-create), and it was restored with its original
`created_at`. But the check that would have prevented it costs one command and
was run only **after** the delete: `grep -rn uuid5 src/`, which prints the
generator of every deterministic id in the system.
⇒ **Before deleting a row you did not create, grep `src/` for whatever produced
its id.** "Which suite leaked this?" quietly assumes a suite did. Three genuine
orphans in the same sweep — a `memory_slots` row, four `review_queue` rows, one
`procedural_memory` row — made the fourth look like more of the same, which is
exactly how the assumption survives.

### 16. Residue is not always inert, and "is_active" is where to look
The same sweep found a `memory_slots` row left by `test_services` on
2026-07-28: `slot_name='session_patterns'`, content `"svce0e62d24 content v1"`,
`is_active=True`, `scope_tier='global'`. `main.py` fetches **every**
`is_active=True` slot with no scope filter and the assembler renders every
global one, so that test marker had been injected into the system prompt of
**every turn for twelve days**. Any Z1 or Z2 measurement taken in that window
would have carried it.
The `procedural_memory` orphan in the same sweep is the subtler shape: it is
`is_active=False`, therefore invisible to both retrieval paths (`_procedural_lookup`
and `retrieval_svc` both filter `is_active=True`) — but `is_active=False` is
the **normal birth state** for a new pattern, and `procedural_extractor.py:86`
and `reflection.py:244` flip it to True on the next matching observation. It
was a dormant seed that a future turn could promote into a live memory whose
evidence turn had already been deleted. It was also never pruned because
C10's cascade only prunes patterns whose batches belong to a *deleted
conversation*, and this turn was removed by an ad-hoc cleanup instead.
⇒ **Rate the residue by what reads it, not by how much of it there is.** One
row can be in every prompt. And deleting turns outside `delete_conversation`
leaves procedural patterns orphaned — use the cascade.

**The leaker was found by bisect the same day, and its defect is #6c's exact
shape.** `test_mcp_server` snapshot-and-restores the `session_patterns` slot —
but the restore was guarded by `if slot_snapshot:`, and on a clean store there
is no slot to snapshot. The suite then *creates* one through `ice_slots set`
and the cleanup does nothing, so **every run left a global slot behind**. A
snapshot-and-restore cannot clean a row that did not exist to be snapshotted;
it needs a `created` flag and a delete branch, which `test_c10_c11` already had
for `pending_items` and was copied from. Fixed 2026-08-09.
⇒ **Any "snapshot the live row, restore it after" fixture needs the
did-not-exist branch.** Verify by clearing the table, running the suite alone,
and counting — which is also the bisect that names the leaker.

### 17. A config value can be present, correct, frozen — and inert
Two instances on 2026-08-11, from one afternoon, and they are the same mistake
in two costumes: **the value was verified, the effect was not.**

*Setting a knob to its off-value is not turning the feature off.* The plan for
Z1's tuning runs was `codex_relation_overlap_boost = 0.0`, to stop G34's
fires-on-every-prompt relation detector from distorting the tuned weights. That
setting is read at **one** site (a score bump). A detected relation has three
other effects, all of which survive 0.0: its fact lines are appended to the
fragment text and still consume budget; its fact edges reach
`_reinforce_codex_edges`, which writes edge strength, promotes `pending` →
`active`, and **commits**; and it still gates `_codex_enumeration`. So the
"neutralised" run would have kept mutating the store it was measuring. This is
the **second** 0.0-≠-off finding in four days — [G15](ROADMAP.md#g15) was the first.

*A literal that equals its setting is a dead knob with no symptom.*
`_session_diversify`, `_relevant_cluster_ids` and `_apply_rrf` each read their
setting only when the caller omits the argument — and every call site passed a
literal. `retrieval_max_per_conversation`, `retrieval_cluster_top_k` and
`retrieval_rrf_k` were unreachable. Nothing looked wrong because in every case
the literal *equalled* the setting (3=3, 10=10, 60=60), so the system produced
the right number by coincidence. **`test_settings_freeze.py` had a row for all
three and passed throughout**, because the declarations never moved — a suite
vouching for knobs it cannot reach.
⇒ **Never accept a config value on inspection. Change it and observe a
decision change** — which is CLAUDE.md's check-where-a-signal-LANDS rule applied
to settings rather than to classifier labels. Two consequences worth stating
separately: an off-switch must be checked at the **source** of the thing it
disables, not at the last site that consumes it; and a freeze/declaration test
proves a value was not edited, **never** that anything reads it.

### 20. The instrument you build to measure a system becomes part of what you measure
2026-08-12: three of the day's headline numbers were partly about the scorer
rather than about ICE. The scorer never called `set_budget_from_turn_count`, so
it ran at a default budget production does not use; the snapshot restored the
database but not the probe→row map, so a stale file produced "every retrieval
leg returns 0" and nearly shipped as *"retrieval is completely broken"*; and the
probe generator's ambiguity guard scored **question + answer** words when
retrieval only ever sees the **question**, letting 74% of ambiguous probes
through the check meant to stop them.

**The rule: before believing a measurement, check that the instrument reproduces
the production path.** Cheap tests that would have caught all three — does the
harness call what `main.py` calls; do the IDs in the map exist in the store; does
the guard test the same information the system has.

### 21. A metric can be green on output that does not exist
`summary_coverage` measures whether must-preserve TERMS appear. A model that
emits `Key terms: a, b, c` and one generic sentence scores **0.9375–1.0** while
producing no summary at all — measured on `granite4:tiny-h`, 12 of 12 items,
2026-08-12. The metric was working exactly as designed; "the terms are present"
and "a summary exists" are different claims and only one was being tested.

**Generalises past summaries:** any presence-based score (coverage, in-vocabulary
rate, hit counts) answers *"is the expected thing in there"* and never *"is what
is there any good"*. Pair every one with either a structural check (is this prose
or a word list?) or a human reading a random sample. On the same day the eyeball
pass overturned the metric ranking of eight models and found fabricated facts
(`kael --role--> fire mage`) that every number had scored as healthy.

### 22. `pgrep -f "<pattern>"` matches the shell that is running it
Three background waiters in one session hung forever because
`until ! pgrep -f "seed_store.py"` matched **its own command line**. The process
being waited on had exited; the waiter kept finding itself.

Use the bracket form — `pgrep -f "[s]eed_store.py"` — which matches the target
but not the literal pattern text in the watcher's own argv. Same trap applies to
`ps | grep`.

**Re-earned 2026-10-15, by name collision:** `pgrep -f '[s]weep.py' | xargs kill` meant for `sweep.py` also killed `verify_sweep.py`, a separate CPU job, mid-run. Match the full path (`[l]ogs/z2-.../sweep.py`) or kill by the PID the launch printed.

**Re-earned 2026-10-17, as a wait that never ends:** `while pgrep -f "<pattern>"; do sleep; done` waiting for a job matched its OWN shell (the pattern is in its command line) and hung after the job finished — four such waiters had to be killed. Wait on a PID, or on a file condition (line count, a DONE marker).

### 23. Reasoning about the code instead of querying the running system
**The most productive failure mode in this repo, measured 2026-08-12: FOUR wrong
conclusions in a single session, every one from reading source and reasoning
forward instead of asking the live system.** Each was stated confidently, each
was wrong, and each took minutes to disprove once actually queried.

| claimed, from reading code | what one query showed |
|---|---|
| "the pgvector query has no index, so it full-scans" | `idx_codex_entities_embedding` exists **and** is migration-covered. Read the diff, never opened the database |
| "`retrieval_max_per_conversation=3` is capping recall" | `_session_diversify` passes **90 of 90**. The token budget is the cap. Read the setting, never traced the pipeline |
| "the vector leg is dead — every hit is bm25" | vector returns **87–89 candidates alone**. Read the leg-stamping code, never ran the leg |
| "procedural extraction produced 0 for every arm" | 25–59 per arm. Read my own script's output under the **wrong dict key**, never queried the table |

**Why it is so seductive here:** the source is well-commented, the comments
explain *why*, and a chain of correct-looking reasoning over correct-looking
code produces a conclusion that feels verified. It is not. The comments describe
intent; the database describes what happened.

**The rule: any claim about behaviour gets a query before it gets stated.** Not
"read the function" — run it, print the count, select from the table, trace the
stages. If a claim cannot be cheaply checked against the running system, say it
is unverified *in the claim itself* rather than in a caveat afterwards.

**The corollary that makes this affordable:** these checks are seconds. Every one
of the four above was disproved by a single query. The cost of the habit is
nothing; the cost of skipping it was four wrong conclusions, one of which nearly
shipped as "retrieval is completely broken".

### 24. A guard that only fires in the harness makes production look broken

**2026-08-13, and it moved a headline number by 2×.** Fifteen probes returned
zero fragments and the recorded hypothesis was that the token budget stopped
them. Wrapping the live `_enforce_token_budget` showed **it was never called at
all**: retrieval exits ~120 lines earlier at `retrieve()`'s
`context_reliance == "Zero_Shot"` guard — a *defensive* guard whose own comment
says the decision is made upstream, and which `main.py` makes unreachable by
setting `context_reliance = "Long_Term_Memory"` before it calls.

The scorer called `retrieve()` directly, so it hit a branch production cannot
reach. Correcting that, plus calling the budget setter `main.py` calls, moved
recall@10 from **0.250 to 0.508** on the same store and the same probes. **A
legacy-mode control reproduced 0.250 exactly** — `recall@1` identical to 17
decimal places — which is what makes the delta attributable to the harness
rather than to luck.

**The rule: when a component has a "this should never happen here" guard, the
harness must reproduce whatever makes it unreachable.** Otherwise the harness
measures the guard, and the guard is not the system.

⚠ **Neither endpoint is a retrieval result (added 2026-08-22).** The 2× swing is
sound evidence about *instruments* — the control reproducing 0.250 to 17 decimal
places is what makes it attributable — and it is no evidence at all about ICE.
Both 0.250 and 0.508 credit only episodic fragments ([#32](#32-a-metric-can-be-structurally-blind-to-most-of-the-system)),
both were taken on a probe set later measured **64% contaminated**, and both came
from a scorer that classifies without the conversation, moving the fusion weights
on 65% of probes ([#44](#44-the-harness-classified-without-the-conversation-and-it-moved-65-of-the-fusion-weights)).
**Cite this entry for the lesson, never for the number.**

### 25. `.env` keys that Settings does not declare take the whole application down

**2026-08-13.** Three `PROBE_*` lines were added to `.env` for an experiment
script that reads `.env` directly. `Settings` is configured `extra="forbid"`, so
**every import of `src.api.config` raised `ValidationError`** — the proxy, the
workers, and all 347 tests at once. The experiment script kept working
perfectly, because it never imported Settings.

That asymmetry is the trap: the new thing was fine and everything else was dead.
It surfaced only when an unrelated command touched the production import path.

**The rule: any new `.env` key gets a declared field in `Settings` in the same
edit.** And: after touching `.env`, run something that imports the app.

### 26. Embeddings cannot tell a converse from a synonym

**2026-08-13, measured on the live encoder.** Opening the relation vocabulary
(G45) meant canonicalising near-duplicate relations by cosine. Calibration
against 30 hand-built pairs found the classes **overlap**, and the worst
offenders were exactly the pairs that must never merge:

| pair | cosine | |
|---|---|---|
| `before` / `after` | **0.8791** | above the 0.86 merge threshold in force at the time |
| `parent_of` / `child_of` | 0.8569 | |
| `teaches` / `learns_from` | 0.8159 | |

Converses share every context word, so a similarity measure places them on top
of each other. Merging `before` into `after` reverses every temporal fact in the
graph, silently.

**The rule: direction and polarity are settled deterministically, before
similarity is consulted — never by a threshold.** A curated converse map plus a
passive-marker check do that job; the threshold only ever decides between pairs
that are already known to be safe. With the guards in place the highest
unsafe pair fell to 0.787 and the threshold could be *lowered* to 0.82, catching
more true merges with fewer wrong ones.

### 27. Things that LOOK broken and are not — check here before debugging

**Every line below cost real time on 2026-08-13 and was settled by a
measurement.** They are collected in one place because each presents as an
obvious bug, and the obvious fix is wrong in every case.

**"The procedural leg returns nothing."** It is not retrieval. `_procedural_lookup`
requires `is_active = true`; activation needs `reinforcement_count >= 3`;
reinforcement needs a cross-session match above `procedural_similarity_threshold`
(0.85) — and two extractions of the SAME habit **measure 0.708**. Patterns are
born at 1 and never activate. Extraction can be working perfectly while the leg
returns nothing forever. See [G49](ROADMAP.md#g49).

**"The probe API is down / the key is wrong" (HTTP 403, body `error code: 1010`).**
Cloudflare fronts `opencode.ai` and rejects anything that looks like a scripted
client. **Send a browser `User-Agent`** and the same key, endpoint and model work
immediately. Nothing is wrong with the credentials.

**v3 update, 2026-10-01:** that browser-UA workaround is historical.
The answer judge returned HTTP400 `MissingSessionID` while the answering
adapter already supplied session identity. Current OpenCode Go requires a
stable `x-opencode-session` and the client's own User-Agent
([provider contract](https://opencode.ai/docs/go/#where-can-i-use-it)).
The judge now sends both; twelve authored controls in both orders completed.
Do not diagnose a provider/model outage from the status alone, copy a sibling
adapter without its routing metadata, or hide an API error by validating its
ERROR result again as malformed JSON. Calibration preserves the original
error reason and stops after three consecutive failures.

**"Retrieval is non-deterministic."** Two separate causes, and only the first is
a defect. (1) `access_count` was written on every retrieval and read by nothing —
now gated by `retrieval_strengthen_writes`; that took identical runs from 26/40
to 40/40. (2) What remains is **process warm-up**: pass 1 differs from passes 2
and 3 on ~2/60 fragment counts with **no rank changes**, and passes 2 and 3 agree
exactly. `_relation_gloss_cache` is a lazily-built module global and the prime
suspect (unverified). **Issue one throwaway retrieval before scoring** rather
than hunting it.

**"`== None` in the ORM filters is a bug ruff caught."** It is **required**
SQLAlchemy: `is None` does not generate SQL. E711/E712 in a `.filter()` are false
positives, and "fixing" them silently breaks the query. Same for the late imports
(E402) in `codex_extractor.py` — they look deliberate.

**"The model returned nothing, the call failed."** An empty reply is a
**legitimate answer** when the prompt says "return an empty list if there is
nothing here". `json.loads("")` raises at char 0, which reads as a failure;
retrying it three times with backoff wastes ~12s per honest non-answer and makes
a correct model look broken. Related: a **truncated** reply still contains
complete objects before the cut — salvage them instead of discarding the
generation. Discarding cost 87% of one probe class.

**"`retrieval_max_per_conversation` is capping recall."** It is not, for
within-conversation probes: `_session_diversify` exempts the CURRENT
conversation entirely, and every generated probe asks about its own. This was
claimed, struck, and is struck again.

**"`.env` says the background model is `gemma4:26b-a4b-it-q4_K_M`, so that is the
model."** That is a stale pin, not a decision. The A12 read ranked it **third**
and named **`qwen3:4b-instruct`** the practical pick — tied on summary quality at
**2.5 GB against 9.6 GB**. Check [PROVENANCE.md](PROVENANCE.md) before trusting
the pin.

**"`data/` is untracked, so commit it."** `data/` is **871 MB** across 102 files
and `data/labeled/` is gitignored for good reason (conversation-derived training
data, on a **public** repo). Only `data/relation_seed.json` is meant to be
tracked. **Never `git add data/` without `git add -n` first.**

**"The coverage metric says 1.000, retrieval is perfect."** Coverage-based scores
(`codex_multihop`, `summary_synthesis`) are **trivially satisfied on a small
store** — if the store holds only the gold turns, everything comes back.
Measured 1.000 on a 2-turn fragment where nothing useful was happening.
`score_typed.py` now refuses to let that read as a result.

### 28. A roadmap entry is not a reliable description of its own subject

**Nine consecutive entries were found wrong about themselves** — the count is not
rhetorical, it was tracked across sessions in 2026-08 (`G30`'s ground check found
five errors in one entry; `G29` made it nine, and was the first where the entry
*overstated* remaining work rather than understating it).

The failure is structural, not careless. An entry is written when a problem is
noticed, and then the code moves: the bug gets fixed by a neighbouring change,
the setting is renamed, half the work ships inside another item, or the entry's
premise was a guess nobody re-checked. Nothing forces the text to follow.

Both directions cost, differently:

* **Understating** — the entry says "add X"; X already exists, and a session
  builds a second one.
* **Overstating** — the entry lists work that is already done, and a session
  spends itself confirming that. **This is the one that wastes a whole session**
  rather than breaking a system, and it is the harder one to notice, because
  finding nothing to do feels like being wrong rather than being finished.

⇒ **GROUND-CHECK THE ENTRY BEFORE WORKING IT.** Read the item, then read the code
it names, then query the running system — *before* planning against its
description. Record what the entry got wrong in the entry itself; that is what
`ROADMAP_DONE.md`'s "what it got wrong about its own subject" field is for.
Budget for this: it is routinely the first hour of an item, and it is not
overhead — it is the item.

### 29. Derive ground truth in the EASY direction

Z1's first retrieval key was built **backwards**: take a curated answer, work
back to the turns that support it. Two rounds of fixes later it still
**mis-grounded ~20% of claims**, and hand-verification by the user **failed it
twice**. Worse, the failures were invisible to every automated check — the key
looked fine.

Two distinct problems, and only one was fixable:

1. **The direction.** Reversed — *pick a real turn first, then write a question
   whose answer is in it* — the gold turn is correct **by construction**. No
   shortlist, no confirmation step, nothing to be wrong.
2. **Some probes cannot be scored at all, and no care in the derivation fixes
   it.** Questions asking for *synthesis* ("go through my entire story") have no
   single answer-bearing turn: **38 of 91 spanned ≥6 gold turns, up to 17**.
   That is a property of the TASK, not of the derivation (user, 2026-08-11).
   Scoring them with recall@k measures nothing — they need their own metric, or
   they must be excluded. This is the same root as [G48](ROADMAP.md#g48).

⇒ When building an evaluation key, ask which direction makes the answer true by
construction, and take it. Then ask which probes the metric can *physically*
score, and type the rest rather than averaging them in.

### 30. A test that seeds stub embeddings cannot test retrieval

Codex suites seeded entities with `[0.05]*1024` — a constant vector. Every
cosine comparison against it returns the same value, so vector ranking is
uniform and the retrieval path under test is not exercised at all: the suite
passes whether ranking works or not. Named as a blind spot in
[G30](ROADMAP.md#g30) and fixed in `tests/test_retrieval_failopen.py`, the first
suite to seed **real** embeddings.

⇒ A fixture value chosen for convenience becomes part of what the test measures.
If the thing under test consumes an embedding, the fixture must contain a real
one — otherwise the green is about the stub.

### 31. "Zero edges" is not "safe to delete" — the in-flight endpoint

G44's node promotion folds a zero-edge stub into a more specific name: `plan`
becomes `the big plan`. Its safety argument was written down and is sound as far
as it goes — *only stubs are eligible, and a stub has no facts to re-attribute,
so the merge cannot destroy anything.*

It is still wrong, because **the degree count sees committed edges and the
caller is holding an uncommitted one.** `handle_triplet` resolves the subject,
then the object, then writes the edge between them. Resolving the object can
promote the SUBJECT away — at that instant the edge that would have given it a
degree does not exist. The caller then writes `source_id` pointing at a deleted
row, Postgres rejects it, and `evaluate_turn` rolls back and **re-raises**, so
the turn loses its codex *and* procedural extraction. The seeder counts the
failure and continues, so a 293-turn run completes and looks finished.

Measured 2026-08-15: 1 turn in 6 on a smoke seed with `CODEX_NODE_PROMOTION=true`;
0 in 6 with it off, same turns, store cleaned between. Reproduced deterministically
at the function level — resolve `zzrepro`, then `the big zzrepro`, and the first
entity's row is gone. Fixed with a `protect_ids` exemption for the endpoint the
caller is still holding.

⚠ **Two things this cost, and both are general.** The first repro used a
two-word generic (`zzrepro plan`) and did not reproduce — promotion only matches
an entity whose WHOLE name is one token of the incoming name, so the fixture was
never eligible and the clean result was about the fixture (TRAPS #13b again).
The second is the handler underneath: promotion's `except` called a bare
`db.rollback()` inside the caller's open transaction, which would discard the
whole batch's uncommitted work — now a SAVEPOINT, so a failed promotion undoes
only itself.

⇒ Before deleting a row on the grounds that nothing references it, ask what the
**current call stack** is about to reference. A "read the database" check cannot
see the caller's intent, and an operation that repairs the store must not run in
the middle of a write to it.

### 31b. Unusual content is indistinguishable from hallucination — unless you look

**Three times in one session (2026-08-15) something judged real corpus content
to be a model error and suppressed it.** Each time the suppression was written
by someone reasoning about what a normal conversation looks like, and each time
one SQL query would have settled it.

* `november --eye_color--> golden black` was cited across three sessions as an
  invented value, and [G43](ROADMAP.md#g43) was partly justified by it. The
  corpus owner has synesthesia; months carry colours. **The value was present in
  the source turn.** The real defect was the closed property vocabulary
  underneath.
* [G44](ROADMAP.md#g44)'s name rule refused `8`, `19`, `2023`, `9.65`, `3/80` —
  **94 numeric refusals of 2,273** — on the reasoning that a node named `8`
  cannot be looked up. Versions, years, prices, sizes and scores are numeric for
  every user; it was deleting the subject of `3.80 --score--> maths`.
* A subagent sent to read output declared a set of triplets fabricated and made
  that the **"dealbreaker"** deciding its model ranking — a verdict one query
  reversed, taking the agent's overall model preference with it. The subject
  matter is sensitive and stays out of this file: **`[PRIVATE:traps31b-third-case]`**
  in `docs/PRIVATE_CONTEXT.md` (gitignored) has the case, and names a real
  design gap it exposed — ICE stores an assistant's *hypothesis about the user*
  as a *fact about the user*, at full confidence, with nothing marking which is
  which.

The failure is not carelessness — it is that the check *feels* unnecessary. An
implausible-looking fact reads as obviously wrong, and "obviously" is doing all
the work.

⇒ **Any claim of the form "the model made this up" gets a corpus query before it
is stated, and the query goes in the write-up.** This binds subagents too: brief
them to verify against the source, because a confident wrong verdict from a
reader is more expensive than a wrong metric — it arrives with reasoning
attached. Corollary for design: a suppression rule written from an outside view
of "normal" content will be wrong for the users who most need memory.

### 32. A metric can be structurally blind to most of the system

Recall@k credited a fragment only when its `source_batch_id` matched the gold
turn — and **only episodic fragments ever set that field**. Measured on one
harvest: 4,124 episodic fragments earned 249 gold credits while **474 codex, 400
procedural and 207 timeline fragments earned zero**. Not because they were
wrong. Because nothing could attribute them to a turn.

So every recall number this project has produced — including the 0.508 that a
whole cycle celebrated, and the 0.664 called "the only solid one" — is an
**episodic-leg score reported under the whole system's name**. Fixing the
attribution alone moved 25 probes from 60% to 84% with ICE untouched.

The tell was available and ignored for months: a per-leg breakdown showing
hundreds of fragments from a leg that never once appears in the numerator.

⇒ **For any metric, ask which components can physically appear in the
numerator.** If a subsystem contributes output that the metric has no way to
count, the metric is not measuring the system — it is measuring the one part
that happens to be countable, and it will read as evidence that the other parts
do not work.

### 33. Two id spaces with near-identical names produce a confident false finding

`ContextFragment.source_batch_id` holds the episodic **row id**.
`codex_edges.source_batch` and `procedural_memory.source_batch_ids` hold that
turn's **batch id**. Verified: 9,662 edges join on `batch_id`, **0** on row id.

Comparing them can never match. When the leg-attribution fix above was first
written it compared the two spaces directly, and the result — codex fragments
scoring zero gold credits — read exactly like a substantive finding: *"the graph
does not cover the gold turns."* That sentence was one step from being written
into the roadmap.

**Recurrence, 2026-09-28:** the typed scorer already built a row→batch lookup
and used it for episodic/temporal hits, but its codex, procedural and summary
coverage branches still compared gold **row** IDs directly to derived **batch**
IDs. The top-level "two ID spaces fixed" comment hid branch-level blindness.
The correction applies the same row-or-batch identity to every branch and
checks a derived fragment from the matching batch against an unrelated one.

What separated bug from finding was asking the cheap structural question — *do
these two columns even live in the same space?* — rather than interpreting the
zero.

⇒ **Before believing a zero, check that the two things being compared could ever
have been equal.** A join count settles it in seconds, and near-identical field
names are the warning sign, not a reassurance.

### 34. Fixing one failure mode can cause a worse one in the same call

The cloud judge returned empty content on long inputs while a toy prompt worked
perfectly — a reasoning model spending its whole `max_tokens` inside the hidden
block (TRAPS #11). Setting `reasoning_effort="none"` fixed it completely.

It also made the judge stop deliberating, and it **over-called `both_failed` on
30 of 73 verdicts**, several at 100% content overlap between the answer and the
expected answer. The failure mode moved from *visibly broken* (empty strings) to
*confidently wrong* (a clean-looking verdict table), which is strictly worse:
the first stops you, the second gets published. Restoring reasoning and removing
the ceiling took `both_failed` from **49% to 31%**.

Cost of the detour: a full 150-probe run on a paid API, spent on verdicts that
had to be discarded.

⇒ **A fix that silences a symptom on a judgement task deserves the same
verification as the feature it fixed.** Reach for budget before capability: pay
for the thinking rather than switching it off. And when a fix works instantly on
a small case and the real case is expensive, test on the real case anyway.

### 35. A generator wrote an empty result over an irreplaceable input

`generate_typed_probes.py --types temporal --limit 6` built 0 prompts (the limit
excluded everything) and **wrote its output file anyway**, overwriting 420 typed
probes with an empty set. `experiments/curation_files/` is gitignored, so there
was no history to recover from. 372 were rebuilt by merging an older 328-probe
file with records recovered out of the answer-run JSONs; **48 codex probes were
lost permanently**, and those had cost a salvage fix to obtain (12 → 89).

Two mistakes stacked: a **writing** command used as a smoke test, and no copy
taken of the artifact every measurement depends on.

⚠ **THE SALVAGE LOST A FIELD, AND IT WENT UNNOTICED FOR A DAY (found 2026-08-17).**
The rebuild is worse than "89 → 41": records recovered from the answer-run JSONs
kept `question` and `gold_turns` but **not `anchor_entity`**, which only the
generator ever wrote. So **29 of the 41 surviving codex probes have no anchor**,
`score_typed.py` reads `(p.get("anchor_entity") or "")`, and those probes score
the anchor half False *by construction* — ceiling 0.5 instead of 1.0. The mean
then read as the graph regressing 0.538 → 0.317 when it had improved.
⇒ **A partial recovery is not a recovery until you diff the KEY SET, not the
record count.** `sorted({k for p in probes for k in p})` against the previous
generation would have caught it immediately. Restore `anchor_entity` when the
lost codex probes are regenerated.

⇒ **Treat a generated corpus as an ASSET, not an output.** Guards now in that
script and worth copying to any generator: refuse to write zero over a populated
file, merge partial runs instead of overwriting, and keep the previous
generation beside the new one. And run smoke tests with `--limit` against a
**temp output path**, never the live one.

### 36. Killing the client does not stop the GPU, and a long run that only writes at the end writes nothing

Two failures that compound, both hit on 2026-08-16.

**The work was lost.** `generate_typed_probes.py` collected every model reply in
memory and wrote the output file only after the last one returned. A ~2-hour
generation was killed near the end and produced **exactly what a run killed
after one second produces: nothing.** The judge had per-probe checkpointing by
then and survived its own kill with 65 usable verdicts; the generator did not,
and lost everything.

**The GPU did not stop.** The Python parent was gone from `htop`/`nvtop` and
**Ollama kept generating** — queued requests outlive the client that queued them,
and a `ThreadPoolExecutor` with N workers means N of them are already in flight.
The machine ran at **105 °C** until a full restart. Killing the process you can
see is not the same as stopping the work you started.

⇒ **Three habits for any run measured in hours:**

* **Checkpoint every unit, not every run.** Append raw results to a sidecar as
  they land. A killed run should be resumable or salvageable, never repeated.
  Cost is one `open(..., "a")` per call; the alternative is hours.
* **Stop the server, not just the script.** `pkill` on the Python parent leaves
  Ollama working. Unload the model explicitly:

      pgrep -f '[g]enerate_typed' | xargs -r kill
      ollama stop <model>            # the part people forget
      ollama ps                      # verify nothing is resident

* **Keep concurrency low on a local GPU.** `--workers 3` against a 27B model is
  three simultaneous generations on one card. Thermals, not throughput, are the
  binding constraint, and there is no backpressure telling you so.

⚠ **Related, and it bit twice the same day:** `/tmp` is cleared aggressively on
this machine. Three run logs vanished mid-session, including the one holding a
two-hour generation's progress. **Write run output under
`experiments/curation_files/`, never `/tmp`.**

---

### 37. A presence metric turns one row into 0.000 or 1.000, and reports both as a result

`score_typed.py` scores the `procedural` class as *"did any procedural fragment
come back at all"*. On the two seeded arms, that metric produced:

| arm | procedural rows | `is_active` | fragments returned | **reported score** |
|---|---|---|---|---|
| 2 — `fixed-gemma4-e4b` | 58 | **0** | 0 | **0.000** |
| 1 — `fixed-qwen3-4b-instruct` | 61 | **1** | 40 of 40 probes | **1.000** |

**Same defect, opposite extremes, one row apart.** Activation requires
`reinforcement_count >= 3`; on arm 1 exactly one pattern reached 4 and every
other sits at 1. That single row is the leg's whole candidate pool, so it is
returned to every query — verified against the leg's own SQL, the nonsense
string `zzzq wumpus glorbnax fleeb` retrieves it at cosine 0.4147, identical to
what a real question gets.

**The zero was predicted; the 1.000 was not, and it is the dangerous half.**
[PROVENANCE](PROVENANCE.md) 2026-08-16 recorded *"the procedural leg will score
zero and it is NOT retrieval"* — correct, on arm 2, and it reads as a flag to
investigate. The identical defect on arm 1 reads as a **finished subsystem**. A
zero gets chased. A 1.000 gets celebrated and then built on.

⇒ **Three habits:**

* **A presence test is not a quality test.** *"Is the expected kind of thing in
  there"* cannot answer *"is what is there any good"* — CLAUDE.md's second
  question, and this is the worked case. Score what the fragment says, not that
  it exists.
* **Before believing a perfect score, ask what the candidate pool is.** A metric
  over a pool of one is a constant. `select count(*) … where is_active` is the
  whole check and it takes seconds.
* **⚑ Feed the subsystem something it must fail.** Nonsense input is the cheapest
  instrument in this repo: one query against `zzzq wumpus glorbnax fleeb`
  distinguished "retrieval is working" from "the pool has one row" instantly,
  after a 372-probe run could not. **Do this before quoting any score at or near
  a ceiling.**

⚠ **Corollary — the same run's `codex_multihop` failed the mirror-image way.**
29 of 41 probes had lost the `anchor_entity` field the metric reads, so the
anchor half scored False *by construction* and capped those probes at 0.5. The
mean (0.317) read as the knowledge graph regressing from 0.538; on the 12 probes
that could actually be scored the graph had **improved**, 68.5% → 75%. **A field
missing from the probe file is indistinguishable from the system failing, unless
you split the population by whether the field is there.**

---

### 38. An undeclared `.env` key takes the whole application down

Adding `COE_API_BASE_URL` / `COE_API_KEY` / `COE_MODEL` to `.env` — and nothing
else — broke **the proxy, the workers and every test at once**:

```
pydantic_core.ValidationError: 3 validation errors for Settings
coe_api_base_url
  Extra inputs are not permitted [type=extra_forbidden]
```

`Settings` is a pydantic-settings model with extras **forbidden**, so it reads
every key in `.env` and refuses any it does not declare. There is no partial
failure: `settings = Settings()` runs at import, so the first thing that touches
config dies, and so does everything downstream of it.

⚠ **This is the second time.** `config.py:549` already carried the note — *"took
the application down — the proxy, the workers and every test at once. Found
2026-08-13, seconds after they were added."* It was found in seconds that time
because a test ran immediately; it was found the same way here, by a test that
had nothing to do with config.

⇒ **An env var is not optional configuration — declare it in `Settings` or do
not put it in `.env`.** The two steps are one change, never two. And the reason
it stays cheap is that *something ran straight afterwards*: the failure is
instant and total, so any test at all catches it. Add the var, then run
anything.

⚠ Note the shape it hides behind: the traceback names **pydantic**, not your
edit, and points at `config.py` rather than at `.env`. If config suddenly fails
to validate and you did not touch `config.py`, look at `.env` first.

---

### 39. A subsystem can produce output that never reaches the prompt

Two independent instances the same day, and they look identical from the score:

| subsystem | produces? | retrievable? | reaches the prompt? | reported as |
|---|---|---|---|---|
| procedural | 1 active pattern of 61 | yes, on every query | yes — but it is the *same* one always | **1.000**, a tautology |
| batch summaries | 3, covering 89 turns | **yes** — `_batch_summary_lookup` returns 2 fragments at cosine 0.52 / 0.48 | **no** | **0.322**, unchanged after fixing the producer |

The batch-summary case is the sharper one. `batch_summaries` sat at **0**, so the
obvious diagnosis was "the summariser is broken". It was not: `seed_store` calls
it and the call had failed **once, transiently**, inside a `try/except` that
prints a warning nobody read. Running it produced summaries immediately.

**And the score did not move.** The producer was fixed, the leg demonstrably
works when called directly, and `summary_synthesis` stayed at 0.322 — because
`leg_budget_share` gives **episodic 95–99%** of every request and the summary
fragments are trimmed before assembly.

⇒ **"The subsystem produces output" and "the output reaches the prompt" are
different claims.** Three questions, in order, before crediting or blaming any
leg:

1. **Does it produce?** `select count(*)` on its table.
2. **Does its leg return it?** Call the leg directly with a real embedding — not
   through `retrieve()`, which fuses and trims.
3. **Does it survive the budget?** Read `leg_budget_share` on a real request.

A failure at (3) looks exactly like a failure at (1) from the score, and fixing
(1) changes nothing. ⚠ The corollary bites the other way too: a subsystem can be
fully *broken* at (1) and still score **perfectly**, if the metric only asks
whether *something* came back — see [#37](#37-a-presence-metric-turns-one-row-into-0000-or-1000-and-reports-both-as-a-result).

⚠ **And a `try/except` around a periodic job converts a transient failure into a
permanent one.** The seeder logs and continues, which is right; what was missing
is that nothing ever re-ran it or checked the count afterwards. A worker whose
output is a *precondition for a measurement* needs its row count asserted, not
its exception caught.

---

### 40. A result written outside the tracked tree is a result you will lose

**What happened (2026-08-20).** A 293-turn seed's log was written to
`/tmp/ice_ner_arm_seed.log`. The machine rebooted between sessions and `/tmp`
was cleared, so that arm's per-chunk grounding lines — the only record of how
often extraction grounded nothing — are gone permanently. The comparison they
existed for cannot be run. Nothing errored; the file simply was not there the
next day.

**It was recoverable only by luck.** The same outcome happens to be persisted in
the database as `codex_edges.extraction_confidence`, so the question could be
re-asked a different way. That is not a plan.

**The trap is wider than `/tmp`, and this is the part that surprises people.**
In this repo the *durable* set is much smaller than it looks:

| location | status |
|---|---|
| `experiments/curation_files/**` — score runs, judgements, snapshots, probe sets | **gitignored** (it carries the corpus) |
| `logs/` | **gitignored** |
| `docs/SESSION.md` | **gitignored, and emptied at session end** |
| `/tmp` | cleared on reboot |
| `docs/PROVENANCE.md`, `ROADMAP.md`, `TRAPS.md`, `FEATURE_INVENTORY.md` | **tracked — the only durable home** |

So "I wrote it down" is ambiguous, and three of the five places a number
naturally lands are erased on a different schedule. A judged run whose verdicts
sit in `experiments/curation_files/judgements/` is one `git clean` from gone,
and the session file that summarised it is emptied on purpose.

**The rule.** *When a run produces a number anyone might cite later, copy the
number into a TRACKED doc in the same session — normally
[PROVENANCE.md](PROVENANCE.md), which already owns "what was done".* The JSON
artifact stays where it is and is still worth keeping; it is the **evidence**.
The tracked doc carries the **claim**, so the claim survives losing the evidence.
Write experiment logs under `logs/` or `experiments/` rather than `/tmp` — they
are still gitignored, but they survive a reboot, which `/tmp` does not.

**The tell.** You are about to say "it's in the session file" or "it's in the
judgements folder" about a number that will be quoted next week. Both are local
and both are swept.

---

### 41. Six instruments in one day ran clean and returned the wrong number

**2026-08-20, during the A9b two-arm comparison.** Every defect below was in the
MEASUREMENT, not the system. None raised an exception. Each returned a plausible
number that would have been reported as a finding.

| # | instrument | what it actually measured | how it was caught |
|---|---|---|---|
| 1 | arm-B config mirror | full TURN vs production's CHUNK — 24 spans against 13 | its own equality assert |
| 2 | stratified probe sampler | target recomputed inside the loop against DRAINING pools, so a 40-probe type stopped at 20 | output count looked short |
| 3 | codex quality sampler | `left join conversations c on true` — a CROSS JOIN for a column never printed; every triplet rendered 3× | sample looked like duplicate extraction |
| 4 | answer judge | source double-truncated (3 turns × 1,200 chars, then 4,000) — judge saw a **median 12.7%** of the gold | **the user asked whether the GT was too small** |
| 5 | gold consistency check | `evidence` numbering is type-dependent — absolute for `codex_multihop`, RELATIVE to a 14-turn window for `procedural`; read as absolute it declared **34 of 40 valid probes broken** | the failure pattern was too uniform to be real |
| 6 | ablation patch | filtered a `(fragments, classification)` TUPLE as if it were a list | read the patched line back |

**⚑ 2026-08-26 — DEFECT 4 RECURRED IN A NEW SCRIPT, AND THE SAME PERSON CAUGHT
IT THE SAME WAY.** `judge_summaries.py` was written with `source[:4000]` and
`summary[:2000]`. The sampled turns run to **22,694 chars** (median 3,572), and
**3 of the 6 turns in the first calibration were over the cut** — two at 9,292
and 10,655, so the judge read ~38-43% of the source while grading a summary of
all of it. It returned **13 of 18 clean summaries flagged as `fabricated`**, a
result that read as a dramatic finding about local models inventing, and was an
artifact of not showing the judge the evidence.

Worse: the fix already existed *in this repo*, three lines of comment in
`judge_answers.py:154` beginning **"⚑ NO CAP. This was `source[:4000]`"** — the
identical constant, in the identical role, with the reasoning written out. The
maintainer's words on catching it: *"are we giving the judge the truncated
source truth to compare as we have gone thru this bs before."*

⇒ **A cap on evidence is not a performance detail, it is a silent change to what
the judge is allowed to know.** Grep any new judge for `[:` before trusting one
number it produces, and treat a fix recorded in one file as a rule for all of
them — a lesson written in a comment does not travel to the next script by
itself.

**What they have in common.** Not one crashed. Each produced output of the right
SHAPE — a percentage, a count, a table — and the shape is what gets believed.
Defects 1, 3 and 5 were caught only because a human or an assert found the
*pattern* implausible, never because anything failed.

**The cost when it is not caught.** Defect 4 alone produced three successive
readings of the same run that each reversed: "arm A wins decisively" → "arm B
wins the graph type" → "dead heat". Two full interpretations were written and
withdrawn. Defect 5 would have deleted 34 valid probes and declared the ground
truth broken.

**The rules that actually work, in order of what they saved:**

1. **Write the assert that would FAIL.** Defect 1 was caught by a mirror-equality
   check written specifically because a mirror is an adjacent system until
   proven otherwise. That is the only defect caught by design rather than luck.
2. **Prove the instrument DISCRIMINATES before spending the run.** Before the
   3-hour ablation, all three conditions were run on 2 probes to confirm they
   produce different fragment counts. An ablation whose conditions are
   accidentally identical returns a clean, meaningless null.
3. **Do not interpret a comparison until the metric has been checked against its
   own ground truth.** Both withdrawn interpretations came from reading a
   comparison before checking what the judge could see.
4. **A number whose failure pattern is too uniform is an instrument bug.** 34 of
   40 probes broken *in exactly the same way* is not data about the world.

**The tell.** You are about to report a number from an instrument that has never
once returned an error. Ask what it would look like if the instrument were wrong,
and check that specific thing.

---

### 42. A new session proposes work the project already did, or work on things it no longer has

**Two instances in one afternoon, both caught by the user, neither by me.**

1. **Proposed re-running a settled experiment.** After measuring the codex graph
   at 20% triplet correctness, the obvious hypothesis was "the extractor is a 4B
   model — try a bigger one." That experiment is **A12**, run 2026-08-12: eight
   models, 4B through 26B, same 60 turns. **The 26B ranked THIRD**, and A12's
   conclusion is explicit — the defects were *"present in ALL SEVEN arms.
   Universal ⇒ prompt/design, not model capability."* The answer was on disk,
   in PROVENANCE, under a heading naming the item.
2. **Nearly ablated a deleted subsystem.** Queued `mera` as an ablation leg.
   MERA was deleted by A4; the flag survives only because it was **re-homed**
   onto the graph-enumeration path. Right answer by luck — the leg does measure
   something — but the reasoning was "the flag exists so the thing exists."

**Why this shape recurs.** A session starts with no memory of what was tried.
Everything looks unexplored. The unexplored thing is *interesting*, so it gets
proposed with confidence — and a confident proposal to re-run settled work is
expensive twice over: it burns the hours, and it implies to the user that the
earlier result did not exist or is not trusted.

**The rule: CHECK THE BLAST RADIUS BEFORE PROPOSING OR CHANGING ANYTHING.**
Both directions, and both are cheap:

- **Backwards — has this been done?** Before proposing an experiment, grep
  PROVENANCE and ROADMAP_DONE for the *subject*, not the item id you have in
  mind. `grep -n "model comparison\|eight-arm" docs/PROVENANCE.md` would have
  cost seconds and saved an hour.
- **Forwards — what does this touch?** Before changing or removing anything,
  find every consumer. A flag existing does not mean its subsystem exists
  (`mera`), and a subsystem existing does not mean anything reads it — the
  codex leg feeds BM25 query expansion and the timeline leg, neither of which
  is obvious from `_codex_graph`'s signature. Disabling codex silently disabled
  timeline; nothing recorded that until an ablation exposed it.

**The tell.** You are about to say "we should test whether X" or "we can just
remove Y" in a session that started less than an hour ago, about a subsystem you
have only read today. Both sentences are a cue to grep first.

---
### 43. Two harnesses disagreed with production about one argument — and the diagnosis of WHY was wrong for a day
<!-- Rewritten 2026-08-22. The original entry's rule was right and its mechanism
     was wrong; both halves are kept, because the correction is the lesson. -->

**2026-08-21, corrected 2026-08-22.** A full day of retrieval measurement — a
two-arm comparison, a three-condition codex ablation, a five-leg ablation, ~2,000
scored requests — was declared invalid because the harnesses call
`orchestrator.retrieve()` with `scope=None` while *"production passes a populated
scope"*.

`retrieve()` does take both a `conversation_id` parameter and a `scope` dict, and
it does derive its conversation filter from **the scope only**
(`orchestrator.py:515`):

```python
conv_id = None
if scope and "conversation_id" in scope:
    conv_id = scope["conversation_id"]
```

**⚑ But the "production" column of the table that proved it was built BY HAND.**
It compared `scope=None` against a hand-written `scope={"conversation_id": …}`,
and cited `services/retrieval_svc.py:152` as the authority — which is the **MCP
`ice_context` pull**, where the scope is *supplied by the caller*. The evaluation
harnesses model the **chat proxy**, whose scope comes from
`resolve_retrieval_scope(db, conv_row)` at `main.py:421`.

Run against the three conversations actually under measurement:

```
f8192c3f  scope_type='auto'  project=None  ->  scope = {}   conv_id = None
33681aa4  scope_type='auto'  project=None  ->  scope = {}   conv_id = None
def5743a  scope_type='auto'  project=None  ->  scope = {}   conv_id = None
```

`services/scoping.py:114+` sets `conversation_id` for `none` and `project` modes
and `conversation_ids` for `manual`/project-attached — and for **`auto`, the
default mode, it sets neither.** The only scope mutation between `main.py:421`
and `:606` is `scope["timescope"]`. So `conv_id` is `None` in chat production
too, and the claims the retraction withdrew were **true of ICE as it runs**:
`_batch_summary_lookup`'s own-conversation half really never fires, and
`batch_summary` appears in **zero** of the 15 recorded `legs_seen` dicts.

**What the defect actually is.** `scope=None` and `scope={}` differ at exactly
**one** reachable site — every other scope read is `if scope`-guarded and treats
them identically:

```python
# orchestrator.py:534-536
cluster_ids = self._relevant_cluster_ids(...)
if cluster_ids and scope is not None:      # <- None skips it; {} applies it
    scope["cluster_ids"] = cluster_ids
```

Measured on 30 stratified probes, both ways: production sets cluster ids on
**90%** of probes and the returned fragment set differs on **17%**. Real, and
two orders of magnitude smaller than the retraction claimed — bounded here only
because `_cluster_filter`'s `OR NOT EXISTS` arm keeps unclustered turns and 268
of 293 turns are unclustered.

**⇒ Two rules, and the second is the one that was missed twice.**

1. **Find the production call site and diff its arguments** — the original rule,
   and it stands.
2. **⚑ Diffing a call site's SIGNATURE is not diffing its ARGUMENT'S VALUE.**
   `retrieval_svc.py` passes `scope=scope`, which reads as "production passes a
   scope" and is useless; the question is what `scope` *contains* on the path you
   are modelling. Evaluate it — `resolve_retrieval_scope(db, conv_row)` is one
   line in a REPL — and do it for the conversations actually under test, because
   the answer depends on their `memory_scope_type`.
3. **And when a system has more than one production path, name which one the
   experiment models.** ICE has two callers of `retrieve()` and they disagree
   with each other. "Production" was ambiguous, and the ambiguity is what let a
   hand-built column pass for a measurement.

**The tell, restated.** The original entry ended: *"a zero that clean is nearly
always a switch, not a design."* Half right. The zero **was** a switch — the
switch is just also thrown in production, which makes it a design defect in ICE
rather than a defect in the instrument. Before attributing a perfect zero to the
harness, check whether production produces the same zero.

---

### 44. The harness classified without the conversation, and it moved 65% of the fusion weights

**2026-08-22, and it is the defect #43 was standing in front of.** Every Z1
harness calls:

```python
c = clf.classify(question[:2000])            # score_typed.py:202, and three siblings
```

Production calls (`main.py:448-451`):

```python
result = classifier.classify(user_message, conversation_id=str(conversation_id))
```

That argument is not decoration. It makes the classifier build a **CL7 context
prefix** from the conversation's recent turns and embed *that*, so the head sees
a different vector. Measured on 100 stratified probes against the live store:

| | differs |
|---|---|
| `topic_tags` | 69 / 100 |
| `intent_tags` | 66 / 100 |
| **RRF leg-blend weights** | **65 / 100** |
| routed model (⇒ context window ⇒ token budget) | 42 / 100 |
| B2 retrieve/don't-retrieve decision | 0 / 100 |

The blend weights **are** the fusion ranking (`orchestrator.py:588-596`). So 65%
of every scored probe fused with weights production would never use, and 42%
derived their memory budget from the wrong model's context window.

**Three things make this worse than #43, which got all the attention:**

* It is **~4× the perturbation** of the scope defect (65% vs 17%), and it was
  invisible while #43 was being written and retracted.
* The **older paper-era runners get it right** —
  `experiments/mature/run_mature_experiment.py:547` and both flaw-ablation
  runners pass `conversation_id=cid`. This is a **regression introduced with the
  Z1 harnesses**, not an inherited habit.
* B2 flipped on **0 of 100**, so the one signal anybody would have spot-checked
  looked perfectly stable while everything downstream of it moved.

⇒ **When a production call passes an argument the harness omits, ask what that
argument CHANGES, not whether the call succeeds without it.** An optional
parameter that alters an embedding is not optional. And check the *older* code
before assuming a divergence is inherent: a harness that used to be right and
is now wrong is a regression with a commit behind it.

---

### 45. A metric measured whether the model obeyed a formatting instruction

**2026-08-22, on the write path — the first time it had ever been examined.**

`summary_coverage` (`turn_density.py:172-180`) is the **trust gate**: its own
code comment calls it *"precisely the trust gate that decides whether a summary
may be injected at all"*, and `post_flight.py:228` uses it to decide whether the
stored summary **replaces the raw turn** in the prompt:

```python
inject_raw = not (summary and coverage >= settings.turn_summary_coverage_threshold)
```

It scores the fraction of must-preserve terms — named entities, figures,
identifiers — appearing anywhere in the summary.

**And the summariser's own prompt orders the model to append them**
(`post_flight.py:75-78`):

> *"End with two final lines formatted exactly as: `Key terms: <comma-separated
> list of the named entities, figures, and identifiers that appear in the …>`"*

Same three categories. So the metric largely measures compliance with a
formatting instruction, and a model that writes a poor summary followed by an
obedient term list scores the same as one that writes a good summary.

Measured on the live store: **193 of 212 summaries (91%) carry the block**,
coverage averages **0.971 with 79% at exactly 1.000**, and every stored summary
ends in a comma-separated list rather than a sentence. At that distribution the
0.7 threshold effectively never binds — **99 turns have their raw text replaced
in the prompt** by a summary nothing verified, and 2 of those are bare
comma-separated lists with no prose at all.

**This is the MECHANISM behind [#21](#21-a-metric-can-be-green-on-output-that-does-not-exist),
which blamed a weak model.** #21 measured `granite4:tiny-h` emitting
`Key terms: a, b, c` plus one generic sentence and scoring 0.9375–1.0, and read
it as that model failing. Every model does it, because the prompt asks for it.
The scoring bug and the prompt were written to serve each other and nobody read
them side by side.

⇒ **Read the metric and the prompt that produces its input in the same sitting.**
A presence metric over terms the generator was told to list is not a measurement,
it is a receipt. And when a metric saturates — 79% at the ceiling — that is the
symptom, not a sign of health: ask what it would take to score *low*, and if the
answer is "disobey the format", the metric is measuring the format.

---

### 46. A floor measured for one source, applied to a comparison it does not cover

**2026-08-22/23, four times in one session, by the session fixing measurement.**

Each time the shape was identical: measure a variance, establish a floor, then
apply that floor to a comparison the measurement never touched.

| the floor measured | what it actually covered | what it was applied to |
|---|---|---|
| judge self-consistency **±2.5 pts** — same store, same seed, same 200 triplets | the judge alone | a comparison of two DIFFERENT stores, where sampling and extraction also vary |
| **1.1%** volume spread between two arms | one pair, one configuration | called a "noise floor" for all runs |
| model deterministic — **12 warm calls identical** | within ONE process | concluded the model was deterministic, full stop. Across processes it is not |
| **grounded 2.5% correct** | a **40-triplet** subgroup | quoted as a settled finding in three tracked docs |

The last one is the sharpest. At n=40 the 95% interval on a rate near 15% is
about **±11 points**, which spans every number in that table — and
`extraction_confidence is INVERTED` was written into PROVENANCE, HANDOFF and
the Z1 index on that basis. Re-measured over 124 turns on two seeds, the runs
**disagree on the direction**. Withdrawn.

**Why it keeps happening.** A floor feels like a property of the system once
you have one number for it. It is not — it is a property of *one comparison
under one set of held-constant things*. Change what varies and the floor no
longer applies.

⇒ **Before using an interval, say out loud what varied when you measured it and
what varies in the comparison you are about to make.** If the second list is
longer, the interval is too small. And **never quote a subgroup rate without
its n** — a percentage over 40 rows is not a finding, it is a hint.

**⚑ FIFTH INSTANCE, 2026-08-23 — and this one had already been written down as
a finding.** "The direction rule is worth **+9.4 points**" compared a control
judged with the **flat sampler** (11.0%, 191 triplets from ~76 turns) against
treatments judged **`--per-turn 3`** (17.1% / 14.4%, 368 from 124). Two
samplers, one subtraction. Re-judging the *same control store* — same judge,
same seed, nothing changed but which turns were sampled — gives **16.7%**. The
entire claimed effect was the 5.7-point gap between the two samplers, and the
real effect is **+0.28 pts, z=0.09**.

What makes this instance worth its own paragraph: the previous four were caught
by the session that made them. This one **survived a session, got written into
FEATURE_INVENTORY, ROADMAP and the Z1 index as ⚠ UNRESOLVED, and shaped the
queue** — the small-model sweep was ordered behind it on the theory that fixing
the prompt was the live lever. It was flagged as unresolved, which is what saved
it; had it been flagged as *settled* it would have been load-bearing.

⇒ **A number produced by two different instruments is not a difference, it is a
difference between instruments.** Before subtracting two rates, check they were
sampled the same way — not just judged by the same model with the same seed.
Rule 4 in the Z1 README said *"same judge, same seed, or the comparison is not a
comparison."* That was necessary and **not sufficient**; it now says sampler too.

---

### 47. Temperature 0 is deterministic WITHIN a process, not across them

**2026-08-23.** Twelve alternating warm calls in one process returned
byte-identical text, so extraction was declared deterministic. Two seeds in
separate processes then shared only **6 of 9** raw responses, diverging on
call 1 with the model already resident:

```
X: [{"object":"detroit","relation":"manufactured_by","subject":"ford"}]
Y: [{"object":"detroit","relation":"lives_in","subject":"ford"}, …]
```

Temperature 0 makes *sampling* deterministic — it does not make the *logits*
bit-identical. Batch composition, kernel selection and memory layout differ
between processes, and two near-tied tokens then resolve differently.
`manufactured_by` against `lives_in` is exactly that kind of tie.

⚠ **It matters more here than the token difference suggests**, because
canonicalisation feeds accepted relations back into the vocabulary and every
minted entity changes what later turns resolve against. One flipped token on
turn 1 changed **31 of 48 turns**.

⇒ **Verify determinism ACROSS PROCESSES, never within one.** And when a system
turns out to be irreducibly variable, stop trying to remove the variance and
start reporting it: repeated runs, stated intervals, and no claim that a
difference is real unless it exceeds the observed spread. ⚠ Check *which*
quantity is unstable before despairing — here **which triplets exist** varies
substantially while the **aggregate correctness rate** moves only 2.7 points
across two seeds, and only the second one most claims depend on.

---

### 48. An unordered SQL read is a coin flip that decides your data

**2026-08-23, three instances in one file.**

`SELECT DISTINCT relation FROM codex_edges` had no `ORDER BY`. Postgres returns
rows in whatever order the plan produces, and that shifts as the table grows
and is vacuumed — so the relation vocabulary arrived **in a different order on
every run**. `canonical_relation` takes an argmax over that list, and real
candidates sit thousandths apart (`has`/`have` **0.9469**, `fails`/`failed`
**0.9431**), so list order decides near-ties. Fixing it made turns 1–19
reproduce exactly where previously turn 1 diverged.

Three more in `get_or_create_entity`, all `.first()` over sets that can hold
several rows: the alias lookup (`aliases` is an array and nothing makes it
unique across entities), the merge_key tier (**many-to-one by design** — that
is its whole purpose), and the promotion scan (which iterates a `set()` *and
mutates the store as it goes*).

⚠ **Picking the ordering key is its own trap.** The first attempt used
`created_at`, which does not exist on `CodexEntity` — caught only by a test.
The obvious substitute, `last_updated`, is **worse than useless**: it MUTATES
on every touch, so it cannot express "which came first" and would have looked
stable while silently reordering. `id` is a random uuid that differs per run.
The right key was `canonical_name` — UNIQUE, so a total order, and derived from
content rather than from history.

⇒ **`.first()` or an iterated `.all()` without `ORDER BY` is a defect wherever
more than one row can match**, and doubly so when the loop writes. Order by
something CONTENT-DERIVED and immutable; a timestamp that mutates and a random
id are both traps that look like fixes.

---

### 49. The metric a change was aimed at moved, and the change made things worse

**2026-08-24/25, twice in one day, on the same investigation.**

Two guards were added to the extractor and each **hit its own target metric**:

| guard | its target | result |
|---|---|---|
| relation vocabulary in the prompt | in-vocabulary relations | **50.9% → 75.2%** ✅ |
| canonicalisation rule | capitalised subjects | **54% → 30%** ✅ |

Both were called wins. Then a blind round measured **truth**: the vocabulary
scored **22% correct against the bare prompt's 60%** — a 38-point drop that
clears zero. It had hit its target *by forcing facts onto dictionary words that
did not fit*: `MIT/Stanford/CMU --works_at--> Google India`,
`authors --cites--> authors`, `AI/ML paper --writes--> AI/ML paper`.

⇒ **Hitting the metric you aimed at is not the same as improving the thing.**
A guard that optimises a proxy will optimise the proxy.

**And the same day, the mirror of it.** The shape table said
`ice_baseline` was best on nearly every column — 1.0% capitalised subjects,
74% in-vocabulary, zero parse failures, most facts per turn. It measured **15%
correct with 30% reversed**. **Structure is not truth, and a system can top
every structural column while being mostly wrong.**

⇒ Before believing a table, ask which column would still look good **if the
thing under test were broken**. Every column in that one would.

**The bad diagnosis this also produced, worth keeping:** the jamming hypothesis
was checked with a *relation-concentration* test — do a few words dominate? They
did not (19.5% vs 18.2%), and that was read as exonerating. It was not: the
jamming spread across **many** dictionary words, which concentration cannot
detect. **A null from a test that could not have detected the effect is not
evidence of absence.**

---

### 50. A guard added for one model silently broke the next one

**2026-08-25, wiring G63/P1.**

Three defences, each added for a real measured failure, each firing correctly —
and together they made a better model look broken:

* **`reasoning_effort: "none"`**, added 2026-08-03 because a reasoning model
  spent its whole budget thinking and returned empty content. NuExtract3 *is* a
  reasoning model and needs that budget.
* **`max_tokens = 1200`**, itself a raise from 500 for exactly this defect —
  still one size too small. Template mode lost **30 of 60 turns** at 1200.
* **`chunk_tokens = 550`**, from an era of small context windows, splitting a
  1,178-token turn into three so entities introduced in one chunk were described
  in another.

⇒ **A guard encodes an assumption about the thing it guards.** Swap that thing
and the guard is a bet on a model that is no longer there. **When replacing a
component, audit what was added to compensate for the old one** — those are the
first things to break, and they break quietly, looking like the new component's
fault.

**The corollary that cost the most time here:** the first three hours of
debugging blamed NuExtract3. The bug was ours — a parse filter testing
`all(k in item ...)`, key PRESENT rather than value a STRING, so a `null`
admitted a triplet that killed a `.strip()` two hundred lines later and lost the
**whole turn's** extraction. Invisible for months because the JSON schema
guaranteed strings on the only path anyone used.

**v3 recurrence, 2026-10-03:** the opposite overcorrection stopped the manual
seed on turn4. A strict string-only parser rejected a specialist row containing
an exact source sentence and null relation/object. Earlier controls covered
null objects only, and a one-turn control in another history missed this shape.
NuExtract3 documents null as an absent field. Generalize the existing attributed
source-only contract to all nullable triple fields; never guess a graph edge.
Test partial fields through the actual claim writer/retriever, plus missing
keys, wrong types, unsupported quotes, truncation and later-chunk rollback.
The same four originals must also finish through real local-model replay.
Passing controls qualify the repaired contract, not every output in a long run.

### 51. A threshold the tester invented turned a working instrument into a false negative

**2026-08-26, choosing whether 174 probes could be salvaged.**

`gt_feasibility.py` asked whether the anchorless probes have enough lexical
signal to shortlist a candidate turn. It cut at a top-candidate score of **1.0**
— a number chosen by the person writing the script, checked against nothing —
and reported:

> **171 of 174 probes have no lexical signal.**

That would have condemned 171 recoverable probes as needing regeneration. The
calibration takes one extra query: run the same cut against the probes whose
gold turns are **already known to be correct**.

| population | median top-candidate score |
|---|---|
| anchored (gold known good) | **0.78** |
| anchorless (under test) | 0.64 |

The threshold rejected most of the *known-good* probes too. And the stage it was
judging already **recovers the true gold turn in the top 6 for 343 of 368 =
93%** of the cases where the answer can be checked.

⇒ **A cut-off invented by whoever is running the test is not a measurement.**
Every threshold needs a population where the right answer is known, run through
the same cut, before it is allowed to classify anything. Ask *"what would a
KNOWN-GOOD case score here?"* — and if that is unknown, the threshold is not
ready to be used.

**Why this shape is expensive:** it fails toward "the data is bad", which feels
like diligence and quietly discards work. The opposite error announces itself;
this one is congratulated.

### 52. `summary_coverage` rewards a model for NOT summarising

**2026-08-26, the background-model bake-off. A SECOND hole, after
[#45](#45-a-metric-measured-whether-the-model-obeyed-a-formatting-instruction).**

#45 caught the metric scoring compliance with a formatting instruction; that was
fixed by `strip_generated_index`, which scores the prose and ignores the model's
own `Key terms:` index. The metric is no longer circular. It is still a
**presence** metric, and presence scales with length:

| model | coverage | prose chars | % of source turn |
|---|---|---|---|
| `lfm2.5:8b` | **0.973 — best of 11** | 3,372 | **95%** |
| `mistral-nemo` | 0.896 | 425 | 12% |
| `ministral-3:8b` | 0.859 | 866 | 24% |
| `qwen3:4b-instruct` | 0.814 | 917 | 26% |

Median source turn: 3,553 chars. **The model that summarised least scored
best**, because a near-verbatim copy contains every must-term by construction.

⚠ **This is the trust gate.** `post_flight` uses coverage to decide whether the
summary **replaces the raw turn** in the assembled prompt. So the gate cannot
distinguish a good summary from the absence of summarisation — and the same
model was independently the worst in the field on the reconciler (0/9), which
is what prompted the check.

⇒ **A presence metric needs a compression term, or a length bound, or it is
partly measuring output length.** More generally: when a metric's best scorer is
also the worst performer elsewhere, look at the metric before crowning it.

**⚑ AND IT IS WORSE THAN BLIND — MEASURED THE SAME DAY.** Once the faithfulness
judge passed its own controls (planted fabrications caught 15/16, verbatim
copies called faithful 16/16), 42 real summaries from three models were graded:

| verdict | n | mean coverage | clears the 0.7 trust gate |
|---|---|---|---|
| faithful | 29 | 0.803 | 23/29 = 79% |
| **fabricated** | 13 | **0.914** | **13/13 = 100%** |

Fabricated summaries score **higher** coverage than faithful ones inside every
model tested, and the fabrication rate tracks coverage across models
(0.859 → 43%, 0.814 → 29%, 0.768 → 21%). **Every invented summary cleared the
gate; a fifth of the honest ones did not.**

**The mechanism is the prompt feeding the metric, again.** `_summary_llm_call`
orders *"every one of these MUST appear verbatim"*. A model that cannot ground a
must-term invents context to carry it, and coverage then rewards exactly that.
So the instruction manufactures the defect the metric scores well.

⇒ **A gate can be worse than absent.** An absent gate admits everything; this one
admits invention preferentially, which is a filter running backwards. Whenever a
generator is instructed to include terms that a metric then counts, assume the
pair is coupled and measure the coupling before trusting either.

### 53. A resident local model can be reachable, deterministic, and still be in a bad generation state

**2026-08-30, resuming the v2 LongMemEval-S run.** The same
`qwen3:4b-instruct-bg` blob and template that had produced valid triplet objects
ten minutes earlier began returning this on the extractor's fixed capability
probe:

`["user","lives_in","berlin","user","works_at","vertex labs"]`

The response was non-empty, valid JSON, semantically recognisable, and identical
across five `temperature=0.0` calls — but it was a flat list, so the v2 parser
correctly produced zero triplets. Reachability, a one-word `ok` probe, full GPU
residency, and deterministic output all looked healthy. A clean
`ollama stop qwen3:4b-instruct-bg` plus reload restored the expected object array
immediately, without changing the model definition or code. The root cause of
the resident bad state remains unknown.

⇒ **Preflight the output contract, not merely model reachability or non-empty
text, on every resumed run.** When a previously passing local model starts
failing that fixed contract repeatedly, preserve the raw response, cleanly
reload that one model, and re-run the same probe before changing prompts,
parsers, or evaluation code. A coherent response is not proof of a healthy
structured-output path.

### 54. `nohup` inside an agent shell is not proof that a process survived the shell

**2026-08-31, restarting the v2 LongMemEval-S run under Codex.** A launch using
`nohup run_lme.sh ... &` returned success, but the process was gone immediately
and its redirected file was empty. The execution sandbox reaped the background
process when its shell ended. The previous attached PTY launch had likewise
disappeared when the assistant turn ended, halfway through an instance.

No completed answers were lost because the runner writes answers atomically and
rejects partial stores, but hundreds of pair-level model calls were repeated.
A transient user systemd service survived the launching tool call and exposed a
stable unit state, PID, journal, and stop operation.

⇒ **Verify liveness after the launching shell has exited.** For a long local
experiment started by an agent, a returned PID or zero exit status is not the
test. Query the process from a fresh command and require new durable progress.
Use an external supervisor (here, `systemd-run --user`) when the run must outlive
the agent turn; keep the experiment's own resumability as the second line of
defence.

### 55. Equal identifiers with different Python types turned the current conversation into an external one

**2026-08-31, v2 LongMemEval adapter.** The adapter created its conversation id
with `uuid.uuid5()` and passed the `UUID` object into `retrieve()`. Retrieved
fragments carry `conversation_id=str(row.conversation_id)`. The values print
identically, database filters work, and every scoping check looked healthy — but
`_session_diversify` used a direct Python comparison.

It therefore saw every current-conversation fragment as external and applied
the three-per-conversation cap. The live trace was unambiguous: BM25 45 + vector
100 → RRF 111 unique → diversify **3** → budget 3. Changing only the current id
to `str` gave diversify 111 → budget 31. This invalidated 500 oracle ICE answers
and 20 stratified ICE answers while leaving the direct-SQL vector arm untouched.

⇒ **Identifier equality needs a type-invariance control at every in-memory
boundary.** A UUID that works in SQL is not proof it works in Python. For any
scope, owner, tenant, conversation, or project id, run the same fixture once as
the ORM/native type and once as the API/string type and require identical
decisions — especially before interpreting a suspiciously exact cap as a system
property.

### 56. Stopping a supervised shell pipeline can kill the logger before the worker handles its signal

**2026-08-31, thermal safety stop.** The systemd unit ran
`uv run python ... | tee run.log`. `systemctl --user stop` signalled the entire
control group. `tee` exited while Python's SIGTERM handler was finishing the
current pair; the next structlog write hit `BrokenPipeError`, and even the
runner's failure message hit the same closed pipe.

Atomic answer files still protected completed work, but the operation described
as "graceful stop" was not graceful and its own diagnostics became unavailable.

⇒ **A graceful worker signal and a control-group stop are not equivalent when a
pipeline is involved.** Either supervise the worker directly and let the journal
own logging, or signal the worker first, wait for its clean exit, then stop the
wrapper. Verify the runner's normal stop footer; process absence alone proves
only that it stopped.

### 57. A resumable scorer reported its process list instead of its disk state

**2026-08-31, 4,096-token retry of 33 mute LME judgements.** `Ctrl-C` set the
scorer's stop flag while four HTTP calls were active. The remaining queued calls
returned `None`, but `pool.map` still yielded 33 entries, so progress printed
`33/33`. The final report used the in-memory list assembled at process start,
where all 33 mutes had deliberately been removed for retry; 15 skipped files
were never added back. It printed `full_ice 7 / 485` and looked complete despite
500 files still existing on disk.

⇒ **When files are the resumability source of truth, reload them before every
final report.** A work queue reaching its end means every item settled, not that
every result was written. Progress now distinguishes settled from written, uses
a five-item cadence for small tails, and the final report repartitions the full
on-disk judgement set.

### 58. “OpenAI-compatible” did not mean both OpenAI endpoint families worked

**2026-09-03, selecting a cloud model for the v2 LongMemEval run.** The
OpenCode model list advertised `muse-spark-1.3-contributor`, but every minimal
request to `/chat/completions` returned HTTP 500. That reproduced an earlier,
much wider test matrix and appeared to confirm that the model itself was down.

The user then supplied the missing control: the identical logical request sent
to `/responses` completed with HTTP 200 and output exactly `OK`. Nothing about
the credential, model id, or prompt changed. Only the endpoint family did. The
successful Responses payload also exposed a different output shape and 393
hidden reasoning tokens for a two-character visible answer.

⇒ **Compatibility is endpoint-specific, not provider-wide.** When a provider
calls itself OpenAI-compatible, test every API family the model claims to support
before declaring the model unreachable. A Chat Completions failure says nothing
about Responses. The harness must parse each schema explicitly, and a reachability
pass still does not establish long-context latency, token-budget behaviour, or
judge quality.

**v3 recurrence, 2026-10-06:** Muse's selected v2 LongMemEval Responses role did
not automatically carry into the separate v3 paired-answer judge, which kept an
old global DeepSeek pin. Report the actual selected role/model/endpoint. Use an
explicit judge-child profile; editing the global PROBE_MODEL would invalidate a
frozen seed because its identity hashes all Settings. Historical judge evidence
on one task/model revision does not qualify another rubric or revision. Reuse
the working transport and test current requests in both orders, then keep
independent answer-pair qualification separate from endpoint availability.

### 59. The same model family on a faster server was not the same memory writer

**2026-09-04, preparing the matched v2 LongMemEval run.** Replacing Ollama's
`qwen3:4b-instruct-bg` with the official `Qwen/Qwen3-4B-AWQ` on vLLM looked like
a serving-only optimisation: same 4B family, fixed temperature-zero extraction,
and a much faster GPU path. Reachability and JSON shape both passed.

The semantic control did not. The Ollama build extracted both directed facts:
`user --lives_in--> berlin` and `user --works_at--> vertex labs`. The AWQ/vLLM
build emitted one reversed fact, `vertex labs --works_at--> berlin`. Supplying a
literal Ollama-style chat template changed the failure instead of fixing it:
reasoning leaked into the output and exhausted useful extraction space. The
exact Ollama model then processed a real 6,731-character LongMemEval turn into
11 triplets in 3.3 seconds, making the speed justification weaker too.

⇒ **A server, quantisation, and chat template are part of model identity when
the model writes benchmark state.** “Same family” and “valid JSON” are not
parity. Before accepting an inference optimisation, hold the prompt fixed and
assert a semantic property with direction—not merely a non-empty parse. If the
writer changes, every downstream answer changes, so either rerun every control
under the new writer or reject the substitution.

### 60. ORM-created test stores can omit the production constraint being tested

**v3, 2026-09-20.** The isolated conversation/slot suite reported a failed slot
uniqueness check and a failed review update. The wrapper correctly used a fresh
database, but `Base.metadata.create_all` omitted the migration-only NULLS NOT
DISTINCT index. A deliberately duplicated slot survived, and a later read could
select that duplicate. The working store already had the correct index.

Mirror the existing index in ORM metadata, then rerun:28/28 passed. Isolation
prevents cross-suite residue; it does not establish migration/schema parity.
Before changing a service to fix an isolated-test failure, inspect the actual
constraints. Keep migration roundtrips separate from ORM-created behavior tests.

**v3 campaign follow-through, 2026-10-01:** other migration-owned vector
indexes were still missing from ORM bootstrap. A fresh isolated Alembic chain
also failed at 15998d67a6f2 while dropping absent `idx_episodic_embedding`.
Neither finding authorises changing the memory algorithm. The manual campaign
now freezes and transactionally clones current production memory-table DDL
only, with no user rows; a real 35-table check verifies columns/defaults,
constraints and indexes, and refuses schema drift or missing ownership on
reattachment. This checks current schema parity, not installation migrations.

### 61. Exception text can contain the memory a log was meant to protect

**v3,2026-09-21.** An intentional idempotency collision during cold restoration
returned a SQLAlchemy exception. The shared retrieval warning stringified it,
which includes SQL parameters: raw evidence, speaker metadata and verification
records. A log saying only that retrieval failed still copied its input payload.

Keep exception class and SQLSTATE, plus the failing leg; do not stringify database
or provider errors by default. A control planted private source text in an actual
StatementError and asserted it never reached the logger while database rollback
still occurred. Testing with a harmless ValueError would have missed the shape.

### 62. A background task captures arguments before a streaming fallback chooses its model

**v3, 2026-09-23.** The chat route added its post-flight task before the
`StreamingResponse` generator ran. `model_used=model_to_use` therefore captured
the *primary* model even if a timeout switched to the local fallback while
streaming. The user saw and ICE stored fallback text, while post-flight was told
the primary wrote it. The G32 native-transport repair now carries completion
and final model identity in mutable generation state; a route control times out
an external model, succeeds locally, and checks the model handed to maintenance.
Whenever a value can change inside a lazy stream, test what the later callback
receives, not what the request handler set before returning its response.

### 63. Two citation numbers can counterfeit ten supporting turns

**v3, 2026-09-24.** Procedural extraction accepted `EVIDENCE: 99,100` when
only ten messages were shown. It then attached *every* batch in the sitting as
support and activated a pattern when the sitting contained ten turns, even if
the model cited only two. A separate periodic reflection writer could reinforce
the same uncited pattern on repeated passes. The working store held zero
procedural rows, so this was a live code-contract defect, not a measured
contamination count.

Map every citation to an in-range, writer-attributed user source before storing
it. Count only cited batches and independently resolved sittings; retain
observations without promoting them when provenance is unavailable. A valid
number is still not proof that the cited message supports the proposed habit —
semantic support needs its own check.
### 64. A second observation may have a different event type from the first
The v3 Codex writer emits `edge_added` for the first source batch and
`edge_strengthened` for a distinct later batch. C10 deletion looked only for
an external second `edge_added`; its test created precisely that artificial
event, so it reported that corroborated edges survived while ordinary
two-source edges expired when their first conversation was deleted. Inspect the
writer's event vocabulary and a surviving original warm/cold source, then test
both source orders through deletion and the actual reader. Reading the edge is
not a new source observation.

### 65. The first source of a graph edge is not its only visible source

**v3, 2026-09-24.** The Codex writer correctly put a second independent batch
in `observed_batches`, but scoped graph paths filtered on the primary
`source_batch`. Conversation B could contain its own supporting sentence yet
fail to retrieve the edge because A first created it; archiving B made it
invisible to the scope resolver too. Resolve graph scope from warm and cold
source batches, filter by the selected visible original, and render and credit
that same source. A stronger source writer alone does not fix a reader that
still assumes one immutable source.

### 66. Two evidence paths can show the same turn without sharing a budget identity

**v3, 2026-09-25.** Codex sentence fragments carried the originating batch ID,
while episodic fragments carried the row ID. Both correctly attributed their
source, but the per-source collapse could not compare them. In a 20-pair
development replay, one follow-up selected 17 sentences alongside their
containing source turn; across all prompts 236 selected claim excerpts appeared
verbatim in selected episodic text, costing 14,600 claim tokens. Check the
*admitted prompt* for exact same-source containment, not only candidate counts
or a shared-looking provenance field. A summary or another source does not
prove that an excerpt is present.

### 67. A correct answer can conceal that memory never ran

**v3, 2026-09-25.** In a three-arm source-to-answer development probe, B2
suppressed retrieval for an explicit question about an earlier action. Every
arm had zero selected memory fragments, yet the cloud answerer gave the
expected command because it was common world knowledge. Two arms explicitly
said they could not verify that this was what the user had done. A lexical
answer check alone would have counted all three as memory successes while the
memory system contributed nothing. Record the gate, admitted source evidence
and source-specificity of the gold before assigning answer credit. The same
question phrased five ways yielded four retrieve and two no-retrieve decisions;
a global bias that removed those flips also added 26 false retrievals on the
existing 655-negative calibration set. Fix the decision with both positive and
negative controls, not just the one missed phrasing.

### 68. A safe write fallback can be completely unreadable at the prompt budget

**v3, 2026-09-25.** A 20-pair replay wrote two complete-source rolling notes
after long NLI pairs returned unknown. The notes covered 13 and seven turns;
neither fit the 650-token own-note allowance. All three subsequent prompts
received zero notes despite a healthy writer and vector index. Check the
*selected prompt*, not the count of stored summaries. Keeping original evidence
is necessary, but the fallback packing unit must be small enough to select
without cutting an original turn.

### 69. The model's input unit can be smaller than the application's chunk unit

**v3, 2026-09-25.** Background NuNER received 250-whitespace-word pieces, but
its installed GLiNER processor counts punctuation/code as additional model
words and truncates at 384. A real replay warned that a 622-model-word piece
was truncated to 384, hiding tail entities from downstream decisions. A
configured word count is not the model's bound; window with that loaded model's
splitter and prove tail coverage through the actual caller.

### 70. NLI can import a true-sounding relation that the source never asserted

**v3, 2026-09-25.** A G51 containment candidate over `emotional validation`
and `validation` seemed safe after NLI gave 0.998 entailment to “emotional
validation is a kind of validation” on a source that explicitly called it a
preferred kind. Earlier `validation loss` and hypothetical controls stayed
out. The matched opposing source — “I track emotional validation in the model,
and validation matters to me” — gave the *same proposition* 0.991 entailment
despite saying nothing about their relationship. In an actual disposable
writer test, that score created a false graph edge. The candidate was removed
before shipping. A local Laya typed-choice shadow also called the unrelated,
hypothetical and former-relation sources `asserted`.

When names themselves suggest a plausible world relation, an NLI entailment
score can reflect that prior rather than the source's assertion. Hold the
proposition fixed and vary only the *source*, including a same-name parallel
mention, before letting a verifier authorize a graph write. A positive-only
source test proves nothing about this failure shape.

**Re-earned in read-side source proof, v3 2026-09-27.** A native source-need
judge accepted21/22 original QA source blocks but also2/22 same-speaker
other-event blocks. An inspiring future collaboration became a cause for
earlier work; one speaker's positive remark became shared agreement. Every
quote was literal. A current-message binary proof initially passed50/50 easy
controls, then falsely suppressed7/22 unrelated-source controls, sometimes
citing the question itself as answering evidence. Both switches stayed OFF.
Holding speaker names fixed while changing the event caught what absent-source
and supplied-positive controls missed. Proof must concern the complete answer
claim and every question qualifier, not merely an exact relevant quotation.

A further claim+NLI revision dropped a requested October qualifier: the claim
was true yet did not establish the full answer. Source entailment and question
coverage need separate checks. A broad agreement question also allowed a
plausible alternative answer in its supposedly opposing source. Manual review
can miss ambiguity just as substring-based labeling does; retain the failed
instrument, exclude disputed gold from clean binary scoring and do not make
the deployed threshold fit those labels.

The question can also contaminate the verifier's premise. Paired frozen forms
passed13/13 with detached original sources, then10/13 when the COMPLETE current
message included the source and appended question: conditions asserted only in
the question became apparent entailments. Quote-local checks rejected those
conditions but lost original speaker/date context and rejected valid answers.
Check the actual joined request, keep the complete source check and retain
original citation context; conservative non-admission is not evidence that the
memory fact is false or should be removed. Reused development passes cannot
activate a semantic gate or stand in for an independent negative panel.

### 71. A sourced answer does not validate a counterfactual training label

**v3, 2026-09-27.** A source-need dataset contained the correct original
statement: pickup moved from 2:10 to 2:45, with a question asking for the
revised time and a gold answer of 2:45. Its generated `current_distractor`
field was 2:10. The builder presented that as **the current value**, hid the
original source and labeled the question as needing old memory. The supplied
current fact now answers the current-value question; the old gold answer no
longer defines that counterfactual. Two other revised-value rows had the same
mistake. All source/gold substring checks passed. Training was interrupted,
and only reviewed old-value questions retained current-value distractors.

Validate the entire constructed input and its question, not just whether the
answer occurs in the original source. A transformation can change which fact
is authoritative even when every original string remains intact.


### 72. An unload acknowledgement can precede actual model release

**v3,2026-09-27.** The first real shared-client→NuNER→idle-runtime drain
received Ollama `done_reason: unload` for the general model and extraction
override, cleared ownership, and logged success. An immediate `/api/ps` still
listed NuExtract as resident. The mocks exercised the acknowledgement but
could not see the asynchronous runner exit.

Confirm exact named-model absence within the existing timeout before forgetting
its ownership. Keep failed or still-resident models due for a later idle retry.
A bounded real rerun confirmed both Ollama models absent and NuNER cache
released, with only the shared encoder process remaining. Control-plane success
is not the resource postcondition it was intended to establish.

### 73. A safe fallback for one scope can leak another source's text

**v3, 2026-09-28.** Batch summaries gained individually scoped source parts,
but the first compatibility path for a mismatched part index returned the full
parent aggregate. When only one of five parent sources passed an explicit batch
or cluster scope, that fallback could include all five. The ordinary index and
full-aggregate tests passed because neither combined a subset scope with a
damaged index. Before shipping, the reader was changed to require every parent
source to pass scope before using the aggregate, and the combined control was
added. A fallback must satisfy the access contract of the *representation it
returns*, not merely the candidate that led the reader to it.

### 74. A complete-seed plan can still call the old small loader and restore an incomplete store

The 2026-09-29 v3 entry audit found a 1,471-turn reseed plan beside a seeder
that still calls the curated-checkpoint loader, which currently returns only
293 turns. The snapshot module says its table list is ORM-derived, but it is a
hardcoded list of 14 tables that omits current Codex claims/links and batch and
conversation notes. A successful seed and matching counts over those 14 tables
would certify the wrong corpus and an incomplete restore without an exception.
**Check the actual loader output and compare a restored store's reader-visible
source links, not just its selected table counts, before tuning.** The code
audit caught this before a new scored run; no invalid v3 score was published.

### 75. A chronological cutoff can make every memory probe a recent-history probe

**v3, 2026-09-29.** The unified catalog supplies a `split_turn` for all 444
typed probes, so it initially looked sufficient to ask each question during a
sequential reseed. A second check showed **all 444 cutoffs equal the latest
gold-source turn**. At that moment the answer can sit in the 40-turn recent
window, even if every long-term retrieval leg fails. A successful full-ICE
answer or selected-source count would not demonstrate long-term memory value;
a recent-history control can receive the answer for free.

Compare the question cutoff with the latest gold turn and the *actual recent
window*. Treat immediate questions as write/read-path diagnostics. Delay a
candidate beyond that window, then review the expected answer against every
intervening turn before scoring: a later correction can make the original gold
wrong. The current selected histories permit 378 such delayed candidates;
66 have no sufficiently late cutoff. Neither the delay nor the old answer
automatically makes a valid scored probe.

### 76. A probe ID can identify a file-local row, not a global question

**v3, 2026-09-29.** The unified 618-question catalog reused 33 original IDs:
49 extra curated rows and one extra typed row shared an ID with another
question. A chronological trace could distinguish some by conversation and
cutoff, but the cloud answer writer and label audit keyed only by `probe_id`.
That would overwrite an answer, attach a review to the wrong question, or
silently shrink a paired denominator. This was found while building a
section-checkpoint source-review packet, before a scored run.

Derive a stable identity from source, original ID, conversation, source file,
cutoff and question. Assert uniqueness across the entire scheduled panel and
carry the old ID as metadata. Do not use a catalog's local ID as a global key
merely because a small sample happened to have no collision.

### 77. A deterministic-looking lexical guard can change its answer by process

**v3, 2026-09-29.** The source-first checkpoint screen initially counted 112
eligible questions in one process and 113 in another. The older
`better_elsewhere()` helper summed floating-point IDF weights while iterating
a Python set of shared words. Hash order changes between processes; for a
borderline equal-score rival, rounding changed the `>=` rejection decision.
The helper now sorts the terms before summing. Two independent catalog checks
then returned 113. Freeze the question-time vocabulary and stable reduction
order before calling a candidate set reproducible.

### 78. A gold source can reach the final prompt without a retrieved fragment

**v3, 2026-09-29.** The new reseed trace initially credited only selected
retrieval fragments. But final prompt assembly may include a complete original
turn through a source-mode conversation note, then suppress the redundant
retrieved fragment. The old funnel would say “gold lost before final prompt”
while the answerer actually saw the complete original. The harness now records
visible source-note IDs separately and reports their union with selected
fragments. Keep rank@5/@10 tied to the ordered retrieved candidate fragments;
a note reaching the prompt does not retroactively make retrieval rank better.

### 79. Original timestamps do not make a historical replay use the historical clock

**v3, 2026-09-29.** The seed stored original 2025–26 turn timestamps, but
relative-time parsing, prompt wording (“Current date and time”), retrieval
recency, maintenance age cutoffs and SQL reflection could still read the
2026-09-29 run clock. The source-time order and as-of row count therefore
cannot certify that temporal decisions match a live conversation at the
original date. The harness now anchors query timescope, prompt date and
retrieval recency to each original question timestamp. Writer/maintenance
internals, SQL `NOW()`, decay and cold archive still need separate treatment;
mark affected findings off-production rather than borrowing credibility from
the complete turn count.

**v3 follow-up, 2026-10-01.** The isolated instrument now supplies source time
to memory-path Python clocks/ORM defaults and explicit SQL `NOW()`. Actual
ORM writes, stale-slot cutoffs and warm-to-cold movement pass opposing clock
controls; real clocks are restored after scope exit. The replay now drives
all ten periodic memory jobs, while declaring its synchronous turn-boundary
schedule rather than claiming asynchronous scheduler equivalence.

**Origin correction, v3 2026-10-01.** Two selected histories had orderly
parseable dates but their text-export builder constructed five-minute gaps.
Calling those dates original caused false calendar authority even after every
clock was correctly anchored. Preserve their declared simulation schedule,
write `synthetic_raw_import`, carry the caveat into source/query/judge metadata,
and keep real-retention claims separate. The third history's 101 complete
user/assistant/time tuples exactly match its provider export. A valid datetime
does not establish where that datetime came from.

### 80. Diagnostic questions can change the conversation they measure

**v3, 2026-10-01.** As-of questions originally used normal exposure writes.
The full prompt could raise access/retention before its vector control, and
both could reinforce evidence before the next recorded historical turn.
Freezing answers afterward cannot remove this contamination. Historical
preflight must keep real exposure behavior; diagnostic probes must observe
the same state without modifying it. The harness now disables exposure writes
inside a PostgreSQL read-only transaction and rolls back each probe. Actual
SQL rejects an attempted write, and graph exposure stays unchanged during the
probe while still changing retention on the normal historical path.

**Repeat-path control, v3 2026-10-02.** A two-turn test initially asserted that
total store access stayed zero. The second historical turn legitimately reads
the first, so that assertion conflated real exposure with diagnostic exposure.
Compare all35 table fingerprints immediately before and after each observer;
the corrected live control passes while normal historical exposure remains on.

### 81. A catalog answer can repeat an assistant's distortion of its own source

**v3, 2026-10-02.** Complete original-source review found a tentative user
recollection restated by the assistant as a precise value. The catalog key then
adopted that precision and an unsupported evaluative conclusion. Another key
made optional character description look mandatory even though the question
asked about a relationship. Adding a gold-turn ID would have certified the
wrong answer target in both cases. Keep catalog provenance immutable, record a
source-reviewed key with explicit attribution/uncertainty and required versus
optional facts, and judge against that reviewed key. Preserve the original
user/assistant source for audit. Recent-only answerability is a separate
eligibility judgment; excluding a recent question does not mean its answer is
false. These source reviews do not independently qualify the answer judge.

### 82. Recorded task labels can still disappear from the measured result

**v3, 2026-10-02.** The answer files retained reviewed knowledge scope and
semantic tasks, but the paired judge grouped grades only by historical probe
type. It could therefore pool easy public controls with private-memory misses.
An authored five-pair coordinator fixture demonstrates the failure shape:
4/5 pooled correct conceals0/1 private recall and a much higher private token
cost. This is a stubbed-judge instrument control, not an observed memory rate.
Consume reviewed scope/tasks in partial/final outcome and token reports. Show
empty and unreviewed cells, errors and uncertainty, and dependent family counts.
Multi-label task groups overlap; neither their totals nor repeated family
occurrences are independent samples. Saving the label is not measuring it.

### 83. A direct worker call inherits validation, but not the scheduler's recovery

**v3,2026-10-03.** The manual seed called `evaluate_turn` directly, so a
retryable extraction error escaped the serial campaign immediately even though
the live runtime would catch it and retry the job. The second manual attempt
reached turn54, where an otherwise unchanged source-only quote collapsed a
double space. Byte equality rejected it; earlier null-field controls had not
covered this real output. Resolve whitespace-only copies to original offsets,
retain original bytes, and keep changed-content negatives. Reproduce the actual
source/model/NER request; a guessed output shape is insufficient.

Recovery belongs at the transaction boundary: a periodic job may have committed
before a later error, so restore the complete durable seed checkpoint before
retrying it. Require a fresh persisted failure before classifying a retry;
an old extraction error beside a new identity refusal must never authorize it.
Bound retries and retain attempts. A persistent pause is not successful work,
and suppressing its exception would falsify the experiment.

**v3 recurrence, 2026-10-04:** turn80 copied only the first letter's case;
replaying the same failure three times wasted a prefix. Normalize only for
source-copy lookup, return original bytes, and isolate complete typed unsupported
proposals instead of poisoning the entire batch. Keep malformed/truncated calls
as actual failures. An original remaining retrievable does not assert its model
proposal is correct. Distinguish an isolated model failure from an integrity
failure and from a repeated outage: retain degraded source/job receipts,
checkpoint before outage pause, and report every planned case. Cloud unconfirmed
requests also consume a durably reserved attempt; interruption must not reset
billing/retry caps. An ungraded ERROR is neither a wrong answer nor a clean tie.

**v3 recurrence, 2026-10-05:** a returned `length` completion proves the model
responded; three such content failures were incorrectly called an outage at
1120 saved turns. Retain the degraded data, but count transport failures for
transport outage decisions. Preserve a frozen run through a registered exact
instrument-only transition, never an edited old manifest or arbitrary hash
bypass. Even editing pinned code during a disposable resume test invalidates
its checkpoint: one control correctly refused for that reason and was rerun
without concurrent edits; it never counted as a passing recovery measurement.

### 84. Model cleanup and cancellation boundaries can stall healthy memory work

**v3,2026-10-03.** Native source-proof calls requested `keep_alive=0` despite
already registering with ICE's owned-model release manager. An actual repeated
frame request took6.77s after unload and3.21s resident; provider loading was
3.52s versus0.31s. Keep residency between calls and use idle-drain release;
standalone replay needs exit cleanup because it has no idle scheduler. This
control isolates reload overhead, not whole-campaign speed or competing-app cost.

The live chat generator also set its in-flight flag before yielding initial
status events but reached its finally afterward. Closing on the first event
left the flag nonzero in an actual route control, blocking background GPU
dispatch. Start the flag with no yield before the protected generation try.
Test cancellation both before generation and during its first content event,
alongside success and upstream failure; a normal completed stream hides it.

### 85. Disabling retrieval legs does not disable every store-derived fragment

**v3, 2026-10-06.** A recent-only control disabled all seven search legs, yet
the temporal empty-window helper directly queried nearest source eras and
appended a fragment after fusion. R4 correctly paused on control contamination
at1434 saved turns. The low-confidence wide-net path also has its own SQL and
labels results `fallback`, bypassing normal vector-leg wrappers.

Keep the integrity assertion. Recent-only must skip the entire search while
retaining shared budgeting/assembly; a warm-vector-leg control must suppress
temporal notes and stay on that leg under weak classifier confidence. Test both
helper positives through full ICE and negative controls through shared final
preparation, not only the overridden leg methods. Verify saved controls before
preserving their prefix. A second instrument repair needs the checkpoint's Git
baseline, distinct archived receipts and an ordered registered transition chain;
the original run header identifies code before the first repair, not the current
paused checkpoint. Never replace an old manifest or overwrite its first receipt.

### 86. Replaying a completed upstream stage can invalidate saved downstream work

**v3, 2026-10-07.** Answer requests durably reserved an unconfirmed error before
being sent. A successful response cleared the error string but retained the
temporary error type. On resume, second-attempt successes were falsely promoted
to degraded rows; finalized answer files were rewritten. The judge correctly
refused their changed file hashes after seven returned orders. Terminal progress
also counted false success dispositions as errors.

Clear temporary request metadata on success and require an actual error before
terminal promotion. A completed upstream artifact must be byte-stable on rerun,
including its bookkeeping. Test answer completion with successful retries and
real exhausted errors, interrupt a judge order, rerun upstream, then resume the
judge; isolated stage tests missed this composition. Count actual errors.

Do not disable the identity guard or replace the judge's hashes. Removing ONLY
the false success fields reproduced both original pinned SHA256 values exactly.
Archive inputs and untouched judge state durably before restoring proven bytes;
refuse changed text and active operators. A closed runner transition permits
read-only completed output reuse, never new calls or old partial-output reuse.

**2026-10-09:** adding failure telemetry changed runner and adapter hashes.
Three integration tests correctly rejected the stale completed-transition chain.
Register only inspected exact metadata revisions and unchanged finished inputs;
bind the helper/registry too and test actual file hashes. Closed edges can
compose, but arbitrary adapters, profiles and partial stages stay rejected.
Verify the real completed artifacts read-only and unchanged; never repair this
by repinning old judge inputs or repeating completed calls.

### 87. An uncertainty container is not an uncertainty count

**v3, 2026-10-07.** Completed r4's replay report says
`summary_support_unknown=0`. Its counter checks `summary_support is None`,
but the stored field contains separate summary and abstract verdict dictionaries.
Reading those dictionaries finds986/986 nonempty summaries unknown with
SupportInputError, and971/980 abstracts unknown. All originals remain available;
the large prompt cost reflects a protection mechanism with no useful summary
substitution on this corpus. Inspect the actual schema and status/reason
denominators. A report's zero can hide100% fallback without any missing row.
Distinguish absent candidate, absent verdict, input rejection and model judgment.

### 88. The right source ID can carry none of the answer

**v3, 2026-10-07.** An admitted r4 code-value question credited its gold parent
source at rank1 and in selected evidence. The complete original retained the
required value, but no generated/selected excerpt or frozen answer prompt
contained it. The answerer reported that it lacked the relevant code. Source-ID
recall was correct as an identity metric and false as a claim about supplied
answer support. Record exact rendered spans and score required semantic units
after representation and final packing. Do not repair this by leaking the gold
answer into runtime selection or by assuming that citing the parent exposes it.

### 89. Pairwise judging can give one saved answer several absolute accuracies

**v3, 2026-10-07.** The same full-ICE answer files were compared with three
controls. On36/111 occurrences graded in every contrast, the final absolute
grade for that identical full answer differed. Order swapping catches another
source of instability but does not remove comparator-conditioned grading.
The apparent full-versus-vector advantage is smaller than this disagreement
population. Cache independently qualified absolute grades by immutable answer,
question, sources and rubric; keep paired preference separate. Review ambiguous
historical-versus-general question intent before interpreting the grade changes.
This observation diagnoses uncertainty; it does not label every disputed
judgment wrong or establish a superior replacement judge.

### 90. A model cannot improve a decision path that never calls it

**v3, 2026-10-07.** Twenty-one maintenance passes inspected1000 reconciliation
items but made0 model decisions. Offline source/link inspection found508
distinct items, all with synthetic-time old/new sources. The authority gate
requires original timestamps, so it returns before model inference. Changing
the decision model would leave that zero unchanged. The queue also consumes
the ordered detector scan cap before later detectors can run. Separate source
eligibility, scan admission, actual calls and decisions; distinguish verified
relative source order from authentic calendar time. Do not remove an expiry
guard just to obtain nonzero actions, or call this model failure without a call.

### 91. Source-window metadata can become invented conversation content

**v3, 2026-10-08.** Initial cited-summary generation treated numbered windows
as turns and described repeated excerpts as repeated user instructions. Other
responses omitted abstract citations and discarded a usable summary alongside
that optional defect. Separate instructions from originals in the real provider
roles, explain that windows are excerpts rather than events, and verify complete
assertions against their actual role/source spans. Withhold a malformed optional
abstract independently. Preserve original fallbacks and failed-control receipts;
a well-formed citation is not proof of entailment or summary completeness.

### 92. A missing query field can silently bypass an existing quality mechanism

**v3, 2026-10-08.** Lexical retrieval selected the correct parent row but omitted
`is_document`. Its converter read the absent flag as false, bypassing the existing
query-selected document chunks. Carrying the actual column through both SQL shapes
restored the required value at766/2048 evidence tokens in an isolated retained
source replay. Check selected columns as well as algorithm branches before adding
a new ranker. A second content loss split a recent turn's budget equally even
when one speaker left most of its share unused; transfer spare allowance before
clipping a long source. Presence of a correct parent ID hides both failures.

### 93. A specialist template can be sent as the wrong task's document

**v3, 2026-10-08.** ICE put old extraction tags and empty-string leaves inside
NuExtract3's user message. The installed template defaulted to document-content
mode because no structured template argument was supplied. A retained short
source consumed3000 output tokens and failed; a smaller retry returned malformed
JSON. The installed/model-card structured template, typed leaves and raw native
transport fixed the retained source at465 output tokens. Verify the actual
rendered task, not merely the user-message prompt shape. Keep all failed attempts
and strict parsing; historical prompt-specific percentages do not transfer to
a corrected template or qualify independent graph precision.

**v3 retained-failure continuation,2026-10-11.** A correct structured task still
does not guarantee a usable response. All five retained degraded role inputs
reproduce despite normal stop:three emit bare tabs inside JSON strings,one has
a delimiter error,one omits quote keys. The old generalist array grammar is
correctly skipped because the specialist emits a facts object. Its matching
native decoder candidate instead completes11 captured requests, preserves five
healthy fact arrays and the empty control, and passes two actual extraction
paths. Eight quotes remain unresolved; syntax is not precision. Keep nullable
source-only evidence and downstream source gates. The exact matching native
grammar was approved/applied2026-10-11; two actual applied extraction paths
complete with original tables unchanged. Keep dedicated serving and independent
precision unqualified; do not turn syntax success into a truth measurement.

### 94. Original-source coverage and successful generation are different receipts

**v3, 2026-10-08.** A conversation fold could repeatedly exhaust400 output tokens
and leave its original group uncovered by the note index, although raw turns
were safe. The cited JSON contract needs field/citation overhead as well as its
word target. With an explicit900-token cap, provider-length still rejects the
prefix but records complete original-only parts and failure metadata. Coverage
then means those originals were retained, not that a summary was approved.
Tests must forbid the false generated approval and verify complete source content
and its reason, rather than insist on no coverage. Keep nonlength/transport/
capacity failures distinct; one completed generation still failed NLI and retained
19,967 source characters, so fallback success cannot be called compression gain.

**2026-10-09 entity notes:** a controlled real-SQL baseline accepted a
length-marked false approval; its source refusal after character600 never
reached the generator. Complete event-linked originals and cited verification
now gate entity-note updates too. An actual E4B parse failure stayed unknown;
typed output constrains format without making semantics true. Readers must
recheck current sources, and private review/proof properties must never render
as facts. Selection counts are not successful enrichments. Targeted test cleanup
is essential: stale fixture entities otherwise become the next case's candidates.

### 95. Complete negative model results still need completion receipts

**v3, 2026-10-08.** Procedural extraction had a session-step key but returned
immediately on `NONE` without writing it. Two unchanged-bucket calls therefore
ran the model twice and produced zero receipts. Record an exact complete negative
as completed work without adding pattern support; the next bucket remains
eligible. Test both sides: valid-looking `NONE` truncated by the provider cannot
acquire that key. Completion, no candidate and unsupported output are distinct
states. A new output reserve makes requests survivable, not habits trustworthy.


### 96. Whole-row hashes can encode physical column order

**v3, 2026-10-08.** A retained SQL dump matched bytes and row counts but restore
verification failed7 table hashes in a fresh ORM-created disposable database.
`row_to_json(t)` follows physical column order; the producer migrations and
ORM declaration differed. Project actual restored columns in immutable producer
COPY-header order and recompute every row hash. Never substitute expected hashes,
rewrite the old manifest or call equal counts proof of equal rows. Production
restore guards remain unchanged; this audit used an explicitly bound child
projection receipt.

### 97. A copied clause is not an adopted assertion

**v3, 2026-10-08.** Paragraph NLI and a copied substring admitted questions or
proposed events as graph facts. Speaker framing worsened admission. Even a model
check that passed standalone controls failed through a shared-source/isolated-
quote writer envelope: it treated a declarative sentence inside a proposal as
established. Put each decision beside the complete original, preserve governing
context, and exercise the real writer/readers. A returned true boolean cannot
override a hypothetical/question status. Unknown preserves originals; it does
not prove a fact false. Keep both semantic outputs/receipts and withheld-source
observations. Literal NLI alone cannot authorize deleting a paragraph's conditions.


### 98. Rejecting a bad rewrite can erase the usable graph candidate

**v3, 2026-10-08.** Vocabulary matching overwrote the extractor's raw predicate;
a past statement could become present, then correctly fail support with no valid
alternative left. Preserve distinct source predicates/quotes until each exact
proposition is verified. Choose a supported canonical or independently supported
raw candidate; never borrow one verdict for the other, write both as corroboration,
or lower a cosine/trust threshold. Actual model checks also rejected harmless
capitalization/synonyms, and once malformed decision IDs; qualify invariance on
the replacement and constrain typed output without relaxing strict admission.

### 99. Missing calendars and repeated sources can hide an eligible correction

**v3, 2026-10-09.** A guard required exactly one original-calendar source per
fact. All508 inspected r4 review items failed before model inference, and even
two corroborating old turns were treated as ambiguous authority. Compare the
latest compatible observation using original calendars or a hash-bound shared
conversation sequence. Keep speaker/conversation/source identity boundaries;
unknown or disagreeing authority defers. Order does not prove replacement or
world-event dates. Reserve detector quotas so one blocked backlog cannot hide
all other core work. Count eligibility, actual model calls and decisions apart.

### 100. A resolved query date is not a source-recording date

**v3, 2026-10-09.** A2010 event question lost a2020 statement about2010 and
returned a non-answering2010 record. The gold was outside recent history, so
the window could not hide the mistake. Separate date resolution from semantic
axis. Unknown/event dates preserve conditions while searching meaning across
recording dates under existing caps; explicit source-clock queries retain their
contract. Source metadata does not establish event dates. Inspect actual final
text and opposing years. A later proof capture also narrowed "where worked"
into an unrequested city and refused the employer before NLI; trace frames,
values and probability calls before blaming the verifier or lowering its gate.

### 101. Similar opposite procedures are false corroboration, not paraphrases

**v3, 2026-10-09.** The real encoder scored tests-before-changes versus
changes-before-tests at0.986. The writer merged them, lost the opposite
description and assigned its sources to reinforcement of the first procedure.
Cosine cannot authorize identity. Require exact identity or complete mutual
entailment within a bounded candidate pool; preserve ambiguous/narrower cases
and inspect valid later neighbors. Actual SQL/NLI controls repair this shape.
Description equivalence still cannot prove the underlying habit was asserted
or repeated in its cited messages; that requires a separate source review.

**Source-admission repair, v3 2026-10-09:** valid numbered citations alone
could activate a two-request pattern by attaching eight topic messages. The
actual E4B/writer control now counts only the two supported messages. A true
imperative must survive semantic checking; direct raw-imperative NLI previously
rejected it. Verify source acts/conditions without inferring execution or
universal traits. Preserve separate diagnostics, native completion and exact
source identities. Repeated bucket reads cannot become fresh corroboration.

### 102. A post-budget note can break the measured memory cap

**v3, 2026-10-09.** Source-date prefixes made a procedure cost92 tokens under
a100-token cap. A temporal empty-window note appended afterward returned127
tokens. The regression correctly failed; raising its budget would conceal the
production defect. Admit only a complete note within remaining capacity, omit
optional nearby-era details whole, and retain useful admitted evidence. The
note says no episodic records were selected, not that the whole store contains
no memory. Check final rendered tokens and source credit after every helper.
Source dates and ICE observation dates are independently labeled: ingesting an
old instruction today cannot turn today into the instruction's event date.

### 103. A correct source can fail before the verifier sees it

**v3, 2026-10-09.** A question asking where someone worked became a city-only
frame; the source named an employer, so fill returned no value and NLI ran
zero times. Inspect the frozen frame and filled value before blaming the NLI
model or loosening its threshold. Preserve requested category breadth and every
explicit subtype/qualifier. Test same-meaning styles alongside narrower/opposing
requests. Also inspect the control label: dated present status may legitimately
answer then-current status; use an undated past event or unknown import clock
to test unjustified event-year inference. Preserve failed artifacts and record
the ground-truth correction rather than force rejection of a valid source.

### 104. A storage transition can make a useful original disappear twice

ICE v3's controlled cold-only original was unreachable without a parsed date,
because the cold reader implemented the older dated-only policy. Allowing
bounded undated cold search exposed a second incompatibility: actual decay →
cold → final prompt → restoration succeeded at the intended 0.12 probation,
then an ordinary repeated question missed the source behind the warm 0.2 floor.
Warm archived 0.08 originals were hidden too. No original had been deleted.
V3 now permits bounded query-relevant cold and archived/probation warm evidence,
retaining decay ranking, source dates, scopes, budget and graph trust rules.
The older temporal fixture's low-ranked archived candidate still loses to newer
same-conversation peers during diversification; that is a legitimate packing
outcome, not SQL invisibility. Observe candidacy separately from final admission,
and test repeat queries after the real storage transition, not just copying a row.


### 105. A generated cluster label can become its own evidence

**ICE v3, 2026-10-09.** At raw cosine 0.86, two two-member clusters fail
pairwise merging without shared source names. A planted generated cast adds
0.10 and causes a merge. Use original-member NuNER mentions for overlap;
labels describe a topic but cannot prove entity identity. Complete short/late/
chapter input and provider completion matter separately from label aptness.
An actual cold move exposes a second conflict: warm-only member counts turn
those same clusters into singletons, bypassing the stricter merge gate. Another
actual centroid moves from [0.894427,0.447214] to [0,1] when two of three
members go cold. Counts, centroids, sessions and source evidence must resolve
the same logical membership, and merges must transfer known archived IDs.
The final real NuNER/E4B path passes; that is no corpus coherence guarantee.
Never revive the retracted arbitrary-consecutive-turn naming rates.


### 106. Keeping the journal does not make a checkpoint complete

**ICE v3, 2026-10-09.** Two compaction rounds initially snapshot two edges,
then drop the unaffected one when one expires and a negated edge is added.
Each new batch starts from empty; actual expiration events carry only edge IDs,
while the parser expects relation/target. Polarity is lost as well. A retained
journal is recoverable evidence, not proof that the derived snapshot is correct.
Capture the full maintained projection in one consistent database view, keep
identity/polarity/source/temporal metadata, and mark only observed events in the
same transaction. Actual concurrent writes stay pending; commit failure rolls
back both products. No reader consumes CodexSnapshot, so repaired checkpoints
must not be credited as an answer-quality or retention improvement.

### 107. A raw insert can depend on defaults the canonical model supplies

**ICE v3, 2026-10-09.** The real periodic control fails while inserting a
reflection proposal without its ID. Read-only inspection finds UUID/pending/time
server defaults in the migrated store, while current ORM-created test tables
have client defaults. This is a writer/schema mismatch, not proof production
is broken. Use the existing canonical ORM writer so both schemas receive the
same values; do not change the test schema to conceal the dependency. Verify
both actual producers, pending JSON payloads and the absence of direct changes.

### 108. Copying invariance must stop at the original evidence boundary

**ICE v3,2026-10-09.** Lowercase/space-normalized evidence copies fail structural
source-proof/need guards before any NLI call, while the same exact copy passes.
Reuse the existing original-span aligner: resolve unambiguous copying changes,
then verify original bytes. Do not lowercase stored text, values or hypotheses,
accept paraphrases, or turn a matched quote into entailment. Exact matches keep
priority; distinct ambiguous original spellings stay unknown. Actual pinned NLI
still withholds negation/hypothetical assertions after successful copy alignment.

### 109. A reference key has a schema, not a remembered format

**ICE v3,2026-10-09.** Offline oracle preflight initially requires a string answer
and rejects a valid quantitative item before creating products. The actual
release contains468 string keys and32 integer keys. Preserve official JSON
values and validate the observed schema; neither stringify everything silently
nor reject real questions because a prior fixture used strings. Upstream keys
are scorer inputs, not answering evidence or qualification of a new adapter.
Likewise, matching legacy history IDs/counts cannot prove identical original
bytes: archived curation may extend past the paper endpoint, disagree inside
it, or cover only prefixes. Freeze selected bytes, retain both artifacts and
report disagreements/missing coverage before using historical references.

### 110. Wiring one phase can leave the whole control ineffective

**ICE v3,2026-10-10.** The fallback-diversity flag had no reader; opposing
actual budget calls produced identical selected evidence. A proposed guard
around best-per-family Phase1 alone would still leave Phase2's equivalent first
fair round, so an AST read could falsely look like a working control. Trace the
complete strategy and show a real selection delta with opposing values. Keep
default-on output and successful reranker order unchanged; reranking's fused
scores are not its relevance order. A reachable fallback control can still be
unexercised on a corpus that always reranks successfully. Report that explicitly
instead of claiming a universal effect or answer gain.

### 111. Labels in the judge input can disappear from its report

**ICE v3,2026-10-10.** The independent grader supplied reviewed task/knowledge
labels to the judge but dropped them and the repeat-before marker during
collection/reporting. A correct grade could therefore enter the wrong pooled
denominator. The old36/111 cross-contrast disagreements include two before
controls; on the older-source cohort the same disagreement count is36/109.
Trace labels to the saved outcomes and metric admission, not just the prompt.
Catalog origin/target is not semantic intent. Current73 development keys provide
only5 tuning/2 validation precise single-source rank occurrences; pretending
all73 are recall questions would measure a different task. Preserve other tasks,
unavailable/uncertain grades, overlapping groups and family dependence explicitly.
Historical registers also need later suspensions: the old direction-rule null
was invalidated by a reversal-blind judge, even though its headline survived.

### 112. A numeric settings inventory does not bind model identity

**ICE v3,2026-10-10.** Offline preparation hashed code and numeric/boolean
consumer settings, yet changing the background or extraction model string
still accepted the identical eight sealed products. A source hash does not bind
a gitignored model pin. Record a safe model/role/revision allow-list and prove
each changed pin refuses reuse before writes. Do not dump Settings: it contains
credentials. Symbolic model IDs and checkpoint paths also do not prove downloaded
bytes, effective context or semantic quality; those need runtime/freeze checks.

### 113. A retrieval allowance is not a hard total-input cap

**ICE v3,2026-10-10.** A proposed tuning coordinate changed min/max/fallback
allocation to4000 and called it a4k prompt cap. The real preamble returned1949
memory tokens after question/output reserves, while final assembly still used
the larger routed window. Trace both consumers. Experimental total-input caps
now constrain the preamble and final ledger together, retaining output reserve
and safety margin; unknown/infeasible windows refuse. Ordinary uncapped callers
retain their policy. A small-budget fixture also loses its original value from
the prompt while preserving it in storage: count that as content loss, not a
successful memory answer. This corrects the new instrument, not evidence that
production's existing conservative allocation is broken.

### 114. Exponential score math does not make whole-worker catch-up equivalent

**ICE v3,2026-10-10.** Native ten-day dispatcher/worker controls show a96-cycle
cap ages only six days and successful dispatch stamps the endpoint, leaving no
ledger record of the omitted cycles. A larger endpoint batch is still wrong for
a source becoming eligible after the strict seven-day boundary: it applies ten
days instead of four. Cold moves also stop warm aging; chronological execution
preserves the first crossing's score/time, while endpoint batching overshoots it.
An initial test incorrectly expected a cold row to keep aging after its move;
actual SQL disproved that assumption. Test eligibility and transitions, not
only the exponent. A chronological planner does not implement the final runner,
and a synthetic native fixture cannot choose useful decay targets. Keep source
truth separate from retention. Raising graph cap also lowers strength/cap ranking
for unchanged facts; zero exposure increment still changes counts/access class.

The v3 research adapter executes exact cadence boundaries directly: the legacy
dispatcher requires positive overdue time and skips equality. Native SQL
interrupt/restore controls qualify durable time groups, not a completed source-
event runner or the semantic quality of jobs held ineligible by the fixture.

### 115. Bounded source windows can rebuild an oversized verification premise

**ICE v3,2026-10-10.** Individually bounded224-token windows did not bound their
combined premise. The repaired251-turn replay still had82 oversized assertion
checks; repeated overlapping citations made25 exceed the512-token limit even
though their exact original interval union fit. Merge matching original overlap,
preserving speakers, unit identity, gaps and corrections; never truncate or pick
the citation giving the preferred verdict. The actual NLI supports24 newly
fitting pairs, but fitting is not support and a supported assertion is not whole-
summary completeness. Larger unions stay unknown. Preserve exact old supported
proofs under their unchanged contract rather than treating every policy version
change as permission to erase useful compression. Frozen artifact/code bindings
must be preserved before edits, not repaired by silently replacing hashes.

### 116. A correct source explanation can approve the wrong graph arguments

**ICE v3,2026-10-10.** In the completed development store, a0.9-confidence
edge makes a team apply for its organisation, while the person actually applied
for the team. NLI entailment0.989514 and an affirmative author verdict both
accept it. The author's reason accurately describes the person's action but
never validates the different candidate actor. Source spans and all internal
proofs can be intact while a direction is wrong. Supply the exact candidate
tuple; require typed subject/object/qualifier agreement as real admission gates,
not more explanatory prose. False/missing checks withhold without losing the
source. Test passive/style counterparts and the same decision through the actual
writer.42 focused native controls and one production opposing-argument writer
pass; this does not establish population precision or justify lowering trust.

The first argument candidate also rejected an established-story fact by treating
its preserved source-world scope as a missing qualifier. Keep adopted narrative
and proposed scenario distinct; one bounded clarification restored the positive
without admitting hypothetical outcomes. Preserve both candidate versions.

### 117. Correct values can hide a missing qualifying field

ICE v3 source/output diagnosis,2026-10-11: a table distinguishes overall and
subject rankings, but a generated claim mentions both values without keeping
their fields distinct. Current NLI support accepts it. The specific summary also
fails coverage, so it is not proof that the bad statement reached the prompt.
A source-checker pilot rejects the claim against one original message but accepts
it with both messages. Word/value presence, a supported receipt and a tiny
positive checker pilot do not establish qualified content or production use.
A bounded prompt candidate restores the field but harms another representation;
its replacement is not automatically the fix. Preserve that negative outcome.

### 118. A failed optional improvement can discard a completed earlier result

ICE v3 native summary replies,2026-10-11: the first response finishes normally
at692 tokens; a coverage retry hits length900. Its typed incomplete exception
escapes the retry helper and the caller returns no summary or abstract, losing
the complete first candidate too. Preserving that exact object must still pass
source/citation/NLI/coverage checks. Actual recorded default-path recovery stays
NLI-unknown and earns no token-budget admission; a separate off-default controlled
failure recovers a supported47-token abstract. Do not turn preservation into
an implicit approval. Full trace logging must exclude frame locals: rich console
exc_info otherwise serializes original text/completions into the receipt.

### 119. A frozen source loader is not fresh preparation under later code

ICE v3 chronological-source audit,2026-10-11: load_selected invokes prepare,
which binds all production source bytes. Approved repairs therefore make the
old fresh command refuse even though the completed original data remains valid.
Do not suppress the guard or recreate its manifest under old hashes. Validate
an explicit registered frozen-writer/current-reader profile, complete original
producer audit and source-file hash before a separately bound input projection.
That projection is not a fresh-writer quality result. Also guard DB connections,
not harmless lazy engine construction, when proving a command makes no DB calls;
an overstrict diagnostic can fail during import without any query or outage.

### 120. Blocking tokenizer metadata can silently change the test's ruler

ICE v3 chronological-parent control,2026-10-11: a strict no-HTTP fixture blocks
the lazy tokenizer's remote metadata lookup. Native code catches that exception
and uses its token estimate, so writer/probe assertions can pass under a different
budget ruler. A teardown guard catches three HTTP attempts despite ten passing
test bodies. Load the installed actual tokenizer with local_files_only=True
before enabling the HTTP guard, then keep the guard strict. Preserve the failed
attempt; do not count it as zero-network or native-tokenizer qualification.

### 121. Text anywhere in a prompt does not prove retrieved evidence exposure

ICE v3 reader-frequency audit,2026-10-11: the legacy helper scans all final
messages for a selected fragment string. Identical current-question or recent-
history text can therefore impersonate the retrieved block. The new native
bridge checks the actual evidence ledger and final retrieved-context/acknowledgement
position; opposing copied-text and zero-evidence controls cannot earn exposure.
Keep legacy default results unchanged as historical accounting, and bind the
new rule explicitly. A row ID alone is still not required-content or answer use.
Two procedures with identical wording also remain different stored artifacts;
source IDs and content signatures cannot reconstruct their absent row IDs.

### 122. A function name is not its measured coverage

ICE v3 chronological-parent audit,2026-10-11: a draft wrongly describes the native
digest as all-src only and credits an absent serializer/resume guard as a new
repair. Reading `code_files` shows eleven scripts/z1 helpers are already bound,
including serializer, parity, clock, recovery and checkpoint/snapshot code.
Correct the spec and all draft propagation before committing. Explicit helper
fingerprints are an inventory of existing coverage, not a second guard repair.
The frozen development seal also includes the serializer: register its exact
observer transition alongside approved production bytes, never suppress its
guard or retrospectively invent fields in old traces. Ground the producer and
consumer functions before claiming a missing hook from their names.

### 123. Editing a bound harness during qualification invalidates its resume test

ICE v3,2026-10-11: a chronological qualification saved an identity, then its
instrument file changed while another repair was being implemented. The same
process resumed with a new file fingerprint and its fault-chain guard correctly
refused. A stale stack line also made the failure look like changed clock logic.
Freeze every bound source/helper/instrument file until qualification finishes;
independent documentation can continue. Preserve the failed epoch and rerun the
affected native control on stable bytes. Never weaken the identity guard or
credit the interrupted run as a clean resume qualification.

### 124. A safe old source restriction can outlive its missing metadata

ICE v3,2026-10-11: sentence retrieval excludes all cold sources under cluster
constraints because archived membership used to be unavailable. Archival now
preserves the exact membership, but the reader restriction remained. A native
source→claim→decay→matching-cluster query falls from one claim to zero while the
unscoped sentence and scoped cold original still return the preserved fact.
Use the same shared membership filters over warm links and known cold arrays;
unknown legacy membership still stays closed under constraints. Qualify both
direct SQL and final preparation under budget pressure, plus opposing exclusions
and actual warm parity. A passing archive-copy test cannot certify every reader.

### 125. Covering graph quotations does not cover their resolved names

ICE v3,2026-10-12: a private packing candidate removes graph text when complete
originals cover every quoted role unit. Its first native comparisons save181/280
tokens while preserving both originals. An opposing source/alias control then
shows that a resolved canonical name appears only in the graph heading; deleting
that heading loses information even though every quotation remains. Require the
actually rendered names as well as quoted role units to be covered, and preserve
unique notes, types and dates. Bind the complete emitted body hash so later
fragment replacement cannot copy a stale coverage receipt. Recompute at final
assembly after every source-note replacement/eviction. A source-ID union alone
cannot establish complete graph coverage or authorize removal of its context.

### 126. Removing overlap and refilling budget changes more than overlap

ICE v3, 2026-10-12: a private exact-containment packing candidate preserves the
required historical value and passes its focused controls. On an actual saved
reader state, reclaiming 407 redundant tokens immediately admits a higher-ranked
430-token candidate and displaces another unique 75-token selected source. The
required-value metric stays green, but this is no longer a pure context saving.
Keep that unqualified tradeoff separate: the deployed narrow repair omits only
covered excerpts after the existing selection and does not refill its savings.
Check every removed selected body and provenance, not only the queried literal.
Actual final content hashes should change when packing changes; compare exact
pre-packing inputs, retained evidence and separately reviewed semantic outcomes.

### 127. Source-note escaping can look like lost answer content

ICE v3, 2026-10-13: four reviewed source spans seem to disappear between budgeted
fragments and final full/no-Codex prompts. All eight cells instead contain the
complete source in native attributed JSON strings, with escaped newlines/tabs.
Decode complete native quoted bodies once for literal observation; never apply
general backslash unescaping to source code. Exclude the encoded wrapper from
raw matching, or a transport newline can impersonate a literal backslash-n.
Keep roles/quoted units separate. Test actual source rendering as well as genuine
omissions and negations. Even representation-correct literal presence cannot
establish semantic support; alternative wording also means a missing exact span
is not necessarily missing meaning. Preserve old reports and version the checker.

### 128. A swept setting can be read live and still reach no decision

ICE v3, 2026-10-14: the sealed tuning plan swept `retrieval_leg_base_weights` in
ten coordinates. Every one changed the same 3/67 prompts as the repeated-baseline
noise floor (2/67) with identical token deltas, whatever leg or direction moved.
`leg_weights.resolve` reads the setting live, but base weights are blended only
for an intent with no profile row, and all 13 intents have profiles; 0/67 questions
touched them. The plan's consumer audit had found the reader, not the decision.
About 2.5 h of local collection measured nothing; no cloud call was spent because
the cheap prompt comparison ran first. Before sweeping, count on real questions
how many decisions the value enters (here: profile rows used vs base fallback),
and compare identical-looking coordinates against each other, not only against
the baseline: ten coordinates matching each other exactly is the signature.

### 129. A second GPU job beside a long local run

ICE v3, 2026-10-14: a bare-vector tuning pass started on the same GPU as a running
read-coordinate collection. Embedding whole long messages 32 at a time took 16.7 GB
and failed with out-of-memory. The collection survived, and its log showed no
failed or fallback source-proof calls in that window, but a fallback there would
have silently changed that coordinate's prompts. Do not start GPU work beside a
long local run; if it is unavoidable, cap batch memory first and check the
long run's log for fallbacks over the overlap window.

### 130. Both Ollama doors cut an oversized input silently — and the model invents what was cut

ICE v3, Ollama 0.32.13, 2026-10-15: background calls on `/v1` run at the host's
32,768-token default. A ~50K-token probe came back HTTP 200, `finish=stop`, with
16,387 prompt tokens kept (the head dropped) — and the model answered the
question about the dropped head with an invented value. Native `/api/chat` with an
explicit `num_ctx` did the same (69K sent at 65,536 → 32,771 kept, HTTP 200);
G32's "typed 400 over context" was a 0.30.7 result. Count the input before
sending, size the context to it, and compare the server's `prompt_eval_count`
afterwards (`bg_native_transport.check_prompt_count`). The same check showed the
`/v1` door does not even repeat itself at temperature 0 (0/6 identical
back-to-back; native 6/6) — so an identity comparison across doors needs a
same-door repeat control first.

### 131. A docstring edit in a bound file breaks a frozen harness — and the quick group cannot see it

ICE v3, 2026-10-15: the native-transport commit changed only the docstring of
`src/workers/nuextract_transport.py`, ran the quick group (green) and was
committed. That file is a registered transition in
`experiments/v3_repair/reader_adoption.py` with a pinned "after" fingerprint, so
the db-group test `test_v3_tuning_contexts::test_native_prefix_collection...`
refused it ("unregistered reader/producer code change"). The quick group never
runs that test. Before committing a change to any file under `src/`, grep
`TRANSITIONS` in `reader_adoption.py`; if the file is listed, register the new
"after" bytes with a reason, and run the db group (disposable database) before
the commit, not after.

### 132. A gate's rate written in its docstring goes stale when its upstream producer changes

ICE v3, 2026-10-15: `_ground_triplets` says its strict rule "marks 4.8% of
existing edges" — measured 2026-08-12 with the generalist extractor. After
extraction moved to NuExtract3 the same rule marked 89% (3,781/4,266) at
confidence 0.35, below the 0.5 retrieval floor, so 70–89% of live edges never
reached a prompt. Nothing failed; the gate kept doing what its comment said.
When a producer upstream of a gate changes, re-measure the gate's RATE on the
new output; a recorded rate is a dated observation, not a property.

### 133. Fixing a broken component can switch on a dormant restriction downstream

ICE v3, 2026-10-15: clustering produced one mega-cluster, which made "search only
the 10 nearest clusters" a no-op. Fixing cluster quality (raw floor 0.55: 38
clusters) turned that restriction on and it scoped out 19/108 gold turns of the
reviewed questions. The broken component had been protecting recall. Before
repairing something, list what consumes its output and measure that consumer
with the repaired version — here automatic scoping was turned off instead.

### 134. A relevance field that nothing writes matches everything

ICE v3, 2026-10-15: `_procedural_lookup` filters patterns on
`trigger_conditions.topic_tags`, treating an empty list as "applies to all".
No writer ever set it, so every procedural pattern was eligible for every prompt,
and the nearest generic note ("the user seeks validation…") landed in 37 of 67
measured prompts. Check that a filter's field is actually populated on real rows
before trusting the filter (`SELECT … GROUP BY trigger_conditions`).

### 135. An unbounded term in a log-odds sum turns a decision always-on

ICE v3, 2026-10-15: the retrieve decision added `0.8 × logit(P_len)`, where
`P_len` saturates with history beyond the recent window; its logit grows without
bound (~+20 at 100K tokens) and swamped the classifier, so base_retrieve was True
on 518/519 prompts. Every individual term looked like "a nudge". Clamp each
additive term to the range its comment intends, and check the decision's rate on
real long histories, not on short fixtures.


### 136. A model asked "which verdict" over-calls the dramatic one — ask what must be true instead

ICE v3, 2026-10-16 (CODEX_V4 §5.2): asked to pick same / replaces / both_true for
two facts of one speaker, gemma4:e4b called "replaces" on 23 of 94 both-true pairs
and on a "might", a reversed relation and a list member; a 27B model on the same
prompt did 18. Rephrased as two questions — "same information?" and "can both be
true at the same time, now?" — the same small model fell to 6 (2 after the label
rule). The model was not too small; the question invited a change verdict for
"newer, more detailed". The NLI model was no fallback: contradiction 0.97–0.999 on
the might / question / list pairs (TRAPS 70). Before buying a bigger model, change
the question into the property the decision actually rests on, and re-run the
planted traps.

### 137. An output cap set from one output shape cuts the next shape mid-JSON

ICE v3, 2026-10-15/16: `summary_output_ratio` 1.3 was set from v3 claims (max 1.05
output/input). Adding five fields to each claim (v4) made answers ~25% longer; 6 of
10 large pieces then hit the cap and the half-written JSON was lost — read at first
as "the new shape finds fewer facts" (54 vs 142). Halving the pieces made it worse,
because the cap halves with the input. At the 8,192 ceiling 9/10 parsed and the
count rose to 220. When a format change loses output, check finish_reason before
judging the format, and re-derive the cap from the new shape's own maximum.

### 138. A label the model writes is not the guard; put the act in the sentence

ICE v3, 2026-10-16: across four instruction wordings, gemma4:e4b's
asserted / suggested / hypothetical / asked label stayed ~85–90% right on 31 source-
varied controls (risky errors 2–5, i.e. noise), while the sentence it wrote carried
the act correctly every time ("The user asked if…", "said that if … they might…").
Tuning the label's wording further was waste. Let readers rely on the sentence; use
the label only as a pre-filter, and make the irreversible decision read the full
sentences.

### 139. A piece that starts mid-message cannot see that the message was pasted

ICE v3, 2026-10-16: long user messages are summarised in 4K pieces. The paste
framing ("here is my spec:") is in the first piece only, so every later piece of a
pasted document was attributed "the user asserted". A one-line header showing how
the message began (context, never a premise) fixed the pieces whose message had any
framing. It cannot fix a document pasted with no framing at all — a 16K-word spec
starting "# PHASE 9" is indistinguishable from the user's own writing by its text;
measure that residue rather than claim it fixed.

### 140. A "check" that writes is a change to the real store

ICE v3, 2026-10-16: to see whether pg_trgm was available, `CREATE EXTENSION
IF NOT EXISTS pg_trgm` was run against the real `ice_db` — it succeeded, so it
installed the extension. Reverted at once (DROP, verified 0). Probe capabilities in
a throwaway database (`CREATE DATABASE … ; DROP DATABASE …`), never with a statement
whose success is itself a write.

### 141. Exact-text dedupe of model-written sentences finds nothing

ICE v3, 2026-10-16: 1,456 facts written by the claim pass over 251 development
turns contained 0 exact-text duplicates, though the history repeats facts often —
the model words each sentence afresh. A dedupe step keyed on text equality would
report "no duplicates" while the store filled with paraphrases. Measure duplicate
rates with a decision over candidates (shared entities + embedding neighbours), not
with equality.

### 142. A side run that lazily imports a module you are about to delete

ICE v3, 2026-10-16: the retrieval comparison ran the legacy codex arm in a
long-lived process; its read path imports codex modules lazily, inside functions.
Deleting those files while it ran would have broken the run mid-checkpoint, after
hours of work. Before deleting or moving code, check which running processes still
reach it lazily (`grep -n "from src… import" <module>` inside function bodies), and
order the deletion after them.

### 143. Deleting "the legacy methods" deletes a shared one

ICE v3, 2026-10-16: step 7 of the codex rework deleted 18 orchestrator methods
listed as legacy codex. One of them, `_codex_scope_sets`, was also the PROCEDURAL
leg's scope resolver. The quick group stayed green; the procedural leg would have
raised on every scoped request, and the failure was caught only when a ported
db-group test reached it. The name said "codex"; the callers did not. Before
deleting a method, grep its callers across the whole module (and its subclasses),
not the subsystem being removed — and run a check that every `self._x(` still
resolves (`hasattr`) before the first test.

### 144. One failing channel can silence a whole retrieval leg

ICE v3, 2026-10-16: the facts leg ran its keyword, meaning and entity channels
inside one `try`. A micro-NER failure (a stub encoder in a test; in production a
missing NER model) degraded the WHOLE leg, so keyword and meaning matches that
needed no NER were thrown away too — logged once as `codex.facts`, which reads
like a database error. Give each optional channel its own degrade point and name
(`codex.facts.ner`), so a failure costs only what actually failed.

### 145. "Expired" is not "history": deletion and forget leak through history readers

ICE v3, 2026-10-16: the entity view, timeline, diff, as-of retrieval and the
predecessor clause all treated any fact with `valid_until` set as past state.
But `/forget` and conversation deletion ALSO expire facts — so forgotten or
deleted text would have reappeared as "replaced facts", in a diff, in an as-of
answer, or appended to its successor in a prompt. History must be REPLACEMENT
(`superseded_by`), and anything whose sources were deleted must be invisible
everywhere; the predecessor must pass the same visibility query as the fact. Each
of the four tests written for this fails with the fix removed. When a store has
several reasons to end a row's validity, every history reader must say which
reasons count.

### 146. "As of a date" is not "said inside the window"

ICE v3, 2026-10-16: the facts leg reused the episodic rule "source recorded in
[t0, t1)" for as-of questions, so a fact stated 100 days ago and still true last
week was dropped from "what was I using last week?". The edge leg it replaced had
answered it (a v2-era check pinned it). For state-at-a-moment, filter on
"stated by t1 and valid at t1"; keep the window filter for range questions. A
test whose window happens to contain the old statement cannot see this — open the
window after the statement.

### 147. A support check proves a line is true, not that it belongs where it is written

ICE v3, 2026-10-17 (G77): reflection's conversation slots passed the claim pass's
checks perfectly — quotes word for word, every kept line entailed ≥ 0.99 — and only
about 9 of 20 lines were a *focus* or an *open item*: an assistant's explanation of
something already settled went into `pending_items`, true and useless, injected into
every later prompt. NLI answers "does the quote say this?", never "is this still open?". Instruction
wording did not fix it (two rewrites: 63% → 73%, a third made open items worse); one call
asking what must be true of each item ("still pending? closed later?", TRAPS 136) took
open items from 70% to 91%. When a check guards a write, name what it guards — truth,
fit, currency — and measure the ones it does not.

### 148. A per-model request table is a spending cap in disguise

The opencode Go plan lists limits as requests per model (Luna: 4,230 per 5 hours,
21,130 per month). The real limit is spend: every response carries an `allowance`
cost, and the table divides the cap by a *typical* request. Z2's answers sent ~25k
input tokens each, ~5× typical, so the monthly limit arrived after 1,493 answers — a
plan built on "4,230 per 5 hours" had paced to a number that never applied. **Before
sizing a cloud stage, read the per-response cost of a few real calls and divide the
cap by that**, not by the table. Large prompts are written to the provider's cache
and almost never read back when every prompt differs, so caching adds cost rather
than saving it. (2026-10-26, Z2 S10; PROVENANCE same date.)

### 149. A baseline stored in a different shape drops out of the metric without a sound

Z2's bare-vector read units keep raw chunks — each with a `turn`, no `source_turns`, no
`prompt_tokens`, no context ledger — while every ICE condition keeps rich fragments. The S11
report read `prompt_tokens` and `source_turns` only, so bare vector, the baseline every claim
is compared against, would have shown no token count, no TUR and 0% evidence reached: not
an error, a blank that reads like a result. Caught only by running the new scoring on the
real units before any grading (2026-10-27): 0% for bare vector, which nothing retrieves that
badly. **When a metric spans conditions built by different code, run it on one real unit of
EACH condition and look for a None or a zero before trusting any comparison.** (Z2 D6e.)


### 150. A later stage that picks "the best-scoring version" silently overrules the policy before it

`choose_representation` decides per question whether a turn shows its original or its summary
(intent, the lossless flag); the reranker then scored the original, the summary and the abstract
and sent whichever scored highest. On B ~50% of pieces were summaries whatever the policy chose
— "prefer original" 49%, "prefer summary" 50% — so the policy and `inject_raw` had no visible
effect, while both stayed in code, tests and docs as if they decided. **When a later stage can
re-choose among alternatives an earlier stage ranked, measure what reaches the output per
earlier-stage decision**: a decision that leaves the same distribution in every class is not
landing. (2026-10-29, Z2 F14/F17; switch `retrieval_rerank_representation`.)

### 151. A judge shown only part of the evidence grades everything else as invented

Z2's grade-1 judge saw REQUIRED plus the cited quotes only — no dates, nothing else from the
conversation. True details from other turns read as "invented": 206 answers graded incorrect
and 1,199 of 1,852 partials marked down with every required point covered, ICE (whose prompts
carry dates) hit harder than plain search. Over half the measured ICE–plain gap was the judge.
**A rubric must say what decides the grade, and the judge must see every fact it is asked to
check (dates included); details it cannot see go to a separate check, never into the grade.**
Test it with an invariance pair: the same answer plus one true unseen detail must keep its grade.
(2026-10-29, Z2 F8/F12; grade-2, `judge_check.py`.)

### 152. An ablation of a part that is already off measures nothing — and reads as "inert"

Z2's cluster group switched off `cluster_restrict`, but automatic cluster scoping had shipped OFF
since audit A12 (2026-10-15); 0 of 208 prompts changed, which looked like "clusters do nothing".
The time-window leg fired on 2 of 174 B questions (none name a window); decay had 90 days and no
question about old evidence. **Before reading an ablation, check that the part's trigger occurred
in the run** (its switch on, its input present, the history long enough); "no effect" without
that is "not tested", in those words. (2026-10-29, Z2 F18; FINAL drops clusters, tests decay on S4/S9.)

### 153. A store that read passes restore into shows the last overlay, not the live state

After Z2's read passes, B's and C's databases showed decay 1.000 on every turn — it looked like
decay never ran. The read passes restore checkpoints into that same database and apply the
neutral-decay overlay; the live replay had changed episodic scores 22,800 times (its
`events.jsonl`). **Read a replay's live state from its event log or checkpoint, never from a
database an analysis stage reuses.** (2026-10-29, Z2 F18.)

### 154. A baseline harness tested only on fakes fails on the library actually installed

FINAL's memory-system baselines (`experiments/final/baselines/run_baseline.py`) were built and
fakes-tested on 2026-10-26 and never run live. The first live trial (2026-10-31, two LoCoMo sessions
per system) found three failures, each fatal at FINAL time and invisible to every test: the runner
passed a `--dataset` argument the script did not accept; Mem0 2.2.1 refuses `search(user_id=…)`
(it wants `filters={"user_id": …}` and `top_k`); Graphiti 0.31 on Kuzu never creates its own
full-text indexes, so its first keyword search raises. A fake implements the API as the harness
author imagined it, so it agrees with the harness by construction. **Before a third-party system's
numbers are trusted — or its long run is planned — run it live on a slice, through the same
command the runner will use, against the versions pinned in its lock file.** (FINAL, RETESTS
build item 6.)

### 155. A one-conversation corpus cannot see a cross-conversation limit

Z2's B and C are each a single conversation of more than 500 turns. Two limits that apply only to
OTHER conversations or SHORT ones — the growth cap (2,000 memory tokens in a new chat) and three
pieces per other chat — therefore never fired there, so Z2's ablation switches for them had nothing
to measure and no verdict was ever written; the growth cap had even been left standing on the
condition that Z2 would decide it. Both bound on every LongMemEval read (fresh chat, one conversation
per session), which is also the product's ordinary case: a new chat asking about earlier chats.
**Before trusting a corpus to judge a part, ask what conversation shape the part keys on (this chat
vs others, turn count, session) and whether the corpus has that shape; if not, the part is
"unexercised", never "no effect".** (Z2 F25; same family as #152 and F18.) **And check the claim
against the units:** "neither limit can show on B or C" was itself wrong for the growth cap — it is
keyed on the chat's length *at the question*, and Z2's own budgets equal the old cap on 71 of B's asks
and all of C's. A shape argument is a hypothesis; the recorded budget per unit settles it in a query.


### 156. Fixing one judge leaves the same flaw in every judge beside it — and a missing verdict keeps turning into "no"

Grade-2 (#151) gave the grading judge dates; the claim check, the controls judge and the background
audit, built alongside it, kept the old blindness. S11-B then reported ICE inventing more than plain
search (49.7% vs 34.1%) — 60 of the 63 dated "inventions" named the exact minute of a real turn — and
memory "fabricating" history the controls judge could not see. The sweep also found BEAM's judge
paraphrased rather than BEAM's own, and plain search unmeasurable in context precision (its pieces
lacked the fields the judge reads). Separately, the third time in Z2: a judge reply that skips items
was combined as a negative — claim verdicts, a cut part reply, and part replies skipping statements
(three C notes failed on every statement). **When one judge's input is fixed, list every judge in
the run and give each the same check (does it see what it is asked to verify?); a public benchmark's
judge is copied, not paraphrased. Any combiner treats an item with no verdict as not judged —
retried or recorded unjudged — never as a "no".** (2026-11-03, Z2 F27; `aux_judge_check.py`,
`experiments/beam/judge_check.py`.) **And a plant's label must be checked, not inferred:** the first
"true" claim plants were claims whose timestamp is a real turn's — but 33 of ICE's 49 put that real
date on content from elsewhere, so the plants were wrong and the "judge error" partly ICE's. A true
plant is one whose content is verified in its source, not one that merely looks right.


### 157. A test fixture written by the reader's assumption agrees with the reader's bug

The LoCoMo baselines' wrap step (`run_baseline.wrap`) opened ICE's read unit as
`units/recent_only/<ask id>.json`; `read_passes.unit_path` saves it as `sha256(ask id)[:24].json`.
Its smoke test wrote the stand-in units by hand under the plain id — the reader's own guess at the
layout — so it passed, and #154's live trial ran the search step only, never the wrap. Every wrap
would have stopped on its first question once FINAL's LoCoMo read existed (found 2026-11-07 while
building Z4, fixed `fad0be0` before the step ran). **A fixture standing in for another component's
output is written by that component's own writer (`R.write_unit(R.unit_path(…))`), never by hand,
and a test asserts the two sides name the same file. And a live trial covers every phase the runner
will call, not just the slow one.** (FINAL; same family as #154.) **Same shape, the same day, inside FINAL:** S9's
`always_retrieve` arm replaced the memory decision with a two-field stand-in; a later commit made
every read record a third field (`breakdown`), and S9's read crashed on its first unit of that arm
(fixed by building the arm from the real decision, `dataclasses.replace(…, retrieve=True)`). **A
stand-in for another component's object is derived from the real one, never re-typed by hand.**


### 158. The writer could resume; its caller deleted the work first

FINAL's LongMemEval-S replays each question through `seed_v3`, which saves a durable checkpoint
(store snapshot + trace position) at every session end — median 6 turns. The caller,
`oracle.run`, never asked for a resume: it `rmtree`'d any unfinished question and replayed it
from turn 1. A question is ~250 turns and ~2.5 h, so every stop threw away up to 2.5 h per
worker; at the maintainer's habit of stopping runs at night the 4.8-day stage would have run for
weeks, and its meter (questions, 0/100 for hours) could not show it. Found 2026-11-13 after one
stop discarded 327 turns; fixed `dd02c6d` (resume from the checkpoint; a refused resume warns and
restarts) and `c890714` (meter in turns). **When a stage is stoppable, check the whole chain
honours it: the writer's checkpoints are worth nothing if a wrapper wipes their directory on
start. Ask "what does a stop at minute N cost?" of every long stage, and meter it in a unit that
moves every few minutes.** Also: a process started in the background from a non-interactive
shell ignores SIGINT — a stop test there must signal the real Python process (not the `uv`
wrapper), or use SIGTERM.


### 159. Two Ollama tags of the same weights cannot be loaded at once — free memory does not matter

Z4's model is FINAL's `gemma4:e4b` under its own tag (`gemma4-e4b-z4`, `num_ctx` 131072): the
same weights blob, a larger window. The plan to run Z4's local part beside FINAL's LongMemEval
sized the GPU — ~11 GB free, the tag estimated at 5–6 GB — and assumed the two would sit side by
side. They cannot. Ollama keeps one runner per weights file: loading the tag unloaded
`gemma4:e4b` (`loaded runners count=1`), and LongMemEval's next call loaded it back, with
16.6 GiB free on the card at that moment (2026-11-14, the load check of Z4's spec §7; one call
took 11 s, no failure recorded). Run together, the two would reload the model on almost every
alternating call. **Before planning two jobs on one Ollama server, check whether their models
share a blob (`ollama show --modelfile` → `FROM`), not just whether the memory adds up; same
weights with different options means one at a time. Two at once needs a second Ollama server.**


### 160. A cloud key inside a local replay's fingerprint: swapping the key broke the replay's resume

`replay_checkpoint.run_identity` pins `settings_sha256` over the whole `settings.model_dump()`, and
`Settings` carries the cloud credential `probe_api_key` (read from `.env`). On 2026-11-15 the cloud key
in `.env` was swapped at 01:30:13 — three minutes after FINAL's LongMemEval replay had started (01:27:41)
with the old one loaded. Its overnight checkpoints carried the old key's settings hash; at the next start
(11:38, after a reboot) the hash differed, and both in-flight questions refused to resume and replayed
from turn 1 (99 + 71 turns, ~1 h). The refusal said "replay code changed" — `continuation()` reports
every identity mismatch that way, whatever field differs; `git status` showed no code change, which is
how the real cause (settings) was found. Earlier stops and restarts all resumed (eight in the log), and
the reboot played no part. The replay never calls the cloud. **A fingerprint meant to catch a changed
experiment must cover only what changes the experiment — never credentials, hosts or anything an
operator rotates. And an error message naming one cause must be raised only for that cause.** Until
fixed (after FINAL; LSREP repo), a cloud key change while a replay is unfinished costs the in-flight
questions; Z4's runner does not fingerprint settings.

### 161. "Cannot resume" ten times — the checkpoint was fine; a blank turn failed the replay

FINAL's LongMemEval-S replay logged `WARNING: gpt4_7fce9456 cannot resume (missing_source_windows);
replaying it from turn 1` eleven times over five days (2026-11-16 → 11-21), each followed by an hour's
replay that failed the same way, while the runner relaunched the lane forever. `oracle.run` caught every
`ValueError` from a resume as a checkpoint refusal — but the resume had been *accepted*; the replay then
reached a turn blank on both sides (the dataset's back-to-back empty user messages) and the fact writer
raised. Same failure shape as **TRAPS 160**: one handler, two causes, a message naming one. What found it:
reading `failures-0.json` and grepping the question id, not the progress meter ("99/100, left 0h04m").
**A retry loop whose attempts all fail the same way at the same turn is a deterministic bug, not
bad luck — count the attempts per item before letting a runner retry.** Fix and the evidence that no
finished result was touched: PROVENANCE 2026-11-21.

### 162. A baseline's own "empty on failure" wrote blank notes for 13 minutes — and a snapshot kept them

Z4's night run (2026-11-22, 02:42 → 02:55): A-Mem's histories A and S3 got `[Errno 111] Connection
refused` on ~225 and ~201 model calls. A-Mem's vendored controller catches every exception and returns an
empty JSON, so each failed note was saved with no keywords, context or tags and no evolution — and the stage
went on, faster than before, because a refused call returns at once. It reached the exchange-100 snapshot
with the blank notes inside, and the next morning's run resumed from it: `done.json` fallbacks A 203,
S3 162 (17–20 % of calls) against 0.4–1.7 % on every other history. Mem0 had a stop for this (`ollama_up`
→ "Ollama is down"); A-Mem never raised, so the stop never ran. Ollama stayed up and other calls from the
same process kept succeeding through the token recorder; each history's refusals started right after one
`Server disconnected without sending a response` on a call ending at exactly 180 s (its timeout).
Root cause NOT reproduced (a fake upstream dropping a call at the timeout boundary left later calls fine).
What found it: the `fallbacks` counter per history read side by side, then the error lines in the stage log
counted by kind and placed against the resume line. **A system that turns failure into a plausible empty
value needs its stop added from OUTSIDE, at the call — the harness's own guard only sees what raises.**
Fix: `run_baseline.reaching` wraps A-Mem's `completion` — a failed connection is retried (5, 15, 30 s),
then raises `ModelUnreachable` (a BaseException, past A-Mem's `except Exception`), stopping the stage with
no snapshot written; timeouts stay A-Mem's counted fallback. A and S3 are re-run from exchange 1.

### 163. A hang never fails, so "retried, then skipped" never ran — and every restart walked back into it

Z4's Graphiti lanes B and ICE2 (2026-11-27/28) sat for hours at 100% of one core with no model call. Kuzu
(Graphiti's embedded graph) threw an internal `unordered_map::at` on an FTS edge query, and the next query
spun forever. The harness had a careful failure rule — retry 3 times, then record the exchange as skipped —
but a hang raises nothing, so the rule never fired; `asyncio` cannot interrupt a call spinning in native
code. Worse, a restart goes back to the last snapshot (a session end), so each manual restart replayed the
same ~25 exchanges into the same place: B kept no progress from 01:53 to 14:30 across two restarts.
What found it: the token log's last-write age per lane (B 84 min, ICE2 40 min, S1 seconds) beside the
processes' CPU (B and ICE2 at a full core) — busy, silent, and stuck. **A failure rule only covers failures
that raise. A step that can hang needs a clock outside the process that can kill it, and the record of what
hung must survive the restart, or the restart just replays the hang.** Fix: `lsrep.supervise` — the search
runs in a worker; 20 min with no model reply and no step finished, the worker is killed, the step written to
`hung.jsonl`, and a step hung twice is skipped (spec Z4 §5; PROVENANCE 2026-11-28).

### 164. The judge's evidence box was empty on every synthetic answer — and only the second judge said so

FINAL's synthetic answer keys (`experiments/synth/keys.py`, `phrase.py`) cite each passage by turn and role
only; `grade.sources()` keeps only citations that carry a `quote`. So every judge call on S1–S9 — FINAL's
main, special and repeat grades, Z4's three memory systems, the second-model checks — went out with
`SOURCES: []`, from 15 Nov to 30 Nov, ~45,000 calls. Nothing failed: the judge still had REQUIRED and graded
from it, Muse 1.3 never mentioned the gap, and the judge qualification (Z2 D6a) ran on a history whose keys
quote, so it never met one that did not. It surfaced only because Claude Haiku 5.5, as the cross-family judge,
wrote "the SOURCES list is empty" in 39–55 of 57–75 replies on S9/S5. Proof was by fingerprint: rebuilt judge
inputs with `SOURCES=[]` matched 5,130/5,130 recorded S9 call identities (B, which quotes: 479/479 with its
passages). **"Is everything there?" has to be asked of each input the judge reads, on every kind of data —
a field that is empty everywhere reads exactly like one that is full.** Fix: `grade.fill_quotes` gives each
turn-only citation that side of that turn (verified: required-answer words present in the passage, median
100%); `sources()` now raises on a citing key with no text; `tests/smoke/test_grade_sources.py` checks every
synthetic key. Re-grade: pre-registration revision 21 (`experiments/final/regrade_sources.py`); a 66-answer
live check changed 1 verdict (2%). Originals: `logs/backup-grades-sources-empty_2026-11-30`.


### 165. A "quick test" of a new model sent private-history text to a provider nobody had cleared

**What happened (2026-12-01, v3, FINAL follow-up).** To see whether a cheap decision model could replace the
judge's claim check, a scratch script ran it over every claim in the blind human sample — the sample spans
all thirteen histories, so 70 of its 309 calls carried passages of the private histories to a free endpoint
whose data retention the provider's own docs do not list. Noticed and stopped mid-run; it cannot be recalled.

**The shape.** "It's only a test" and "it's only the human sample" both felt like small inputs; neither is a
data-flow decision. The cleared list of where private text may go (MODELS.md: the judge, the answerer, local
models) is per model, and a new model is not on it until the maintainer says so.

**Rule.** Before the first call to any model or endpoint not already cleared for private text, filter the
inputs to the synthetic histories (S1–S9) or ask — and name the provider's retention terms when asking.
Evaluate a new model on synthetic data first; private text follows only on an explicit yes.
(The maintainer cleared OpenCode Go's decision models for private text afterwards, 2026-12-01 — the same
terms already accepted for Muse; the rule is about asking first, not about this provider.)

### 166. A new key added to `.env` crashed every new ICE process — and leaked its prefix into a log

**What happened (2026-12-02).** An OpenAI key for an experiment-only answerer was added to `.env` as
`OPENAI_API_KEY=…`. ICE's `Settings` (`src/api/config.py`) forbid unknown keys (`extra_forbidden`), so
every ICE process started afterwards died on import — the running 2K read stage failed twice on S5
before anyone looked. The pydantic error printed a truncated copy of the key (`sk-proj-…`) into the
stage log. `experiments/lme/cloud_provider.py::load_selected_env` already said why ("the v2 Settings
class rejects unknown keys"); nobody read it before giving the instruction.

**Shape.** `.env` is ICE's settings file, not a general secrets drawer. Anything ICE's `Settings` does
not declare breaks ICE — silently for a runner that retries with back-off.

**Rule.** Experiment-only credentials go in their own git-ignored file — `.env.openai`, read by
`load_selected_env` (2026-12-02) — never in `.env`. Before telling anyone to add a line to `.env`,
check `Settings` declares it. After any `.env` edit with runs going, check the next stage start in
`runner.log`. A crash that prints a secret: redact the log line, and say so to the maintainer.

### 167. A folder exclude list let a new run's answers into FINAL's number — twice

**What happened (2026-12-02).** `all_results.locomo_answer_length` measured FINAL's LoCoMo answer length
over `cloud-answers-LOCOMO-*`, excluding names containing `-short-` or `-zep-`. Revision 23's first
re-answer folders had already slipped in once and the exclude list was extended. The third re-answer
(`cloud-answers-LOCOMO-zep4omini-*`, 3,033 five-word answers) matched neither string, so paper 2 and
ALL_RESULTS reported FINAL's median answer as **199 words; it is 286**. Nothing failed; the number just
moved, in the direction that looked plausible.

**Shape.** An exclude list over a growing folder namespace goes stale the moment someone adds a run;
every new variant name is a fresh chance. A summary statistic over a pooled glob has no way to notice.

**Rule.** Select the folders a number is about by an INCLUDE pattern that names them
(`cloud-answers-LOCOMO-conv-*`), never by excluding the others. When a new run writes folders next to a
reported run, re-generate ALL_RESULTS and diff it before and after — a reported number that changes
without its run changing is this trap.

### 168. The paper described parts that were switched off at the freeze

**What happened (2026-12-02).** Paper 2 §3 listed procedures and conversation summaries as retrieval sources and said
the evaluated system had "every part on". At `v3-z3-freeze` procedures, turn summaries in reads, conversation notes,
batch summaries and topic scoping are all OFF; none reached any of FINAL's 1,555 prompts. Found while writing a glossary.

**Shape.** The text was written from the architecture doc, which describes everything that exists; what ran is the
frozen defaults. A capability in the code reads like a capability in the experiment.

**Rule.** Before a paper says a part is used, check its switch at the frozen tag (`git show v3-z3-freeze:src/api/config.py`)
AND count it in the saved prompts. FEATURE_INVENTORY's "Default now" column is the index.

### 169. A per-question difference printed with a family-weighted interval

**What happened (2026-12-02).** `family_interval` bounds the mean of family means; the exploratory analyses (F4, F4b, F4c)
paired it with a per-question difference. And neither paper said that the primary tests' differences are family means,
so the text (+3.2) and the table's subtraction (1.3) disagreed with no explanation.

**Rule.** An interval must bound the estimate it stands beside. Say which weighting a difference uses wherever a reader can
subtract two table entries and get another number.

### 170. A trained part of the system had seen the test set, and nobody had looked

**What happened (2026-12-03).** The classifier head (July) was trained on 23,756 prompts, 7,971 of them the maintainer's own
chats — among them 1,527 of 1,906 comparable user turns of the private TEST histories, chosen months later. "B tuned no
parameter" was true of settings and silent about the head. A reader of the draft asked; the overlap took one query.
Measured (ALL_RESULTS G7): retrained without the test conversations, 3–5 of 346 fetch decisions change (noise 0).

**Rule.** Before a held-out set is called held out, match it against the training data of EVERY learned component, not only
against what was tuned. When measuring the effect, drop only the test rows: dropping the whole source also removes the
capability it taught (dropping all own chats moved 124 of 346 decisions and said nothing about the leak).

### 171. The same caveat said in every paragraph reads as a weak result

**What happened (2026-12-03).** Both papers repeated "exploratory", "a reference point, not a ranking", "reported as plainly" beside each
number; eight AI readers summarised them as "honest, but". Every caveat was true; the count was the fault.

**Rule.** State the result, then its cause. Each caveat once, where a reader meets it first or in Limitations; exploratory
sections are listed once. Never drop a caveat to achieve this.

### 172. The system's pieces carried dates and the baselines' did not

**What happened (found 2026-12-03, after the paper called it a win).** ICE's retrieved pieces open with "[source recorded: <date>]"; FINAL's
plain vector and long-context pieces open with "[User, turn N]". On 63 synthetic time questions that is a 40-point gap; on the other 981,
ICE minus long context is +1.4 [−0.3, +3.2] and minus vector −1.1 [−2.6, +0.3]. LoCoMo's 91 vs 80 is the same: 91.0 vs 91.3 without
the temporal category. It was registered that way, noticed at 2K (paper 2 §5.4), and not carried back to the headline tests.

**Rule.** A baseline gets every field of metadata the system's pieces show. When one question type explains one comparison, recompute EVERY
comparison without that type before writing any of them up.

### 173. A similarity score called re-pasted text continuity

**What happened (2026-12-03).** Six people from a public chat log were proposed for a memory test because their later sessions were close, by
embedding, to sessions ten or more back (0.56–0.84). The top score (0.84) pasted the same code into every session and asked for a fix; a 0.71
pasted the same novel passages (12% of its user words are new). Each request carried its own context, so nothing depended on memory. Counting
the user's NEW words (no 8-word run seen before in that person's history) and reading every third session left two of the six.

**Rule.** Before a conversation is called a memory test, count new text and READ it in order: the score must drop for a history that repeats
itself. Similarity finds sameness; a memory test needs facts stated once, used later, and changed.

### 174. A protocol's rule was shortened in a spec and the word for it stayed the same

LSREP's first paper asks every question again at every later checkpoint. Z2 D4 wrote "at least twice" instead, every later note said "asked again", and a
direct question about it was answered yes ("123 of 179 were asked again") although most questions had one repeat and 142 of 233 private ones none. The same shape
twice more: the memory systems' harness kept ONE overwritten store while ICE's own replay saves every checkpoint, and the vector baseline's
"same budget" was ICE's growing ceiling.

**Rule.** Before building a piece, find how the repo or the earlier paper does that job, copy it, and list every difference to the maintainer with a count before it runs. Answer "is it as before?" with the exact
rule and the numbers. Save every intermediate store. (What saved this one: A-Mem printed every model decision, Graphiti stamps every fact, Mem0 only adds.)

### 175. A crash recorded nowhere replays forever

**What happened (2026-12-10/12).** Z4's Graphiti worker skipped an exchange after three caught errors and after two hangs, but when
Kuzu's `unordered_map::at` took the whole process down (SIGSEGV / SIGABRT) nothing wrote down which exchange it died in. The runner
restarted the stage, the store rewound to the last session end, and the worker walked back into the same exchange: one history
resumed at the same turn ten times, ~16 h lost, and the meter only showed "restarts".

**Rule.** Every way a step can end — error, hang, **death by signal** — must leave a record keyed by the step before anything
restarts it, and the retry limit must count all three. A resume point should be as close to the failure as is cheap to save
(measure the save; here 0.4 s against 60–160 s a step).

### 176. The answer key moved on for a question about the past

**What happened (found 2026-12-16, after every score was in).** S9 asks "what was the storage quota in April?" before and after the quota changes in June. Every key is computed from the
facts valid when the question is ASKED, so after June it required June's value and listed April's as superseded: the right answer was graded "outdated". 34 synthetic asks, 16 questions, 11
asks in FINAL's registered run and in the parts test. ICE gave the old value 10 times on synthetic changes as first counted, 3 times without these. No comparison changed (`KEY_DATES.md`).
Plan checks, hashes, a blind sample of 162 and a forward walk had all passed; reading one "failure" to use as an example found it.

**Rule.** A question that names a time has its key computed for THAT time. And before counting a failure type, read ten of its answers beside their keys.

### 177. Two suites disagreed and the label on the suite was taken as the reason

**What happened (2026-12-16).** "Real conversations favour ICE, synthetic ones do not" was written as the finding. A cold reader asked what else differs. Splitting by who said the cited turn
showed it: no difference where the user said it, 18.5 points where the assistant did, and synthetic keys cite the assistant alone in 6.8% of questions against 58.7% in real ones. History length, the
obvious suspect, was not it: at equal length the gap stays.

**Rule.** When two groups of data disagree, split both by every property the rows already carry (speaker, length, distance, type) before naming the group as the cause.

### 178. Two papers print the same scores under different category names

**What happened (2026-12-16).** Mem0's Table 1 reprints A-Mem's LoCoMo row, but A-Mem's "multi-hop" stands under "single-hop", its "open-domain" under "multi-hop" and its "single-hop" under "open-domain". Our own draft of paper 2 compared ICE with Mem0 category by category, by name, so three of
the four comparisons set different questions against each other. Proof: Mem0's printed overall J (66.88) follows from its four categories only with A-Mem's names (category sizes 282, 321, 96, 841); with its own it would be 62.14. The same holds for all six systems checked.

**Rule.** Before comparing a category across papers, rebuild the printed overall from the categories and their sizes. If it does not come out, the names are not what they seem. Cite LoCoMo categories by number.

### 179. The generated conversations had the shape of a conversation reversed

**What happened (2026-12-16).** In real histories the user writes 34 words and the assistant 426 (medians); in our synthetic ones the user writes 127 and the assistant 76. Vector search misses long replies and finds short ones, so the synthetic suite could not show the largest difference between systems. Six review rounds
had read the text for how natural it sounded; nobody had compared its lengths with real chats.

**Rule.** Before trusting generated data, compare its plain counts (length by speaker, turns, gaps, who holds the facts) with real data, not only how it reads.

### 180. A correction to the paper was made from a one-line label, and corrected it wrong

**What happened (2026-12-16).** A reviewer asked who had checked the questions. The saved decisions of two histories said `reviewed_by: maintainer-delegated`, so the paper was changed to say a model had reviewed them, not the author. The maintainer read it and said no. The exchanges of that day show that the maintainer had brought
three lists of decisions and the model had only settled the disputed ones.

**Rule.** A label on a file says how someone summed up the work, not who did it. Before the paper says who did what, read the exchange, and ask the person.

### 181. A rule about the window was right for one prompt format and wrong for the next

**What happened (2026-12-16).** "Inside the window" meant "at most 256K tokens of conversation back". Adding a printed date to every message made the turns longer, so the same 256K prompt reached less far back, and 82 questions whose evidence the prompt did not hold were scored as if it did. The error ran in our own system's favour: "ICE and the long prompt
do not differ firmly inside the window" became a firm 2.4 points for the long prompt. It was found only because another analysis read the saved prompts and its column did not match.

**Rule.** When the saved prompt can say whether a text was there, read the prompt; never infer it from a distance. After any change to what is printed around a message, recheck every split that counts tokens.

### 182. A measure called "evidence found" counted the wrong half of the evidence

**What happened (2026-12-16).** Keys cite a turn, a turn is two messages, and vector search stores each alone. Returning the user's half of a turn counted as finding it, so 68 % "found" hid that only 35 % of the cited replies had come back, and the accuracy gap on short replies looked unexplained.

**Rule.** Count what was found in the unit the answer needs, and check a coverage measure once by the quoted words themselves.


### 183. Switching off one part switched off a second job the same part did

**What happened (2026-12-19).** "ICE without its reranker" (`live_loo_rerank`, run 21, the six people) found 57.0 against whole ICE's 85.5. A trial
of the same version on LoCoMo returned NOTHING on all three test questions: the fetch decision (B2) said no memory, and the step that brings
such a question back (`memory_source_rescue`, mode `reranker`) needs the reranker's best score, so with the reranker off it had none and held
everything back (`source_action: rescue_withheld`). On the six people that happened on 49 of 380 questions (12.9 %); where it returned
something it found 65.5. So the row measured "no reranking AND no rescue", and was read as the first.

**Rule.** Before naming a version "without X", list every decision X feeds (grep its setting and score), and read a few saved units of the
version for empty or withheld output before the long run, not after.

### 184. A seeded interval changed every run, because the questions came out of a set

**What happened (2026-12-19).** Intervals in PARTS_LME.md moved a little between two runs of the same report on the same files
([-35.7, -14.9] then [-35.9, -14.9]). The resampling WAS seeded; `parts.paired` built its question families by iterating
`a.keys() & b.keys()`, a set, and Python randomises string hashing per process, so the same seed drew different families. The same
shape sat in `who_is_asked.py` (a loop over a set comprehension), where a small bin's edge moved by 7 points. Nothing crashed and every
number looked plausible; only two runs side by side showed it.

**Rule.** Anything that feeds a seeded resample or a sign-flip test iterates in a fixed order: `sorted(...)` around every set. Prove it the
cheap way, by running the report under two `PYTHONHASHSEED` values and comparing the outputs byte for byte.

**It came back (2026-12-20)** in a script written after the rule: `deferred_results.py` passed `{ask: …}` dicts built from set
intersections straight to `all_results.cluster_interval`, and the paper's replication intervals moved by 0.1-0.3 between two runs.
Fixed at the one door — a wrapper that sorts the families before resampling — rather than at each caller. **A rule that lives at every
call site is broken by the next caller; put the sort inside the shared function's entrance.**


### 185. A version named "meaning alone" had the reranker on

**What happened (2026-12-19).** The parts runs on the six people, LoCoMo and LongMemEval named the build-up's first version `warm_vector`
"meaning alone", and paper 2's draft read the next step (`add_1_bm25`) as "keyword search added". A cold reviewer asked for the missing
"meaning + reranker" row. It was there: `warm_vector` is the seed_v3 arm `vector_only`, which switches the other legs off and leaves the
reranking model ON (saved units: ranked scores about 3 to 5.6, the reranker's scale; `add_1_bm25` has fused scores about 0.03). The
build-up's group order puts the reranker second, so `add_1_bm25` adds keyword search AND switches the reranker off. S9's own table had
the right label ("search by meaning, reranked") all along; the new scripts, PROVENANCE 18-19 Dec, DEV_EVIDENCE's first step and the draft
did not. The development finding "keyword search +10.4 on WORLD" is the same two-change step.

**Rule.** Name a version from what its read actually ran (the saved unit's scores and legs), not from its condition name or its place in
an order. A build-up step that changes two switches is reported as both.

### 186. "In the first 2,000 tokens" as a cut of the full selection understated ICE by 13 points

**What happened (2026-12-19).** Paper 2's "in 2K" column, its budget table and paper 3's no-model flip took each version's full-budget
selection and kept the pieces that fit in 2,000 tokens. Two cold reviewers flagged that ICE's own 2K run found more. On the same 380 six-people
questions: cut 43.3%, ICE's real 2K read 56.7%. Plain vector search: cut 29.8, real 29.8. The candidate lists are identical in both reads and
the selection is in rank order; the difference is ICE's budget step, which swaps a long exchange that does not fit for its summary instead
of dropping it. The cut skips it. An offline re-pack cannot reproduce this: the saved candidates do not keep the summary texts, and 445
packed pieces carry no turns. Fixed where real 2K reads exist (whole ICE on three tests; vector's cut is exact): parts_real.REAL2K, the
`real2k_plain_minus_whole` comparison. The build-up versions' "in 2K" and the curve below 16K remain cuts, understated for any version
that degrades long pieces.

**Rule.** A budget is measured by running at that budget. A cut of a larger read is a stand-in only after it is shown to equal a real read
for THAT system; a system that summarises what does not fit is exactly where it will not.

### 187. S9's one firm answered parts result was mostly the lost rescue, not the reranker's order

**What happened (2026-12-19).** "Without the reranking model, ICE answers 8.9 points less" (S9, `loo_rerank`) was paper 2's only firm answered
parts result. TRAPS 183 had shown that switching the reranker off also switches off the rescue of held-back questions, but only the
evidence-found reads were repaired (`live_loo_rerank_fetch`); S9's answered row was never checked. Saved reads: 27 of 271 questions got no
memory without the reranker against 6 for whole ICE; 21 newly empty, of which whole ICE answered 20 right and the reranker-off version 3.
On all paired questions -8.2 [-12.5, -4.4]; on those that still got memory -2.0 [-5.3, +0.8], not firm (s9_gate.py, results/S9_GATE.json).

**Rule.** When a switch is found to change a second thing (TRAPS 183), re-check EVERY result that used the switch, answered ones too,
not only the measure that exposed it.

### 188. A value in points read as a fraction, because the reader guesses the unit from the size

**What happened (2026-12-20).** `deferred_results.py` stored the per-person ICE-vector gaps in points (21.6, -0.4, 1.0); every other rate
in the results files is a fraction. `published_scores.flatten` reads any float in [-1, 1] as a fraction and multiplies it by 100, so the
two values that happened to be small printed as -40.0 and 100.0 while their neighbours, being larger than 1, printed right. Neither key
was printed in a paper; a new sentence about CIRCUIT was about to use it.

**Rule.** One unit per results file (fractions), whatever the markdown shows; a reader that infers a unit from a value's size fails only
on the values near the boundary, so check a new block of keys against its JSON for every element, not a sample.

### 189. A tag present on a subset was read as present on all

**What happened (2026-12-20).** The six people's four-point table in the Qwen set-up took each ask's point from the `point` field of
`asks-union.json`. Only the asks ADDED at a point carry it; an original ask that falls on a point does not. So 25% held 39 asks instead of
the 76 families asked by then, the Muse rows differed from the union's own four-point table (66.7 / 70.4 / 62.5 / 55.3 against 67.1 /
66.7 / 60.1 / 55.9), and the 25% gap read +12.8 where every family gives +6.6 [-4.0, +17.1], not firm. An outside reviewer found the two
tables disagreeing. `points-map.json` (each family's ask at each point, union.py's rule) is the source; with it the rows match exactly.

**Rule.** Where two scripts compute the same cell, make one read the other's mapping, and test that they agree on a shared row.

### 190. The scratch folder is RAM, so a large archive written there takes memory, not disk

**What happened (2026-12-21).** Packing the run records for Hugging Face (59 GB of JSON) was about to write its archives under
the session scratchpad in `/tmp`. On this machine `/tmp` is a `tmpfs` of 32 GB held in memory (`df -h /tmp`), not the disk with
482 GB free. The archives went to `logs/hf-release/` (gitignored, on disk) instead; they came to 2 GB, but nothing predicted that
before the run.

**Rule.** Before writing anything sized in gigabytes, check what holds the target folder (`df -h <dir>`), and put large outputs
under `logs/`, never in the scratchpad.

### 191. A stop request that only the running stage can hear

**What happened (2026-12-08, the 30K vector lane).** Ctrl-C logged "stop requested", yet the runner went on starting builds for
twelve minutes (S5 → S8, then the next lane's stages). Stages that call `subprocess.run` directly never saw the flag, and the
runner did not check it between stages, so a stop landed nowhere; the runner and its child had to be killed by hand.
`experiments/z2/run_z2.py` now checks `ctx.stopping` between stages as well as inside them, and
`interrupt_unmanaged_children` sends the interrupt to in-process commands' children too.

**Rule.** A stop flag must be checked at every point where new work starts, not only inside the loop of the work running when
it was set; test a stop by sending it during a stage that runs a subprocess.

### 192. A part that failed quietly inside a finished run was counted as measured

**What happened (8 December, found 2026-12-23).** The reranker ran out of GPU memory on 50 of the six people's 1,619 reads. ICE fell
back to the fused order and logged a warning, as TRAPS 11 asks; the runner saw a finished read, and the grades, tables and paper followed.
Nobody counted the warnings. It surfaced two weeks later only because a new test compared its own selections with the saved ones and one
history agreed on 67% of turns where the others agreed on 92 to 99%. It cost ICE about half a point; it could as easily have flattered it.

**Rule.** A run is complete when every part it claims to measure ran on every item. Count the fallback warnings before grading
(`grep -c degraded`), fail or redo those items, and compare any re-read with the saved one before trusting either.

### 193. A cut-off request that blocked every later one

**What happened (2026-12-23).** A script asking Ollama for a 24,576-token window was stopped by its time limit. After that, every request
for that window waited for ever with the card idle, while requests with the already loaded window (8,192) were answered at once: Ollama still
counted an unfinished request, so it would not reload the model at the new size. It looked like a slow model for four minutes.

**Rule.** No output and an idle card is a stuck request, not a slow one: look at `/api/ps` (its `context_length` against the one asked for).
Unloading the model (`keep_alive: 0`) frees it. Use one window size for all jobs that share a model.

### 194. A small model asked an open question answers with the words of the prompt, or says yes

**What happened (2026-12-24 and 26, topics).** Asked which area of life a chat belongs to, gemma4:e4b answered with the examples in its own prompt, or with "Interests" and "Miscellaneous". Asked which of 20
messages belong in "selling old things", it accepted half of them, jokes included. Three times the output looked plausible in the counts (topics made, messages filed) and was wrong when read. Two judges failed
in the same way: asked yes or no, a larger model accepted 12 to 15 of 35 topics that were planted wrong.

**Rule.** Give a small model the narrow part (write a line on this; name this list) and let vectors do the grouping. Show it short lines, not raw messages, when it has to pick. Judge by a choice among several, not by
yes or no, and plant wrong ones first: a judge that accepts them says nothing. Read ten outputs before believing a count.

### 195. An agent let loose to test one tool used the others

**2026-12-26, R3 2.1.** To see whether a coding agent would ask ICE, OpenCode was started with every permission granted (`--auto`) and a small local model. It did not ask ICE: it tried two web searches with the question in them. The question came from a public history and both searches failed, so nothing was lost; with a private history it would have been a leak.

**Check:** a live test of an agent forbids everything first and allows the one tool under test. It runs in a throwaway home folder, so the person's own settings stay as they are, and never on a private history while any tool that reaches the internet is allowed.

### 196. A test of an agent whose answers lay one folder up

**2026-12-26, R3 2.2.** A coding agent was given a project in a folder beside its own home folders and the results of earlier runs. In its second minute it searched `..` for a function's name. The sandbox let it: it stops writing outside the project, not reading. The run would have measured an agent that can read the other runs.

**Rule.** Shut an agent under test in a box that holds the programs, the project and a new home, nothing else (`bubblewrap`), and read what it did in the first run before starting the long one. The same look showed that the model's calls to its tools were broken, which in the counts would have been "wrong answers".

### 197. A word filter in front of the model threw everything away, and the output still looked full

**2026-12-26, R3 2.3.** Decisions in a project were read by the background model, but only from messages that held one of about 40 English phrases ("we decided", "going with"). Twenty exchanges with thirteen clear rules gave 32 facts and no decision. Nothing failed and nothing was logged: the model was never asked, and the facts made the store look healthy.

**Rule.** Count what each kind of memory gives on a text whose answer is known, one kind at a time. A zero beside a healthy total is a filter, not an absence. A list of phrases in front of a model is such a filter for everyone who writes differently.

### 198. A run left over from the last try worked in the same folder

**2026-12-26, R3 2.2.** The first trial of a coding agent with ICE gave a result that did not fit its log. An earlier run of the same test had been cut off from its script but not ended, and was still changing the same project folder.

**Rule.** Before repeating a test that writes files, look for what is left of the last one (`ps`, by the id noted at the start), and give every try a folder of its own.

### 199. Two local models taking turns on one card were measured as one slow model

**2026-12-23, R3.** A small script still asked a small model now and then while a large one answered. The card holds one of them, so each question threw the other out: about 10 s every time, counted as the large model's time.

**Rule.** Before timing anything, look at what is loaded (`ollama ps`) and again in the middle of the run. One model at a time on one card, the others unloaded.

### 200. The wording was tried without the sentence production puts in front of it

**2026-12-26, R3 2.3.** A prompt was chosen by a small script of its own: 31 of 35 found. In ICE the same prompt found 24, and nothing said so. The shared model call adds one harmless-looking system sentence ("You output exactly one JSON object and nothing else."), and the small model read less carefully with it.

**Rule.** Try a wording through the function that will send it, not through a copy of the request. Then compare one known case in the real store with the trial's answer for the same text.
