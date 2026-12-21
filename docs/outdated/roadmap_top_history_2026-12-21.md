# Roadmap top blocks, moved out 2026-12-21

Verbatim from `docs/ROADMAP.md` as it stood on 2026-12-21, when the experiments had finished and the
roadmap was cut back to the post-paper queue. Never edited. Earlier blocks: [roadmap_top_history_2026-10-15.md](roadmap_top_history_2026-10-15.md).

## The paper-1 corrections note (was in the "How to use" block)

> > **Corrections (verified in code, 2026-07) — the paper's limitations section repeats two claims that are false in the actual code; fix before arXiv:**
> 1. **NER was loaded, not regex-fallback.** [ner_utils.py](../src/retrieval/ner_utils.py) loads `models/ner/ner_model.pt` (present on disk) and only regex-falls-back if that file is missing. NER was active during the experiments (empirically ~95% recall). Codex's weak numbers come from other handicaps, **not** entity detection.
> 2. **No "corroboration trap" starving retrieval.** Codex retrieval filters only on `valid_until == None` (time-validity) in `_traverse_graph`, MERA, and context_payload regeneration — **none filter `confidence == 'active'`**. So `pending` (single-extraction) edges *are* traversed and injected; `confidence=='active'` only gated a coarse 1.5× score boost. The claim that pending edges never contribute to retrieval is false. The real Codex weaknesses are chunk size (A1), entity-vs-relation retrieval (A4), leg under-representation (A10), and an inert confidence signal with no reinforcement (A3, now fixed).

## The CURRENT POSITION block and the "database is empty" standing answer

### 📍 CURRENT POSITION — 2026-10-15 (v3)

**Phase:** bounded read tuning is **closed** — no survivor beat the ±3/67 answer-noise
floor, so settings are frozen unchanged ([results](../experiments/v3_repair/results/tuning-freeze-2026-10-15.md)).
The [Z2 spec](specs/Z2_EVALUATION.md) is **approved**; the next session builds Z2.
**Z2 is not FINAL** (FINAL = the paper experiment after Z2 → fix pass → Z3).
Count: 162 anchored entries, 100 checked / 62 open (2026-10-17: G68, G69 closed by CODEX_V4; G77, G12, G32, G78 closed). Older dated status notes from this
spot are kept verbatim in [outdated/roadmap_top_history_2026-10-15.md](outdated/roadmap_top_history_2026-10-15.md).

**⚑ BEFORE THE Z2 REPLAY — next session, inside Z2's build** (each production change
needs the maintainer's approval):
- ~~**[G27](#g27)**~~ — *default fixed 2026-10-15:* `background_model_name` now defaults
  to `gemma4:e4b`. Before, an install with no `.env` pin fell through to the first
  confirmed registry entry, `gemma4:26b-a4b` (18 GB). Z2 was already safe (`.env` pins it).
- ~~**[G32](#g32) + [G4](#g4)**~~ — *fixed 2026-10-15:* background calls use Ollama's
  own `/api/chat` with the context sized to the counted input (both doors silently
  cut an oversized input and the model invented the cut fact — TRAPS 130); a
  server-side cut now fails the call loudly on either door.
- ~~**Summary output cap / all-or-nothing acceptance**~~ — *fixed 2026-10-15:*
  [SUMMARY_CLAIMS_V3](specs/SUMMARY_CLAIMS_V3.md) — quoted `{sources, quote,
  speaker, text}` claims, enforced schema, per-claim acceptance, pieces, output cap
  scaled to input (1.3×). Qualified: reader-usable pieces 9 → 28 of 31. The fold no
  longer freezes on an oversized single turn (C would have stopped near turn 37).
- **⚑ ORDER DECIDED (maintainer, 2026-10-15): non-codex audit fixes → FULL CODEX REWORK → Z2.**
  Z2 runs once, on the finished system; fixing after Z2 would mean re-running it.
  - ~~*Non-codex audit fixes*~~ — **done 2026-10-15**: reranker scores over-long
    passages by their best window (A4), procedures extract answer preferences
    scoped by topic (A10), the history-length term in the retrieve decision is
    bounded (A11), cluster bonuses need real similarity and automatic cluster
    scoping is off (A12). Findings: [PROVENANCE 2026-10-15](PROVENANCE.md).
  - *A6 — what reaches prompts:* measured by Z2 itself (D9 reports how often each
    artifact kind reached a prompt). Attach the count to **Z2 S0's 50-pair B slice**
    as the early warning before the long replay — on 2026-10-14 only 6/920 selected
    turns arrived as summaries and the graph leg produced 42 candidates over 67
    questions. No separate run (maintainer, 2026-10-15).
  - *Z2 reporting note (A7):* full ICE fills ~28% of its reported memory budget by
    design (growth cap, no reallocation; median 10K of 38K). Budget comparisons
    and token-efficiency figures must use the budget ICE actually used.
  - ~~*In progress 2026-10-15 (c):*~~ **codex rework — BUILT 2026-10-16/17** (spec [CODEX_V4](specs/CODEX_V4.md), steps 1–10; the v2/v3 edge codex deleted, ledger in [CLEANUP](CLEANUP.md)). §5.3 done 2026-10-17: B = 0.30 (median adjacent rerank-logit gap), inert on the dev corpus (0/67 selections change at any B ≤ 2.0). Re-embed proven on an `ice_db` copy. Measured: retrieval comparison on 67 dev questions — codex prompt tokens 54,767 → 2,904, gold-turn coverage unchanged (101/101/102 no-codex). Decided 2026-10-17: no yield point in the claim pass (abandoning mid-pass discards the pieces written); the inert `timeline` leg weight kept as a seam. Migration applied to ice_db 2026-10-17 (backup in `backups/`).
  - *Earlier (2026-10-15 c):* codex rework — spec [CODEX_V4](specs/CODEX_V4.md) approved.
    Earlier note: **codex rework — remove and rewrite, not patch.** Read first:
    [prior art and design review](research/2026-10-15-codex-prior-art.md) (Graphiti/Mem0
    source read; proposes showing a verified self-contained fact sentence — a v3 claim —
    with the verbatim quote attached, and finding duplicates/changes by entity + fact
    similarity rather than by relation term). Target design
    (maintainer): a relation is a term (not only familial); the triple carries
    validity (valid from / until), strength and confidence; the attached source
    sentence(s) are what the answering model sees — close facts, not walls of text.
    Why: measured 2026-10-15 — grounding hides 70–89% of live edges (conf 0.35 <
    trust floor 0.5); a rendered "Source excerpt" is the whole message (median 3,488
    chars for a 52-char sentence), 34% duplicating a raw turn already in the prompt;
    paraphrased re-observations become new edges (2 strengthened of 1,356), so
    changes never meet (1 expired); pronoun facts dropped; extraction splits big
    turns at every heading (~130 chunks, 12–16 min per C turn). G68 folds in:
    output truncation is negligible (1/502 calls on C's largest turns).
  - ~~*After the codex rework:*~~ **[G77](#g77)** — *done 2026-10-17* — no human wall outside the codex (maintainer,
    2026-10-15). Pinned-memory updates, cluster names, coding-decision conflicts and stale-work
    notices wait in a review queue nobody reads (largest store: 391 cluster proposals, 120 slot
    updates, none applied), so Z2 — which has no human — would see them do nothing.
- ~~**[G12](#g12)**~~ — *closed 2026-10-17* — *audited 2026-10-15, not a Z2 risk:* 0 timeouts and 0 failed background
  calls in the 5.5 h development replay; every replay-path call scales its timeout via
  `bg_timeout()`. Left: an input-size term (folded into the transport change) and the
  fixed 15 s in model auto-tagging (`registry.py:227`, not on the replay path).
- **[G68](#g68)** — *check, not fix:* extraction already chunks at up to 4,096 tokens with a
  3,000-token output cap (shipped 2026-08-25; this block used to say 550/1,200). Dev
  replay: 511/512 turns in one piece, 5/537 calls hit the cap. Still check C.

**⚑ FIX-PASS BRANCH (maintainer, 2026-10-26).** While Z2 runs from `main`, fix-pass and
FINAL-prep work is committed on branch **`fix-pass`**, worktree
**`~/Programs/ice-worktrees/fix-pass`**. Gitignored inputs are symlinks to main's: `.venv`,
`.env`, `.python-version`, `models`, `data/{labeled,synthetic,simulation,archive,
curated_fixes.jsonl}`, `experiments/lme/data`, `experiments/beam/data`,
`docs/{SESSION,PRIVATE_CONTEXT}.md` — all listed in `.git/info/exclude`. `logs/` is a REAL
folder in the worktree (a linked `logs` failed the scripts' "outputs stay under logs/" check)
holding links to the main folder's input subfolders (z2-questions-final, the v3 input plan,
final-private-inputs, z2-ledger-detail-…, z2-run-main, fix-pass, the reconcile/codex
qualification sets). Shell commands reset to main's folder between calls: `cd`
into the worktree in every command. Real commits, not yet GPU-tested. `main` keeps the frozen
system Z2 measures. **Nothing from this branch reaches `main` until the GPU is free
(after Z2's local stages, ~2026-11-02/03), each item is tested, and then the branch is
merged (maintainer, 2026-10-26).** Meanwhile the branch also collects everything Z2 has
shown about the system and the FINAL preparation (machinery, datasets). A new session
resumes with `cd ~/Programs/ice-worktrees/fix-pass` and this list.

*Checklist (✅ done on the branch · ⏳ test later on GPU/DB · ☐ open):*
- ☐ **⚑ GATE before FINAL's cloud phase (maintainer, 2026-10-29; moved from the local run by pre-registration revision 9, 2026-11-05 — the local phase runs during the window, its outputs unseen until it closes): research briefing for external review (ICE v3 architecture, Z2→Z3 findings, the FINAL plan; a 4–6 page PDF, appendices if useful; task in the gitignored docs/PUBLISHING.md [PRIVATE:research-briefing]).** Once Z3 is frozen and only FINAL remains; ~1 week; external feedback goes into the
  pre-registration before FINAL's first answer. No code, config or experiment changes while it is made.
- ✅ **Z2 F20 fact replacement**: G60 off; `codex_fact_reconcile_design=context` with `fields` evidence is the
  default (GPU day: 35/46 correct kept, 14/53 wrong kept; pre_g60 33/44). DB tests 38/38 on a disposable database.
- ✅⏳ **Z2 F1 fix (a)** source check never cancels a positive retrieval decision (rescue kept) —
  test: tests/smoke/test_source_need_route.py + test_summary_snapshot.py on the disposable DB.
- ✅⏳ **Z2 F2/F10 switches** (keep candidates past the cap; conversation-order evidence), off until
  [RETESTS](../experiments/z2/results/RETESTS.md) R2/R3. **F12 judge grade-2** built; R5/R6 re-grade all of Z2.
- ☐ **Z2 results findings** (F1 source check cancels memory on 18/174 B questions and 16% of real
  turns; F2 64-candidate ceiling; F3 inert subsystems; F4/F5 open): [experiments/z2/results/FINDINGS.md](../experiments/z2/results/FINDINGS.md).
- ✅⏳ `561250a` **G79** batch summaries never written (model call rejected `schema`) —
  test: a replay that writes batch notes + the source-support check.
- ✅⏳ `1b4b79b` **G60** fact replacements 53/99 wrong → `same_item` question required —
  test: `logs/fix-pass/reconcile_eval.py` (thresholds inside), then `tests/test_codex_facts.py`.
- ✅ `8f8a4a9` S8 part-wise judge failure counted as "not faithful" → error. After the
  merge, in the cloud phase: re-judge S8 C (clear `s8-C/status.json` + `bg-audit.json`;
  failed parts were never cached, so only they are re-asked).
- ✅ Entity links 20% wrong (S8 B 79/99, C 80/99 valid) — judge right on the cases read; by role:
  mention 22/118 wrong, object 10/28, subject 7/52. Mostly plain nouns made entities
  ("sensors", "baseball", "text"), generic heads ("worker"), markdown junk. Two structural
  rules measured, **neither separates** (mentions only to entities that are a fact's subject/
  object: wrong kept 3/22 but right kept 50/96; recurrence ≥ N other facts: same story).
  **No fix built**; the facts leg is ~600 tokens/question in B, ~46 in C — revisit if S11
  credits the codex with answers.
- ✅⏳ `f42e956` Turn summaries C 15% / B 5% unfaithful, fold notes B 9% / C ~17% — real:
  swapped roles, changed values, pasted test strings reported as the user's own questions;
  all passed NLI (weak on who-did-what). **G75** second reading by the background model,
  `summary_claim_check_enabled` default OFF — test: `logs/fix-pass/claim_check_eval.py` on
  393 S8-labeled items (thresholds inside), plus the per-turn cost on a replay slice.
- ✅ **Session summaries stopped** (`2e9f4ed`, 2026-10-27; faithful B 8/44, C 3/12, written unverified
  by reflection, read only by MCP `ice://session-start`, never by chat prompts): no longer written or
  shown; the table and its count/delete code remain. Procedures B 26% unfaithful but ~0.7 per prompt — low
  priority.
- ✅ Codex fact recall vs the ledger B 0.42 / C 0.51 — the sample is 88% assistant-side;
  assistant facts ~40-50%, advice ~37-42%; user facts too few to judge (6 / 3). Missed
  content stays in the raw turns (≈80% of prompt memory tokens), so **no fix** unless S11
  shows questions failing that the codex would have answered.
- ✅ **B7 CLOSED (2026-10-29, no change):** judged like the live model, no variant beats it (test mean
  macro-F1 live 0.609, standardize 0.613 but more style flips, kaiming 0.607, layernorm 0.605); retrain = live exactly.
- ✅⏳ `dffb68f` **B7** classifier input-norm / init variants — train + compare later with
  `logs/fix-pass/b7_variants.py` (F1 + style flip rate on Z2's 35 base/messy pairs).
- ✅ **Z3** decision sheet drafted: [specs/Z3_DECISIONS.md](specs/Z3_DECISIONS.md) — picks: sealed
  B/C + the four untouched private groups; 6 synthetic conversations; LongMemEval-S
  100-instance slice with the oracle evidence as a read-time control; + a long-context
  baseline; leave-one-out only; local answerer; Haiku 5.5 as second judge. **⚑ Maintainer
  decides D1–D5, D7.**
- ✅ `26791d5` FINAL machinery: one history registry (`experiments/z2/histories.py`) replaces
  the B/C constants in replay/clock/ledger/questions/run_z2 — a FINAL history is an entry.
- ✅ Z3 decided 2026-10-26 (FINAL_experiments.md §2.1): private B/A/D/laptop/software, BEAM 40
  conversations (`experiments/beam/`), synthetic S1–S8 + S9 ablation conversation,
  LongMemEval-S slice unchanged, MemoryAgentBench benched, stitched ICE chat dropped.
- FINAL build list (§2.1, items 5–13) — state 2026-10-26:
  - ✅ synthetic: plan format + validator (`experiments/synth/plans.py`), answer keys from the
    plan (`keys.py`), turn-by-turn generator (`generate.py`, fakes-tested; cloud run pending).
  - ✅ synthetic plans S1–S9 written by Claude Haiku 5.5 agents, all validating; S8 = S1's style
    twin with identical asks; S9 26 asks per component. Occurrences committed beside the plans.
  - ✅ BEAM: pinned + selected (`experiments/beam/select.py`, MANIFEST), adapter (`adapter.py`:
    originals with BEAM's own dates, asks, nugget + tau-b scoring).
  - ✅ LongMemEval-S: slice pinned (`experiments/lme/final_slice.json`); `oracle.py --dataset s --slice`.
  - ✅ long-context baseline read condition (`read_passes` `long_context`).
  - ✅ FINAL runner `experiments/final/run_final.py` (prep → local → grade on Z2's driver; 55
    histories in the registry; source clock for synthetic/BEAM; condition presets; B's FINAL asks
    from the sealed families through `split.load_final`).
  - ✅ synthetic questions S1–S9 (Haiku agents, `phrase.py` checks; S8 = S1 polished) and asks.
  - ✅ private originals A, D, SW, LAP (`experiments/final/private_originals.py`); LAP = the
    101-pair laptop chat (maintainer-approved swap; the DeepSeek thread is never used).
  - ✅ FINAL grading pieces: `grade.py --occurrences/--judge` with per-plan reference files and plan
    ledgers (`phrase.py`), BEAM grading (`experiments/beam/grade.py`), `qualify.py --judge`.
  - ✅ private question chain (`experiments/final/run_private_questions.sh`, `questions.py finalize-final`).
  - ✅ synthetic generation: the assistant gets a local, plan-built briefing (never the probes) +
    the last 8 exchanges; drift checks; sides `--user/--assistant local:<model>|cloud:<role>`
    (assistant on a free/cheap cloud model when available, else local).
  - ✅ resolved by Z3 D13 — a cross-family judge on ~450 answers (a fresh non-Meta model picked at the
    time, local or cheap cloud, the last pass), no second full judge.
    Was: second judge: Claude Haiku 5.5 on OpenCode costs about as much as Luna per the plan's table
    and the maintainer has no Anthropic API key — candidates GLM-5.3-flash / MiniMax-M3.1-flash
    (fifth families), qualified on the planted controls after the plan renews; pick the cheapest
    that passes. The haiku role stays in profiles.py unused until decided.
  - ✅ grading stages in `run_final.py` (cloud last); cloud-answerer subset (`cloud_subset.py`); FINAL
    report (`report.py`); blind human check (`human_sample.py`); S1 replayed twice (runner stages).
  - ✅ pre-registration (`docs/specs/FINAL_PREREGISTRATION.md`) — approved by the maintainer 2026-10-26;
    **revision 2 approved the same day** (Z3 D12): headline = M1 accuracy, M2 supported current
    accuracy by evidence distance (replaces 1–5), M3 cost per correct answer; + A-Mem, LoCoMo extra
    table, BEAM 128K full-history upper bound. Estimate ≈ 35–38 GPU days.
  - ✅ Models and run order decided (Z3 D13): Muse 1.2 answers, Muse 1.3 judges, no Muse in the
    ground truth, a cross-family judge sample (picked at the time); all local, then all cloud.
  - ⚑ `main` has `d561cb5` + `95df259` (Z2 answerer → Muse 1.2, local-first order, D6d) — the
    branch must take them at merge (conflicts expected in `experiments/z2/answers.py`).
  - ✅ D13 code (2026-10-27): main merged into the branch (`fe37edb`); all local then all cloud in
    `run_final.py`; audit inventory before reads; ground truth without Muse; scoring r2 + paper-1
    measures (update accuracy, context precision, TUR, fidelity audit) + cross-family judge +
    subset stage — `46349ed`..`afd7b47`. Main has the same scoring as Z2's headline (Z2 D6e).
  - ✅ 2026-10-27: session summaries removed (`2e9f4ed`); cross-family judge picked at the time, local
    allowed (`1bf14c8`); detectable difference per dataset in the pre-registration (`a070936`);
    nomic-embed-text pulled.
  - ✅ 2026-10-28 (maintainer): suites pooled first, no per-conversation verdicts (decision 1 moot);
    public benchmarks in their own scoring — BEAM keeps nuggets only (decision 2 dissolved); BEAM
    trimmed to 128K (20) + 500K (5), 1M dropped (`select.py --trim`); upper bound on both kept tiers.
  - ✅ 2026-10-28: B pooled into LSREP private with its role stated (Z2 testing, sealed questions);
    upper bound = Muse 1.2 (`UPPER_BOUND`) — revised the same day: full window, BEAM 500K tier only.
  - ✅ 2026-10-28: D dropped from FINAL (the v3 hyper-parameter tuning history) — runner, registry,
    extractor, docs. Private FINAL = B (disclosed), A, SW, LAP.
  - ✅ 2026-10-28: main experiment = ICE as it runs (`full_default`) vs plain vector, recent only,
    long context at 256K (`full`, warm vector only in S9's parts test); tests M1 + M2 on all questions, P1 out-of-window where
    ≥ 100 pairs; synthetic suite carries the claims, private is the real-world check; full history on BEAM
    500K in Muse's 1M window, compared with ICE and long context from the main grades.
  - ✅ A-Mem (paper memory layer, pinned), LoCoMo (pinned, exported), BEAM 128K full-history runner —
    `585e3d3`, `bfcb962`, `c6002ac`, `6d0a950` (§2.1 items 15–17); upper bound set (Muse 1.2).
  - ✅ r2 machinery (FINAL_experiments.md §2.1 items 14–17) built 2026-10-27.
  - ✅ memory systems Graphiti, Mem0, A-Mem in an isolated env (`experiments/final/baselines/`), **on
    LoCoMo only** (2026-10-28); `nomic-embed-text` pulled; live run needs the GPU.
  - ✅ S9 build-up decided yes (preset final_main+final_ablation+final_buildup).
  - ✅ 2026-10-28 clean-up (`5388684`): each public benchmark runs its own way (table: prereg §1);
    LoCoMo speakers on fixed sides, Mem0 per speaker, ICE at a 2K budget + prompt-size column on
    LoCoMo; LongMemEval-S full context; B's parts run dropped. Local phase ≈ 14–17 GPU days.
  - ✅ 2026-10-28: named LSREP measures (prereg §2 table); public benchmarks scored by field norms only —
    LoCoMo by Mem0's protocol (`experiments/locomo/grade.py`; category 5 excluded, 1,540 questions),
    LongMemEval-S by its own judge (`--upstream-only`), BEAM by nuggets.
  - ✅ 2026-10-28: LoCoMo's session-opening second-speaker lines (124) ride the user side with the
    first speaker's reply — ICE embeds the user half only, so an empty user side was unfindable by
    vector (156 of 1,540 questions cite one). LoCoMo has no same-speaker repeats.
  - ✅ 2026-10-28: caching — long context and full history in time order with one shared start per
    checkpoint (B: ~97% of each prompt shared, all ≤ 256K); grouped sending in answers; judges keep
    one session per history. Synthetic conversations on the cloud (MiMo user / DeepSeek assistant),
    generator checks against invented values. Cache check: a reused 51K start cost 22× less.
  - ☐ before the full synthetic run: a longer trial on all nine plans (unverified-turn rate), and the
    maintainer reads the 20 S1 turns; two items fail every try (S2 t6 suggestion, S3 t4 paste).
  - ☐ efficiency audit before FINAL's long runs (maintainer, 2026-10-28, after Z2's grading crawled: claim checks one
    call per claim and one at a time, ranking/controls/LongMemEval/BEAM/LoCoMo graders one at a time — all fixed):
    the LOCAL runs (replay, read passes; Z2's S12 runs ~398 s a question; FINAL's local phase 14-17 GPU days) and
    whatever is left in the cloud (run_z2 `status` re-reads ~7 GB of read-pass units to draw its meter).
  - ✅ FINAL grading cost recomputed 2026-10-28 from measured calls (Z2 B: a grading call $0.00084, a batched
    claim call $0.00135): answers ~$57 (long context cached) + grading ~$35 (our data ~$11, claims ~$12,
    precision/controls ~$3, LoCoMo J ~$4, BEAM/LongMemEval/audits ~$5) ≈ $92 — about 1.5 months of the $60 plan.
    The earlier ~$150 assumed one call per claim. Recommendation: no change to the measurement (claims on every
    answer, the judge's own reasoning); only if real spend runs over: claims on otherwise-correct answers only.
  - ✅ 2026-10-28 efficiency: FINAL's local phase in parallel lanes (experiments/final/local_lanes.py; 2 lanes ~180 h
    each vs ~360 h one at a time; match OLLAMA_NUM_PARALLEL); graders 4 at a time; meters count real work;
    long-context units carry their prompt size; experiment runs keep local models loaded.
  - ☐ live trials when the GPU is free must include: a LoCoMo replay slice (144 turns end a session
    with an empty assistant side — never exercised), and one LongMemEval-S full-context read.
  - **Next, in order (2026-10-26):** (1) Z2 local stages finish (~Nov 3–4); (2) GPU free: ~20 generated
    S1 turns for the maintainer to read, fix-pass GPU tests, short BEAM/LME-S/baseline trials; (3) plan
    renews (~Nov 8): Z2 grading, the 20-call cost check, private question chain + review; (4) Z2
    results → D9 clean-up and the fold decision → freeze; (5) pre-registration approved; (6) merge,
    then FINAL. Pre-registration APPROVED 2026-10-26 (r2); second judge → cross-family sample (Z3 D13).
    **Superseded 2026-10-27 (Z3 D13):** Z2 S12 local now, then one cloud block (Z2 answers on Muse 1.2 +
    grading + FINAL's private ground truth); fix-pass tests; freeze; FINAL local; FINAL cloud.
  - ☐ live trials when free: generator on 20 measured cloud calls; replay/read slices on GPU.
- Decided not to build yet: a fold staleness fix (G73) — the fold is deliberately
  non-recursive and dated; S11's `loo_notes` vs `full` superseded-value rate decides it.
- Merge after S12 reads: quick + db smoke groups on the branch, the ⏳ tests, then merge.

**AFTER Z2, from its evidence (the fix pass):**
graph — [G63](#g63) wrong speaker/direction, [G76](#g76) assistant suggestion stored
as a user fact, [G60](#g60) supersession, [G67](#g67) maintenance agent, [G71](#g71)
findings from the retired extractor; summaries — [G73](#g73) folds inventing content,
[G75](#g75) the trust gate admitting it, [G57](#g57) write-path findings; other
background outputs — [G49](#g49) procedure signals that change nothing, [G74](#g74)
cluster names; measurement — [G70](#g70) is memory ever read, [G66](#g66) do better
facts give better answers, [G55](#g55)/[G48](#g48) metrics that cannot see their
subject, [G65](#g65) judge stability. Closed by Z2's machinery itself:
[G40](#g40) (question-type labels replaced) and [G72](#g72) (fresh stores).
Also in the fix pass (maintainer, 2026-10-24): [G79](#g79) — batch summaries are never
written (the batch summariser's model call rejects `schema`; 0 rows in both Z2 replays),
and [B7](#b7) — classifier init/input-scaling variants, never tested (input is length-1, so
each feature is ~±0.03 against a fan-in init).

**CONDITIONAL — only if Z2 shows the problem, otherwise after the experiments:**
[A9](#a9) NER rework (only if questions fail on unrecognised entities),
[T5](#t5) temporal-label wiring (only if time questions fail), [G51](#g51) entity
links, [G69](#g69) learned relation vocabulary, [G28](#g28) style invariance (fix
only what Z2's messy-phrasing questions show flipping).

**PARKED until after the experiments** (quality of life; harmless to results):
[B4](#b4) feedback loop, [G8](#g8) sticky model state (entry still says "Redis" —
stale), [G20](#g20) dead code, [G24](#g24) async DB calls, [G25](#g25) log privacy,
[G30](#g30) test blind spots, [G29](#g29) drift (boy-scout only, fix when touched), [G78](#g78) re-embed batching by tokens (opened 2026-10-17).

**Closed 2026-10-15:** [A12](#a12) — background specialisation decided in practice
(`gemma4:e4b` general, NuExtract3 extraction); output quality is measured by Z2's
background audit.

**Post-FINAL by design** (unchanged): Track F, the parked B3/B6/C13/C14/G2/G3/G15/
G17/D3/E10, and research limitations H1–H3; experiment machinery G19/H4 is
superseded by Z2's question machinery.


> ## 📋 THE SPLIT — PRE-FINAL vs POST-FINAL
>
> **Historical, 2026-10-15:** scheduling now lives in the CURRENT POSITION block above; the counts and lists below are the 2026-08 split.
>
> **51 open items.** The count has been re-taken after every phase since 2026-07-28,
> and the trail of re-takings is in
> [outdated/roadmap_session_log.md](outdated/roadmap_session_log.md) and `git log -p` —
> a stack of superseded counts is not information. What matters is the split below.
>
> **Why this split exists (user, 2026-08-04):** the list reads as one queue, but it is two.
> Some of it is **research** — it must be true before FINAL measures the system, because
> FINAL measures a frozen system and anything found afterwards is a change. The rest is
> **productization** — it makes ICE a product people can run, and none of it changes a
> number in the paper. Mixing them makes the remaining work look far larger than the part
> that actually gates the experiments.
>
> ### 🔬 PRE-FINAL — the research gate. Nothing here may slip past FINAL.
>
> - **Gates, in order:** **[Z1](#z1)** (every piece tested in isolation on real prompts) →
>   **[Z2](#z2)** (whole system, batched spot checks, read by eye, repeated) → the fix pass →
>   **[Z3](#z3)** (FINAL's redesign) → FINAL.
> - **Inside Z1:** **[G9](#g9)** (its first commit — constants → settings), **[G28](#g28)**
>   (style invariance), **[G4](#g4)(b)** (VRAM budget), **[A12](#a12)** (the model choice —
>   see the decision below), **[G32](#g32)(b)** (chat-half `num_ctx` + truncation guard),
>   **[B4](#b4)** (validated fine-tune promotion).
> - **Correctness bugs that would corrupt a measured result:** ~~**[G31](#g31)**~~,
>   ~~**[G33](#g33)**~~, ~~**[G5](#g5)**~~, ~~**[G7](#g7)**~~, ~~**[G11](#g11)**~~ — **all
>   five DONE 2026-08-08.** Still open: **[G24](#g24)** (async hygiene in the hot path),
>   **[G25](#g25)** (log privacy — raw prompts in logs, and this repo is public),
>   **[G6](#g6)** (indexes via migrations), and **[G27](#g27)** (shared-mode background
>   model resolves to the wrong model — opened after this split was written).
>   *(G33/G7/G11 were left unstruck here when they closed and this block went on
>   listing them as open bugs until 2026-08-10 — a session reading it would have
>   re-done finished work. This is the "propagate on completion" rule failing in
>   the preamble, which is the same failure that lost G27, G34 and G35.)*
> - **Audits with teeth:** **[G29](#g29)** (drift), **[G30](#g30)** (test blind spots),
>   **[G20](#g20)** (dead code).
> - **What a retrieval result MEANS (opened 2026-08-08):** **[G34](#g34)** (the relation
>   detector fires on every prompt, so the `+0.25` overlap boost is applied on noise) and
>   **[G35](#g35)** (uncapped depth-3 fan-out ⇒ fragment size set by graph topology). Both
>   are pre-FINAL for the same reason: they make a number describe something other than
>   what it appears to describe, and only on a *populated* store — which is FINAL's store.
> - **Scheduled after Z1 by decision:** **[T5](#t5)** (wire `Temporal_Recall` into Track T),
>   **[A9](#a9)b**'s pre-flight question (Z2's), the **relation-vocabulary decision + the
>   enum's fate + the alias dictionary** (all Z2's, fed by the `codex_relation_gaps` ledger).
> - **FINAL's own machinery:** **[G19](#g19)** (simulation-harness upkeep), **[H4](#h4)**
>   (probe realism).
>
> ### 🏭 POST-FINAL — productization and deferred-by-design. Not a backlog debt.
>
> - **All of Track F** (F1–F3, F5–F9, F11–F13, F15, F16) — the packaged app, the frontend,
>   the graph view, settings exposure, cloud models, the hardware advisor. **[F2](#f2)** and
>   **[F4](#f4)** have live backend halves already shipped and waiting on a surface.
> - **Parked on evidence that does not exist yet:** **[B3](#b3)** (learned MoE routing — needs
>   training data), **[F12](#f12)** (parked behind B3), **[B6](#b6)** (tree conversation),
>   **[C13](#c13)/[C14](#c14)** (caching — premature, not blocked),
>   **[G2](#g2)/[G3](#g3)** (parked by the shared-first decision), **[G15](#g15)**,
>   **[G17](#g17)**, **[D3](#d3)** (needs F5's SSE surface), **[E10](#e10)**.
> - **Research *limitations*, not tasks** — these describe what FINAL cannot answer and belong
>   in the paper's future-work section rather than in a queue: **[H1](#h1)**
>   (cross-conversation), **[H2](#h2)** (multi-user), **[H3](#h3)** (year-scale),
>   **[H5](#h5)** (fine-tune scheduling on user machines).
>
> ⚠ **The split is a triage, not a contract, and HOW it was made limits how far to trust
> it:** each item was classified from its **entry text plus the 2026-08-04 session's
> context — NOT by re-reading all 56 entries end to end.** The broad boundaries are sound
> (all of Track F is productization; the gates and the correctness bugs are not), but a
> few Track G items could move once someone reads them closely. **If you are about to
> rely on one item's placement, read that entry first.** Known soft edges: **[G12](#g12)** (dynamic
> timeouts) may already be satisfied by `bg_timeout()` and wants an audit before it is either
> checked off or kept; and anything Z1/Z2 *find* is pre-FINAL by definition regardless of
> which list it started in.
>
> ### 🧭 THE ROUTE INTO Z1 — three clusters, in this order (decided 2026-08-04)
>
> Grouped by *what breaks if you skip them*, not by track letter: whether the input to a
> measurement was intact, whether its output is clean, and whether the machinery Z1 needs
> exists at all.
>
> **① MAKE THE INSTRUMENT TRUSTWORTHY — ~~[G31](#g31)~~ · ~~[G5](#g5)~~ · [G25](#g25).**
> Each makes a *measurement* lie or leak, and Z1's whole job is measuring components in
> isolation — fixing them after Z1 means re-running Z1. **G31 and G5 DONE 2026-08-08**
> (records in [ROADMAP_DONE.md](ROADMAP_DONE.md)); both were worse than their entries said.
> **[G25](#g25) stays open but LEFT the critical path** — re-measured 2026-08-08 and two of
> its premises are false. ⚠ **Read its entry; do not build from its old text.**
>
> **② THE CODEX WRITE PATH'S REMAINING HOLES — ~~[G33](#g33)~~ · ~~[G11](#g11)~~ · ~~[G7](#g7)~~.**
> **COMPLETE 2026-08-08.** All three entries were wrong about their own subject — G33's stated
> mechanism was false, G11 needed a schema change rather than the one-line widening its spec
> prescribed, and G7's "missing" constraint already existed. A fourth hole was found in passing
> and fixed: C10's cascade did not sweep `codex_relation_gaps`, leaving raw content from turns
> the user had asked to forget.
>
> **③ Z1-PREP PROPER — ~~[G9](#g9)~~ · ~~[G36](#g36)~~ · ~~[G37](#g37)~~ · [G30](#g30) · [G28](#g28).**
> **G9, G36 and G37 DONE.** G9 moved ~160 constants into settings and proved the behaviour
> frozen; G36 made every retrieval leg report its own failure and stopped two scope resolvers
> failing open; G37 stopped a scope that resolves to nothing from reading everything.
> **[G30](#g30) is NEXT** — the machinery Z1 needs, and it inherits both G36's
> `retrieval_leg_failed` event and `tests/test_retrieval_failopen.py` as the worked example for
> its own headline complaint. **[G28](#g28) runs INSIDE Z1's coverage matrix — do not pull it
> forward.**
>
> **⚠ The cluster history — which entry was wrong in which direction, and the measurements
> behind each close — is in [ROADMAP_DONE.md](ROADMAP_DONE.md), not here.** This block is the
> route, not the record.
>
**Implementation order (dependency-honoring).** Steps 0–9 are DONE — C7's runtime,
Track T, the service layer and MCP, the maintenance agent, the coding core, C4/C9 and
C10/C11, G23+C17's data longevity, the F10/F14 import engine, and B1's retrain. Their
records are in [ROADMAP_DONE.md](ROADMAP_DONE.md); the sequence itself is history and
does not need re-reading.

**What is left of it:**

10. **Z1-prep → [Z1](#z1), the gate.** G9 ✓ · G36 ✓ · G37 ✓ · **G30 next** · G28 inside
    Z1's own coverage matrix. Spec: [Z1_tuning_coverage.md](specs/Z1_tuning_coverage.md).
11. **[Z2](#z2)** — the read-the-output pass, then the fix pass. Strictly after Z1.
12. **FINAL** — the experiment redo, strictly last.
    [FINAL_experiments.md](specs/FINAL_experiments.md)
13. **Post-FINAL:** [B3](#b3) (only if its gates pass — [B3_routing.md](specs/B3_routing.md)),
    the whole of Track F (design conversation from [F_design_brief.md](specs/F_design_brief.md);
    [F2](#f2) first), and [C13](#c13)/[C14](#c14) per the Z1 profile.

### ❓ "The database is empty — is that a problem?" NO. (Standing answer, 2026-07-28 — asked every few sessions)

> The live store holds ~0 rows and **that is the correct state**, not damage to repair.
> 1. **The old tagged DB could not be used even if we kept it.** C17 moved every vector to 1024, B1
>    changed the classifier's label schema, and a dozen migrations changed columns since — those rows
>    are unreadable by this system. It had also decayed. It is archived
>    (`backups/ice_backup_20260719_115426_paper-era-pre-1024-wipe.tar.gz`, plus Exp2's mature store at
>    `~/ice_exp2_mature_snapshot.sql`) as a historical record, not as a resource.
> 2. **A mature store is not kept, it is BUILT.** Exp2 built one by replaying conversations through
>    the live pipeline with the background workers running synchronously at checkpoints — that is what
>    "mature memory" means. The filling procedure is the first half of the experiment
>    (`experiments/mature/run_mature_experiment.py`), and it has to run anyway.
> 3. **So an empty DB is the right starting line** for Z2 and FINAL both. Nothing is blocked on it and
>    nothing needs restoring. Also standing: **no project is registered** either (the wipe removed it,
>    the user declined to re-register) — `scripts/register_project.py` when wanted.

**⚠ ① NEW WORK NOBODY HAD WRITTEN DOWN — from two full-codebase audits, 2026-07-28.** The roadmap
was missing a whole group. Three new items, all evidence-backed, none of them speculative:
- **[G29](#g29)** — 11 duplication clusters, **8 already drifted**. Its two *bugs* — the **scope leak**
  (three retrieval legs ignored the project boundary) and the **silently broken feature**
  (`decision_add` claimed to dedupe/supersede and didn't) — were **fixed 2026-07-28 (`033b5b7`)**,
  both reproduced on a live seed first. The remaining clusters are cleanup. ⚠ **The
  token-estimator cluster — the largest, "wrong in 19 of 22 places" — is CLOSED as of
  2026-07-29 by C16**: one real tokenizer in `src/memory/tokens.py`, and the error it was
  hiding is now measured (1.9× under on fenced Python, 1.68× under on ICE's own stamped turn
  format, 1.2× OVER on plain prose). The read-time-representation cluster is untouched.
- **[G30](#g30)** — the test suite proves things *connect*, not that they *work*: `api/main.py` (the
  whole request path) has **no test**, retrieval *quality* has **3 assertions**, and **no test uses a
  real LLM**, so answer quality is entirely unmeasured. *(2026-08-08: a first dent — G5 added
  `tests/smoke/test_sse_parsing.py`, the first tests to import `api/main.py` at all. They cover
  the SSE parse helpers only; the request path itself is still untested.)*
- **[G28](#g28)** gained **11 more style bets**, two of which write a **permanently wrong record**
  (unfenced code never reaches the knowledge graph; `is_document` set by counting `"Assistant:"`).
Plus **[Z2](#z2)** below — the read-the-output pass — which is a *gate*, not a task.
These are **not** this-session work; they are wired here so the next sessions pick them up in order.

**⚑ For FINAL, superseded 2026-10-27 by [Z3 D13](specs/Z3_DECISIONS.md) (models per role, all local then all cloud, answerer and judge both Muse).**

**🤖 AI-USAGE MAP — where LOCAL runs and where CLOUD earns its cost (decided 2026-07-25, user; standing reference for every later item).** Hardware: **24 GB VRAM + 64 GB RAM**. Cloud budget: **~₹5,000 (~$60) TOTAL, hard cap** — not a subscription.

- **Runtime / every-turn work → 100% LOCAL, non-negotiable** (personal memory + per-call cost would be absurd): post_flight, codex_extractor, procedural_extractor, batch_summarizer, conversation_summary, clustering, reflection, maintenance_agent, chat answering. All ride the shared bg model — ⚠ see **G27**: shared mode currently resolves to the registry's *first-confirmed* model, not the routed chat model (VRAM thrash + a FINAL reproducibility hole; fix before FINAL).
- **The live registry is already current-SOTA for 24 GB** (verified 2026-07-25 against July-2026 sources): `qwen3.6:27b` (strongest single 24 GB default, Q4_K_M, 262K ctx), `gemma4:26b-a4b` (long-context reliability champion, 8K→64K), `qwen3-coder:30b-a3b` (MoE, coding), `gemma4:12b`, `qwen2.5:7b`, `tinyllama`. **No model changes needed** — MoE routing decides which answers; B3 revisits routing post-FINAL.
- **One-time offline work — LOCAL for volume, CLOUD only where quality is load-bearing:**

| work | volume | local | cloud | verdict |
|---|---|---|---|---|
| B1 labeling (25k+ rows, two-labeler) | huge | ✅ **two distinct local families** (Qwen3.6-27B + Gemma-4-26B-A4B) — independence comes from different architectures | — | **LOCAL**, served by **SGLang** (see below) |
| B1 disagreement tiebreak | ~200–400 rows | ✅ a **third** local family | — | **LOCAL** (hardened 2026-07-25 — no cloud outside FINAL) |
| B1 synth (bulk + rare-label) | large | ✅ | — | **LOCAL** |
| NER retrain labeling (A9) | large | ✅ | — | **LOCAL** |
| FINAL synthetic transcripts | large | ✅ | — | **LOCAL** |
| FINAL **evolving GT generation** | medium | — | ✅ | **CLOUD** — GT errors were the #1 complaint |
| FINAL **judge (~4,500 probes × 2)** | medium | — | ✅ | **CLOUD, DUAL JUDGE** — two DIFFERENT families score every probe, and **no judge may share a family with the answerer** (self-preference bias); inter-judge κ reported; never average the two — disagreements go to auto-score/human audit |
| FINAL `cloud_longctx` / `full_ice_cloud` | ~550 each | — | ✅ | **CLOUD by definition** (frontier baseline + equal-answerer head-to-head) |
| FINAL local conditions (`full_ice`, `vector_rag`) | the GPU nights | ✅ | — | **LOCAL** |

- **CLOUD IS EXCLUSIVE TO FINAL** (user, hardened 2026-07-25): every other phase — B1 labeling *and* its tiebreak, NER, synth — is 100% local. FINAL is "the final shot"; the whole ₹5,000 cap backs the judged runs + the frontier baseline. Provider = **OpenRouter** (any model via one API, hard credit cap, prompt caching + sticky routing — decisive for a rubric reused across thousands of calls). Ollama Cloud free tier is *not* needed anywhere. Full rationale + cost model: **[FINAL_experiments.md](specs/FINAL_experiments.md) rev 2026-07-25**.
  **⚑ RE-COSTED + SCALED 2026-08-04 (see that spec's §2.10 re-costing block):** at live prices (DeepSeek-V4-Flash **$0.068/M in · $0.137/M out**, cheaper than July's figures) and with the judge lane **doubled for the dual judge (~9,000 calls)**, FINAL's whole cloud spend estimates to **$10–20, worst case ~$30** — 2–6× headroom under the cap. ⚠ **The ₹5,000 cap is a GUARD, not a forecast: do not load ₹5,000 of credit.** OpenRouter's minimum purchase is **$5**, there is a **+5.5% purchase fee**, and **credits may expire after a year** — so buy ~$20 once, near the run.
  **⚑ FOUR distinct model families are required, not three (derived 2026-08-04).** `cloud_longctx`/`full_ice_cloud` make a *cloud* model the answerer, so the no-shared-family rule binds against it too: local answerer · cloud answerer · judge A · judge B, all different. **This couples [A12](#a12) to the judge choice** — picking the local model narrows the judge pool, so make that choice knowing which cloud families remain.
  **⚑ A flat coding subscription MUST NOT serve FINAL (2026-08-04).** Plans like OpenCode Go ($10/mo, OpenAI-compatible endpoint, ~158k DeepSeek-V4-Flash requests/mo) are excellent for *unbounded exploratory coding* and are the right tool for side projects — but their own docs say the roster "may change", which is the exact reason the Ollama Cloud free tier was rejected: **a shifting roster cannot pin the manifest-recorded model a paper needs.** Keep the two budgets separate; they were never the same money.
- **⚡ LOCAL SERVING ENGINE for bulk jobs = SGLang (or vLLM), NEVER Ollama** (user: Ollama is unusably slow for bulk labeling). SGLang wins this workload specifically: **RadixAttention prefix caching** (the ~400-line labeling rubric is identical across all 25k rows — a maximally prefix-heavy workload, up to ~6.4× on such cases) + **first-class JSON-schema constrained decoding** (compressed FSM, ~3× faster than standard guided decoding; replaces retry-on-bad-JSON). Serve **AWQ/GPTQ HF weights, not GGUF**. Precedent exists: the v1 labeler already used vLLM at `localhost:8001/v1` (`scripts/classifier/legacy/promt_labeling/VLLM_label_dataset.py`) — OpenAI-compatible, so client code barely changes. Ollama stays the *runtime/chat* server; SGLang is spun up per bulk job.
- **Cost reality: the budget is NOT the constraint.** DeepSeek-V4-Flash ≈ $0.09/M in, $0.18/M out, cache hits $0.0028/M (~98% off) ⇒ estimated FINAL total **$5–10** (~6× headroom). Consequence: **don't reflexively pick the cheapest judge** — run D8's calibration gate; escalating a failed judge costs ~$10, not the budget.
- **FINAL run layout:** per-condition folders `experiments/final/<dataset>/<condition>/`, local + cloud lanes in PARALLEL (GPU never idles while the cloud judges; contiguous per-condition calls maximize cache hits; one condition re-runnable alone), with a shared cloud pacer/budget-guard.
- **Privacy unchanged:** `allow_personal_cloud` (default False) gates every personal-memory byte regardless of provider; synthetic + LongMemEval data is freely cloud-able.

**USER-REQUIRED duties (consolidated from the specs — the human's own to-do list):**

| phase | duty | size |
|---|---|---|
| 3 (E7) | register `ice-mcp` in your harness config | **DEFERRED by user (2026-07-18) — no memory worth mounting yet; do NOT remind. Revisit only when the user raises it.** |
| 5 (E-core) | register projects; approve/decline the git post-commit hook per project | minutes |
| 7 (G23/C17) | ~~run `ice_backup.sh` before the migration~~ **DONE 2026-07-19** — archive confirmed; user chose store WIPE over re-embed | — |
| 8 (F10) | ~~export chat history; pick a decay policy; machine on for big imports~~ **ENGINE DONE 2026-07-20 (`316e11f`)** — Claude/DeepSeek exports used for format-reference + dry-run only (user: don't import for real yet); hybrid decay chosen as default. Real import (incl. the pending ChatGPT proper-JSON export) is the user's to run anytime via `scripts/ice_replay_import.py --in <file> --policy hybrid` | done (engine) |
| 9 (B1) | one-time training-data consent · review labeler disagreements (~200–400 rows) · 5% audit · run + approve promotion | ~2–3 h total |
| 10 (Z1) | machine on for ≤4 sweep nights · read the tuning report's load-bearing table | ~30 min + nights |
| 11 (FINAL) | subscribe one Ollama Cloud paid month (~$20; set a cancel reminder) · laptop-on nights (~a week, resumable) · decide `--allow-personal-cloud` · optional & skippable: small Anthropic key (~$5–10) for the prestige appendix (**Pro ≠ API**) | setup ~10 min + nights |
| post (B3) | confirm registry tags (~1 min/model) · cloud toggle choice | minutes |
| standing | review-queue passes once F2 exists (agent + reflection proposals) | occasional |

**Recovery / future-self notes (when something goes wrong):**
- **Ground-truth order: current code > the item's spec > this roadmap entry > memory.** Specs declare their `Assumes` chain — read it before coding.
- **Code↔spec divergence:** STOP; re-ground in source; fix the spec and its dependents FIRST; record the divergence in the entry; then code (README rule 12). Never improvise past a mismatch — that's what the specs exist to prevent.
- **A number seems wrong** → tune it via Z1-prep's protocol (never hand-edit constants mid-implementation). **A mechanism seems wrong** → back to its spec's Decisions section; disagree there, in writing.
- **Session bootstrap:** CLAUDE.md → this section → the item's spec → its Assumes chain → the exact files it names.
- **Entry-trim status:** the heaviest superseded entries are trimmed to spec pointers; some long entries still carry full prose *plus* a spec link — **the spec is authoritative wherever they disagree**; trim further opportunistically.

---

