# Feature inventory — everything ICE actually has

**Why this file exists.** By FINAL, nobody remembers the whole system. The
failure this prevents has already happened twice: a capability gets rebuilt
because nobody knew it was there (the coding core, built and forgotten inside
45 days), and a capability gets *assumed active* in a write-up when its setting
defaults to off. Both produce a false claim about the system.

**Built 2026-08-15** by reading `src/` end to end — three passes, one per area,
each entry carrying a verified `file:line`. **~433 features.**

## How to use it

* **The `On by default?` column is the point of the file.** A feature that is
  OFF is not a feature the system has; it is a feature the system *could* have.
  Never describe one as active without checking the setting.
* **`DEAD OR INERT` sections are the second point.** They list what is
  implemented and cannot currently fire. Read them before attributing a
  measurement to a subsystem — several of today's wrong conclusions came from
  assuming an inert path was running.
* **It rots.** Code wins over this file, exactly as with every other doc here.
  Re-derive an entry before depending on it; the `file:line` is there so that
  costs seconds.

> ⚠ This is an inventory, **not** a design reference and **not** a queue.
> [ICE_Architecture.md](ICE_Architecture.md) owns how things work,
> [ROADMAP.md](ROADMAP.md) owns what is left to do.

## ⚑ Z3 FREEZE — what FINAL runs with (v3; frozen 2026-11-05)

**Rule (maintainer, 2026-11-01): nothing is deleted before FINAL.** A part Z3 rejects is switched
**OFF** — its default changes, its code stays — and is deleted only **after** FINAL, each deletion in
its own commit and logged in [CLEANUP.md](CLEANUP.md). Deleting before the experiment risks bugs nobody
measures. So every row below ends as **ON**, **OFF (code kept)**, or **unchanged** — never "removed".
The `Z3 decision` column is the freeze record; a row still ☐ at the freeze blocks it. **OFF must be
off everywhere:** each part switched off is checked by query at the freeze — no rows written, no job
run, no fragment in a prompt — since a switch that stops the read but not the writer still costs
FINAL time (TRAPS: "check where a signal lands").

**Decided already (measured; the default is what FINAL runs):**

| Part | Switch | Default now | Decided by | Z3 decision |
|---|---|---|---|---|
| Reranker candidates | `retrieval_rerank_candidates` | `256` | R2 (B cited-turn coverage 90.8% at 256 vs 81.1% at 64; 512 the same) | ✅ ON at 256 |
| Keep unranked candidates behind the ranked ones | `retrieval_rerank_keep_unranked` | `False` | R2 / F2 (+1 point at 64; not adopted) | ✅ OFF (code kept) |
| Reranker sees the recent turns | `retrieval_rerank_query_context` | `none` | x3 (C loses 26 cited turns) | ✅ OFF (code kept) |
| Reranker's topical instruction | `retrieval_rerank_instruction` | `strict` | x3 (level: +1 / −1) | ✅ OFF (code kept) |
| Reranker / search-order blend | — (not built) | — | F23 (every blend level or worse) | ✅ not built |
| Fact replacement design | `codex_fact_reconcile_design` | `context` | R8 / F20 | ✅ ON (`context`) |
| Summary claim second reading (G75) | `summary_claim_check_enabled` | `False` | R8 (5–15% unfaithful; second reading not adopted) | ✅ OFF (code kept) |
| New-chat memory cap | `context_growth_cap_ladder` | `[[30, 8000, 150], [100, 12500, 100], [500, 19500, 30]]` | F25 (offline refill of S12's ranked lists; live read 8,000 budget) — was 2,000 in a new chat and stepped back at bracket edges | ✅ CHANGED (8,000 start, never steps back) |
| Pieces per other chat | `retrieval_max_per_conversation` | `None` (no limit) | F25 (S12: ≤ 3 original turns per past chat on 134/134; live read 15) — was 3 | ✅ OFF (code kept) |
| Classifier init/input variants (B7) | `classifier_model_path` | live checkpoint | R8 (no change) | ✅ unchanged |
| Memory gate's terms inside running chats (F24) | `ltm_*` | as shipped | maintainer (B/C in-sample) | ✅ unchanged — FINAL measures it (MDM/MDF/NMH) |
| Automatic cluster scoping | `retrieval_auto_cluster_scope` | `False` | A12 (cut 19/108 gold turns) | ✅ OFF (code kept); not in the parts test |

**Decided at Z3 (Z3 judging run 2 + R7 on B and C; grade-2, paired):**

| Part | Switch | Default now | Candidate | Decided by | Z3 decision |
|---|---|---|---|---|---|
| Evidence in conversation order (F10) | `retrieval_evidence_order` | `relevance` | `conversation` | R3 (`retest_c256_order`) | ✅ OFF (code kept) — B −1.7, C +6.8: B and C disagree, default waits |
| Originals before summaries (F14) | `retrieval_rerank_representation`, `representation_summary_first_intents` | `best_score`, `True` | `policy`, `False` | R4 (`retest_c256_originals_first`, `retest_c256_policy`) | ✅ OFF (code kept) — summaries off is better on both |
| Wider search legs | `retrieval_rerank_candidates` + `retrieval_bm25/vector_candidate_limit`, `codex_fact_candidate_limit` | 256 + 100/100/64 | 512 + 300/300/192 | R4 (`retest_c256_wide_originals`) | ✅ OFF (code kept) — +2.3 / +2.8, slower |
| Turn summaries in reads (F13) | `turn_summaries_in_reads` | `True` | `False` | R4 (`retest_c256_no_summaries`) | ✅ CHANGED to `False`, the default since the Z3 freeze (2026-11-05) — B +7.0 [0.0, +13.9], C +2.7, equal tokens; summaries still written; R7 confirmed |
| Reranker rescue of a "no memory" decision (F4) | `memory_source_rescue_mode`, `memory_source_rescue_min_score` | `proof`, `0.0` | `reranker`, bar `0` | R10 graded (`r10-answers`/`r10-grade`, phase 2) + `nomem_cost` | ✅ CHANGED to `reranker`, bar 0, the default since the Z3 freeze (2026-11-05) — 26 → 113 correct of 146 refused; R7 confirmed |

**Decided at Z3 by D9's simplification pass** (Z2's leave-one-out grades, S8 quality, reach into
prompts; [Z3_DECISIONS](specs/Z3_DECISIONS.md) D9). A part that goes is switched OFF — a default-only
setting is added where none exists — never deleted before FINAL:

| Part | What controls it now | Known now | Z3 decision |
|---|---|---|---|
| Batch summaries (cross-conversation notes) | `batch_summaries_enabled` (`False`): job `batch_summarize` and the `batch_summary` leg | never ran in Z2 (G79), fixed, untested — D9 rule 2 | ✅ OFF (code kept) — a design decision, not a measurement; off in R7 (flag `batch_summary`); production switch `batch_summaries_enabled=False` since the Z3 freeze (2026-11-05) — never queued, the job refuses, the leg reads nothing |
| Session summaries (reflection) | job `reflection` | faithful B 8/44, C 3/12; only reader MCP `ice://session-start` | ✅ OFF — no longer written or shown since `2e9f4ed` (2026-10-27) |
| Procedural memory | `procedural_memory_enabled` (`False`): the extractor in post-flight and the procedural leg | B 26% unfaithful; ~0.7 fragments a prompt | ✅ OFF (code kept) — Z2 0 to ±1.7 points; off in R7 (flag `procedural`); production switch `procedural_memory_enabled=False` since the Z3 freeze (2026-11-05) — the extractor is not called, the leg reads nothing |
| Conversation fold (notes) | `conversation_notes_enabled` (`False`): job `conversation_summary` and the prompt block | in every prompt; ~⅓ stale; `loo_notes` | ✅ OFF (code kept) — Z2 B +1.1 / C −1.3 judge-correct, ~560 tokens a prompt; off in R7 (harness `no_fold`); production switch `conversation_notes_enabled=False` since the Z3 freeze (2026-11-05) — never queued, the job refuses, no block in a prompt |
| Entity mention links | — | ~20% wrong; no structural fix | ✅ unchanged — no switch; reported |
| Temporal retrieval, maintenance merges | `timescope_enabled` (`True`); maintenance agent | inert on B (F3); S9 tests them in FINAL | ✅ ON (unchanged) — FINAL's S9 parts test measures them |

---

## Request path — api, retrieval, classifier, model_registry

Scope read in full: `src/api/` (main.py, config.py, prompt_assembler.py, memory_decision.py, context_ledger.py, core.py, db.py, chat_commands.py, routers/{adapter,memory_slots,user_control}.py), `src/retrieval/` (orchestrator.py, leg_weights.py, coverage.py, timescope.py, evolution.py, ner_utils.py, configurable_orchestrator.py), `src/classifier/` (classifier.py, schema.py, schemas.py, model.py, templates.py, dataset.py, promotion.py, ner_model.py), `src/model_registry/` (registry.py, runtime_probe.py).

Defaults are the code defaults in `src/api/config.py`. `.env` overrides them at runtime and is gitignored — every "Default" below is what a stranger's install gets.

---

### 1. Request lifecycle — `src/api/main.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| OpenAI-compatible chat proxy | `src/api/main.py:366` | — | `POST /v1/chat/completions` is the only chat entry point. Classifies, decides, retrieves, assembles, routes, streams, then stores the finished turn. | — | — | YES |
| Health endpoint | `src/api/main.py:82` | — | `GET /health` returns `{"status":"ok"}`. No auth, no DB touch. | — | — | YES |
| Conversation id via header | `src/api/main.py:400` | G26 | Client sends `X-ICE-Conversation-ID` to continue a conversation; absent, ICE mints a new one and returns it in the response header. | — | — | YES |
| Boot-time model load | `src/api/main.py:56`, `src/api/core.py:62` | E0/G13/C7 | One classifier+embedder per process, loaded eagerly at startup so the first request is not slow. | — | — | YES |
| Embedding-identity boot guard | `src/api/core.py:78` | G23/C17/D1 | Refuses to start if the store was written with a different embedding model or width than configured — prevents silently comparing incompatible vectors. | `embedding_model_name`, `embedding_dim` | `Qwen/Qwen3-Embedding-0.6B`, `1024` | YES |
| Runtime lease / standby | `src/api/core.py:88` | E7/D6 | If another ICE process already owns background maintenance, this one runs event jobs only and promotes itself when the owner exits. | `runtime_lease_ttl_seconds` | `180.0` | YES |
| User-activity signal | `src/api/main.py:380` | C7/D7 | Every chat request marks the user as active, which is what stops background jobs from stealing the GPU mid-conversation. | `user_active_threshold_seconds`, `job_yield_grace_seconds` | `90`, `10` | YES |
| Generation in-flight gate | `src/api/main.py::chat_completions` | C7/D7 | Blocks GPU background dispatch during generation, with finally cleanup on success, failure or content cancellation. Initial status cancellation never starts the flag. | — | — | YES |
| Mini-MoE model routing | `src/api/main.py:512` | C16/G20 | Picks the best-matching model from the registry for this turn's topic/intent — **only when the client sends `model: "ice-proxy"`**. Any other model name is passed straight through to Ollama. | — | — | NO (client must ask for `ice-proxy`) |
| Session-sticky model | `src/api/main.py:513` | C7/D9/G8 | Once routed, a conversation keeps the same model until 3 consecutive turns share no topic/intent with the previous turn. State lives on the conversation row. | — | hardcoded `3` shifts | YES (within `ice-proxy` routing) |
| Topic/intent shift counter | `src/api/main.py:478` | G8 | Compares this turn's tags against the last stored turn's; no overlap increments the shift counter, any overlap resets it. | — | — | YES |
| Low-confidence log | `src/api/main.py:499` | — | Emits `low_confidence_fallback` when the classifier's peak probability is under threshold. Log only — the retrieval consequence is the wide net (below). | `confidence_fallback_threshold` | `0.75` | YES |
| Foreground generation transport | `src/api/foreground_transport.py`, `src/api/main.py` | G32(b) | Local Ollama uses native `/api/chat` and converts complete NDJSON answers to the client SSE contract; externally configured models keep OpenAI-compatible SSE. Thinking is not answer text. An incomplete stream is reported and is not stored. | — | — | YES |
| ICE telemetry SSE events | `src/api/main.py:748`–`774` | F5 | Emits `classified`, `retrieval`, `context_ready`, `generating` (and `degraded`) events before the model tokens, so a frontend can show what ICE did. | — | — | YES |
| Primary-model timeout fallback | `src/api/main.py` | G5/G32(b) | On connect/read timeout or a remote protocol error, emits `degraded` and retries the local registry fallback model. A completed fallback supplies the model identity for post-flight; partial or failed output is not stored. | `foreground_read_timeout_seconds` | `120.0` seconds read timeout | YES |
| Per-stream segment isolation | `src/api/main.py:736`, `:241` | G5 | Primary and fallback streams are kept in separate buffers so a truncated primary line cannot corrupt the fallback's first line. | — | — | YES |
| SSE salvage of truncated JSON | `src/api/main.py:112` | G5 | Recovers `delta.content` from a stream line whose JSON object never closed, instead of dropping the token silently. | — | — | YES |
| SSE damage reporting | `src/api/main.py:265` | G5 | Logs `sse_stream_damaged` at WARNING with counts every time a line was dropped or salvaged. Never first-occurrence-only. | — | — | YES |
| Multi-model turn warning | `src/api/main.py:275` | G5 | Warns when one stored turn's answer came from two models (timeout + fallback) — the turn is not clean extraction/training signal. | — | — | YES |
| Token-prediction reconciliation | `src/api/main.py`, `src/api/foreground_transport.py` | C16/G32(b) | Native Ollama's final counts or compatible SSE usage are compared with ICE's prompt prediction when available. Logged, never enforced. | `token_usage_reconciliation` | `True` | YES |
| `num_ctx` request | `src/api/foreground_transport.py` | C16/G32(b) | Local native requests explicitly ask for the guarded prompt plus generation reserve (`fit`), or the capped serving window (`max`). External OpenAI-compatible requests receive no Ollama-native options. | `ollama_send_num_ctx`, `ollama_num_ctx_mode`, `ollama_num_ctx_max` | `True`, `fit`, `32768` | **YES for local Ollama** |
| Post-flight turn storage | `src/api/main.py` | G32(b) | After a complete, nonempty response, embeds the prompt and writes the turn with an idempotency key. Incomplete and failed generations are excluded. Runs as a FastAPI BackgroundTask. | — | — | YES |
| Session ("sitting") boundary | `src/api/main.py:294` | C6 | Silence longer than the gap opens a new session id on the turn; clustering, the recent window and maintenance all key off it. | `session_gap_minutes` | `30` | YES |
| Post-flight job enqueue | `src/api/main.py:330` | C7 | Hands the finished turn to the in-process maintenance runtime (codex extraction, procedural extraction, summarisation). | — | — | YES |
| Session-gap work unit | `src/api/main.py:342` | C7 | A new sitting triggers a cluster-freshening + overdue-maintenance burst. | — | — | YES |
| Private-conversation storage flag | `src/api/main.py:422`, `:831` | G16 | A conversation scoped `none` stores every turn with `is_private=True`, which every retrieval leg excludes from global search. | — | — | YES (when scope = `none`) |

---

### 2. Memory-retrieval decision (B2) — `src/api/memory_decision.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Log-odds retrieval prior | `src/api/memory_decision.py::decide_memory_retrieval` | B2 | Classifier and cheap context signals supply the baseline search decision; optional source refinement does not overwrite its probability. | `ltm_decision_threshold`, `ltm_prior_bias` | `0.5`, `0.4` | YES |
| ~~Current-source retrieval refinement (v3)~~ — **removed 2026-10-29 (Z2 F1)** | `src/api/memory_preparation.py::prepare_memory_context` (was `source_need.judge_source_need(current_only=True)`) | G28 | Used to let the current message, proved against itself, skip a baseline positive. Z2: skipped needed memory on 18/174 B questions and 175/1,119 real replay turns, correct skips 0 on questions ([FINDINGS F1](../experiments/z2/results/FINDINGS.md)). A positive is now never put to the source judge; only the negative rescue remains (next row). | `memory_source_gate_enabled` now gates the rescue judge only | `True` | DEAD (removed) |
| Source-backed negative rescue (v3) | `src/api/memory_preparation.py::prepare_memory_context` | G28 | Provisional scoped/reranked search, one request-local frozen question, then factual proof only from surviving complete originals. Repack/credit only the proven original; other candidates cannot gain admission through it. Contextual-material utility remains unqualified. Z2 F4: left 130 of 456 LongMemEval questions with no memory (its judge reads only the visible prompt — in a new chat, the question). | `memory_source_rescue_enabled`, `memory_source_rescue_mode` | `True`, `"reranker"` | NO — the proof mode; the reranker mode is the default since the Z3 freeze |
| Reranker rescue of a negative (v3, R10) | `src/api/memory_preparation.py::prepare_memory_context`, `orchestrator.py::_rerank` (`last_rerank_top`) | R10 / Z2 F4 | `memory_source_rescue_mode="reranker"`: on a negative B2 decision, retrieve and admit the retrieval as a positive's would be when the best raw reranker score (log-odds of "relevant") reaches the bar; no judge or proof model call. Withheld below the bar / nothing retrieved (INFO), or unscored (WARNING). Best score kept on `PreparedMemory.rescue_score` and in read units' gate record. Real path: a reworded question B2 refused (0.53 → 0.40) admitted at 5.5; an unrelated request withheld at −4.6. | `memory_source_rescue_mode`, `memory_source_rescue_min_score` | `"reranker"`, `0.0` | YES — the default since the Z3 freeze (R10 graded: 26 → 113 correct of 146 refused; R7) |
| Source-judge quote alignment (v3) | `src/api/source_proof.py::prove_source_fact`, `source_need.py::parse_verdict`, `workers/extraction_result.py::original_source_quote` | G28 | Resolve exact or unambiguous case/whitespace copies to original bytes. Exact matches keep priority; distinct ambiguous spellings/paraphrases stay unknown. Warn per alignment. No stored-text/value normalization; source proof still needs all four complete/leading-context NLI checks. | Existing source gate/rescue controls | `True` | YES; controlled mechanics/pinned-NLI qualification, not population recall |
| Complete local source-judge input (v3) | `src/api/source_need.py::judge_source_need` | G28 | Native Ollama owns context/output bounds, disables thinking for negative-prior source need and retains existing E4B until guarded idle drain; complete overlength requests warn and retain the prior. Source proof runs with thinking off since 2026-10-18, its frame instructions ending with an explicit new-generation ⇒ null-frames line (history B 150 questions: skips 12 like thinking on, agreement 128–131/150 vs thinking-on's own 125/150, ~7× faster; G28 panel 24/24 identical). | `memory_source_gate_input_tokens`, `memory_source_gate_context_tokens`, `memory_source_gate_output_tokens` | `8192`, `32768`, `256` | YES; native local Ollama required |
| Complete factual source proof (v3) | `src/api/source_proof.py::prove_source_fact` | G28 | One request-local native call (thinking off, new-generation ⇒ null frames) freezes question forms without inventing narrower answer subtypes; per-source calls fill an exact-source value/citation. Four CPU NLI pairs bind full original and leading context through citation end. Explicit city/date qualifiers remain required, unknown preserves prior. Existing models/caps/thresholds unchanged; broad quality/latency remains unqualified. | `memory_source_proof_output_tokens`, shared source-judge model/input/context bounds | `2048`, `gemma4:e4b` / `8192` / `32768` | YES |
| Final source exposure (v3) | `src/retrieval/orchestrator.py::retrieve/record_exposure`, `src/api/memory_preparation.py` | G28/G38/G75 | Chat defers retention credit and cold restoration until evidence survives final admission/eviction, including removal of a retrieved complete original already present in the active conversation note. Provisional, rejected or duplicate evidence cannot count as exposure; reads still do not corroborate graph truth. Direct search callers retain existing behaviour. | `retrieval_strengthen_writes` | `True` | YES in shared chat preparation; writes switch still applies |
| Classifier prior | `src/api/memory_decision.py:190` | B2 | The starting point is the classifier's own `Needs_Memory` probability, tilted toward retrieving. | `ltm_prior_bias` | `0.4` | YES |
| Memory-pressure length prior | `src/api/memory_decision.py::decide_memory_retrieval` | B2/A11 | Adds push toward retrieval as conversation history accumulates beyond what the recent-turns window can show. One-sided: never penalises a short conversation. Since 2026-10-15 its logit is clamped (was unbounded: base_retrieve 518/519 on long histories). | `ltm_length_weight`, `ltm_pressure_midpoint_tokens`, `ltm_pressure_scale_tokens`, `ltm_length_logit_cap` | `0.8`, `2000`, `4000`, `3.0` | YES |
| Shared conversation pressure | `src/memory/conversation_stats.py:11` | G29/B2 | One query gives chat and an explicitly scoped pull the same warm-turn count and approximate history tokens. This estimate only informs B2 and dynamic retrieval budgeting; prompt spending is counted separately. | — | — | YES (when a conversation is known) |
| Creative-topic bump | `src/api/memory_decision.py:204` | B2 | A `Creative_&_Media` prompt leans toward retrieving. | `ltm_bump_creative` | `0.7` | YES |
| Referential-word bump | `src/api/memory_decision.py:64`, `:206` | B2/D8 | Presence of "my/that/last/again/…" in the prompt leans toward retrieving. A word-presence test, not a density heuristic. | `ltm_bump_referential` | `0.5` | YES |
| Low-confidence safety net | `src/api/memory_decision.py:208` | B2 | When the classifier is unsure, lean toward retrieving rather than answering blind. | `ltm_bump_low_confidence`, `confidence_fallback_threshold` | `0.8`, `0.75` | YES |
| Temporal bump (detector OR label) | `src/api/memory_decision.py:239` | T2/B1-D7/E12 | A parsed time expression, or a high `Temporal_Recall` probability, is a large push toward retrieving. Measured inert (see DEAD section). | `ltm_bump_timescope`, `temporal_label_threshold` | `3.0`, `0.85` | YES (but see DEAD) |
| Coding-scope bump | `src/api/memory_decision.py:243` | E1/D11 | A conversation attached to a project almost always wants context, so it leans toward retrieving. | `ltm_bump_coding` | `0.7` | YES |
| Decision breakdown telemetry | `src/api/memory_decision.py:252` | B2/F5 | Every input to the decision is logged as `memory_decision` — p_ltm, pressure, each bump, the final probability. | — | — | YES |
| Model-derived total budget | `src/api/memory_decision.py:92` | C16 | Derives the context budget from the routed model's real window instead of a fixed number, clamped so it can never exceed the window minus room for the answer. | `context_input_fraction`, `context_budget_min/max/fallback`, `context_generation_reserve` | `0.75`, `4000`/`40000`/`23000`, `2048` | YES |

---

### 3. Context accounting & eviction (C16) — `src/api/context_ledger.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| One-unit prompt ledger | `src/api/prompt_budget.py::assemble_budgeted_prompt`, `src/api/prompt_assembler.py::assemble_prompt` | C16 | v3 reports actual structured block costs including message envelopes and evidence acknowledgement; remeasures each bounded reassembly. Unknown window warns that fit is unmeasured. | `token_count_safety_margin` | `1.20` | YES |
| Question-aware memory budget | `src/api/context_ledger.py:163`, `src/api/main.py:544` | C16 | Subtracts the user's own message from the memory allowance, so a 10,000-word paste does not get a full memory block on top of it. Memory shrinks but never below the floor. | `context_budget_floor`, `context_generation_reserve` | `1500`, `2048` | YES |
| Eviction plan | `src/api/prompt_budget.py::assemble_budgeted_prompt` | C16 | v3 removes optional session status, slots, bookmarks, summary, recent turns, then evidence. Required project constraints/question/essential system survive; final counts and usage describe survivors. | — | order is code-fixed | YES; all six blocks reachable |
| Extreme-pressure warning | `src/api/main.py::chat_completions` | C16 | v3 refuses known required-context overflow with HTTP400 context_length_exceeded before generation or graph usage credit. Answer reserve is never silently reduced. | `context_generation_reserve` | `2048` | YES |
| Serving-window truth | `src/api/main.py:536`, `src/model_registry/runtime_probe.py:122` | C16 | Budgets against what Ollama actually allocated (`/api/ps`), clamped by the model's architectural ceiling (`/api/show`), instead of the registry's claim. | `context_use_serving_window` | `True` | YES |
| Window-truth log line | `src/model_registry/runtime_probe.py:90` | C16 | Emits registry / runtime / GGUF-max / derived-budget on every request, and warns when the budget exceeds any visible ceiling. | `runtime_probe_timeout`, `runtime_probe_cache_ttl_seconds` | `2.0`, `300` | YES |

---

### 4. Prompt assembly — `src/api/prompt_assembler.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Multi-message prompt | `src/api/prompt_assembler.py:230` | — | Builds a real user/assistant message sequence rather than one fused string, with an explicit "the last message is the live question" instruction. | — | — | YES |
| Memory-use sentence (S9 ablation) | `src/api/prompt_assembler.py::MEMORY_USE_RELEVANCE` | pre-registration r10 | "relevance": one system-prompt sentence — use memory only where it bears on the message; say a thing was not discussed rather than guess. R7: memory answered never-said questions (B 53% vs 80% with none) and intruded into messages that need none; the base prompt asks for detail drawn from the context. FINAL reads it on S9 beside full ICE (`instr_relevance`). | `memory_use_instruction` | `"none"` | NO — an ablation arm, not part of the frozen system |
| Current datetime anchor | `src/api/prompt_assembler.py::assemble_prompt` | T1 | Gives UTC date and clock time; explains that source recording, learning and event time differ. | — | — | YES |
| Memory slots, three tiers | `src/api/prompt_assembler.py:280`–`296` | C9/D6 | Injects standing user memory under one header: global slots always, project slots only for the attached project, conversation slots only for this conversation. | `slot_token_cap` | `300` per slot | YES |
| Bookmark injection | `src/api/prompt_assembler.py::bookmarked_turn_texts` | C16/C1 | v3 latest five pinned turns use the same source-supported representation selector as other turn readers. Complete evidence and source time; budget removes whole blocks rather than source prefixes. | — | 5 turns | YES |
| Project session-start block | `src/services/projects.py::chat_session_start`, `::chat_constraints` | E4/D6 | v3 status/diff/tasks appear at sitting start; up to five active project constraints load separately every request and cannot be evicted. MCP keeps complete session-start default. | `session_gap_minutes` | `30` | YES (project-scoped conversations only) |
| Evolving conversation notes | `src/api/prompt_assembler.py::conversation_summary_block` | C4/D3a/G73/G75 | Once history outgrows the recent window, whole query-relevant source notes are selected within a fixed allowance and stamped with how far behind they run. An indexed single-source complete-original note shares a prompt slot with its complete episodic row by source ID; a retrieved batch part additionally requires exact body containment. Shrinking or evicting the note restores either original. Supported compressions, partial excerpts and distinct rows stay separate. | `conversation_notes_enabled`, `conversation_note_prompt_tokens` | `False`, `650` | NO — switched off at the Z3 freeze (D9; code kept) |
| Summary claim second reading | `src/memory/summary_support.py::check_claims` | G75 (fix pass) | After NLI accepts a summary claim, the background model re-reads it against its cited source and keeps only exact restatements (same roles, same values; pasted text is not "said"). One extra call per summary; a failed check keeps the NLI verdicts and warns. Branch `fix-pass`, not yet measured. | `summary_claim_check_enabled` | `False` | NO |
| Session-bounded recent window | `src/api/prompt_assembler.py:112`, `:158` | C16/C6 | The recent-turns window is bounded by the current sitting, not a turn count, plus the last turn of the previous sitting so a coffee break does not cut the thread. | `recent_window_scope`, `recent_window_bridge_turns`, `recent_window_max_turns` | `"session"`, `1`, `40` | YES |
| Recent-window filters | `src/api/prompt_assembler.py:132` | C16 | Private turns, document sections and promoted pastes are excluded from the continuity window — matching every retrieval leg's filters. | — | — | YES |
| Per-turn window cap | `src/api/prompt_assembler.py:193` | C16 | One turn may not eat more than a third of the recent window; an over-large turn degrades to an eligible summary, then a independently source-supported abstract, rather than being cut mid-sentence. | `recent_window_max_turn_frac` | `0.35` | YES |
| Newest-first budget spend | `src/api/prompt_assembler.py:196`–`226` | C16 | The budget is spent on the newest turns; the oldest fall off. (It used to discard the newest.) | — | — | YES |
| Cluster names in the header | `src/api/prompt_assembler.py:334` | C5 | When retrieval was cluster-scoped, the retrieved-context header names the clusters. | — | — | YES |

---

### 5. Chat commands (C11) — `src/api/chat_commands.py`

All eight are always on; a message whose first line starts with `/` never reaches the classifier, retrieval or the model, and is not stored to episodic memory.

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Slash-command interception | `src/api/main.py:430`, `src/api/chat_commands.py:84` | C11/D3 | Parses the first line only; unknown `/x` returns a help hint rather than leaking into chat as a prompt. Handled commands stream a normal SSE completion. | — | — | YES |
| `/remember` | `src/api/chat_commands.py:160` | C11 | Appends text to a memory slot; `in <slot>` picks the slot, `@project`/`@conversation` picks the tier. Default slot `pending_items`, global tier. | `slot_token_cap` | `300` | YES |
| `/slots` | `src/api/chat_commands.py:183` | C11 | Shows the persistent slots for one or all tiers, with a 160-char preview each. | — | — | YES |
| `/bookmark` | `src/api/chat_commands.py:216` | C11/C1 | Bookmarks the last stored turn — makes it lossless and decay-immune. | — | — | YES |
| `/search` | `src/api/chat_commands.py:227` | C11 | Searches memory directly and prints up to 12 dated fragments. No model call. Uses the same scope resolver as chat. | — | 12 shown | YES |
| `/scope` | `src/api/chat_commands.py:248` | C11/C6 | Sets the conversation's memory scope to `auto`, `project`, `none` (incognito) or `manual`. A bare `/scope` changes only the mode. | — | — | YES |
| `/forget` | `src/api/chat_commands.py:274` | C11/D1 | Queues a forget proposal for review. Nothing is deleted until approved. | — | — | YES |
| `/delete-conversation` | `src/api/chat_commands.py:321` | C11/C10 | Prints a full deletion manifest (turns, chunks, clusters, summaries, codex edges, slots, decisions) as a dry run; `confirm` within the TTL performs it. | `chat_confirm_ttl_seconds` | `600` | YES |
| `/help` | `src/api/chat_commands.py:109` | C11 | Lists the commands. | — | — | YES |
| Command journalling | `src/api/chat_commands.py:135` | C11/F5 | One `chat_command` structlog event per handled command with its outcome (applied / rendered / refused / unknown / error). | — | — | YES |

---

### 6. REST control surface — `src/api/routers/`

Thin adapters over `src/services/`. All routes are unauthenticated and mounted unconditionally.

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Memory-slot CRUD | `src/api/routers/memory_slots.py:43`,`54`,`66`,`81` | C9/E0/G14 | List / get / update slots per tier, plus `/initialize` to create the seven default global slots. | `slot_token_cap` | `300` | YES |
| Bookmark endpoints | `src/api/routers/user_control.py:97`,`102` | C1 | Bookmark a turn; list bookmarks (optionally per conversation). | — | — | YES |
| Manual label correction | `src/api/routers/user_control.py:110` | C3 | Overrides a stored batch's topic/intent/context-reliance labels — the curated-label source the fine-tune reads. | — | — | YES |
| Conversation deletion | `src/api/routers/user_control.py:121` | C10 | Manifest-first deletion; `?dry_run=true` previews. | — | — | YES |
| Scope set/get | `src/api/routers/user_control.py:132`,`154` | C4/C6/E1 | Sets scope mode, cluster ids, project attachment, and the included/excluded conversation and cluster sets. Every id set is `None`=unchanged, `[]`=clear. | — | — | YES |
| Commit notification | `src/api/routers/user_control.py:146` | E3 | The post-commit hook's target — triggers code-graph reconciliation for a project. | `maintenance_intervals["project_poll"]` | `600`s poll fallback | YES |
| Cluster create/assign | `src/api/routers/user_control.py:163`,`167` | C5 | Explicit user-created clusters and manual turn assignment. | — | — | YES |
| Review queue | `src/api/routers/user_control.py:176`,`180` | C6/D1 | Lists pending proposals (forget, dedupe, fine-tune, tier-2 agent actions) and approves them. | `agent_max_tier2_proposals` | `5`/run | YES |
| Conversation import | `src/api/routers/user_control.py:190`,`202`,`207` | F10/F14 | Replays a server-side transcript file into memory with a decay policy; status endpoints for progress. | `import_immune_window_days`, `import_recent_days` | `14`, `30` | YES |
| Document ingest + library | `src/api/routers/user_control.py:217`–`254` | C12/D10 | Add (path or blob), list, status, per-chat enable toggle, delete. Documents become their own conversations. | `document_extraction_engine` | `"builtin"` (scanned PDFs refused, never silently ingested empty) | YES |
| Model-registry CRUD | `src/api/routers/user_control.py:269`–`285` | — | Get / refresh / update / delete registry entries (tags, priority, context_window, base_url, confirmed). | — | — | YES |
| Domain-error translation | `src/api/routers/adapter.py:15` | E0 | Maps service errors to HTTP 404/400/409 so routers stay parse→service→format. | — | — | YES |
| DB session pool | `src/api/db.py:12` | — | Sync SQLAlchemy engine, pool 50 + 20 overflow, pre-ping, 1h recycle. | `database_url` | `postgresql+psycopg://ice:ice_local_dev@localhost:5432/ice_db` | YES |

---

### 7. Retrieval legs — `src/retrieval/orchestrator.py`

Eight mechanisms report as five `source_type`s. All legs run on every retrieving turn unless the noted condition fails.

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| BM25 episodic (full-text) | `src/retrieval/orchestrator.py:782` | — | Postgres `ts_rank` full-text search (historical BM25 name): OR of full-query lexemes normalized by the same `english` configuration as stored text. Digits, Unicode and late terms retained; not true BM25 scoring. | `retrieval_bm25_candidate_limit` | `100` | YES |
| BM25 AND-fallback | `src/retrieval/orchestrator.py:857` | G36 | If the OR query fails, retries with `plainto_tsquery` (AND) before giving up. | — | — | YES |
| Vector episodic (pgvector) | `src/retrieval/orchestrator.py:891` | C8/C2 | Cosine similarity over turn embeddings, multiplied by decay and an in-score recency weight. Document turns are excluded (their chunks compete instead). | `retrieval_vector_candidate_limit` | `100` | YES |
| In-score recency weight | `src/retrieval/orchestrator.py:916` | C8 | Recency is folded into the vector score itself, because the candidate set is cut by score before post-fusion bonuses can rescue anything recent. Skipped for creative topics. | `retrieval_episodic_recency_boost`, `retrieval_episodic_recency_tau_days` | `0.25`, `30.0` | YES |
| Chunk-level vector search | `src/retrieval/orchestrator.py:986` | C2 | Searches chunks of documents and all long turns directly; visibility (privacy, decay, archive, cluster, conversation) is enforced through the parent turn. Candidate maximum 3 chunks per parent; parents and excerpts compete until packing. | `retrieval_chunk_candidate_limit` | `30` | YES |
| Codex facts leg | `src/retrieval/orchestrator.py::_facts_leg` (:1349) | CODEX_V4 D8 | Verified fact sentences by three channels — keyword (`to_tsvector`), meaning (fact embedding), and named entities (micro-NER ∪ whole-word store-name lookup) — fused by RRF. A fact is visible when ANY of its source turns passes the request's scope/privacy/exclusion/cluster/time filters. Current facts only; as-of = facts stated by the window end and valid then; range = facts stated in the range (current, or replaced after it began). A `/forget`- or deletion-expired fact is never served. A current fact renders its newest visible replaced predecessor inline. | `codex_fact_candidate_limit` | `64` | YES (under `summary_assertion_method=v4`, the default) |
| Procedural leg | `src/retrieval/orchestrator.py::_procedural_lookup` | C9/D4/A10 | Confidence/active/date/project/source/trigger eligibility precedes similarity order and candidate cap. Since 2026-10-15 extraction writes `trigger_conditions.topic_tags` (cited turns' tags), so a pattern is eligible only on matching topics; before, nothing wrote them and every pattern matched every prompt. Extraction asks for answer preferences (`procedural_extractor.pattern_prompt`). A foreign or mismatched nearest procedure cannot hide a valid lower neighbor. Topic/intent triggers ignore reserved proof metadata. Existing project exemption and partial surviving support remain. Old 3-intent whitelist is gone. | `procedural_memory_enabled`, `procedural_min_conf`, `retrieval_procedural_limit` | `False`, `0.3`, `5` | NO — switched off at the Z3 freeze (D9; code kept) |
| Batch-summary leg (own) | `src/retrieval/orchestrator.py:2107` | — | This conversation's source-current batch notes, ranked by similarity; missing or changed source/output/policy manifests are withheld. | `retrieval_batch_summary_limit` | `3` | YES |
| Cross-conversation note leg | `src/retrieval/orchestrator.py::_batch_summary_lookup` | C4/G29/G53/G73 | v3 ranks independently indexed source notes. Whole-root freshness and every covered source's conversation/batch/cluster scope and exclusions still apply; private sources cannot cross scope. Own root is excluded. A note credits its own source batches; valid unindexed roots use the prior aggregate fallback. | `retrieval_conversation_summary_limit` | `2` | YES (cross half off under incognito) |
| Cold-storage leg | `orchestrator::_cold_lookup`, normal and wide-net callers; `ConfigurableOrchestrator::_cold_lookup` | T3/G30 | Query-relevant cold originals compete without a date. Meaning ranking when a query vector is supplied, lexical matching otherwise; no undated empty browse. Explicit source-clock windows alone filter recording dates or permit date-only browse. Shared scopes/privacy, reranker and episodic budget lane. | `timescope_cold_limit`; configurable `cold` ablation | `5`; ON | YES; end-answer/retention utility unqualified |
| Cold resurrection (probation) | `src/retrieval/orchestrator.py:2269` | T3/D-U1 | A cold memory selected by retrieval budgeting moves back into live memory with its original source spans and timestamp provenance with a decay score just above the archive line. Unengaged, it re-archives within days. | `timescope_probation_score` | `0.12` | YES (when a cold hit survives the budget) |
| ~~Timeline leg~~ | deleted (CODEX_V4 step 7) | T4/D-U2 | The edge timeline block is gone; a current fact carries its replaced predecessor inline, and `graph.entity_timeline` lists replaced facts. The `timeline` leg weight is **inert** (no producer), kept as an inert seam (decided 2026-10-17). | `retrieval_leg_base_weights["timeline"]` | `0.6` | **NO — no producer** |
| Evolution vector widening | `src/retrieval/orchestrator.py` (evolution mode) | T4 | Under an "how did X evolve" query, the vector leg's candidate pool widens before era stratification. (Its timeline-fragment half went with the timeline leg.) | `retrieval_vector_candidate_limit_evolution` | `300` | YES (evolution mode only) |
| Era-stratified sampling | `src/retrieval/orchestrator.py:967` | T4 | For evolution queries, cuts candidates into equal-count time buckets and keeps each bucket's best, so the idea's early life is represented and not drowned by the recent, densest era. | `evolution_era_buckets`, `evolution_per_era` | `4`, `3` | YES (evolution mode only) |
| Wide-net fallback | `src/retrieval/orchestrator.py:2691` | C15 | When **both** the topic and intent heads are genuinely unsure, replaces all legs with one broad vector sweep plus the codex leg. Widens ranking, not visibility — every scope, privacy and time filter still applies. | `confidence_fallback_threshold`, `retrieval_wide_net_candidate_limit`, `retrieval_wide_net_budget_fraction`, `retrieval_wide_net_budget_floor` | `0.75`, `100`, `0.3`, `1500` | YES (fires only on double-head uncertainty) |
| Leg-failure reporting | `src/retrieval/orchestrator.py:190` | G36 | Every leg that swallows an error logs `retrieval_leg_failed` with the leg name, every time. DB errors roll back; Python errors do not (rolling back would expire the request's identity map). | — | — | YES |
| Honest empty-window note | `src/retrieval/orchestrator.py:2322` | T3 | A windowed query with no episodic matches injects an explicit "no memories between X and Y" note, plus the nearest eras that do have matches. Never silently widens. | — | — | YES (windowed queries only) |
| Retrieval strengthening (write-on-read) | `src/retrieval/orchestrator.py:2665` | G38/Z1 | Selected episodic row IDs gain access count/decay once per retrieval, even for multiple chunks; one atomic SQL update. The same write switch gates cold restoration. This is retrieval selection, not final-prompt exposure or answer-use proof. | `retrieval_strengthen_writes`, `decay_strengthen_amount` | `True`, `0.15` | YES |
| Codex evidence promotion on read | Removed | G38/G70/CODEX_V4 D7 | Candidate lookup never strengthens a fact; only FINAL-prompt exposure counts as usage (`usage.record_graph_access` → `_record_fact_usage`), and usage only ranks (D7 bonus), never admits or adds support. | — | — | NO — removed |

---

### 8. Codex facts internals (CODEX_V4) — `src/retrieval/orchestrator.py`, `src/api/prompt_budget.py`

The v2/v3 graph internals (traversal, relation fit/detection, enumeration, edge
trust, payload matching, the extraction direction rule, the relation-vocabulary
cache) were deleted on 2026-10-16 — ledger in [CLEANUP.md](CLEANUP.md), code at
`8079eb2`, design in `docs/outdated/ICE_Architecture_section4_codex_v2_v3.md`.

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Question entities | `orchestrator.py::_facts_entities` (:1481), `_known_names_in` (:1506) | CODEX_V4 §1b | Micro-NER names (matched by vector or exact) ∪ conversation entities whose name occurs whole-word in the question. Measured on 67 reviewed dev questions: micro-NER 15 / whole-word 25 / both 29 reach a gold turn's facts. A micro-NER failure degrades only this channel (`codex.facts.ner`). | `codex_entity_match_threshold`, `codex_enum_entity_limit` | `0.85`, `8` | YES |
| Micro-NER prompt entity extraction | `src/retrieval/ner_utils.py`, called from `_facts_entities` | A9b | Pulls entity strings out of the live prompt with the already-loaded encoder. | — | `tier="preflight"` | YES |
| NER regex fallback (loud) | `src/retrieval/ner_utils.py` | G31 | If the micro-NER `.pt` is missing, falls back to a capitalised-word regex and warns with the cwd. | — | — | YES (as a guard) |
| Entity matching by vector / exact | `_match_entities_by_similarity` (:1111), `_match_entities_exact` (:1311) | A4/G41/G29 | Nearest visible entity by cosine (same source/project filter as exact); exact canonical/alias as fallback and the `fuzzy_match=False` path. Payload ILIKE matching was removed. | `codex_entity_match_threshold` | `0.85` | YES |
| Grounded query expansion | `orchestrator.py` (BM25 prompt) | A4 | Matched entities' names/aliases are added to the BM25 search prompt. ⚠ Effect unmeasured (see the G52 re-run note in the 2026-08-22 history). | `codex_expansion_max_terms` | `8` | YES — effect unmeasured |
| Code-graph anchors | `orchestrator.py::_code_graph_anchors` (:1466) | E1b | A derived (static-analysis / project-fact) entity the question names renders its pointer payload, inside its project only. | — | — | YES (project scope) |
| Predecessor clause | `orchestrator.py::_render_fact` (:1522) | CODEX_V4 D1/D6 | `[Fact; speaker, modality; date; current] sentence (earlier: … — until …)`. The predecessor must pass the same visibility query as the fact (scope, exclusions, a surviving source). | — | — | YES |
| Strength bonus (support ⅔ + decayed usage ⅓) | `orchestrator.py::_fact_strength_bonus` (:1533) | CODEX_V4 D7 | After the reranker, adds up to B: support saturates at 4 sources, usage at 5 exposures. Ranks, never admits. | `codex_fact_strength_bonus` | `0.30` | YES — ⚠ **inert on the dev corpus** (§5.3, 2026-10-17: B = median adjacent rerank-logit gap; 0/67 selections change at any B ≤ 2.0; 4/1,438 facts had a second source; usage unexercised by replays) |
| Skip a fact whose sources are in the prompt | `src/api/prompt_budget.py::_fact_sources_in_prompt` (:36) | CODEX_V4 D8 | At final assembly, a fact whose every visible source turn is already present whole (retrieved or recent window) is dropped — the turn already says it. | — | — | YES |
| Fact usage on final exposure | `src/memory/usage.py::_record_fact_usage` (:26) | CODEX_V4 D7 | +1 usage per current fact in the final prompt / MCP context; aged daily by `decay_fact_usage`. | `retrieval_strengthen_writes`, `codex_decay_daily` | `True`, `0.99` | YES |

---

### 9. Fusion, selection and budget — `src/retrieval/orchestrator.py`, `leg_weights.py`, `coverage.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Local relevance reranker | `src/retrieval/reranker.py`, `orchestrator.py::retrieve`, `_wide_net_fallback` | v3 repair / G64/G66 | Scores rendered candidates and alternatives before caps/collapse. Pinned local Qwen3-Reranker-0.6B; weights return to CPU after scoring. Warning + original fusion fallback on failure. | `retrieval_rerank_enabled`, `retrieval_rerank_model`, `retrieval_rerank_revision`, `retrieval_rerank_device` | `True`, `Qwen/Qwen3-Reranker-0.6B`, `e61197ed45024b0ed8a2d74b80b4d909f1255473`, `auto` | YES, requires cached weights |
| Reranker bounds | `src/retrieval/reranker.py` | v3 repair / audit A4 | Caps candidates, model batch and full templated input length. Since 2026-10-15 an over-length passage is scored by its best overlapping window (every window read; ~1.3 s per long passage); only a passage no window fits stays unscored and last. | `retrieval_rerank_candidates`, `retrieval_rerank_batch_size`, `retrieval_rerank_max_tokens` | `64`, `4`, `4096` | YES |
| Bounded family opportunity before reranking | `retrieval/reranker.py::candidate_pool` | G61/G66 | Nominate each source family's highest fused candidate, then fill original fusion order under the same64 cap. Small caps retain fusion-priority families. Representatives still compete on relevance and final token budget; no guaranteed injection. Counts/method logged. | Existing `retrieval_rerank_candidates` | 64 | YES |
| Keep candidates past the rerank cap (Z2 F2) | `retrieval/reranker.py::rerank` | Z2 F2 | Fusion finds a median 250 candidates on B; the cap reranks 64 and dropped the rest unseen. On: the rest stay behind every reranked one in fusion order (scores placed below the lowest), so the token budget is the only bound; never under a relevance floor. Measured need, effect untested. | `retrieval_rerank_keep_unranked`, `retrieval_rerank_candidates` (max 512), `retrieval_rerank_batch_size` (max 64) | `False`, **`256`** (since 2026-10-30, R2: B 81→91%, C 58→84% cited-turn coverage), `4` | **NO** — off until RETESTS R2 |
| Evidence in conversation order (Z2 F10) | `api/memory_preparation.py::conversation_order` | Z2 F10 | After the budget chose the pieces, write them in the order their turns happened (earliest source turn; undated notes first). Changes position only, never selection. | `retrieval_evidence_order` | `relevance` | **NO** — off until RETESTS R3 |
| Original-text margin in reranking (Z2 F14) | `retrieval/reranker.py::rerank` | Z2 F14 | A summary/abstract replaces a turn's own text only when its reranker score is higher by more than the margin (logits); otherwise the original stays and the shorter form remains for budget degradation. 51% of B's episodic pieces in prompts were reworded; turn summaries complete on ~63% (S8). | `retrieval_rerank_original_margin` | `0.0` | **NO** — 0 until RETESTS R4 |
| Reranker respects the representation policy (Z2 F17) | `retrieval/reranker.py::rerank` | Z2 F17 | `policy`: score only the text choose_representation picked (one pair, not three); summary/abstract stay for budget degradation. `best_score` (shipped) let a shorter form override the pick — on B the policy and the lossless flag had no visible effect (~50% summaries whatever they chose). | `retrieval_rerank_representation` | `best_score` | **NO** — until RETESTS R4 |
| Summary-first intents (Z2 F17) | `memory/representation.py::choose_representation` | C1/Z2 F17 | Analysis/planning/ideation intents show the summary first. On B they lost with summaries too (−9.1 ±8.2). Off: original first for every intent, summary as the budget fallback. | `representation_summary_first_intents` | `True` | YES (shipped); off tested as RETESTS R4 `retest_originals_first` |
| Fact replacement design (Z2 F20) | `memory/facts.py::reconcile`, `screen`, `passages`; `workers/fact_extractor.py::_ask` | CODEX_V4 D6 / G60 / Z2 F20 | `pre_g60`: can-both-be-true decides (Z2's baseline). `g60`: + same specific item (kept 10/46 correct). `context`: each fact's cited quote and date, reason first, explicit-contradiction rule (S8: 33/46 correct, 15/53 wrong kept). | `codex_fact_reconcile_design`, `codex_fact_reconcile_context` (quote / window / turn / fields) | `context`, `fields` | YES — `context`+`fields` default since 2026-10-29 (GPU-day eval: 35/46 correct kept vs pre_g60 33, 14/53 wrong vs 44); `pre_g60` = what Z2 measured |
| Reranker rejection floor | `src/retrieval/reranker.py` | v3 repair | Optional yes/no logit floor; ranking is active while rejection defaults off. Ten native preparations compare None/-5 at five authored as-of states: required originals/gates preserved, up to 2619 prompt tokens saved. Zero can reject required historical content; broader calibration/answer effects remain pending. Research ledger names a gated relevance-admission stage; no default change. | `retrieval_rerank_min_score` | `None` | NO |
| Relevance-ordered packing | `orchestrator.py::_enforce_token_budget` | v3 repair | Successful reranking uses score order without source-type quotas; alternatives were scored independently. Oversized candidates do not hide later small ones. | `retrieval_rerank_enabled` | `True` | YES on successful rerank |
| Reciprocal-rank fusion | `src/retrieval/orchestrator.py:2369` | — | Merges the legs by rank rather than by raw score, weighted per leg. | `retrieval_rrf_k` | `60` | YES |
| Intent-dependent leg weights | `src/retrieval/leg_weights.py:101` | G9/D9 | Each active intent contributes its opinion about how much each leg should count; topic overrides add on top. E.g. `Code_Change` pushes procedural and codex up, `Casual_Banter` pushes everything down. **v3 measured 2026-10-14:** every one of the 13 intents has a profile row, so `retrieval_leg_base_weights` is blended only when no intent fires (0/67 development questions); ten base-weight sweeps matched the noise floor (TRAPS 128). The base weights still pin the timeline weight, but the timeline leg fired on 0/67. Scaling a leg across the profile rows changes 38-61/67 prompts (bm25/vector/codex), procedural 5/67. | `retrieval_leg_base_weights`, `retrieval_leg_profiles`, `retrieval_leg_topic_overrides` | 13 intent rows + 2 topic rows | YES |
| Leg-name validation (raises) | `src/retrieval/leg_weights.py:63` | G9 | A weight on a non-existent leg is refused outright, because fusion would silently ignore it. Validated at **read** time, so a runtime sweep cannot bypass it. | — | — | YES |
| Unknown-label warning (warn-once) | `src/retrieval/leg_weights.py:73` | G9 | A profile row naming a label the live checkpoint does not have warns once and is ignored — a v1 rollback drops `Code_Change` and must not take retrieval down. | — | — | YES |
| All-zero weight guard | `src/retrieval/leg_weights.py:165` | G9 | If every rankable leg collapses to ≤0, warns loudly and falls back — an all-zero set admits every candidate at score 0 (recency decides, relevance discarded), which is unrankable rather than restrictive. | — | — | YES |
| Post-fusion bonuses | `src/retrieval/orchestrator.py:276` | — | Adjusts each fragment's score by keyword match, length brackets, recency band and a meta-discussion downweight, clamped to a total multiplier. | `retrieval_bonus_*`, `retrieval_penalty_short`, `retrieval_max_total_bonus_multiplier`, `retrieval_min_total_bonus` | keyword `1.0`, long `1.5`, substantial `0.5`, short `-0.7`, bookmarked `0.5`, recent top-10% `1.0` / top-30% `0.5`; clamp `[-0.9, 4.0]` | YES |
| Meta-discussion downweight | `src/retrieval/orchestrator.py:307` | — | When the query wants narrative fact, turns whose stored intent leans analytical are multiplied down. Classifier-driven, not string-matched. | `retrieval_meta_downweight_factor` | `0.55` | YES |
| Recency-band bonus | `src/retrieval/orchestrator.py:317` | — | The most recent 10% / 30% of a conversation's turns get a bonus — skipped entirely below a minimum turn count, where "the recent 10%" is one turn and means nothing. | `retrieval_recent_top_pct`, `retrieval_recent_mid_pct`, `retrieval_recency_min_turns` | `0.10`, `0.30`, `20` | YES |
| Cluster-scoped retrieval | `src/retrieval/orchestrator.py::_relevant_cluster_ids` | C5/G29/A12 | Picks the clusters most relevant to the prompt and scopes the episodic legs to them. **Automatic scoping OFF since 2026-10-15**: with meaningful clusters it scoped out 19/108 gold turns. An explicit user-chosen cluster scope still applies; unclustered turns always stay visible. | `retrieval_auto_cluster_scope`, `retrieval_cluster_top_k`, `retrieval_cluster_candidate_multiplier` | `False`, `10`, `3` | NO (automatic); YES (explicit) |
| Explicit cluster pick wins | `src/retrieval/orchestrator.py:499` | C6 | A hand-picked cluster set is never overwritten by the automatic picker. | — | — | YES |
| Session diversification | `src/retrieval/orchestrator.py:2529` | — | Caps how many fragments one *foreign* conversation may contribute; the active conversation is uncapped. `None` = no limit, the default since Z2 F25 (2026-11-02): in a new chat every memory is foreign, and 3 held S12's prompts to three original turns per past chat (134/134). Invisible on single-chat corpora (B, C). | `retrieval_max_per_conversation` | `None` (was `3`) | NO (off; code kept) |
| Exact-text dedupe | `src/retrieval/orchestrator.py:2546` | — | Drops byte-identical fragments. | — | — | YES |
| Same-original selected excerpt coverage | `orchestrator.py::_same_source_excerpt_contains`, `::_omit_covered_source_excerpts`, `::_enforce_token_budget` | P2/G55 | After original selection, omits a complete exact excerpt only when another selected episodic fragment from the same original/conversation covers its text and chunk/source/edge identities. Preserves unique/disjoint/unknown evidence and whole-source capability. No budget refill, new score or model; logged costs reflect the retained list. Three actual native reads preserve other selected evidence; 407 prompt tokens saved in two cells. | Existing budget paths; no new setting | Active | YES |
| Provenance collapse | `src/retrieval/orchestrator.py:2406` | C16 | Per-turn bounds apply to admitted fragments; selected complete raw turns exclude redundant excerpts, but summaries do not claim complete-source coverage. | `retrieval_collapse_enabled`, `retrieval_max_frags_per_turn` | `True`, `2` | YES |
| Coverage-based stopping | `src/retrieval/orchestrator.py:2484`, `src/retrieval/coverage.py:108` | C16/Z2 | Asks "do I have enough to answer this yet?" against the *question* rather than against the other fragments: repeatedly takes the candidate covering most of what is left, and stops when nothing adds anything. Catches redundancy without looking at words. | `retrieval_coverage_enabled`, `coverage_alpha`, `coverage_min_gain`, `coverage_min_keep`, `coverage_max_keep` | **`False`**, `0.7`, `0.02`, `2`, `40` | **NO** |
| Coverage knee detection | `src/retrieval/coverage.py:79` | C16 | Cuts where the cumulative-coverage curve bends (Kneedle), with a prominence floor so a curve with no knee is not randomly truncated. | `coverage_knee_enabled`, `coverage_knee_min_prominence` | `True`, `0.08` | NO in practice (only runs when coverage is on) |
| Set-level quality floor | `src/retrieval/orchestrator.py:2492`, `src/retrieval/coverage.py:65` | C16 | The only arm that can say "there is nothing here" — if the best candidate is far below what a real match looks like, injects nothing rather than the best of a bad set. | `retrieval_set_floor_enabled`, `retrieval_set_floor` | **`False`**, `0.25` | **NO** |
| Unplaced-fragment admission | `src/retrieval/coverage.py:125` | C16 | A fragment ICE cannot place in the vector space (a rendered timeline, a codex payload with no embedding) is admitted without competing, and the count is logged rather than inferred. | — | — | NO in practice (coverage off) |
| Fragment vectors fetched, not encoded | `src/retrieval/orchestrator.py:2442` | C16 | Coverage reuses stored embeddings rather than encoding 100 fragments (~380 ms) on the request path. | — | — | NO in practice (coverage off) |
| Fusion-fallback family-diversity control | `src/retrieval/orchestrator.py::_enforce_token_budget` | A10/G29 | True retains best-per-source-type admission plus fair round-robin filling; false fills by fused score through the same source/cap/budget guards. Successful reranking always owns order. Main/wide callers report actual selection mode. This is a reachable control, not measured answer benefit. | `retrieval_leg_guarantee_enabled` | `True` | YES for fusion fallback; successful reranking bypasses diversity |
| Fusion-fallback round-robin budget fairness | `src/retrieval/orchestrator.py:2592` | A10 | Each round, every leg contributes its next-best fragment, highest-scoring leg first — so episodic (dozens of fragments) cannot soak the whole remainder. Exhausted legs drop out and their share goes to the rest. | — | — | YES |
| Degrade-before-drop | `src/retrieval/orchestrator.py:2569` | C1/C3 | A fragment too big for the remaining budget is swapped for its trusted summary, then a independently source-supported abstract, before being dropped entirely. | `turn_summary_coverage_threshold` | `0.7` (term-retention prerequisite) | YES |
| Leg budget-share telemetry | `src/retrieval/orchestrator.py:2628` | G35 | Logs what share of the injected tokens each leg actually took, on every retrieval, not sampled. Reveals a leg crowding others out *inside* the budget — which a total-tokens check cannot show. | — | — | YES |
| Dynamic budget split | `src/retrieval/orchestrator.py:372`, `:407` | CL4/G9/C16 | Splits the context budget between the recent-turns window and retrieval, by conversation length, average turn size and active labels. Leftover budget is deliberately left **unspent** — that is what makes ICE token-efficient. The growth cap starts a new chat at 8,000 memory tokens (+150 a turn, brackets continuous, none past 500 turns) since Z2 F25 (2026-11-02); it was 2,000 and bound on every fresh-chat read — and on B's checkpoints under 500 turns (71 of 208 asks) and all of C's (F25 correction). | `context_growth_cap_ladder`, `context_recent_fraction_ladder`, `context_recent_density_ladder`, `context_recent_fraction_groups`, `context_overhead_reserve` | 3-row cap ladder (8,000 start); 4-row fraction ladder + default `0.15`; 3-row density ladder; 5 label groups; `1800` | YES |
| Shared base recent-window curve | `src/memory/recent_window.py` | G29/B2/C4 | B2, the C4 summary-creation gate and the retrieval allocator read one configurable turn-count ladder. B2/C4 use the base fraction; retrieval can still adjust it for density and labels. | `context_recent_fraction_ladder`, `context_recent_fraction_default`, `context_recent_fraction_min`, `context_recent_fraction_max`, `context_total_budget_fallback`, `context_overhead_reserve` | 4 rows; `0.15`, `0.05`, `0.85`, `23000`, `1800` | YES |

---

### 10. Scoping, privacy and exclusion — `src/retrieval/orchestrator.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Scope resolution (shared) | `src/api/main.py:421`, `src/services/scoping.py:114` | C6 | One resolver turns a conversation row into a retrieval scope. Modes: `none` (incognito), `manual` (user's closed pick), project-attached, `project`, `auto` (unscoped). | — | `auto` for a new conversation | YES |
| Private-turn invariant | `src/retrieval/orchestrator.py:808`, `:899`, `:1003`, `:2210`, `:2707` | G16 | Global search never sees private turns. Explicit conversation scoping is the only door to them, and every episodic leg carries the same filter. | — | — | YES |
| Incognito isolation | `src/retrieval/orchestrator.py:539`, `:1274` | G16/C6 | A `none`-scoped conversation reads only itself; codex resolves the empty set; procedural and cross-conversation summaries are skipped entirely. | — | — | YES (when scope = `none`) |
| Conversation-set filter | `src/retrieval/orchestrator.py:639` | D11/C6/G29 | One shared filter for all episodic legs — a single conversation or a list. An **emptied** set matches nothing rather than falling through to global. | — | — | YES |
| Cluster filter (shared) | `src/retrieval/orchestrator.py:659` | C5/G29 | One cluster-scope SQL fragment, used by all four episodic legs including the wide net (which had none until C6). Turns no clustering pass has reached yet stay visible. | — | — | YES |
| Exclusion sets ("keep it, stop reading it") | `src/retrieval/orchestrator.py:693`, `:1361` | C6 | Excluded conversations and clusters are never retrieved, in **every** scope mode. An entity survives unless *every* piece of evidence for it comes from an excluded conversation. | — | — | YES (when exclusions are set) |
| Document knowledge-vs-text split | `src/retrieval/orchestrator.py:1390` | C12 | A document switched off in a chat stops contributing its text but its extracted facts stay in the graph. Text visibility and knowledge visibility are different questions. | — | — | YES |
| Fail-closed scope resolution | `src/retrieval/orchestrator.py:1276`, `:1347` | G36 | If the scope or exclusion resolver errors, the codex and procedural legs match **nothing** instead of everything. Failing open would widen visibility silently. | — | — | YES |
| Empty conversation set = nothing | `src/retrieval/orchestrator.py:1311`–`1326` | G37 | A named conversation set that resolves to no batches reads nothing, not everything — which is the first turn of every manually-scoped conversation. | — | — | YES |
| Project derived-entity visibility | `src/retrieval/orchestrator.py:618`, `:630` | E1b/D3 | Code-graph and project-fact entities are invisible outside their project, even when reachable through a conversation edge. | — | — | YES |
| Project code-graph allowance | `src/retrieval/orchestrator.py:1335` | E1b/D11 | An attached project adds its derived entities and the static-edge batch to the allowed set, and a project scope never falls back to unscoped. | — | — | YES (project conversations) |
| Project conventions in procedural | `src/retrieval/orchestrator.py:2055` | E1/D1 | Project-scoped conventions are invisible outside their project and pass regardless of batch scope inside it. | — | — | YES |
| Working-tree freshening on read | `src/services/retrieval_svc.py:131` (via `settings`) | E11/D5 | A project-scoped pull runs `git status` first (rate-limited) so retrieved code pointers match the tree being edited right now. | `reconcile_on_read`, `reconcile_on_read_min_interval_seconds` | `True`, `2.0` | YES |

---

### 11. Temporal retrieval (Track T) — `src/retrieval/timescope.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| TimeScope kill switch | `timescope::detect_timescope`, `orchestrator::_resolve_timescope` | T2 | Off forces current date semantics. Ordinary archival/probation recall remains available; cold omission has a separate configurable ablation. | `timescope_enabled` | `True` | YES |
| Deterministic time parsing | `src/retrieval/timescope.py:258` | T2 | Parses ISO dates, month+year, month+day, "5th of march", quarters, halves, early/mid/late, seasons, anchored bare years and months, "N days/weeks/months/years ago", "yesterday", "the other day", "last week/month/year". Regex only, no LLM, <1 ms. | — | — | YES |
| Joint gate | `src/retrieval/timescope.py:446`–`465` | T2/A4 | A time expression alone never flips the mode — it must co-occur with a recall shape (question mark, interrogative opener, or high `Needs_Memory`). "Yesterday" inside a statement stays "current". | — | — | YES |
| Code stripping | `src/retrieval/timescope.py:433` | T2 | Temporal words inside fenced or inline code are content, not intent, and are removed before scanning. | — | — | YES |
| Vague pasts not resolved | `src/retrieval/timescope.py` (by omission, module docstring) | T2 | "A while back" / "long ago" are deliberately NOT turned into a window — an invented window silently hides everything outside it. | — | — | YES |
| Window padding | `src/retrieval/timescope.py:189`–`222` | T2 | Every resolved window is padded so a memory written a few days either side of the named date still matches, scaled by granularity. | `timescope_pad_min_days`, `pad_month_days`, `pad_span_days`, `pad_year_days`, `rel_short_frac/cap`, `rel_long_frac/cap` | `3`, `14`, `21`, `30`, `0.4`/`45`, `0.15`/`120` | YES |
| Evolution cues | `src/retrieval/timescope.py:153` | T4 | "How did X evolve", "evolution of", "over time", "originally", "at the start" put the query into evolution mode. A compare cue counts only when two expressions resolved. | — | — | YES |
| Future guard | `src/retrieval/timescope.py:498` | T2 | A window entirely in the future is scheduling, not memory — falls back to "current". Windows never extend past now. | — | — | YES |
| Query-date axis | `retrieval/timescope.py::TimeScope`, `::detect_timescope`, `::from_scope` | T2/T3 | Parser resolves dates with axis unknown; it cannot infer whether an event or a source-recording date is intended. Explicit/legacy source_record scopes retain their original clock contract. Event/unknown axes cannot silently exclude later retrospective statements. Axis is serialized/logged by chat and replay. | `TimeScope.axis` | explicit/legacy `source_record`; detected `unknown` | YES |
| Mode-aware time filters | `src/retrieval/orchestrator.py::_timescope_leg_filters` | T3 | Only source_record windows filter recorded timestamps. Warm archived/probation originals compete in all modes with positive scores; no current-only0.2 veto remains. Event/unknown dates remain answering conditions within existing candidate/prompt caps. | — | floor `0.0`, no archived exclusion | YES |
| Mode-aware recency origin | `src/retrieval/orchestrator.py::_recency_params` | T3/D9 | Source_record as_of re-anchors date recency to the midpoint; range/evolution flatten it. Non-current event/unknown axes flatten recording-date recency, because an event year does not rank when its evidence was recorded. | `retrieval_episodic_recency_boost/tau` | `0.25`, `30.0` | YES |
| Summary leg skipped under a window | `src/retrieval/orchestrator.py:2112` | T3/D14 | A summary's creation date is long after the period it compresses, so serving it under a time window would mislead. | — | — | YES |
| Procedural span overlap | `src/retrieval/orchestrator.py::_procedural_lookup` | T3 | Explicit source_record windows filter observation-span overlap; event/unknown dates do not borrow a memory-observation clock. No event dates are invented. | — | — | YES |

---

### 12. Fragment representation — `src/retrieval/orchestrator.py`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Read-time raw-vs-summary choice | `src/memory/representation.py::choose_representation` | C1/G75 | Shared by retrieval, chat recent history, explicit recent reads and classifier context. Read switch `turn_summaries_in_reads` (Z2 ablation group 4, 2026-10-19): off = raw text only, no summary or abstract. Finite coverage AND current independent NLI support required, and the question's guard terms present in the raw turn must also be in the summary: since 2026-10-18 only the question's names (preflight NER) and numbers (`orchestrator._guard_terms`); the old every-word guard blocked 668/798 eligible summaries on filler and flipped with wording 23/200 vs 2/200. Unknown roles, changed text/model and missing verdicts retain raw. Classifier applies its separate documented prefix budget after selection; answer evidence stays complete until budgeting. | `turn_summary_coverage_threshold`, `representation_guard_terms`, `turn_summaries_in_reads` | `0.7`, `specific`, `False` | YES — but since the Z3 freeze reads show the original words (summaries still written) |
| Recent-window rows excluded from retrieval | `src/api/memory_preparation.py::_shown_recent_rows`, `src/retrieval/orchestrator.py::_without_shown` | Z2 S6b | Rows the final prompt's recent window shows are dropped after fusion (main and wide-net paths), so the retrieval budget refills with older memory — 13.8% of evidence tokens on history B turns 101–150 re-showed recent turns (2026-10-19). Only when the evidence-free prompt plus the whole retrieval budget fits; otherwise nothing is excluded and `recent_rows_not_excluded` warns (the recent window is evicted before evidence on overflow). Facts keep CODEX_V4 D8's separate skip. | — | always | YES |
| Keyword protection | `src/memory/representation.py:19` | C1/G75 | Each matched query term must survive a compressed representation; preserving one name cannot excuse dropping another. | — | — | YES |
| Date/time stamping | `src/memory/time_format.py`, `orchestrator.py`, `prompt_assembler.py` | T1 | Episodic alternatives, chunks and recent history retain source date/time/timezone. Synthetic import and unknown provenance are explicit. Summary creation/update timestamps are labeled and budgeted. Cold rows preserve recorded provenance when present; legacy unknown remains explicit. | — | — | YES |
| Fact dating | `orchestrator.py::_prime_edge_times`, `_fact_line` | T1 | Batched source-batch lookup separates source-recorded time from learned/recorded-validity time. It does not invent event dates from import clocks. | — | — | YES, explicit fact lines |
| Complete episodic candidates | `src/retrieval/orchestrator.py:2861` | C2 | Complete eligible representations reach packing without word-prefix cuts. Documents with chunks use relevant excerpts; legacy documents without chunks remain complete candidates. | — | whole-block token budget | YES |
| Sentence-boundary truncation | `src/retrieval/orchestrator.py:105` | C3 | Cuts on the last sentence boundary inside the cap (if past 60% of it) so fragments stop mid-thought less often. | — | — | YES |
| Bookmark score multiplier | `src/retrieval/orchestrator.py:2882`, `:1047` | C1 | A bookmarked turn's retrieval score is multiplied up. | `retrieval_bonus_bookmarked` | `0.5` (i.e. ×1.5) | YES |

---

### 13. Classifier — `src/classifier/`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Pre-flight prompt classification | `src/classifier/classifier.py:129` | B1/D8 | The only classifier. MLP head over a frozen Qwen3-Embedding-0.6B encoder. v2 schema: 27 logits — 11 topic + 12 intent (multi-label) + 4 independent context sigmoids. | `classifier_model_path`, `label_schema_path` | `models/classifier/ice_classifier_v4_schema2.pt`, `data/labeled/label_schema.json` | YES |
| Schema-driven head layout | `src/classifier/schema.py:90` | B1/D1 | Head widths, offsets and label names all come from the schema JSON — no magic slices anywhere in the tree. | — | — | YES |
| Two-generation checkpoint loading | `src/classifier/model.py:179` | B1/D5 | Loads v1 or v2 checkpoints; the file declares which it is. A rollback is a file swap, not a code change. | — | — | YES |
| Checkpoint-stamped decision threshold | `src/classifier/classifier.py:68`, `:202` | B1 | The tag threshold travels with the weights (v1 calibrated 0.3, v2 sweeps to 0.65) — promoting a model promotes its calibration. The setting is only the fallback for checkpoints predating the stamp. | `classifier_threshold` | `0.3` (**fallback only** — the live checkpoint's own stamp wins) | YES |
| Argmax floor | `src/classifier/classifier.py:223` | — | If no label clears the threshold, the single highest label is emitted, so a turn is never untagged. | — | — | YES |
| CL7 prior-turn context prefix | `src/classifier/classifier.py::_get_context_turns/_run_ml_classifier` | CL7/G26/G75 | The last3 turns supply the encoder prefix after shared summary support/coverage eligibility. Unsupported/stale summaries use raw under existing word budgets; no classifier NLI call. Prefix presence and context-read failure are observable; no new accuracy claim from source preservation. | `classifier_context_turns`, `classifier_context_max_words`, `classifier_turn_word_cap` | `3`, `500`, `150` | YES |
| Shared train/inference templates | `src/classifier/templates.py:103` | B1/D3 | Both training and serving render the encoder input through one function, closing the v1 train/inference mismatch by construction. Templates are versioned and frozen. | — | template v2 | YES |
| Offline context twin | `src/classifier/templates.py:128` | B1/D3 | The pipeline builds the same-shaped context prefix from a message list that the live path builds from the DB. | `classifier_context_turns`, `classifier_context_max_words` | `3`, `500` | YES (pipeline only) |
| Derived 3-way context reliance | `src/classifier/schema.py:258`, `:285` | B1/D6 | The old `Zero_Shot` / `Long_Term_Memory` / `Real_Time_Search` string is derived from v2's independent sigmoids, so every pre-B1 consumer keeps working unchanged. | — | — | YES |
| `p_temporal` / `p_complex` exposure | `src/classifier/schema.py:325` | B1 | Two signals the 3-way could never express: a memory query with a time dimension, and "the strongest model would answer this materially better". | `temporal_label_threshold` | `0.85` | YES for `p_temporal`; `p_complex` has **no consumer** |
| Per-head confidences | `src/classifier/classifier.py:197` | C15/B3 | Publishes each head's peak probability separately, so the wide net fires on honest per-head uncertainty rather than a max over all 27 logits. | — | — | YES |
| Native 1024-dim input | `src/classifier/model.py:51`, `classifier.py:146` | C17/A9a | v2 heads consume the full embedding; a rolled-back v1 head automatically gets the 384-dim MRL prefix of the same encode. | `embedding_dim` | `1024` | YES |
| Input-normalisation / init variants | `src/classifier/model.py::ICEClassifier` | B7 (fix pass) | Training-time options: standardise the input with train-split statistics, an input LayerNorm, or Kaiming init. Saved in the checkpoint. Exist to be measured (`logs/fix-pass/b7_variants.py`); the shipped model uses neither. Branch `fix-pass`. | `train.py --input-norm / --init` (checkpoint fields) | `none` / `default` | NO |
| Encoder device placement | `src/classifier/classifier.py:135` | C16 | The encoder runs on the GPU, the ~25k-param head on CPU; one 1024-float copy per classification bridges them. GPU encode measured 21 ms vs 321 ms on CPU. | `embedding_device` | `"auto"` | YES |
| Checkpoint promotion (backup + atomic) | `src/classifier/promotion.py:56` | B1/B4 | Copies the outgoing checkpoint to a timestamped backup, then atomically replaces the live path. One implementation, two callers (fine-tune and the full retrain pipeline). | `classifier_model_path` | — | YES (when a promotion runs) |
| Unattended fine-tune gate | (setting) `src/api/config.py:84` | D6/H5 | The classifier is never retrained unattended: enough curated labels + a session end produces a **review-queue proposal**, not a promotion. | `auto_finetune`, `finetune_min_curated`, `finetune_val_fraction` | **`False`**, `20`, `0.2` | **NO** |
| Embedding cache for training | `src/classifier/dataset.py:123` | Z1-prep | Caches encoded rows next to the JSONL, keyed by row count + template version, so sweeps do not re-encode 25k rows. | — | `cache=True` | YES (pipeline only) |
| OOM-backoff encoding | `src/classifier/dataset.py:48` | B1 | Halves the batch size on CUDA OOM rather than capping sequence length — capping would truncate in training where inference does not. | — | batch `128` | YES (pipeline only) |
| Capped positive weights | `src/classifier/model.py:254` | B1 | Rare labels are heard without shouting: `neg/pos` ratios capped, because uncapped a 1%-prevalence label makes "say yes" the cheapest policy. | — | cap `3.0` | YES (training only) |
| Background NER tier | `src/retrieval/ner_utils.py::_extract_background`, `::_background_model_windows` | A9b | `tier="background"` uses NuNER Zero for post-flight consumers, including Codex grounding by default. The configured 250-whitespace-word coarse chunks are further split by the loaded model's own word splitter and limit with overlap; unavailable bounds warn and fall back to micro-NER. Empty model name also falls back. | `background_ner_model`, `background_ner_device`, `background_ner_threshold`, `background_ner_chunk_words` | `numind/NuNER_Zero`, `"auto"`, `0.5`, `250` | YES (background callers only — never the request path) |

---

### 14. Model registry — `src/model_registry/`

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Registry file | `src/model_registry/registry.py:26`, `:65` | G31 | `models/model_registry.json`, anchored to the install rather than the cwd — read from the wrong directory it silently returned an empty registry and handed a whole eval run the wrong model. | — | — | YES |
| Ollama discovery | `src/model_registry/registry.py:257` | — | Enumerates locally installed Ollama models and adds unseen ones with priority 5 and an 8192 context window. | `ollama_base_url` | `http://localhost:11434` | YES (on refresh) |
| Hugging Face auto-tagging | `src/model_registry/registry.py:135` | — | Maps HF model-card tags onto ICE topic/intent labels. An HF-tagged model is auto-confirmed. | — | — | YES |
| Background-model auto-tagging | `src/model_registry/registry.py:176` | G29 | If HF has nothing, asks the background LLM to tag the model against the label list, with a JSON schema constraint. Failure now logs `model_autotag_failed` (it had silently 404'd forever in the shipped config). Timeout `bg_timeout(150)` since G12 (was a fixed 15 s). | `background_model_mode`, `background_model_name` | `"shared"`, `"gemma4:e4b"` | YES (fallback path) |
| Best-model selection | `src/model_registry/registry.py:295` | — | Scores confirmed models by topic overlap + intent overlap + priority. Falls back to the first confirmed model, then the configured default. | `default_fallback_model` | `qwen2.5:7b` | YES (only reachable via `model: "ice-proxy"`) |
| Confirmed-only gate | `src/model_registry/registry.py:303` | — | An unconfirmed model is never routed to. A user must confirm it via `PUT /user-control/model-registry/{name}`. | — | — | YES |
| Context-window lookup | `src/model_registry/registry.py:320` | C16 | Provides the model's declared window to the budget derivation. Returns None for an unknown model, which falls to `context_budget_fallback`. | `context_budget_fallback` | `23000` | YES |
| Runtime window probe | `src/model_registry/runtime_probe.py:44` | C16 | Reads the live runner's allocated window (`/api/ps`) and the GGUF architectural max (`/api/show`), cached per model. | `runtime_probe_timeout`, `runtime_probe_cache_ttl_seconds` | `2.0`, `300` | YES |
| Over-window warning | `src/model_registry/runtime_probe.py:112` | C16 | Warns when the derived budget exceeds **any** visible ceiling, not just the live runner's — tinyllama registers 8192 against a 2048 GGUF ceiling. | — | — | YES |

---

### 15. Ablation harness — `src/retrieval/configurable_orchestrator.py`

Not on the live request path (`main.py:594` constructs `HybridRetrievalOrchestrator` directly). Listed because the final experiment will reach for it.

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Per-leg ablation flags | `src/retrieval/configurable_orchestrator.py` | G19/G36 | Z2 S9's ablation switches use these (2026-10-19; `bm25` now listed in `SUPPORTED_FLAGS`, which it was read without). Toggles `vector`, `bm25`, `rrf`, `cluster_restrict`, `session_diversify`, `codex`, `mera`, `fuzzy_match`, `procedural`, `batch_summary`, `dynamic_budget`, `keyword_boost`, `recency_boost`, `timescope`, `cold`. Every flag defaults ON; cold availability is independent of date parsing. | — | all ON | N-A (experiment only) |
| Real recency-boost override | `src/retrieval/configurable_orchestrator.py:146` | G19 | Saves and zeroes the settings values around the call. The old version rebound a *module-local copy* while scoring read the parent's — so `recency_boost: False` did nothing, for as long as the flag existed, making Exp 3's `add_keyword_boost` and `full_ice` arms the same configuration. | `retrieval_bonus_recent_top_10pct`, `..._top_30pct` | `1.0`, `0.5` | N-A |
| Simple merge (no RRF) | `src/retrieval/configurable_orchestrator.py:109` | — | Concatenates legs and sorts by raw score, for the `rrf: False` arm. | — | — | N-A |
| Fixed-budget arm | `src/retrieval/configurable_orchestrator.py:162` | — | `dynamic_budget: False` pins retrieval to 8000 tokens and the recent window to 4000. | — | hardcoded | N-A |
| Timescope ablation seam | `src/retrieval/configurable_orchestrator.py:45` | T2/T3 | `timescope: False` forces every query to CURRENT in the parent, collapsing all temporal branches without touching the legs. | — | — | N-A |

---

## DEAD OR INERT

Ordered by how likely each is to be assumed working.

1. **RESOLVED v3 2026-09-19: optional prompt blocks were buried in the essential system block.**
   Structured assembly now reports all six evictable blocks independently. The
   bounded reassembly consumer removes static context before evidence, preserves
   separately fetched project constraints, and refuses known required overflow.
   Regression checks exercise the actual assembler, SQL bookmark reader and chat
   route; historical claims that this already worked were incorrect.

2. **Per-leg attribution (`ContextFragment.leg`) never reaches any output on the default config.**
   `leg` is stamped in `_apply_rrf` (`orchestrator.py:2400`) and read in exactly one place — `_apply_coverage`'s audit record (`:2522`–`:2523`) — which only runs when `retrieval_coverage_enabled` is True, and it is `False`. Everything user-visible keys on `source_type` instead: the `retrieval` SSE event (`main.py:757`), `_log_leg_budget_share` (`:2646`), and the budget's round-robin lanes (`:2600`). C16 added this field precisely because "no experiment ICE has run could say whether BM25, vector search or chunk retrieval did the episodic work" — on the default config, that is still true.

3. **RESOLVED v3 2026-10-10: `retrieval_leg_guarantee_enabled` had no reader.**
   Opposing100-token calls formerly selected the same two families. The flag now
   selects the complete fallback diversity strategy or global fused-score fill;
   guarding Phase1 alone would still leave the equivalent first fair round.
   Successful reranking is unchanged and source/cap guards remain shared. Actual
   main/wide caller controls establish a decision effect and effective mode
   receipt; this does not retire default-on diversity or prove answer benefit.

4. **RESOLVED v3 2026-09-24: `settings.ollama_num_ctx_mode` is read by the native foreground transport.**
   `fit` asks for the guarded prompt plus answer reserve; `max` asks for the capped serving window. A two-sided request-body control checks both and verifies that external compatible requests receive no Ollama `options`.

5. **RESOLVED v3 2026-09-27: `release_background_ner()` runs on idle empty drain.**
   `MaintenanceRuntime._release_bg_model_once()` invokes the existing cache release, sharing a lock with actual NuNER loading/inference. Cache and load-attempt state reset so the next job can reload. A real factory+NuNER→pump control confirms release; this does not unload the shared embedding encoder or establish a whole-stack GPU budget.

6. **`ClassificationResult.p_complex` is computed and read by nothing.**
   Set at `schema.py:326`. `grep -rn p_complex src/` finds only the assignment and docstrings. The field's own comment says "B3 consumes it; nothing routes on it yet" — confirmed.

7. **`ClassificationResult.p_rts` has no live consumer either.**
   Set at `schema.py:315`/`:323`. Its only indirect path is `context_reliance == "Real_Time_Search"`, checked at `orchestrator.py:468` — but both callers overwrite the label to `Long_Term_Memory` *before* calling `retrieve()` (`main.py:587`, `retrieval_svc.py:108`), so that branch and the `Zero_Shot` branch at `:466` are unreachable from every production path. The code comment at `:456` already says they are "purely a defensive guard".

8. **`ctx_confidence` is telemetry only.**
   Computed at `schema.py:317`/`:323`, and the only reader outside the classifier is the log breakdown (`memory_decision.py:254`). The low-confidence bump uses `result.max_confidence` (`:202`), not this. So the head-margin signal does not participate in any decision.

9. **The temporal arm of the B2 decision is measured inert.**
   `memory_decision.py:237`–`240` adds `ltm_bump_timescope` (3.0). The comment at `:217`–`:236` records the E12 measurement: over 9,441 held-out rows, disabling the whole arm moves **one** decision, because Temporal_Recall rows carry mean `p_ltm` 0.931 and 98.3% already retrieve. This is a subset signal added to its own superset's decision. Sweeping `temporal_label_threshold` (`0.85`) here will not move anything; the earned consumers (T5) are unwired.

10. **RESOLVED v3 2026-09-23: B2's recent-fraction ladder ignored settings.**
    `src/memory/recent_window.py` now owns the base fraction and overhead calculation. B2, the C4 summary-creation job and retrieval all use it; retrieval alone adds density/label modifiers after the base. Focused two-direction and ladder-edge checks move both B2's input and retrieval's budget. This is wiring validation, not evidence of better answer quality.

11. **`find_best_model(required_tokens=…)` is never exercised.**
    `registry.py:295` filters out models whose context window is too small — but the only caller (`main.py:518`) never passes the argument, so `required_tokens` is always 0 and the filter never applies.

12. **`ConfigurableOrchestrator` is unreachable from the request path.**
    `main.py:594` and `retrieval_svc.py:147` both construct `HybridRetrievalOrchestrator`. The subclass exists for `experiments/flaw_ablation/*` and two smoke tests only.

13. **`schema.empty_probs()` and `_LABEL_ONLY_PRIORS` have no producer.**
    `schema.py:131`, `:278`. DI3 was the only thing that emitted a probability-free result, and it was deleted in D8. Both survive as guards for hand-built `ClassificationResult` objects (tests, scratch scripts) — correct to keep, but nothing in `src/` reaches them.

14. **`_codex_enumeration`'s relation channel is doubly gated.**
    `codex_relation_detection_enabled` (default `True`) now governs only `_detect_relations` (`orchestrator.py:1215`), whose only caller is the enumeration path (`:1701`), which itself first requires a literal `_ENUM_CUES` substring ("list", "all", "who are", …) at `:1595`. Its scope shrank on 2026-08-11 and the comment at `config.py:681`–`686` says so; worth knowing before treating it as a general codex ablation seam.

15. **`LegacyICEClassifierV1` and `load_v1_schema` are live only for rollback/gate.**
    `model.py:136`, `schema.py:241`. Not dead — `_by_width()` (`schema.py:246`) and the D5 non-regression gate need them — but no production request loads them while `classifier_model_path` points at the v2 checkpoint.

---

## SURPRISES

1. **Mini-MoE routing is off unless the client asks for it by name.**
   `main.py:512` gates the entire registry-based model selection (and therefore session stickiness, and therefore the whole `find_best_model` scoring path) on `body["model"] == "ice-proxy"`. Any other model string is forwarded verbatim to Ollama. An experiment harness that sends a real model name gets *no* routing at all — while still getting the full retrieval and assembly path. This is easy to configure wrongly by accident and produces a plausible-looking run.

2. **Two of C16's three "is this enough" arms are off by default, and they are the only arms that can inject nothing.**
   `retrieval_coverage_enabled = False` and `retrieval_set_floor_enabled = False`. On the default config there is no mechanism anywhere in retrieval that says "there is nothing worth injecting" — the budget always fills to its cap with the best of whatever came back. The `coverage.py` module docstring is explicit that coverage measures direction and never quality, and that the set floor is the only quality gate; both are inert today.

3. **RESOLVED for local foreground Ollama, v3 2026-09-24: `ollama_send_num_ctx = True` by default.**
   Native `/api/chat` now receives the requested window and emits a warning if it is disabled or clamped. Externally configured OpenAI-compatible providers have their own context policy; the explicit request is not a universal guarantee against a model's architectural ceiling. A real native completion and request-body controls checked the local path.

4. **RESOLVED v3 2026-09-23: vector anchor matching lacked project visibility.**
   The vector matcher now applies `*self._entity_source_filters()` inside its ranked SQL query, like exact/payload matching. Before repair, a disposable two-project control returned a hidden derived row for an unscoped query; after repair, it selects the visible conversation row and each project's own nearest row. Standard derived writers currently store NULL embeddings, so this qualified a latent/imported-vector path, not a measured leak from the working store.

5. **Retrieval calls no LLM at all — and that is now enforced by deletion, not by policy.**
   `_hyde_rewrite` and the per-orchestrator background client were both removed (`orchestrator.py:134`, `:758`). Query expansion is grounded in the graph (`_expansion_terms`, `:1650`). This matters for the experiment: the pre-flight path's only model forward passes are one classifier encode, one prompt encode, and the micro-NER — there is no generation-side variance in retrieval.

6. **Cold storage and cold resurrection are far more complete than "archived" suggests.**
   The cold leg ranks archived rows by meaning when a query vector is supplied; ordinary and undated evolution recall now compete under the same five-parent cap. Only explicit source-clock windows permit empty-term date browsing. A selected hit can restore the complete original at its original timestamp on 0.12 probation. Production exposure waits for final prompt assembly; candidate-only, evicted and write-off diagnostic reads cannot restore it. Old dated-only measurements do not describe this v3 revision.

7. **`_strengthen_retrieved` is a write on every retrieving turn, and the reproducibility cost is measured.**
   `retrieval_strengthen_writes` is `True` in production; `config.py:549`–`559` records 26/40 identical result sets with it on against 40/40 with it off. Any A/B comparison that leaves it on is competing against its own drift.

8. **`config.py` is not purely a settings file — it carries measurements.**
   Several defaults are annotated with the run that set them (`codex_relation_canonical_threshold` calibrated on 30 pairs, `token_count_safety_margin` from a live tinyllama reconciliation); others remain unmeasured (`codex_max_fanout = 12`, `codex_relation_fit_weight = 0.25`). The historical `procedural_similarity_threshold = 0.85` is inert in the current v3 writer, so it is excluded from tuning rather than treated as an active uncalibrated knob. Any headline number quoting active unmeasured values should carry that flag.

9. **`probe_api_key` / `probe_api_base_url` / `probe_model` are runtime settings for a tooling-only path.**
   `config.py:522`–`532`. They exist in the production `Settings` class solely because pydantic forbids extra keys and bare `.env` lines took the whole application down. `probe_api_key` is a credential living in the same object the proxy loads — never log a settings dump.

10. **The RAG leg is gone, not disabled.**
    `orchestrator.py:2098`–`2105`. Documents now enter as their own conversations and are retrieved by the ordinary episodic/codex/cluster legs. `ConfigurableOrchestrator` no longer has a `rag` flag, so "ablate documents" now means ablating vector+bm25+codex — there is nothing separate left to switch off. Any experiment design carried over from Exp 1/2 that names a RAG arm is describing a system that no longer exists.

11. **Retrieval deliberately leaves budget unspent.**
    `orchestrator.py:398`: "NO reallocation — leftover stays unused. This is what makes ICE token-efficient compared to the vector baseline." A token-efficiency claim therefore depends on the growth-cap ladder, and `config.py:618`–`623` records that `dynamic_budget` scored **worst** in the flaw ablation (−0.11 while adding tokens and doubling fragment count). The ladders are now data (`context_growth_cap_ladder` etc.) and unswept.

12. **Eight legs, five `source_type`s, and the budget's fairness lanes key on `source_type`.**
    `orchestrator.py:2600`. bm25, vector, chunks, cold and the wide net all report `"episodic"`, so they share one round-robin lane while codex, procedural, batch_summary and timeline each get their own. The RRF weights, by contrast, key on the leg name (`_apply_rrf:2386`) — so `cold` and `batch_summary` carry distinct fusion weights but no distinct budget share. This asymmetry is documented as intentional (`ContextFragment.leg` comment, `:61`–`:66`) and is easy to misread as a bug.

---

## Storage and background jobs — memory, workers

Scope: every file in `src/memory/` and `src/workers/`. Read from source on 2026-08-15; live-DB queries used where a claim about behaviour needed one (marked **[queried]**).

---

### 0. The job table itself — `src/workers/runtime.py` `JOBS` (C7)

Every entry, with its cadence from `settings.maintenance_intervals`. **A job with no interval is event-only and NEVER runs on a cadence.**

| Job name | Callable | Lane | Where | Interval (`settings.maintenance_intervals`) | Trigger | Cadence-run by default? |
|---|---|---|---|---|---|---|
| `post_flight` | `post_flight:evaluate_turn` | gpu | `src/workers/runtime.py:75` | — (absent) | event: `main.py:331` after a turn is stored | NO (event-only) |
| `facts_extract` | `fact_extractor:extract_facts` | gpu | `src/workers/runtime.py:78` | — | event: `src/services/bookmarks.py` (bookmark / remember note) only; the normal path is a direct call inside post_flight | NO (event-only) |
| `chunk_pending_documents` | `document_chunker:run_pending_documents` | gpu | `src/workers/runtime.py:79` | 7200 s (2 h) | overdue | YES |
| `cluster_assignment` | `clustering:run_cluster_assignment` | gpu | `src/workers/runtime.py:80` | 1800 s (30 min) | overdue + `session_gap` work-unit | YES |
| `cluster_merge` | `clustering:run_cluster_merge` | gpu | `src/workers/runtime.py:81` | 10800 s (3 h) | overdue | YES |
| `decay_episodic` | `decay:apply_decay` | cpu, `pass_cycles` | `src/workers/runtime.py:83` | 5400 s (1.5 h) | overdue | YES |
| `decay_codex` | `codex_decay:decay_fact_usage` | cpu, `pass_cycles` | `src/workers/runtime.py` | 5400 s | overdue | YES |
| `decay_procedural` | `procedural_decay:decay_procedural_patterns` | cpu, `pass_cycles` | `src/workers/runtime.py:85` | 5400 s | overdue | YES |
| `reflection` | `reflection:run_reflection` | gpu | `src/workers/runtime.py:86` | 7200 s | overdue + session-end burst | YES |
| `batch_summarize` | `batch_summarizer:batch_summarize` | gpu | `src/workers/runtime.py:87` | 7200 s | overdue + session-end burst | NO — `batch_summaries_enabled=False` since the Z3 freeze: never queued (`runtime.job_switched_off`), the job refuses |
| `conversation_summary` | `conversation_summary:run_conversation_summaries` | gpu, needs_db | `src/workers/runtime.py:90` | 7200 s | overdue + session-end burst | NO — `conversation_notes_enabled=False` since the Z3 freeze: never queued, the job refuses |
| `maintenance_agent` | `maintenance_agent:run_maintenance_agent` | gpu, needs_db | `src/workers/runtime.py:93` | 43200 s (12 h) | overdue + session-end burst | YES |
| `fine_tune` | `fine_tune:fine_tune_classifier` | gpu | `src/workers/runtime.py:94` | — (deliberately absent) | session-end burst **only if** `auto_finetune` | **NO** |
| `project_reconcile` | `src.coding.reconciler:reconcile_project` | cpu, needs_db | `src/workers/runtime.py:99` | — | event: `commit` work-unit handler (`src/api/core.py:95`) | NO (event-only) |
| `project_poll` | `src.coding.reconciler:poll_projects` | cpu, needs_db | `src/workers/runtime.py:100` | 600 s (10 min) | overdue | YES |
| `decision_extract` | `decision_extractor:run_decision_extraction` | gpu, needs_db | `src/workers/runtime.py:101` | — | event: `src/coding/reconciler.py:196`; also a direct call in post_flight for project-attached turns | NO (event-only) |
| `import_replay` | `src.ingestion.importer:run_import_replay` | gpu, needs_db | `src/workers/runtime.py:107` | — | event, self-re-enqueueing slices (`src/services/ingestion.py:114`) | NO (event-only) |
| `ingest_document` | `src.services.documents:run_document_ingest` | gpu, needs_db | `src/workers/runtime.py:111` | — | event: upload (`src/services/documents.py:184`) | NO (event-only) |
| `ingest_folder` | `src.ingestion.documents.watch_folder:run_watch_folder` | cpu, needs_db | `src/workers/runtime.py:114` | 900 s (15 min) | overdue | YES |

---

### 1. Maintenance runtime — scheduling, gating, leases (C7 / D1–D10, G4, G24)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| In-process maintenance runtime (replaces Celery+Redis) | `src/workers/runtime.py:188` | C7 | One asyncio tick task inside the proxy owns all background work. No separate worker process. | — | — | YES |
| Two lane semaphores | `src/workers/runtime.py:206` | C7 | Registered GPU jobs run one at a time, CPU jobs two at a time. Clustering and long-turn chunk catch-up now use the GPU lane. This is maintenance scheduling, not global GPU ownership across requests. | — (hardcoded 1 / 2) | 1 / 2 | YES |
| ~60 s jittered tick | `src/workers/runtime.py:162`, `:391` | C7 | The scheduler wakes every 60 s + 0–15 s of jitter to check what is overdue. | — (hardcoded) | 60 / 15 | YES |
| GPU readiness after lane wait | `src/workers/runtime.py::_run_job` | C7 / G4 | Recheck idle/generation readiness after acquiring the GPU lane. A returning user defers the waiting job with its original arguments and retry count, before claiming or stamping a run. | `user_active_threshold_seconds`, `idle_burst_seconds` | 90, 120 | YES |
| Idle gate for overdue dispatch | `src/workers/runtime.py:302` | C7 D7 | Periodic jobs only start when no generation is in flight and the user has been quiet. | `settings.user_active_threshold_seconds` | 90 | YES |
| Idle-burst gate for queued gpu events | `src/workers/runtime.py:324` | C7 D7 | A queued post-flight waits for this much quiet before it starts; cpu-lane events go immediately. | `settings.idle_burst_seconds` | 120 | YES |
| Mid-flight yield (a running job stands down) | `src/workers/runtime.py:308`, `:762` | G4(a) | If the user comes back while a job is running, the job abandons at its next chunk/turn boundary and is requeued — no retry burned, ledger row marked `yielded`. | `settings.job_yield_grace_seconds` | 10 | YES |
| **A job's model call steps aside for an answer** (`ice-server`) | `src/workers/bg_client_factory.py::_OwnedCompletions`, `bg_native_transport.py::_send`, `runtime.py::let_answers_finish` | G24 | Cut the moment a message arrives, made again a second after the last answer; the job keeps its work. Not for work that waited too long. | — | — | YES |
| **Answering model loaded ahead** (`ice-server`) | `src/api/foreground_transport.py::load_ahead` | G24 | While the memories are looked up, when another model has its place. | — | — | YES |
| **Thinking shown, or left out** (`ice-server`) | `foreground_transport.py` | F5 / G24 | `reasoning_content` in the stream; never stored. | `answer_thinking`, `think` in a request | True | YES |
| **Topics across chats** (`ice-server`) | `src/workers/topics.py`, `src/services/topics.py`, `/topics` | R3 1.10 | The background model writes a line per subject of a chat; lines alike in meaning are one topic. The person's corrections hold. | `topics_alike`, `topics_run_seconds`, interval `topics` | 0.62, 180 s, 1800 s | YES (made); used in a search only when chosen |
| **Several topics chosen for a chat or a message** (`ice-server`) | `src/services/scoping.py::_chosen_scope`, `topics` in a request | R3 1.10 / C6 | What is in any of them, and the chat itself. | — | none chosen | no: the person chooses |
| **Coding agents at `/mcp`** (`ice-server`) | `src/mcp/agents.py`, `ice connect`, `src/mcp/skill/ice/SKILL.md` | R3 2.1 | Six tools for every day on the running server; all ten at `/mcp/all`. The agent asks, ICE adds nothing by itself. | `agent_memory_tokens` | 4,000 | YES (the address); an agent has it after `ice connect` |
| **Code map in nine languages** (`ice-server`) | `src/coding/languages.py`, `src/coding/code_graph.py` | R3 2.4 / E1b | Python by `ast`; TypeScript, JavaScript, Go, Rust, Java, C, C++, C# by tree-sitter. Files as git lists them. | `code_graph_max_files`; per project `ignore` | 20,000 | YES, for a project with a folder |
| **A project's own documents** (`ice-server`) | `src/coding/project_documents.py`, `_documents_leg` in `orchestrator.py` | R3 2.5 / E10 | README, `docs/`, rules files as passages with file and line; searched only inside the project; read again when they change; no summaries, no facts. | `project_documents_enabled`, `project_passage_tokens`, `project_documents_candidates` | True, 350, 20 | YES, for a project with a folder |
| **What is settled in a project** (`ice-server`) | `src/workers/decision_extractor.py`, `projects.settled` | R3 2.3 / E8 | One model call per exchange and commit message, no fixed phrases; a contradicting rule replaces the older one, with undo; goes with every message in the project under the person's own words. | `project_rules_tokens`, `decision_conflict_threshold` | 800, 0.6 | YES, in a project |
| **Agent sessions by hooks** (`ice-server`) | `ice hook`, `POST /agents/event`, `src/mcp/skill/ice-pi.js` | R3 2.3 | The person's message and the final answer of Claude Code, Codex and Pi are kept as a chat of the project. | — | — | after `ice connect`; Codex asks once |
| **`ice code add`** (`ice-server`) | `ice`, `compose.override.yml` | R3 2.4 | Lends an ICE in Docker a folder of code, read-only, and makes it a project. | — | no folder | no: the person adds one |
| Yield call sites | `batch_summarizer.py`, `conversation_summary.py` | G4(a) | The places a long job can cheaply abandon: per conversation summarised, per source group folded. The v4 claim pass (summaries + facts) has NO yield point — decided 2026-10-17: no yield point — abandoning mid-pass discards every piece already written (the whole post-flight reruns), and documents arrive one section per call; revisit only if Z2 timing shows the chat waiting on background work. | — | — | YES |
| GPU-utilisation gate (nvidia-smi) | `src/workers/gpu_check.py:27` | C7 D7 / G4 | Dedicated mode only: refuse to start bg work while the card is above the threshold. **Always returns False in shared mode.** | `settings.gpu_util_threshold`, `gpu_check_cache_seconds`, `background_model_mode` | 70, 10.0, `"shared"` | NO (inert in the default shared mode) |
| Event queue with single-flight dedupe | `src/workers/runtime.py:339` | C7 D4 | Identical (job, kwargs) already queued/running is dropped rather than double-run. | — | — | YES |
| Queue-depth warning | `src/workers/runtime.py:356` | C7 §4 | Logs a WARNING when more than 20 events are backed up. | — (hardcoded `QUEUE_DEPTH_WARN`) | 20 | YES |
| Exponential retry with backoff | `src/workers/runtime.py:519` | C7 | A failed job retries at 30 s / 120 s / 480 s, then logs `maintenance_job_failed`. | — (hardcoded `RETRY_DELAYS`) | (30,120,480) | YES |
| Ledger (`maintenance_ledger`) schedule state | `src/workers/runtime.py:662`, `models.py:484` | C7 D3 | Per-job last_started/last_finished/status/error/runs, surviving restarts; feeds overdue catch-up. | — | — | YES |
| Optimistic ledger claim (lease = 2× interval) | `src/workers/runtime.py:687` | C7 D3 | Stops a second app instance double-running periodic jobs (double decay destroys memory). Event runs stamp unconditionally. | — | — | YES |
| Overdue computation, incl. crashed-run grace | `src/workers/runtime.py:167` | C7 | Never-run ⇒ due now; started-but-unfinished ⇒ due after 2× interval. | — | — | YES |
| Closed-form decay catch-up | `src/workers/runtime.py:153`, `:488` | C7 D5 | After downtime, decay applies `rate ** cycles` in one UPDATE instead of N runs; cycles clamped. | `settings.runtime_cycles_cap` | 96 | YES |
| Runtime lease / STANDBY mode | `src/workers/runtime.py:130`, `:630`, `:646` | E7 D6 | A second core process (app + `ice-mcp`) starts in standby: its own event jobs run, but periodic dispatch, the burst and lease stamping stay with the owner. Promotes itself when the lease goes stale. | `settings.runtime_lease_ttl_seconds` | 180.0 | YES |
| Session-gap work unit → cluster this sitting now | `src/workers/runtime.py:372`; fired at `src/api/main.py:342` | C7 / C6 | A >30-min silence opens a new sitting; the runtime immediately freshens that conversation's clusters and forces an overdue pass. | `settings.session_gap_minutes` | 30 | YES |
| Commit work unit (coding) | registered `src/api/core.py:95`; fired `src/services/projects.py:205` | E3 | A git commit triggers `project_reconcile`. | — | — | YES (when a project is registered) |
| `task_done` work unit | `src/workers/runtime.py:225` (comment) | E4 | Reserved name; no handler registered anywhere. | — | — | **NO — unregistered** |
| Session-end burst (the quartet) | `src/workers/runtime.py:563` | D6/D8 + C4 | When a sitting has been over for `session_gap_minutes`, run reflection + batch_summarize + maintenance_agent + conversation_summary once for that sitting. Since the Z3 freeze two of the four are switched off (batch_summarize, conversation_summary): the burst queues only reflection and maintenance_agent. | `settings.session_gap_minutes` | 30 | YES |
| Consent-gated fine-tune proposal | `src/workers/runtime.py:595` | D6/H5 | Enough curated labels + session end ⇒ either run the fine-tune (if `auto_finetune`) or leave ONE pending `finetune_proposal` in the review queue. | `settings.auto_finetune` / `settings.finetune_min_curated` | **False** / 20 | **NO** (proposal only) |
| Destructive-op guard (`generation_in_flight`) | `src/workers/runtime.py:290` | C10 | Conversation deletion refuses to run while a chat stream is live (post-flight would FK-fail into a deleted conversation). | — | — | YES |

---

### 2. Post-flight — density, representation, and the chained pipelines

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Post-flight turn evaluation | `src/workers/post_flight.py:136` | C1 / C7 | On every stored turn: measure density, decide raw vs summary, then run derivatives. Facts and procedural stages make independent progress; either failure propagates for bounded runtime retry. | — | — | YES |
| Key-term extraction (MUST-PRESERVE vocabulary) | `src/workers/turn_density.py:72` | C1 / A9b | Named entities (background NER), figures and identifiers guide retention of terms the source supports; omission is permitted to avoid fabrication. | `settings.turn_max_must_terms` | 25 | YES |
| Entropy score (facts-per-token) | `src/workers/turn_density.py:108` | C1 | Blends entity density, figure density, code presence and lexical diversity into 0–1, stored on the turn. | — | — | YES |
| Codex facts eligibility (CODEX_V4) | `src/workers/post_flight.py::evaluate_turn`, `fact_extractor.py::extract_facts` | G57 / CODEX_V4 D3 | Every non-private turn reaches the facts stage, short corrections and documents included (they get their own claim pass). A turn with no text at all (empty prompt and reply) writes no facts, makes no model call, commits its idempotency key and logs `facts_skipped_empty_turn` every time (2026-11-21; `summary_support.source_windows(allow_empty=True)`). | — | all non-private turns | YES |
| Claim-pass completion contract | `summary_support.generate_claims`, `completion_text.complete_text` | G61 / CODEX_V4 | Each piece must complete (finish_reason stop) or it fails alone; other pieces stand. A piece cut by the cap is a failure, never a short answer. | — | strict complete output | YES |
| Original quote alignment | `src/memory/source.py::original_source_quote` (moved from the deleted `extraction_result.py`) | G61 | Unique literal/whitespace/case-equivalent spans resolve to original source bytes; the read-side source checks use it. | — | — | YES |
| Local call duration telemetry (v3) | `bg_client_factory.py::_OwnedCompletions`, `::native_call_timings`; `api/source_need.py`, `api/source_proof.py` | G4/Z1 | Shared background calls log wall time and failures; native source calls retain finite provider load/prompt/evaluation/total times and a nonnegative unattributed residual only when all durations are consistent; missing/inconsistent metadata stays unknown. Source judges keep their owned model until idle drain; manual seed exit performs guarded owned-model cleanup. | Existing owned-model policy | `keep_alive=-1`, `bg_release_after_drain=True` | YES |
| Representation decision matrix | `src/workers/turn_density.py:130` | C1 / ML4 | Documents and short turns skip the summary LLM call entirely; code and creative turns keep raw as the hint but store a summary; long turns let measured coverage decide. | `settings.turn_raw_keep_max_words` | 350 | YES |
| Grounded summarisation + one retry | `src/workers/post_flight.py::generate_summary`, `turn_density.py::retry_on_coverage_miss` | C1 / C3 / G29 | Source-window assertions carry citations; supported key terms guide one optional coverage retry. A better complete retry wins. Typed incomplete retry warns with native metadata and traceback without frame locals, preserving the exact first candidate/citations/abstract for existing verification. First-call failure and unrelated failures keep their prior behavior. | `turn_summary_max_tokens`, `turn_summary_coverage_threshold` | `900`, `0.7` | YES; no added call/model |
| Coverage prerequisite | `src/memory/representation.py::choose_representation` | C1/G75 | Finite term retention is necessary for summary use, alongside independent current source support and matched-query-term preservation. Coverage alone cannot establish faithfulness. | `turn_summary_coverage_threshold` | `0.7` | YES |
| Independent abstract (hierarchy level 3) | `src/workers/post_flight.py`, `src/memory/representation.py` | C3/G75 | Generated beside the summary with its own cited assertions and independent current source/NLI support. Read-side budget use also preserves matched query terms. Summary coverage cannot qualify it; a supported abstract can survive an ineligible summary. | Existing source-support policy | independent current verdict | YES |
| Document-section handling | `src/workers/post_flight.py::evaluate_turn` | C12 | Document sections retain lossless representation eligibility and use a document-specific summary prompt. Graph extraction no longer depends on density. | — | — | YES |
| Incognito skip of derivative pipelines | `src/workers/post_flight.py:267` | G16 | A private turn keeps its own summary/lossless evaluation but never feeds codex, procedural, clustering, batch summary or reflection. | — (per-conversation `memory_scope_type='none'`) | — | YES |
| Long-turn chunking trigger | `src/workers/post_flight.py:260` | C2/C3 | A document turn or a turn over the word threshold is chunked for chunk-level retrieval. | `settings.turn_long_turn_chunk_words` | 600 | YES |
| Project-turn decision extraction | `src/workers/post_flight.py:281` | E8 | Project-attached turns also run cue-gated decision extraction inline. | — | — | YES (only for project-attached conversations) |
| Namespaced job idempotency keys | `src/workers/idempotency.py:24` | G29 | One shared `idempotency_keys` table; keys are `sha256("<job>:<batch>")` so one job's marker cannot make another skip work it never did. | — | — | YES |

---

### 3. Codex facts — the write path (CODEX_V4, 2026-10-16)

The v2/v3 edge extractor (NuExtract3 triplets, relation vocabulary and
canonicaliser, grounding confidences, gap ledger, conflict reconciler, payload
regeneration, compaction) was deleted — see [CLEANUP.md](CLEANUP.md) and code at `8079eb2`.

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| One claim pass for summaries and facts | `src/memory/summary_support.py` (v4 method), `src/workers/fact_extractor.py::extract_facts` (:56) | CODEX_V4 D3/D4 | The turn-summary claim pass emits self-contained fact sentences with quote, speaker, modality and the source's own subject/relation/object; a turn with no summary (short turns, documents) gets its own pass (`_claim_record`). Pieces ≤ 4,096 tokens; output cap 2.0 × input (ceiling 8,192), with an elastic floor since 2026-10-18: 3.0 × input from the job floor (900) up to 2,048 — 2 of 476 claim calls on history B were cut, both mid-size. A failed piece is retried once before it is skipped (`summary_piece_retry`, 2026-10-19): of 4 pieces cut in a 30-turn history-C replay, 3 finished far under their cap when replayed. Locked instruction m5, pinned by sha256. | `summary_assertion_method`, `summary_piece_tokens`, `summary_output_ratio`, `summary_output_ceiling`, `summary_output_small_ratio`, `summary_output_small_cap` | `"v4"`, `4096`, `2.0`, `8192`, `3.0`, `2048` | YES |
| Quote + NLI verification | `summary_support.verify_assertions`, `src/memory/support.py` | CODEX_V4 D4 / A1 | A claim is kept only if its quote is in the cited window and DeBERTa entailment ≥ 0.95 on that short window; confidence = entailment. | `source_support_threshold` | `0.95` | YES |
| Post-rules | `src/memory/facts.py::post_rules` (:70) | CODEX_V4 D4 | assistant/document `shared` → `asserted`; subject == object dropped; object cut mid-token / subject-object absent flagged. | — | — | YES |
| Entity resolution | `facts.py::resolve_entity` (:101) | CODEX_V4 D5 / G50 | user/assistant and pronouns by speaker → exact/alias → `merge_key` → new (uuid5 of the canonical name). No trigram tier (a plural and a version suffix score the same). Values > 6 words or > 80 characters stay text. NuNER mentions in the sentence add `mention` links. | `codex_fact_entity_max_words`, `codex_fact_entity_max_chars` | `6`, `80` | YES |
| Same / replaces / both-true reconciliation | `facts.py::candidates`, `::screen`, `::reconcile`; `fact_extractor._ask`, `::_ask_many` | CODEX_V4 D6 | Same speaker only; candidates share a named entity or are among the 8 nearest at cosine ≥ 0.80. The background model answers "same information?" and "can both be true now?". With ≥ 2 candidates one batched call screens them all (Z2 S0, 2026-10-18); only candidates it calls same/replaces are re-asked alone, and that single-pair answer decides; a failed batch asks each candidate alone and warns every time. asked/suggested/hypothetical never replace or get replaced; older never replaces newer; a failed call = both true. Same → +support; replaces → `valid_until` + `superseded_by` (undo: `restore_fact`). Dev gold: single-pair 88/99; batched + confirm 90/99, planted 10/12, false replaces 6 → 1. | `codex_fact_candidate_cosine`, `codex_fact_candidate_k`, `codex_fact_reconcile_model` | `0.80`, `8`, `""` (= background model) | YES |
| Facts stage in post-flight | `src/workers/post_flight.py:365`; JOBS `facts_extract` (`runtime.py:78`) | CODEX_V4 | Runs after density/representation for every non-private turn; own idempotency key `facts:<batch>`; bookmarks enqueue `facts_extract`. Warns `facts_none_written` when a > 50-word turn yields nothing. No user-active yield point inside the claim pass — decided 2026-10-17: no yield point — abandoning mid-pass discards every piece already written (the whole post-flight reruns), and documents arrive one section per call; revisit only if Z2 timing shows the chat waiting on background work. | — | — | YES |
| Deletion / forget over facts | `facts.py::source_plan` (:343), `::apply_source_plan` (:366); `services/conversations.py` | CODEX_V4 D10 / C10 | Deleted turns' sources (their quotes) are removed; a fact left with none is expired and journaled (`source_deleted` / `user_forget`); a corroborated fact keeps going with support recounted. Such facts are never shown again (`has_source`, superseded-only history). | — | — | YES |
| Fact usage decay | `src/workers/codex_decay.py::decay_fact_usage` (:27), job `decay_codex` | CODEX_V4 D7 | Daily fade of prompt-usage; validity and support untouched. | `codex_decay_daily` | `0.99` | YES |
| Entity merge + undo | `src/workers/codex_ops.py::merge_entities` (:37), `::unmerge_entities` (:231) | D5 / CODEX_V4 D12 | Re-points edges and fact links, unions aliases, leaves a husk, journals an `undo` block; the maintenance agent's Tier-2 "same" verdicts apply themselves with an audit row (`_apply_merge_audited`, `maintenance_agent.py:594`). | — | — | YES |
| **Owned model release after idle drain (v3)** | `src/workers/bg_client_factory.py::local_model_call`, `::release_owned_models`, `::release_bg_model`; `src/workers/runtime.py::_release_bg_model_once`; `ner_utils.py::release_background_ner` | G4 / G32(a) | Track model identities actually called by the local shared client, including NuExtract overrides and native source judges. Idle empty drain skips active calls, unloads only owned identities and confirms each absent from `/api/ps`; failed/busy releases remain due. Release guarded NuNER cache too. Dedicated-server calls and unrelated host models are not unload targets. Ordinary background generation uses the compatible SDK; native NuExtract3 and source judges share the same ownership lock. | `bg_release_after_drain`, `bg_release_timeout_seconds` | `True`, `10.0` | YES |
| **Faithfulness-tuned summariser prompt** | `src/workers/post_flight.py` `_summary_llm_call()` | **BG_LAYER_FIXES §1.1** | The must-preserve block and its retry twin ask the model to preserve terms *the turn supports* and omit the rest, instead of ordering every term verbatim. Measured on `gemma4:e4b`, n=70: fabricated **15.7% → 2.9%**, faithful **82.9% → 95.7%**, incomplete unchanged. ⚠ **MODEL-COUPLED** — the identical change on `qwen3:4b-instruct` was a LOSS (54% → 34% faithful). Changing the background model means re-measuring this prompt. ⚠ Expect lower `summary_coverage` (0.784 → 0.640); that is the metric noticing the model stopped padding, not a regression. | *(no setting — prompt text)* | — | YES |
| **Typed rejection of merge candidates** | `src/workers/maintenance_agent.py:275` | **G50** | Every duplicate candidate is typed by `difference_kind()` before queueing. A pair differing by a digit, spelled-out number, gender word, tense word or token permutation is dropped with a journalled `merge_rejected` event and never shown to a model or a human. Measured on the live store: 51 merge / 59 defer / 46 rejected. | — (no flag) | — | **YES — always on** |
| **Token-budgeted summary batching** | `src/workers/batch_summarizer.py:31`, `:49` | — | Batches turns by a TOKEN BUDGET (`ollama_num_ctx_max` − `batch_summary_max_tokens` − prompt overhead, ÷ safety margin ≈ **26,200 content tokens**) instead of a fixed 50 turns. The fixed count sent **37,359 tokens at a 32,768 window** on 2026-08-17 — a hard 400. Always advances ≥1 turn, so an oversized single turn becomes a batch of one (then skipped by the `<5` floor) rather than an infinite loop. | `ollama_num_ctx_max` / `batch_summary_max_tokens` / `token_count_safety_margin` | 32768 / 1200 / 1.20 | **YES — always on** |
| **Per-batch summariser isolation** | `src/workers/batch_summarizer.py:126` | — | One batch's failure is rolled back, logged at **WARNING with its turn and token count, every time**, and the loop continues. Previously a single `try` wrapped the whole pass and re-raised, so the first oversized batch killed two later batches that would have fitted — the arm finished with **0** summaries and 40 `summary_synthesis` probes were unscoreable. The outer `try` still re-raises genuinely fatal errors. | — (no flag) | — | **YES — always on** |
| **Batch-summary output ceiling** | `src/workers/batch_summarizer.py:92` | — | Max generated tokens per original-source batch note. Was hardcoded 500, which truncated 2 of 3 summaries mid-sentence while `bg_model_output_truncated` logged it and nothing acted. | `batch_summary_max_tokens` | **1200** | YES |
| **CoE gateway credentials** | `src/api/config.py:557` | — | Endpoint/key/model for the TCET campus Qwen3.6-35B-A3B gateway. Declared so `.env` validates; **no code path reads them yet** — reserved for model-judgement calls that would otherwise need a local model spun up. See [MODELS.md](MODELS.md) §3. | `coe_api_key` / `coe_api_base_url` / `coe_model` | `""` / `""` / `qwen3.6` | **NO — declared, unused** |
| Verified conversation-order receipts | `ingestion/importer.py::_store_turn`, `memory/source_order.py`, `time_format.py::source_stamp` | G60 | Explicit optional hash-bound canonical sequence/position persists beside raw source boundaries and is rendered on episodic, recent, bookmark, chunk and Codex source readers. The reseed supplies verified ordered input; generic unknown-order import does not infer order from arrival. Cold copies retain JSON. | Supplied `source_sequence` | None | Only with trusted upstream receipt |
| Bi-temporal mirror listener | `src/memory/models.py:708` | G45 §5 | Any ORM path that sets `valid_until` automatically sets `unlearned_at`, so "when did the fact stop being true" and "when did ICE stop believing it" can never diverge by omission. **Bypassed by bulk `query.update()` / raw SQL.** | — | — | YES |

---

**v3 bounded resource/lifecycle coverage,2026-10-09:** real shared final
preparation/all-ten-synchronous-periodic/cold-read control samples16.44GiB
globalGPU with the current two32k local writers and retrieval components.
All42 original hashes survive; one old source reaches the1944-token prompt
warm and cold. Reflection/assignment/episodic movement occur; absent graph/
procedure candidates and below-window notes leave several branches inert.
This is measured coverage, not a new default or proof of semantic/answer gain.
Worst-case interactive/long-input/async/HTTP/cloud-answer coverage remains
unqualified. [Methods and limits](PROVENANCE.md#2026-10-09--v3-bounded-resource-and-periodic-cold-read-profile).

### 4. Procedural memory

**Switched off at the Z3 freeze (2026-11-05): `procedural_memory_enabled=False` — the extractor is not called and the leg reads nothing; every row below is kept code, deleted only after FINAL.**

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Session-scoped habit extraction | `src/workers/procedural_extractor.py::extract_procedural` | G42 | Reads only writer-attributed user spans from non-private, non-document turns in one conversation's sitting; unknown speaker text abstains. | `settings.procedural_min_session_turns` | 3 | YES |
| Re-extract in steps as a session grows | `src/workers/procedural_extractor.py:117` | G42 | Buckets by `n_turns // step` so a 20-turn session costs 5 model calls, not 20. | `settings.procedural_session_step` | 5 | YES |
| Prompt-block cap, trimmed from the front | `src/workers/procedural_extractor.py:137` | G42 | The most recent behaviour survives the character cap. | `settings.procedural_max_prompt_chars` | 12000 | YES |
| Procedural output completion and negative cache | `procedural_extractor::extract_procedural` | G42/G61 | Complete actual request+reserve checked; only exact complete NONE records negative session-bucket receipt. Malformed/truncated output never stamps or reinforces; new buckets remain eligible. | `procedural_extraction_max_tokens`; existing session step | 512 tokens;5 turns | YES |
| Procedural source-semantic admission | `memory/procedural_support.py`, `procedural_extractor::extract_procedural` | G42 | Existing E4B reviews complete authoritative cited user messages; only positive sources count toward support/activation. At least two distinct supported IDs; topic/quote/hypothetical/opposite sources do not count. Complete negatives cache without a habit; unknown retains diagnostic receipt/retry, original bytes preserved. | fixed safety policy, shared BG pin | input8192 tokens/16384 bytes, context32768, output2048, batches12 | YES (shared mode; dedicated unknown/unqualified) |
| Procedural proof journal and typed rendering | `StoreMeta` procedural_review keys; `_procedural_lookup` | G42/G70 | Proposals are separate diagnostics; admitted observations bind exact source/pattern/model/prompt/policy identities. Revalidated readers label explicit instructions, observed behavior or unverified legacy/stale procedures. Paraphrase source proofs retain their mutual-entailment link; legacy unqualified rows cannot reinforce. | — | — | YES |
| Procedural source/observation clocks | `procedural_support::source_time_context`, `_procedural_lookup` | G49/T3 | Compact eligible source-record ranges and at most two separately identified conversation-order ranges, unknown calendars explicit. ICE observation interval is independently labeled and is not an event date. Warm/cold originals participate; date prefixes count toward the existing budget. | — | — | YES |
| Cross-session reinforcement only | `src/workers/procedural_extractor.py::_source_session_ids` | G42 | Resolves every prior cited batch through warm/cold originals and reinforces only from a new session; same-session/unknown support does not refresh `last_observed` or postpone decay. | — | — | YES |
| Pattern semantic identity | `procedural_extractor::extract_procedural`, `memory/pattern_support.py` | G42 | Same-project cosine shortlist; exact description identity or complete bidirectional pinned NLI support authorizes merge. Opposite/narrower/unknown descriptions remain distinct. Reserved metadata binds candidate hashes, policies and direction verdicts; source habit truth remains separate. | `procedural_match_candidates` | 5, range1–32 | YES |
| Historical cosine merge threshold | `src/api/config.py::Settings` | G42 | Compatibility pin only; cosine cannot approve procedural merges. Excluded from current tuning. | `procedural_similarity_threshold` | 0.85 | NO — INERT |
| Promotion to active | `src/workers/procedural_extractor.py::extract_procedural` | G42/G49 | Three independent source-qualified sessions or at least10 semantically supporting cited turns ⇒ confidence0.8/active. Two true citations plus eight topic mentions remain two sources/inactive. No activation-rule reduction. | `settings.procedural_min_cited_turns` | 10 | YES |
| Project-scoped patterns | `src/workers/procedural_extractor.py::extract_procedural` | E1 D1 | A habit observed in a project-attached conversation is stored and deduplicated only within that project. | — | — | YES |
| Staleness retirement | `procedural_decay::decay_procedural_patterns` | G49 | ICE last-observation age over180 days and fewer than3 reinforcements deactivates, never deletes. One SQL statement returns active population, stale recurrence-protected and actual retired counts; replay preserves the receipt. Source dates do not replace the observation clock. | `settings.procedural_stale_days` / `procedural_min_reinforcement` | 180 / 3 | YES |

---

### 5. Decay, archival and cold storage

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Access-weighted episodic decay | `src/workers/decay.py:97`–`132` | — | Three UPDATE classes: unaccessed, accessed, creative. Turns younger than 7 days are never touched. | `decay_daily_unaccessed` / `_accessed` / `_creative` | 0.95 / 0.98 / 0.99 per day | YES |
| Per-cycle rate DERIVED from the cadence | `src/workers/decay.py:32`, `:56` | G9 | The daily target is the setting; the per-cycle multiplier is computed as `daily ** (1/(86400/cadence))`, so changing the cadence preserves the target. Deliberately not a knob. | (derived from `maintenance_intervals`) | — | YES |
| Creative floor | `src/workers/decay.py:135` | — | Creative turns never decay below this — they are re-read in bursts months apart. | `settings.decay_creative_floor` | 0.3 | YES |
| Bookmark / permanent immunity | `src/workers/decay.py:100` etc. | — | `decay_immune=TRUE` or `is_bookmarked=TRUE` skips all three decay UPDATEs. | — | — | YES |
| Self-expiring import immunity window | `src/workers/decay.py:102`; column `models.py:116` | F10 | `decay_immune_until` protects imported history for a window and needs no sweeper — the filter re-admits the row when the window lapses. | `import_immune_window_days` | 14 | YES |
| Archive at threshold | `src/workers/decay.py:153` | — | Below 0.1 a turn is archived; v3 bounded original-source readers still permit relevant archived/probation rows, with decay-dependent ranking. | `settings.decay_archive_threshold` | 0.1 | YES |
| Warm archived/probation reach | `orchestrator::_timescope_leg_filters`, BM25/vector/chunks/wide-net callers | G30/T3 | Archived/probation originals remain bounded candidates without a date. Removes current-only 0.2 hard floor/archive veto, retains positive-score requirement, decay ranking, query constraints, scopes/privacy and final budget. Graph trust/validity unchanged. | existing candidate/prompt caps | unchanged | YES; broad retention/answer effects unqualified |
| Un-archive on recovery | `src/workers/decay.py:146` | T3 D11 | A row whose score recovered above the archive line comes back — symmetric with archiving, and the automatic probation reversal for resurrected rows. | — | — | YES |
| Archived rows keep decaying | `src/workers/decay.py:86` (comment) | T3 D11 | The three UPDATEs no longer filter `is_archived=FALSE`; before the fix an archived score froze at ~0.1 and cold storage was unreachable. | — | — | YES |
| Move to cold storage | `src/workers/decay.py:163` | T3 D12 | Below 0.05 the row is copied to `cold_storage` (with conversation_id, is_private, batch_id, embedding, source_spans and ts_provenance) and deleted from `episodic_memory`. | `settings.decay_cold_threshold` | 0.05 | YES |
| Codex fact usage aging | `src/workers/codex_decay.py::decay_fact_usage` | CODEX_V4 D7 | Current facts' prompt-usage fades daily; validity, support and confidence are never touched. (Conversation edges, and their retention floor, are gone.) | `codex_decay_daily` | 0.99 | YES |

---

### 6. Clustering (C5 v5)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Exclusive assignment | `src/workers/clustering.py::_run_cluster_assignment` | C5 v5 | A turn joins only its single best-scoring cluster — multi-assignment plus mean centroids was the mega-cluster feedback loop. | `settings.cluster_similarity_threshold` | 0.6 | YES |
| Wait-for-a-friend cluster creation | `src/workers/clustering.py::_run_cluster_assignment` | C5 v5 | An unmatched turn waits; clusters are born only from ≥2 mutually similar waiting turns (union-find), so a new cluster starts with two turns of evidence. | — | — | YES |
| Singleton age-out | `src/workers/clustering.py::_run_cluster_assignment` | C5 v5 | A turn that waits longer than 24 h gets its own cluster — one-off topics are real. | `settings.cluster_singleton_age_hours` | 24.0 | YES |
| Session-affinity bonus | `src/workers/clustering.py::_score_against_cluster` | C6 payoff | Sharing a sitting with a cluster's members adds a bonus. | `settings.cluster_session_affinity_bonus` | 0.10 | YES |
| Cluster bonus raw-similarity floor | `src/workers/clustering.py::_score_against_cluster`, `_pair_score` | A12 | Tag/entity/session bonuses (up to +0.5) count only when raw cosine ≥ the floor; below it they could carry a ~0.1-similar turn over the 0.6 threshold and union-find chained such pairs into one mega-cluster. | `cluster_min_raw_similarity` | `0.55` | YES (since 2026-10-15) |
| Entity-overlap bonus (capped) | `src/workers/clustering.py::_score_against_cluster` | C5 | Shared NER entities bridge low bulk-text cosine between scenes of one story. | `cluster_entity_overlap_bonus_per_shared` / `_cap` | 0.08 / 0.30 | YES |
| Tag-overlap bonus (capped) | `src/workers/clustering.py::_score_against_cluster` | C5 v5 | Capped because within one conversation tags are near-uniform and uncapped this was a constant offset. | `cluster_tag_overlap_bonus` / `_cap` | 0.05 / 0.10 | YES |
| Background-tier NER for cluster entities | `src/workers/clustering.py::_extract_turn_entities` | A9b | Existing background NuNER; full originals use native windows, explicit prefix cap warns. Historical separation is not current entity precision. | `background_ner_model` / `cluster_entity_extraction_max_chars` | `numind/NuNER_Zero` / None (full native windows) | YES |
| NER-grounded cluster naming | `src/workers/clustering.py::_generate_cluster_name` | C5 v5 | Complete attributed original cohort, ten distinct warm/cold members; typed name160/description500 token reserves. Capacity/incomplete/invalid proposals preserve old labels. Topical metadata, not source proof. | — | — | YES |
| Name/description regeneration cadence | `src/workers/clustering.py::_assign_turn_to_cluster` | C5 | Regenerated every 5th member, not on every assignment. | `settings.cluster_name_regen_interval` | 5 | YES |
| Centroid renormalisation | `src/workers/clustering.py::_recompute_centroid_from_members` | C5 (v4 carry) | An average of unit vectors is not unit length; without this, centroid scores deflate as clusters grow. | — | — | YES |
| Deterministic oldest-first queue | `src/workers/clustering.py::_run_cluster_assignment` | C5 v5 | The unassigned query had LIMIT without ORDER BY; oldest-first is also what makes the age-out work. | `settings.cluster_max_turns_per_run` | 25 | YES |
| Singleton re-absorption (repair pass) | `src/workers/clustering.py::_run_cluster_merge` | C5 v5 / G10 | A one-turn cluster whose member scores above the assignment bar against a sibling is folded in and deleted — heals singletons already in the DB. | `cluster_similarity_threshold` | 0.6 | YES |
| Pairwise cluster merge | `src/workers/clustering.py::_run_cluster_merge` | C5 | Two gates: raw cosine floor, then adjusted score with a tight entity-bonus cap. Merging is permanent, hence the higher bar. | `cluster_merge_min_raw_sim` / `cluster_merge_similarity_threshold` / `cluster_merge_entity_bonus_cap` | 0.82 / 0.90 / 0.10 | YES |
| Private-turn exclusion | `src/workers/clustering.py::_run_cluster_assignment` | G16 | Incognito turns are never clustered. | — | — | YES |
| Source-derived cluster cast | `src/workers/clustering.py::_cluster_source_cast` | G74/C5 | Recurring literal NuNER mentions from distinct original sources determine entity bonuses. Generated descriptions have no authority; refresh on membership changes. | — | ten-member cohort | YES |
| Logical warm/cold membership | `src/memory/cluster_labels.py:68`, `:78`, `:83`, `:88`, `:97` | C5/G30 | Known archived memberships contribute to counts, centroid, session sets and source cohort; merges transfer known cold IDs. No invented legacy membership. | — | no count/centroid cap | YES |
| Cluster label generation receipt | `src/workers/clustering.py::run_cluster_assignment` | G74 | Worker reports accepted/incomplete/invalid/error admission attempts; reporter separates legacy and malformed observations. Attempts are not network calls or semantic accuracy. | — | per invocation | YES |

---

### 7. Summarisation layers

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Batch summarisation of old turns (switched off at the Z3 freeze: `batch_summaries_enabled=False`) | `src/workers/batch_summarizer.py::batch_summarize` | G11/G73 | Groups at least5 eligible warm/cold originals by token budget; original attributed notes require NLI support, otherwise complete source survives. Fingerprinted manifests detect edits/deletions; stale caches rebuild from either tier. | — | — | YES |
| Age-OR-decay selection | `src/workers/batch_summarizer.py::_eligible` | G11/G73 | A warm or cold source qualifies at original `decay_score < 0.3` OR age over the cutoff. Legacy cold unknown document status cannot enter a new compressed batch. | `settings.batch_summary_age_days` (and hardcoded 0.3) | 30 | YES |
| Coverage stamp (`batch_summary_id`) | `src/workers/batch_summarizer.py::batch_summarize` | G11/G73 | Stamps exactly the complete warm/cold originals a note covers, including explicit original-only fallbacks, in the same transaction; never a generated prefix. Stale-cache repair clears both tiers before regeneration. | — | — | YES |
| Lossless/document/private exclusions | `src/workers/batch_summarizer.py:51`–`56` | G11/G16 | Lossless turns, documents and incognito turns are never batch-summarised. | — | — | YES |
| Independent conversation source notes | `src/workers/conversation_summary.py::run_conversation_summaries` | C4/G73 | v3 generates only from original attributed groups. New tails append independently; changed sources rebuild. Cached output never enters generation. | — | — | YES |
| Query-selectable conversation notes | `src/workers/conversation_summary.py::_readable_parts`, `src/memory/conversation_notes.py`, `src/api/prompt_assembler.py::conversation_summary_block`, `src/retrieval/orchestrator.py::_batch_summary_lookup` | G73 | Derived part-vector index selects complete query-relevant source notes for the active prompt and cross-conversation retrieval, after source freshness/scope/privacy checks. Unsupported multi-turn generation groups become complete attributed source-turn parts so a short turn can fit; a single oversized turn is omitted from this allowance, not cut. Cross notes credit only their own source batches. Snapshot-valid unindexed roots fall back to the complete aggregate until background backfill. | `conversation_note_prompt_tokens`, `retrieval_conversation_summary_limit` | 650, 2 | YES (indexed rows) |
| Rolling-summary source snapshot | `src/memory/summary_snapshot.py` | C4/G73 | v3 policy3 binds original IDs/fingerprints, independent parts, output and verifier policy. Both readers reject stale/legacy/part-mismatched caches. | — | legacy rows regenerate | YES |
| Window gate on creation | `src/workers/conversation_summary.py:171` | C4 D3a | A summary row is created only once the conversation outgrows the recent-turns window — a 2-turn chat never earns one. | (via `memory_decision.estimate_recent_window_tokens`) | — | YES |
| Complete original-source groups | `conversation_summary::_original_groups`, `::_default_llm`, `::_source_note` | C4/G73 | Full actual request capacity checked. Provider-length retains complete originals with failure/usage receipts and no generated verdict; other capacity/transport/finish failures propagate. | `conversation_summary_chunk_words`, `conversation_summary_max_words`, `conversation_summary_max_tokens` | 3500 / 250 words / 900 output tokens | YES |
| Never half-advance | `src/workers/conversation_summary.py:206` | C4 | A failed LLM call rolls back that conversation and leaves the old row intact for the next burst. | — | — | YES |
| Source-supported independent note | `src/workers/conversation_summary.py::_source_note` | C4/G73/G75 | Current full-pair NLI required before generated note substitutes for source. Unknown/unsupported preserves full original; no mandatory-term retry. Long-source compression remains open. | `source_support_threshold`, `source_support_max_tokens` | 0.95 / 512 | YES |
| Incognito conversations DO get summaries | `src/workers/conversation_summary.py` module docstring; query at `:146` has no privacy filter | C4/G16 | Deliberate: their own context. The retrieval consumer's join is the privacy shield. | — | — | YES |

---

### 8. Reflection (the four-part pass)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Reflection driver | `src/workers/reflection.py::run_reflection` | G77 | For each of up to 200 recent conversations with ≥10 non-private turns: synthesis, then the conversation's own slots. (Codex enrichment removed with CODEX_V4; global slot proposals and motif detection retired by G77, 2026-10-17.) | — (hardcoded 200 / 10) | — | YES |
| Session synthesis | ~~`src/workers/reflection.py::_synthesize_session`~~ | — | **REMOVED 2026-10-27 (branch fix-pass)**: wrote a `SessionSummary` row per conversation each pass, unverified — Z2 S8 found 8/44 (B) and 3/12 (C) faithful, and no chat prompt read it. The table stays (forget/delete still clears old rows). CLEANUP 2026-10-27. | — | — | DEAD (removed) |
| ~~Pending-items slot append~~ | removed (G77, 2026-10-17) | G77 | Appended every conversation's unresolved items to the GLOBAL `pending_items` slot, uncapped. Dormant only because replay stores had no slot rows (largest store: 106/109 summaries would have appended). Replaced by the conversation-tier `pending_items` write below. | — | — | **NO — removed** |
| Reflection pattern observations | ~~`src/workers/reflection.py::_synthesize_session`~~ | G42 | Gone with session synthesis (2026-10-27). Reflection never writes or reinforces retrievable procedural rows. | — | — | DEAD (removed) |
| Conversation slots from reflection | `src/workers/reflection.py::_refresh_conversation_slots` | G77 | Writes the conversation's OWN `conversation_focus` (≤3) and `pending_items` (≤5) from quoted claims over the newest turns that fit one piece (`summary_piece_tokens`); each claim must quote its window word for word and pass NLI (`source_support_*`); focus is quoted only from the user's words, and open items must pass `_open_still_pending` (pending and not closed later; fail-closed). Qualified: held-out 38/41 fit (PROVENANCE 2026-10-17). Applies itself via `slots.write_journaled` (an `applied` `memory_slot_update` row; `review.undo` restores). Never writes a global slot. Skips a conversation whose newest turn was already reflected on. Replaced `_evolve_memory_slots` (global proposals, 200-char snippets; 107/120 rewrote global `project_context` with the batch topic). | `summary_piece_tokens`, `source_support_threshold` | 4096, — | YES |
| ~~Codex entity enrichment~~ | removed (CODEX_V4 D11.1); `run_reflection` keeps a `entity_enrichment_receipt_v1` receipt with `skipped: codex_v4_facts` | A7.3/G67 | Model-written entity notes stopped for conversation entities; the entity page lists its facts. | — | — | **NO — removed** |
| Description-update journalling | `src/workers/reflection.py:358` | T4 D13 | Every overwrite of the one mutable-in-place field leaves a `description_updated` event. | — | — | YES |
| ~~Motif detection~~ | removed (G77, 2026-10-17) | G77 | Proposed cluster names as pending `new_cluster_proposal`; approval created an EMPTY cluster. Retired by maintainer decision; approval of a legacy row is refused. | — | — | **NO — removed** |

---

### 9. Maintenance agent — every detector, tier, cap and zero-condition

Driver: `src/workers/maintenance_agent.py::run_maintenance_agent`. `detect_all`
reserves an equal bounded candidate quota for each registry detector, using
priority only for remainder slots. Budgets smaller than the registry rotate
the scheduled detectors in runtime state. Empty/error quotas are not refilled;
the sum of all allocations never exceeds the existing scan cap. Returned
receipts distinguish allocation, actual returned items, errors and unscheduled
detectors. Source-authority reason counts are separate from model decisions.

**Global caps**

| Cap | Setting | Default | Effect |
|---|---|---|---|
| Candidate quotas per run (all detectors combined) | `settings.agent_max_scanned` | 50 | Sum of detector quotas ≤50; a busy first detector cannot take all slots. This is not a count of physical SQL rows examined. |
| LLM decisions per run | `settings.agent_max_llm_decisions` | 25 | Items needing a verdict past this return `skipped_cap` |
| Tier-2 notices per run | `settings.agent_max_tier2_proposals` | 5 | Since G77 it bounds `stale_work` notices only (nothing else proposes) |
| Auto-applications per run | `settings.agent_max_applications` | 10 | Bounds self-applied writes: entity merges and stale-slot removals |

**Detectors 1–2 (`reconciliation_leftover`, `pending_pileup`) and 4 (`contradiction`) — DELETED 2026-10-16 (CODEX_V4 step 7).** They worked on conversation edges, which no longer exist; same/replaces/both-true is decided at write time (D6). Pending legacy `codex_reconciliation` / `codex_contradiction` items are archived by migration `d5e8a1c3b7f2` and refuse approval. Detector 3 is now the first.

**Detector 3 — `duplicate_entities` (Tier 0 auto-merge OR Tier 2 LLM verdict that APPLIES itself — CODEX_V4 D12: audit row `applied`, undo via `codex_ops.unmerge_entities`)**

| Aspect | Detail |
|---|---|
| Where | `src/workers/maintenance_agent.py:104` |
| Cap | `min(remaining_budget, agent_dup_pairs_per_run=10)` |
| Channel A (Tier 0, auto-merge, no LLM) | Two DISTINCT entities sharing a casefolded canonical name or alias |
| Channel B (Tier 2, LLM verdict required) | pgvector cosine ≥ `agent_dup_cosine_threshold` on the entity-NAME embedding, same `entity_type`, both `source='conversation'`, neither already merged, ORDER BY cosine DESC LIMIT cap |
| Merge order | `_merge_order` (`:179`) keeps the entity with more `codex_events`; ties break on the older first event, then id |
| Skip-forever list | Every `review_queue` row of type `entity_merge` carrying a `pair_key`, **regardless of status** — a pair proposed, approved, rejected or auto-dismissed is never re-detected |
| Threshold | `agent_dup_cosine_threshold` = **0.90**, `agent_dup_pairs_per_run` = 10 |
| Zero when | (a) the scan budget was consumed; (b) no name/alias collisions; (c) no pair ≥0.90; (d) every candidate pair already has a `pair_key` row; (e) `llm_decider is None`; (f) the LLM answers `different`/`unsure` — only `same` proposes |
| **[queried]** | 7,949 entities, all with embeddings, all `source='conversation'`. **Name-overlap channel: exactly 0 colliding names.** `canonical_name` is UNIQUE and `get_or_create_entity` sets `aliases=[name]` where `name.lower() == canonical_name`, so two distinct rows can essentially never share a normalised name — **Tier 0 auto-merge is dead on conversation-extracted entities.** Cosine channel: **≥200 pairs above 0.90 exist** — candidates are plentiful; the detector simply never got to run. |

**Detector 5 — `stale_slot` (Tier 2, LLM — pure removals apply themselves, G77)**

| Aspect | Detail |
|---|---|
| Where | `src/workers/maintenance_agent.py:257` |
| Finds | Each active `pending_items` slot ROW (any tier — keyed by id since G77; it used to take `LIMIT 1` by name across tiers) with non-empty content untouched for ≥14 days, oldest first, up to the cap |
| Decides | LLM suggests the lines to keep, from the 5 most recent non-private turns (of the slot's own conversation for a conversation-tier slot); the whole slot is shown. Empty ⇒ nothing. **Applies** only when every suggested line is already a slot line (pure removal) — journaled, undoable; anything added or reworded is written `dismissed` |
| Blockers | Skipped while a `memory_slot_update` for that slot is pending, or a rejected/dismissed one postdates the slot's last change |
| Threshold | `agent_stale_slot_days` = 14 |
| Zero when | The slot does not exist, is empty, was touched within 14 days, a proposal is pending, or a rejection postdates the slot's last change |
| **[queried]** | `memory_slots` has **0 rows** — this detector returns zero on the live store, always |

**Detector 6 — `stale_work` (deterministic notice — no LLM; written `applied`, G77)**

| Aspect | Detail |
|---|---|
| Where | `src/workers/maintenance_agent.py:291` |
| Finds | `tasks` rows in status `pending`/`active` untouched for ≥14 days, with no `stale_work` notice newer than the task's last move (or legacy pending row) |
| Applies | The payload IS the notice (self-describing for the review UI), written `status='applied'` — nothing waits on a person; branch + goal included |
| Threshold | `agent_stale_task_days` = 14 |
| Zero when | No registered projects/tasks, or a DB error (rollback + `stale_work_detector_failed` WARNING since 2026-10-17 — no longer silent) |
| **[queried]** | 0 projects, 0 tasks |

**Agent infrastructure**

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Bounded JSON decider | `src/workers/maintenance_agent.py:370` | D1 | One temperature-0 completion on the bg model, JSON-schema constrained, short output; any error or unparseable reply reads as `unsure` and nothing is written. | — | — | YES |
| Forced-enum answers with an escape | `src/workers/maintenance_agent.py:422` | D1/D2 | The enum always contains `unsure`, so a model with no good answer has a legal way to decline — the difference from the codex relation vocabulary, where forcing produced ~78% wrong facts. | — | — | YES |
| Graceful LLM-free degradation | `src/workers/maintenance_agent.py:724`, `:765` | D2 §4 | Passing `llm_decider=None` still runs Tier 0 and the deterministic Tier-1 items. | — | — | N-A (call-site) |
| Per-run journalling | `src/workers/maintenance_agent.py:728`, codex_ops | G17 / D4 | Every graph write carries `source: "maintenance_agent"` and `batch_source = agent_run_id`. | — | — | YES |
| LLM budget counts only real calls | `src/workers/maintenance_agent.py:735` | D8 | An item that resolves without the model does not consume the decision budget. | — | — | YES |
| Dismissed-pair record | `src/workers/maintenance_agent.py:689` | D2 | An LLM "different" verdict writes a `resolved` review row so the pair is never re-proposed — without user noise. | — | — | YES |

---

### 10. Fine-tuning

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Curated-label fine-tune | `src/workers/fine_tune.py:141` | B4/G1 | Retrains the MLP head from the CURRENT live checkpoint on user-curated labels (10 Adam epochs, lr 1e-4). | — | — | **NO (never cadence-run)** |
| Validated promotion | `src/workers/fine_tune.py:229` | B4/G1 | The candidate replaces the live checkpoint only if it beats it on a deterministic held-out split; otherwise the artifact is kept unpromoted. | `settings.finetune_val_fraction` | 0.2 | YES (when the job runs) |
| Row-count gate | `src/workers/fine_tune.py:176` | G9 | Below this many curated rows there is no held-out check and no promotion. One setting, one gate. | `settings.finetune_min_curated` | 20 | YES |
| Schema-driven, template-faithful encoding | `src/workers/fine_tune.py:94` | B1 D3 | Prompts are rendered through the SAME templates the live classifier serves with; a bare-text fine-tune would reintroduce the train/inference mismatch. | — | — | YES |
| v1-row context masking | `src/workers/fine_tune.py:74` | B1 | Rows labelled under schema v1 train the topic/intent heads and are masked out of the context head rather than fabricating a v2 target. | — | — | YES |
| Timestamped artifact always kept | `src/workers/fine_tune.py:217` | G31 | Every run writes `models/classifier/ice_classifier_finetuned_<ts>.pt`, anchored to the install root. | — | — | YES |

---

### 11. Decision memory (E8)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Deterministic cue gate | `src/workers/decision_extractor.py:64` | E8/A6 | No cue, no LLM call. Priority: constraint > incident > decision. Code blocks are stripped first. | — (hardcoded cue lists) | — | YES |
| Bounded JSON extraction | `src/workers/decision_extractor.py:81` | E8 | One call extracts decision / rationale / alternatives / files / type, with an explicit "reply empty if there is no real decision". | — | — | YES |
| Duplicate skip | `src/workers/decision_extractor.py:184` | E8 D7 | Same type + same files + very high similarity ⇒ nothing written. | `settings.decision_duplicate_threshold` | 0.95 | YES |
| Auto-supersede (Tier 1) | `src/workers/decision_extractor.py:191` | E8 D7 | Similar + overlapping files ⇒ the old row gets `valid_until` + `superseded_by`. Bi-temporal, no event journal. | `settings.decision_conflict_threshold` | 0.85 | YES |
| Tier-2 conflict decided | `src/workers/decision_extractor.py::_decide_tier2` | E8 D7 / G77 | Similar but different files ⇒ new row, then one background call in CODEX_V4 D6's framing (`fact_extractor._ask`): not same AND not both-true-now ⇒ supersede (`valid_until` + `superseded_by`, audit row `applied`, `review.undo` clears); otherwise both stand (row `resolved`; a failed call says so at WARNING). D6 was qualified on facts, **never on coding decisions**. | `decision_conflict_threshold`, `codex_fact_reconcile_model` | 0.85, — (bg model) | YES |
| Single write door | `src/workers/decision_extractor.py:150` | G29 | `reconcile_and_insert` is the ONLY way a Decision row is written — the manual `/decision` path used to bypass it and write unconditional duplicates. | — | — | YES |

---

### 12. Background-model plumbing

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Shared-mode background client | `src/workers/bg_client_factory.py:153` | C7 D7 | Background work reuses the main Ollama server (no second model in VRAM). Dedicated mode points at `localhost:8002`. | `settings.background_model_mode` | `"shared"` | YES |
| Background model pin | `src/workers/bg_client_factory.py::get_bg_model_name` | G27 | Defaults to `gemma4:e4b` (A12's choice; 2026-10-15). Explicitly unset ⇒ shared mode falls through to the first `confirmed` registry entry, which is NOT the chat model (on this host the 18 GB `gemma4:26b-a4b`). **Warns on every call** when unset. | `settings.background_model_name` | **`gemma4:e4b`** | YES (pinned by default since 2026-10-15) |
| Native background transport | `src/workers/bg_native_transport.py`, routed from `bg_client_factory._OwnedCompletions` | G32(a)/G4/G12 | Shared-mode background calls go over Ollama `/api/chat`: `num_ctx` sized to the counted input (floor 32,768, doubling, capped at the model maximum), explicit `keep_alive`, `think` from `reasoning_effort`, `format` from `json_schema`, timeout + 1 s per 1K input tokens. Over the model maximum ⇒ refused before sending. Server read <70% of the estimate ⇒ `bg_input_truncated`, call fails (both doors). Untranslated params warned. | `background_transport`, `bg_num_ctx_floor`, `bg_keep_alive`, `bg_timeout_seconds_per_1k_input` | `"auto"`, 32768, -1, 1.0 | YES (since 2026-10-15) |
| Foreground cut-input warning | `src/api/main.py` post-flight usage reconciliation | G32 | `foreground_input_truncated` when Ollama read <70% of the predicted prompt (answer already streamed; warns only). | — | — | YES |
| Foreground/background identity separation | `src/workers/post_flight.py::generate_summary`, `src/workers/procedural_extractor.py::extract_procedural` | G27 | v3 foreground model_used remains provenance; turn summary and habit extraction use the background factory even when a cloud model answered. | `background_model_name` | `gemma4:e4b`; unpinned warning remains for an explicit unset | YES |
| Complete background text required | `src/workers/completion_text.py::complete_text` | G32/G73 | v3 turn/conversation/batch summaries and procedural extraction reject partial, empty or missing-finish output. No batch coverage/checkpoint advances from a length-limited prefix; turn summary keeps raw. | — | finish_reason=stop | YES |
| Summary claims v3 (quoted pointers, per-claim acceptance) | `src/memory/summary_support.py` (`claim_schema`, `_parse_v3`, `verify_assertions`, `generate_claims`) | SUMMARY_CLAIMS_V3 | Turn summaries, fold notes, entity notes: `{sources, quote, speaker, text}` claims under an enforced schema; quote/speaker checked mechanically; only supported claims stored, drops recorded. Windows summarised in pieces; output cap scales with piece input. | `summary_assertion_method`, `summary_piece_tokens`, `summary_output_ratio`, `summary_output_ceiling`, `entity_note_max_tokens` | `"v3"`, 4096, 2.0 (was 1.3 until 2026-10-15 (c)), 8192, 900 | YES (since 2026-10-15) |
| Fold oversized-group fallback | `src/workers/conversation_summary.py::_source_note` | SUMMARY_CLAIMS_V3 / G73 | An oversized group is noted in pieces; an input that cannot fit (`input_over_budget`) falls back to the source text instead of failing the conversation every cycle (C froze near turn 37 before). | — | — | YES |
| Reasoning suppression | `src/workers/bg_client_factory.py:23` | G32 | Adds `reasoning_effort="none"` to every bg completion. Without it a reasoning model spends the whole budget in a thinking block Ollama strips, and `content` comes back EMPTY — the entire background layer producing nothing. | `settings.bg_disable_reasoning` | True | YES |
| Empty-content and truncation warnings | `src/workers/bg_client_factory.py:69`, `:79` | G32(a) | Logs when a bg call returns empty content or `finish_reason == "length"` — the two silent ways background output dies. | — | — | YES |
| Schema-refusal retry, loudly | `src/workers/bg_client_factory.py:55`, `:120` | G32(a) | A server that rejects constrained decoding gets one unconstrained retry, at WARNING; timeouts/OOM are re-raised, never downgraded. | — | — | YES |
| JSON-schema constructor | `src/workers/bg_client_factory.py:136` | G32 | One constructor for `response_format`. Measured: `{"type":"json_object"}` scored 0/8 (honoured by nobody, still HTTP 200) while `json_schema` scored 8/8 on the same endpoint. | — | — | YES |
| Output-scaled timeouts | `src/workers/bg_client_factory.py:202` | G12 | `base × clamp(max_tokens/500, 1, 6)`; prefill-heavy callers add their own 60 s floor. | `settings.bg_timeout_base_seconds` | 30.0 | YES |
| Loud JSON salvage | `src/workers/llm_json.py:83`, `:88` | G29 | One place turns a model reply into JSON, returning None (never a silent `{}`/`[]`) and logging which failure mode hit. | — | — | YES |

---

### 13. Storage primitives — `src/memory/`

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| One ORM file, all models | `src/memory/models.py` | — | 30 tables incl. episodic + chunks, codex entities/edges/events/snapshots/relation-gaps, procedural, clusters, slots, documents, imports, cold storage, review queue, ledger, store_meta. | — | — | N-A |
| Process-singleton embedder | `src/memory/embedder.py:66` | G23 D6 | ONE `SentenceTransformer` shared by every writer and retrieval path (was five copies at truncate_dim 384). | `settings.embedding_model_name` / `embedding_dim` | `Qwen/Qwen3-Embedding-0.6B` / 1024 | YES |
| Embedder device selection | `src/memory/embedder.py:41` | C16 | `auto` puts the encoder on the GPU when one exists — measured 321 ms/encode on CPU vs 21 ms on GPU, paid on every chat turn. Costs ~1.2 GB VRAM. | `settings.embedding_device` | `"auto"` | YES |
| GPU-load fallback to CPU | `src/memory/embedder.py:90` | C16 | If the card is full the embedder loads on CPU and says so at WARNING rather than refusing to boot. | — | — | YES |
| MRL 384-prefix narrowing | `src/memory/embedder.py:108`, `:114` | A9a | The one legal narrowing, for the micro-NER and the v1 rollback checkpoint; any other width raises rather than feeding a head garbage. | — | — | YES |
| Shared chunker | `src/memory/chunking.py:119` | A1/C2 | Sentence/code-line atomic units, greedy packing to a token budget, overlap carried forward, headings as hard section boundaries, char-level hard split for minified blobs. | `chunk_tokens` / `chunk_overlap_words` | 550 / 50 | YES |
| Real tokenizer counting | `src/memory/tokens.py:83` | C16 | The one answer to "how many tokens is this?", using the embedder's own already-loaded tokenizer. Replaced four incompatible estimates, one of which undercounted ICE's own stamped format by 1.68×. | — | — | YES |
| Per-message envelope accounting | `src/memory/tokens.py:102` | C16 | Counts messages, not their concatenation — chat templates add ~4 tokens per message. | — (hardcoded 4) | — | YES |
| Cross-family safety margin | `src/memory/tokens.py:145` | C16 | Applied only where UNDER-counting costs correctness. Measured, not guessed (first live reconciliation: predicted 283 vs server 331). | `settings.token_count_safety_margin` | 1.20 | YES |
| Session (sitting) resolution | `src/memory/session.py:15` | C6 | A turn joins the previous sitting if the silence is ≤30 min, else mints a new `session_id`. Feeds clustering, the maintenance trigger, and procedural extraction. | `settings.session_gap_minutes` | 30 | YES |
| Embedding-identity stamp + boot guard | `src/memory/store_meta.py:98` | G23 D1 | `create_core()` refuses to boot when settings' embedder disagrees with what the store carries — cosine-comparing mixed-model vectors is the existential failure. Bootstraps a stamp only on a provably empty store. | `embedding_model_name` / `embedding_dim` | as above | YES |
| Pending-re-embed warning | `src/memory/store_meta.py:128` | G23 D1 | A matching stamp with unfinished re-embed tables boots WITH a loud warning — degraded recall, never a crash. | — | — | YES |
| Vector-column discovery from the catalog | `src/memory/store_meta.py:53` | G23 D4 | Never a hardcoded list; a new vector column announces itself. | — | — | YES |
| Resumable re-embed runner | `src/memory/reembed.py:232` | G23 D4 | Re-encodes every registered vector column in dependency order, per-table progress stamps, safe to kill and rerun. `context_clusters` centroids are recomputed last from fresh member vectors. Each fetched page is encoded in sub-batches bounded by PADDED tokens (`token_batches`, G78 — an over-long text alone); a row count alone OOMed on one 8K-token turn. | (`batch_size` arg), `reembed_batch_padded_tokens` | 256, 16,384 | N-A (manual/import-triggered) |
| Unregistered-vector hard error | `src/memory/reembed.py:126` | G23 D4 | A vector column with no source-text rule is a HARD ERROR naming the spec — a future table must state how its text is derived before it can ship. | — | — | YES |
| Husk-skipping re-embed | `src/memory/reembed.py:99` | G23/D5 | Merge husks, deletion husks and non-conversation entities are skipped — re-encoding a husk would resurrect a deleted entity into vector matching. | — | — | YES |
| Portable JSONL export | `src/memory/portability.py:72` | G23 D2 | One JSONL per table + manifest (alembic head, embedding identity, counts). Vectors excluded by default; `maintenance_ledger` always excluded (a foreign runtime lease could stall the target machine). | `with_vectors` arg | False | N-A (manual) |
| Staged state-copy import | `src/memory/portability.py:143` | G23 D2 | Manifest validation (alembic heads must MATCH exactly) → id-preserving inserts → re-embed pass (forced: inherited stamps describe the source store) → codex payload regeneration sweep. | `merge` arg | False | N-A (manual) |
| Self-referential FK backfill | `src/memory/portability.py:131` | G23 D2 | `sorted_tables` cannot order rows WITHIN a table, so self-FKs are stripped on insert and backfilled in a second pass. | — | — | YES |
| Full backup (pg_dump + models + config) | `src/memory/backup.py:132` | G23 D3 | One tar.gz with the dump, `models/`, `env.snapshot`, `backup_info.json` (alembic head, git commit, db size) and a RESTORE.md. Falls back to pg_dump inside the container when the host lacks it. | `--out-dir` / `--tag` | `backups/` | N-A (manual) |
| Implausibly-small-dump refusal | `src/memory/backup.py:76` | G23 D3 | A dump under 4 KB raises rather than being called a backup. | — | — | YES |

---

### DEAD OR INERT

1. ~~**`src/workers/codex_inject_watcher.py` — entirely dead.**~~ **DELETED 2026-10-16 (CODEX_V4 step 7).** A watchdog-based `/codex_inject` YAML/JSON entity injector with its own `main()`. Evidence: `grep -rn codex_inject_watcher src scripts tests` returns **zero** references outside the file itself; it is not in `JOBS`, not imported anywhere, and nothing starts it. Same pattern as the v1 drop-zone watchdog C12 replaced with a cadence scan. It also writes entity ids with `uuid.uuid5(NAMESPACE_DNS, …)` while the extractor uses `CODEX_NAMESPACE` — the two would mint different ids for the same name.

2. **Maintenance-agent Tier 0 (auto-merge of normalisation-equal entities) cannot fire on conversation-extracted entities.** ⚠ Written against the deleted `get_or_create_entity`; the writer is now `facts.resolve_entity`, which also resolves by `merge_key` at write time — re-verify before relying on this item. `codex_entities.canonical_name` is UNIQUE and stored lowercase, and `get_or_create_entity` (`codex_extractor.py:1049`) sets `aliases=[name]` where `name.lower()` IS the canonical name — so two distinct rows cannot share a normalised name unless something outside extraction writes an alias. **[queried]** 0 colliding names across 7,949 entities. Every duplicate therefore has to go through the Tier-2 LLM channel.

3. ~~**`pending_pileup` (detector 2) is structurally near-dead.**~~ **DELETED with the edge codex (CODEX_V4 step 7).** It requires an entity with >3 live pending AND >2 live active edges that share `(source, target, relation)`. `handle_triplet` reinforces the existing edge for a given (source,target) pair instead of writing a duplicate, so extraction cannot produce that state. **[queried]** 4,662 live pending edges, 0 matching entities.

4. **`stale_slot` (detector 5) is inert until some slot has content.** **[queried]** `memory_slots` has 0 rows. *(G77, 2026-10-17: reflection's global `pending_items` append was removed; reflection now creates conversation-tier `pending_items` rows, which detector 5 then watches.)*

5. **`stale_work` (detector 6) is inert.** **[queried]** 0 projects, 0 tasks. *(Its DB-error fallback now warns — `stale_work_detector_failed`, 2026-10-17.)*

6. **Procedural trigger labels remain unwritten.** The sole procedural writer now stores reserved equivalence-proof metadata in `trigger_conditions`; the reader checks only topic/intent labels, so metadata does not create a trigger restriction. Reflection no longer writes procedural rows. Trigger-match precision is still unexercised, independently of semantic description matching.

7. ~~**`CodexSnapshot` rows remain write-only for retrieval.**~~ **DELETED (model, table via migration `d5e8a1c3b7f2`, compaction job) — CODEX_V4 D11.2.** V3 compaction writes complete projection checkpoints; the replay observer records them, but no production memory reader consumes them. Compaction itself filters pending markers. Successful checkpoint counts are not reader contribution or historical field-level replay.

8. **`SessionReplay` has no writer in `src/`.** The model exists, `services/conversations.py` counts and deletes rows, tests create them — but nothing in production ever inserts one.

9. **`BatchSummary.start_turn_index` / `end_turn_index` are write-only by design** (documented at `models.py:559`): positions in a run-local filtered list, not turn identity. Coverage is `episodic_memory.batch_summary_id`.

10. **`TableRule.post_sql` has no user.** Documented at `reembed.py:74` — C12 dropped `rag_chunks`, the only NOT NULL vector column. Kept as a two-line seam.

11. **`is_gpu_busy()` always returns False in the default configuration** (`gpu_check.py:31`) because `background_model_mode` defaults to `"shared"`. `gpu_util_threshold` (70) and `gpu_check_cache_seconds` (10.0) are dead settings unless dedicated mode is enabled.
    - **⚑ WHY `dedicated` SURVIVES ANYWAY — settled 2026-08-17, do not re-litigate as dead code.** The mode conflates two independent things: *which model* does background work, and *which server* serves it. **`background_model_name` already decouples them** — pinning `qwen3:4b-instruct` gives a separate bg model on plain Ollama with no second server, and `config.py:43` says so outright ("That replaces the old vLLM side-server for most setups"). So `dedicated`'s only unique contribution is **a second process on :8002**, whose purpose — running bg work *alongside* live serving — is **contradicted by `yield_if_user_active()`** (`runtime.py:762`), which makes bg jobs *abandon* when the user returns. Two opposite strategies for one problem; the parallelism is never exercised.
      ⇒ **It is not dead code to delete — it is the Track F packaging seam.** A shipped app may have to bring its own model server rather than assume Ollama is installed, and this is that seam, already built. **The model half is live today** (`--bg-model` is what the two-arm seed varies); **the server half is a productisation decision** and belongs to Track F, not to any experiment. Both the app and every experiment currently reach the model through in-process function calls, so neither path has a live consumer for the distinction. Deleting it is USER-GATED and a deliberate Track F call.

12. **The `task_done` work-unit kind is reserved but unregistered** (`runtime.py:225`); calling `notify_work_unit("task_done", …)` logs `work_unit_unhandled` and does nothing. `commit` IS registered (`api/core.py:95`).

13. ~~**`codex_node_promotion` is OFF by default**~~ **setting deleted with the extractor (CODEX_V4).** and, when on, only stub nodes with degree ≤ 0 are eligible — so the G44 "second half" ships inert.

14. ~~**`codex_constrain_relation_enum` is OFF by default**~~ **setting deleted — there is no relation vocabulary (CODEX_V4 D2).**; the enum wiring exists solely so Z2 can flip it and measure.

15. **`auto_finetune` is OFF by default** — the fine-tune job has no cadence entry at all, so the only path to it is a session-end burst with `auto_finetune=True`. Otherwise it leaves one pending review-queue proposal, forever (a second one is never created while the first is pending).

16. **`decay_strengthen_amount` (0.15) and `retrieval_strengthen_writes` are read on the retrieval side, not here** — but note `access_count` IS read by decay (`decay.py:104`, `:117`) to split the access classes, so it is not the pure dead column the config comment's "no reader in the retrieval path" wording might suggest.

---

### SURPRISES

**More complete than expected**

- **The runtime's yield mechanism is real and wired into two long jobs** (three until CODEX_V4 deleted the extractor; the v4 claim pass has none by decision, 2026-10-17). `JobYielded` is a distinct exception type specifically so a caller's `except Exception` cannot swallow it, a yield does not burn a retry, and the ledger records `yielded` as a non-failure status. **[queried]** the live ledger shows `conversation_summary` at status `yielded` — it has actually fired in production.
- **Runtime lease / standby arbitration across processes** is fully implemented, including self-promotion when the owner's lease goes stale and lease release on clean shutdown — a two-process (app + `ice-mcp`) story most projects would have left as a TODO.
- ~~**The codex write path has SEVEN independent quality gates**~~ (v2/v3 — replaced by quote + NLI + post-rules + D6, CODEX_V4) stacked before an edge lands: relation canonicalisation, converse guard, clause-shape demotion, unusable-node refusal, NER grounding, property-value source check, and A6 conflict reconciliation. Each was added against a measured failure and each logs its own rate.
- **Grounded summarisation is measured, not hoped for.** Coverage is computed, one retry names the dropped terms, and the retry is kept ONLY if it scores better — and the shared helper exists because the two copies had already drifted.
- **The re-embed runner refuses to run on an unknown vector column** rather than skipping it. That is the rare case of a maintenance tool being fail-loud about its own coverage.
- **Portability's import refuses a mismatched alembic head outright** instead of "trying its best" — with the exact commands to fix it in the error message.

**Less complete than expected**

- **The maintenance agent's scan budget is shared and ordered, with no fairness.** `detect_all` hands each detector the *remaining* budget and breaks at zero, so a backlog in detector 1 starves detectors 2–6 completely. That is exactly what happened on the live store: 50 reconciliation leftovers ate the entire budget and the entity-merge detector — which had ≥200 valid candidates waiting — never executed. Nothing in the run summary says a detector was skipped; `outcomes` simply has no key for it.
- **Reflection is a SECOND, unregulated writer of `procedural_memory`** (`reflection.py:190`). It uses a hardcoded 0.85 similarity (ignoring `settings.procedural_similarity_threshold`), has no evidence requirement, and derives patterns from truncated 200-char snippets of the last 200 turns — i.e. it re-creates precisely the single-source fabrication G42 removed from `procedural_extractor`. It can also reinforce a pattern to `is_active=True` with no cross-session check.
- ~~**`_enrich_codex_entities` selects by `codex_events` count with no privacy filter**~~ (removed with CODEX_V4 D11.1) — it reads `episodic_memory` by `batch_source` and does not exclude `is_private` turns, unlike every other reflection sub-pass (which filter `is_private = FALSE` at the query). Worth confirming before the final experiment. **Superseded on v3 main:** complete-source selection filters private warm/cold rows; current source-bound proof/diagnostic contract is described above. Legacy notes remain unverified.
- ~~**The relation vocabulary is still 197 hardcoded words in the extractor's prompt**~~ (gone — CODEX_V4 D2) (`codex_extractor.py:78`–`263`) even though G45 made the vocabulary open — the prompt still leads with the closed list and the model is only *invited* to invent. The gate moved; the bias did not.
- **Codex idempotency is consolidated:** (now `extract_facts` with `job_key("facts", …)`; formerly `extract_codex`) calls `idempotency.job_key("codex", batch_id)`, matching post-flight and procedural writers. The earlier hand-hash surprise was stale; rechecked in the [v3 named-policy audit](reviews/2026-10-10-v3-policy-consumers.md). Shared keys do not themselves prove semantic completion or corroboration.
- ~~**Compaction partial reconstruction is superseded on v3 main, 2026-10-09.**~~ (compaction deleted, CODEX_V4 D11.2) The full current entity/edge projection preserves unaffected edges and current properties/aliases/notes without inventing missing event payload. Real ID-only expirations and polarity survive. Old snapshots remain unverified; no production reader is added.
- **Batch summarisation's `decay_score < 0.3` trigger is a hardcoded literal** (`batch_summarizer.py:53`) sitting beside the settings-driven age cutoff — G9 swept the age but not the decay half of the same OR.
- **`decide_representation` returns `inject_raw: True` on every branch** (`turn_density.py:130`–159); only the coverage gate in post_flight can flip it. So "store both, choose at read time" is real, but the write-time default is always raw.

---

## Interfaces and coding core — services, mcp, coding

Scope read in full: `src/services/` (13 modules), `src/mcp/server.py`, `src/coding/`
(3 modules), `src/ingestion/` (3 modules + `documents/` 6 modules), `src/paths.py`.
`ls src/` = api, classifier, coding, ingestion, mcp, memory, model_registry,
paths.py, retrieval, services, workers — every non-excluded directory is covered.
Defaults cross-checked against `src/api/config.py`.

---

### A. `src/services/retrieval_svc.py` — explicit retrieval pulls (E0/D4)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Explicit context pull (`context_for`) | `src/services/retrieval_svc.py:88` | E0 D4, C11, F1, G29 | Runs classify → memory-decision → orchestrate and returns structured fragments. With a known conversation identity it uses the classifier's prior-turn context and the same warm-turn pressure/count as chat; identity is separate from SQL visibility, so an `auto` pull can still search shared non-private memory. An unknown identity remains closed. Powers MCP `ice_context`, `/search`, and F1 preview. | `settings.context_budget_fallback` (when no `budget` passed) | `23_000` | YES |
| Explicit pull ALWAYS orchestrates | `src/services/retrieval_svc.py:130-138` | B2, spec rev 5 | The B2 retrieve/don't-retrieve decision is computed with the real conversation pressure when known and *reported* in the result but never used to answer empty-handed — `context_reliance` is forced to `Long_Term_Memory`. | — | — | YES |
| Timescope detection on the pull | `src/services/retrieval_svc.py:99-112` | T/timescope | `detect_timescope` runs on the task text and its scope dict is merged into the retrieval scope ("last week", "in June"). | — | — | YES |
| C6 scope parity for pulls | `src/services/retrieval_svc.py:110-128` | C6/G29 | A known caller `conversation_id` is removed from the caller's filter, then its conversation row is resolved through the ONE scope resolver. Incognito/manual/project filters apply; `auto` stays open to shared non-private memory. Caller-supplied non-identity keys win; an unknown identity is kept as a closed single-conversation filter. | — | — | YES |
| Project pull freshens the working tree | `src/services/retrieval_svc.py:131-142` | E11 | A project-scoped pull calls `freshen_working_tree` first so retrieved code pointers match the tree being edited now. Failure logs a warning and the read continues commit-fresh. | `settings.reconcile_on_read` | `True` | YES |
| Constraint injection ("do not touch") | `src/services/retrieval_svc.py:39` | E8 (D7)/G29 | Active `constraint` decisions from the resolved project whose `files_affected` appear in the task text are prepended with score 10.0. A projectless pull returns no project decisions; path-ish tokens are regex-extracted from the task. | — (cap param `cap=5`) | 5 | YES (project-scoped explicit pulls only) |
| Recent turns | `src/services/retrieval_svc.py:186` | G16, E1 | Most recent stored turns; unscoped calls honour the privacy invariant (`is_private = FALSE`), `project=` returns all of a project's conversations' turns. | — (`limit=10`) | 10 | YES |
| Conventions listing | `src/services/retrieval_svc.py:220` | — | Active procedural patterns, strongest confidence first. | — (`limit=15`) | 15 | YES |
| Session-start block data | `src/services/retrieval_svc.py::session_start_block` | E4, C9 | Global-tier slots (the last session's summary dropped 2026-10-27). Backs `ice://session-start`. Global tier only by design. | — | — | YES |

### B. `src/services/slots.py` — memory slots (E0/C9/G14/C16)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Three-tier slot vocabulary | `src/services/slots.py:30` | C9 (D5) | ONE constant defines the legal slot names per tier: global (7: persona, user_preferences, tool_guidelines, project_context, guidance, pending_items, session_patterns), project (4), conversation (2). Every adapter inherits it. | — | — | YES |
| Hard per-slot token cap | `src/services/slots.py:55` | G14, C16 | Content over the cap is hard-truncated on every write, using REAL tokens (not word×1.33), and the response carries `truncated: true` + a warning + a WARNING log line. | `settings.slot_token_cap` | `300` | YES |
| Tier validation with named missing anchor | `src/services/slots.py:97` | C9 (D6/D7) | A project slot without a project_id, or a conversation slot without a conversation_id, raises a ValidationError naming the missing attachment. | — | — | YES |
| Versioned update / create-on-write | `src/services/slots.py:154` | C9 | Update bumps `version`, stamps `updated_by` and `last_updated`, reactivates an inactive slot; missing slots are created at version 1. | — | — | YES |
| Append (never silent overwrite) | `src/services/slots.py:191` | C9 | `ice_remember`'s slot branch — newline-appends through the same versioned path. | — | — | YES |
| Initialize the seven global slots | `src/services/slots.py:207` | C9 | Creates the seven default global slots empty; skips existing; the unique index guards the concurrent-init race (→ ConflictError). | — | — | N-A (explicit call; REST-only) |

### C. `src/services/graph.py` — codex graph read/write (E0 D3 / T4 / A7 / F3)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Entity resolution by UUID / canonical / alias | `src/services/graph.py:26` | E0 D3 | One resolver used by every graph call. | — | — | YES |
| Entity view (facts + links + backlinks) | `src/services/graph.py::entity_view` | F3, E0 D3, CODEX_V4 D11.1 | Current facts (by support, recency) and replaced facts (each naming its successor), the user's description, properties, up to 20 out-edges and 20 in-edges (code graph). A fact whose sources were all deleted is never listed. | — | — | YES |
| Entity description edit (journaled) | `src/services/graph.py::entity_edit` | A7/F3, D13, G17 | Writes the user's note (`description`), journaled via `log_description_update`; no payload regeneration (CODEX_V4). | — | — | YES |
| Edge listing (± expired) | `src/services/graph.py::edges_list` | T4 / E1b | Code-graph edges touching an entity, optionally including expired ones (conversation edges no longer exist). | — | — | YES |
| Entity timeline (`log` porcelain) | `src/services/graph.py::entity_timeline` | T4, CODEX_V4 | The entity's REPLACED facts, newest first; `None` when it has only current facts. Deletion- or forget-expired facts are not history. | `settings.timeline_max_transitions` | `8` | YES |
| Entity diff over `[t0, t1)` | `src/services/graph.py::entity_diff` → `retrieval/evolution.py::entity_diff` | T4, CODEX_V4 | Facts first stated in the window ("added") and facts that stopped being current in it ("expired", naming the replacement); facts without a surviving source never appear. JSON-safe. | — | — | YES |
| Symbol lookup with codex fallback | `src/services/graph.py:181` | E1b, E11 | `ice_where`'s engine: code graph first (file:line, signature, docstring), then codex name/alias resolution for non-code names, then an honest "no match" object. | `settings.reconcile_on_read` | `True` | YES |
| Freshen-target resolution for a symbol read | `src/services/graph.py:146` | E11 D3 | Explicit project ref → the symbol's `slug:` prefix → the sole registered project → None (bare cross-project lookup stays commit-fresh). | — | — | YES |
| Rendered architecture document | `src/services/graph.py:204` | E8 (D8), E11 | Builds an architecture markdown doc live over the stores: module tree with docstring one-liners, key decisions with rationale, constraints, project conventions, plus the last 15 git commits read live via subprocess. Never a maintained file. Flags an unreachable root inline. | — | — | YES (MCP `arch_doc` only) |

### D. `src/services/scoping.py` — conversation scope + curation (C3/C4/C6/C12/G16)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Closed scope vocabulary | `src/services/scoping.py:22` | C6 | Only `none`/`auto`/`project`/`manual` accepted; an invented mode is rejected rather than silently retrieved as `auto`. | — | — | YES |
| Set scope (+ project attach/detach) | `src/services/scoping.py:35` | C4, E1 D11 | Sets the mode, optionally attaches/detaches a project by slug/name/id (`""` detaches). An incognito conversation REFUSES project attachment. | — | — | YES |
| Cross-chat inclusion set (manual mode) | `src/services/scoping.py:38,152` | C6 | `included_conversation_ids` is the user's own pick for a `manual` conversation; kept (not wiped) across mode flips. `None` = unchanged, `[]` = clear. | — | — | YES |
| Exclusions in EVERY mode | `src/services/scoping.py:39-40,176` | C6 | `excluded_conversation_ids` / `excluded_cluster_ids` are never retrieved in any mode — "keep the memory, stop reading it". Also subtracted from a closed set so an excluded conversation cannot be re-admitted. | — | — | YES |
| Privacy re-sync on scope flip | `src/services/scoping.py:84-88` | G16 | Crossing the `none` boundary in either direction rewrites `is_private` on every episodic row of that conversation (the denormalised retrieval-time invariant). | — | — | YES |
| The ONE scope resolver | `src/services/scoping.py:114` | C6 | Conversation row → retrieval scope dict, shared by the chat path and the service/MCP path. Precedence none → manual → attached → project → auto. Marks hand-picked clusters `cluster_ids_explicit` so the automatic picker cannot overwrite them. | — | — | YES |
| Document visibility injection | `src/services/scoping.py:194` | C12, D3/D4/D5 | Documents are OPT-IN everywhere: enabled document conversations get ADDED to closed-set modes; in `auto` every non-enabled document conversation is added to the exclusion set. | — | — | YES |
| Knowledge-vs-text split for documents | `src/services/scoping.py:246-251` | C12 D4 | A document whose `knowledge_shared` latch has tripped keeps its codex/procedural facts visible everywhere even where its TEXT is hidden — a separate `exclude_knowledge_conversation_ids` deny set, read by `orchestrator.py:1390`. | — | — | YES |
| Manual label correction | `src/services/scoping.py:254` | C3 | Records a `CuratedLabel` row (corrected topic/intent/context_reliance) feeding the consent-gated fine-tune's curated set. | — | — | YES (REST-only surface) |

### E. `src/services/conversations.py` — deletion & /forget (C10/C11/G25/G32)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Manifest-first conversation deletion | `src/services/conversations.py:124` | C10 | Phase A is pure reads producing a per-store manifest and exact work lists; phase B applies them FK-safely in one transaction, one commit. | — | — | YES |
| Dry-run preview identical to the real run | `src/services/conversations.py:336` | C10 | `dry_run=True` runs phase A only and returns the same manifest the real run would. | — (`dry_run=False`) | `False` | NO (must be asked for) |
| Refuse deletion mid-generation | `src/services/conversations.py:139-144` | C10 | Raises ConflictError while `runtime.generation_in_flight` — a live stream's post-flight would write into the void. | — | — | YES |
| Corroborated facts survive | `facts.source_plan` / `apply_source_plan`, called from `services/conversations.py` | C10 D2 / CODEX_V4 D10 | A fact with a source outside the deleted batches keeps going; its deleted sources (their quotes) are removed and support recounted. | — | — | YES |
| Sole-support facts expired, never hard-deleted | `facts.apply_source_plan` | C10 / CODEX_V4 D10 | Journaled `fact_expired`, reason `source_deleted`; never shown again (not current, not history, not in a diff, not as a predecessor, not as-of). | — | — | YES |
| User-authored entity descriptions protected | `src/services/conversations.py:83` | C10 | An entity whose description was ever edited via `mcp_edit`/`manual_edit` is never husked by a cascade. | — | — | YES |
| Entity husking (no liveness column) | `src/services/conversations.py:99` | C10, D1/D2 | Orphaned conversation-source entities get an unmatchable canonical name, emptied aliases, NULL embedding, `[deleted]` payload, journaled `entity_expired`. Row kept for the audit trail. | — | — | YES |
| Cluster emptiness / detach handling | `src/services/conversations.py:200-228` | C10, C5 | Clusters with no remaining members (via both FK paths) are deleted; surviving born-here clusters get their conversation anchor NULLed. | — | — | YES |
| Procedural pruning + deactivation | `src/services/conversations.py:232-243,364` | C10 | The deleted batches are removed from `source_batch_ids`; a pattern with no evidence left is deactivated. | — | — | YES |
| Decision expiry + review staling | `src/services/conversations.py:268-303` | C10 (spec rev 6) | Live decisions from the deleted batches expire bi-temporally; pending review items of three types referencing the content go `status="stale"`. | — | — | YES |
| Honest logs caveat | `src/services/conversations.py:57` | G25 | Every manifest restates that log files are NOT redacted by deletion. | — | — | YES |
| `/forget` proposal (fuzzy ⇒ queue) | `src/services/conversations.py::propose_forget` | C10/C11 D4 | Embedding-matches turns and current facts (visibility-guarded) and files a `forget_request` review item. NEVER applies anything. Zero matches ⇒ nothing queued. | — | — | YES (stays user-gated by design) |
| `/forget` apply arm | `src/services/conversations.py:513` | C10/C11 | On review approval: delete the listed turns (+ links, chunks by CASCADE, curated labels, cold rows) and expire the listed facts (and facts left without a source) journaled with reason `user_forget`; tolerates rows that vanished since the proposal. | — | — | N-A (approval-gated) |

### F. `src/services/projects.py` — the project/coding control plane (E1/E3/E4/E8)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Project resolution by UUID/slug/name | `src/services/projects.py:41` | E1 | Every project-taking call accepts any of the three. | — | — | YES |
| Register + bootstrap a repo | `src/services/projects.py:83` | E1, E1b, E9 | Validates the root, slugifies, creates `Project` + `ProjectState` (branch + HEAD), then runs a FULL code-graph parse and the six fact parsers, returning a report with entity/edge/fact counts. | — | — | N-A (USER-REQUIRED entry point) |
| Consent-installed post-commit git hook | `src/services/projects.py:58,122` | E3 D5 | Writes a `post-commit` hook that POSTs the new hash to `http://localhost:8000/user-control/projects/{id}/commit`, falling back to a `$GIT_DIR/ice_pending_commit` marker file if the app is down. Always `exit 0`. Never overwrites a hook ICE did not write. | `install_git_hook` param | `False` | **NO** |
| Git-log replay flag | `src/services/projects.py:86,108` | F10 (deferred) | Accepted, stored into `project.settings["replay_git_log"]`, echoed in the report — and read by nothing. See DEAD OR INERT. | `replay_git_log` param | `False` | **NO** (and inert) |
| Project listing / status counts | `src/services/projects.py:142,156` | E1 | Roots, settings, goal, branch, last reconciled commit, unreachable flag, plus counts of code entities, derived facts, active decisions, open tasks. | — | — | YES |
| Project goal | `src/services/projects.py:185` | E1/E4 | Sets `ProjectState.goal`, surfaced in the session-start block. | — | — | YES |
| Commit notification routing | `src/services/projects.py:197` | E3 | Turns a commit signal into the runtime's `commit` work unit; with no runtime (headless/tests) it reconciles INLINE instead. | — | — | YES |
| Task CRUD + status machine | `src/services/projects.py:215,231,244` | E1/E3 | pending/active on create; pending/active/done/dropped on transition. Tasks accumulate commit hashes and changed files via the reconciler. | — | — | YES |
| Decisions list (± superseded) | `src/services/projects.py:259` | E8 | Active decisions by recency, optionally by type, optionally including superseded ones with their `superseded_by` pointer. | — (`limit=25`) | 25 | YES |
| Manual decision entry through E8's reconciler | `src/services/projects.py:277` | E8 D8 | A hand-written decision goes through `reconcile_and_insert`, so it dedupes and supersedes exactly like an extracted one. Returns E8's real status vocabulary — `recorded`/`duplicate`/`superseded`/`conflict_queued` — never a bare "ok". Types: decision \| constraint \| incident. | `settings.decision_duplicate_threshold` / `decision_conflict_threshold` | `0.95` / `0.85` | YES |
| Session-start ("where was I") data | `src/services/projects.py:320` | E4 D6 | Project state + a reflog-anchored `git diff --stat` since the last sitting + open constraints + ≤3 idle tasks + ≤3 freshest decisions. Advances `last_session_at` only when it was itself stale past the session gap. | `settings.session_gap_minutes` | `30` | YES |
| Session-start markdown renderer | `src/services/projects.py:373` | E4 | One renderer shared by the chat assembler and the MCP `ice://session-start` resource. | — | — | YES |
| Chat-path session-start entry | `src/services/projects.py:399` | E4 | The assembler's one-call entry (used by `main.py:644`) — rendered block or None. | — | — | YES |

### G. `src/services/documents.py` — document registry (C12)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Add a document (path or blob) | `src/services/documents.py:88` | C12 | Registers + ingests exactly one of `path`/`blob`. Origins: upload \| paste \| watch_folder \| project. `conversation_id` is optional — a watch-folder drop belongs to no conversation and lands enabled NOWHERE. | `origin` param | `"upload"` | YES |
| SHA-256 de-duplication → enable instead of re-ingest | `src/services/documents.py:122-132` | C12 | Same bytes = same document: it is enabled in the current conversation and the response says `deduplicated: true`. | — | — | YES |
| Document-vs-transcript routing | `src/services/documents.py:136-156` | C12 D6 | Structured formats (csv/xlsx/pptx/docx) are documents by construction (and refuse `kind=transcript`); everything else is classified by `detect_blob_kind`. Explicit `doc_kind` always wins. | — | — | YES |
| Transcript ingest → ghost conversation | `src/services/documents.py:193` | C12b, F14 | A pasted chat log goes through F14's raw slicer and lands as a real conversation with user/assistant turns whose id IS the document's conversation — so scoping, sharing and deletion treat it exactly like a PDF. | — | — | YES |
| Dry-run estimate | `src/services/documents.py:164-173` | C12 D5 | Section count, page count, and a time estimate with a human string, plus the note that extraction runs per section. Writes nothing. | `settings.document_seconds_per_section` | `6.0` | NO (must be asked for) |
| Background ingest via the runtime | `src/services/documents.py:181-186` | C12 | With a runtime present the document is marked `ingesting` and the `ingest_document` gpu-lane job is enqueued; without one it ingests inline. | — | — | YES |
| Kill-safe resumable ingest job | `src/services/documents.py:321` | C12 | Re-reads the source (file OR the stored `source_text` — blobs never had a file) and replays; per-section idempotency keys skip what already landed. | — | — | YES |
| No-silent-failure statuses | `src/services/documents.py:296-315` | C12 | Every-section-failed is `failed` with a reason, not `ready` with 0 sections; partial success is `ready` plus a visible `error` string and a WARNING. | — | — | YES |
| Library listing with `enabled_here` | `src/services/documents.py:359` | C12 | Every document newest-first; with a conversation id each carries whether it is enabled there. | — | — | YES |
| Live enable/disable toggle | `src/services/documents.py:372` | C12 D3 | A document is readable only where it is currently enabled. A link row is NEVER deleted on disable — `first_enabled_at` is the promotion latch's evidence. | — | — | YES |
| Knowledge-promotion latch | `src/services/documents.py:396-404` | C12 D4 | The moment a SECOND distinct conversation enables a document, its extracted knowledge joins the graph permanently (`knowledge_shared`); the text stays opt-in forever. Irreversible, logged. | — (link count ≥ 2) | 2 | YES |
| Delete document = delete its conversation | `src/services/documents.py:411` | C12, C10 | Routes through C10's single cascade rather than being a second deletion path; also how "un-sharing" a promoted document works. | `dry_run` param | `False` | NO for dry-run |

### H. `src/services/ingestion.py` — conversation import lifecycle (F10/F14)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Start an import | `src/services/ingestion.py:62` | F10 | Validates the decay policy and path, detects the format, parses to count work, prints a cost estimate, creates the `ImportRun` and enqueues the sliced replay job. | `policy` param | `"hybrid"` | YES |
| Dry-run preview (no run row) | `src/services/ingestion.py:96` | F10 D5 | Format, conversation/turn counts, seconds estimate + human string, and the "keep the machine on / imports arrive auto-scoped" note. Creates NO ImportRun. | — | `False` | NO |
| One import at a time | `src/services/ingestion.py:100-102` | F10 rev 10 | A live `running` row raises ConflictError. | — | — | YES |
| Crashed-import reaping | `src/services/ingestion.py:47` | F10 rev 10 | A `running` row whose heartbeat is older than the window is marked `aborted` so a fresh start is not blocked; resume rides the hash ledger, not the row. | `settings.import_stale_run_seconds` | `600.0` | YES |
| Inline replay with no runtime | `src/services/ingestion.py:117-126` | F10 | Headless/test path: replay synchronously then finalize the run row. | — | — | N-A |
| Import status (one or latest + recent) | `src/services/ingestion.py:130` | F10 | Full progress dict: totals, done, skipped, failed turns, timestamps, error, report; plus the 10 most recent runs. | — | — | YES |

### I. `src/services/bookmarks.py` — turn-level control (C1/C7)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Bookmark a turn | `src/services/bookmarks.py:47` | C1 | Flags a turn bookmarked + `lossless_flag` + `decay_immune`, then enqueues `facts_extract` for its batch (priority). | — | — | YES |
| Extraction enqueue with loud failure | `src/services/bookmarks.py:38` | C7 | No runtime ⇒ an ERROR log line, never a silent skip. | — | — | YES |
| List bookmarks | `src/services/bookmarks.py:63` | C1 | All bookmarked turns, optionally conversation-scoped. | — | — | YES |
| Latest turn id | `src/services/bookmarks.py:71` | — | TUI/chat-command helper: the most recent turn id of a conversation. | — | — | YES |
| Free-text note capture (`remember_note`) | `src/services/bookmarks.py:81` | E7 spec rev 6 | Stores arbitrary text as a bookmarked, decay-immune, lossless, `inject_raw` turn in ONE dedicated deterministic-id conversation (`uuid5(NAMESPACE_URL, "ice://mcp-notes")`, scope `auto`) and enqueues codex extraction. | — | — | YES |

### J. `src/services/review.py`, `clusters.py`, `registry_svc.py`, `errors.py`

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Review queue listing by status | `src/services/review.py:35` | D8 | Statuses in play: pending, approved, rejected, plus `resolved` (agent-settled) and `stale` (C10). | — (`status="pending"`) | pending | YES |
| Approval APPLIES the item | `src/services/review.py::approve` | D1/D2 D6/G77 | `memory_slot_update` → slots service; `entity_merge` → `codex_ops.merge_entities`; `forget_request` → `apply_forget`. Refused: legacy codex conflict kinds (CODEX_V4) and `new_cluster_proposal` (retired, G77). | — | — | YES |
| Undo a self-applied decision | `src/services/review.py::undo` (REST `POST /user-control/review-queue/{id}/undo`, MCP `ice_control` `review_undo`) | G77 | Reverses one `applied` row: slot text restored (refused if the slot changed since), decision supersession cleared, entity merge unmerged. Row becomes `undone`; a second undo is refused. | — | — | YES |
| Reject (feeds the never-re-propose check) | `src/services/review.py:100` | D1 | Flips to rejected without applying; D1's detectors query rejected rows so a proposal is not re-raised. | — | — | YES |
| Explicit cluster creation | `src/services/clusters.py:12` | C5 | Creates a named `ContextCluster` by hand. | — | — | YES (REST-only) |
| Explicit turn→cluster assignment | `src/services/clusters.py:21` | C5/G29 | Writes authoritative `EpisodicClusterLink` membership and retains the legacy primary `cluster_id` pointer. Duplicate input/repeat calls do not duplicate links; `assigned` counts existing distinct turns found. | — | — | YES (REST-only) |
| fcntl-locked model registry | `src/services/registry_svc.py:19` | E7 spec §4 | The registry JSON is shared mutable state between the app and `ice-mcp`; every load-modify-save (and every read) runs inside one exclusive sidecar-lockfile lock so no reader sees a half-written file. | — | — | YES |
| Registry read / refresh / update / delete | `src/services/registry_svc.py:31,36,41,54` | — | Refresh re-populates from Ollama; updates are restricted to four fields (`topic_tags`, `intent_tags`, `confirmed`, `base_url`). | — | — | YES |
| Domain-error vocabulary | `src/services/errors.py:9-22` | E0 | `NotFoundError`/`ValidationError`/`ConflictError`; each adapter maps them (REST 404/400/409, MCP tool error, chat inline reply). Services know nothing about HTTP. | — | — | YES |

### K. `src/mcp/server.py` — ICE-as-MCP (E7)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| `ice-mcp` entrypoint, stdio or HTTP | `src/mcp/server.py:499` | E7 | `pyproject [project.scripts]` console script. stdio by default; `--http` serves streamable-http. Logging is forced to stderr because stdio transport owns stdout. | `--http` flag | stdio | NO (stdio default) |
| Postgres attach-or-boot | `src/mcp/server.py:67` | E7 D6 | If postgres answers, attach; else `docker compose up -d postgres` and wait 30 s; on failure exit nonzero printing the exact command. | — | — | YES |
| Docker linger on shutdown | `src/mcp/server.py:106-111` | E7 D6 | The core stops but docker stays up so the next session attaches instantly; `./stop_ice` remains the all-the-way-down path. | — | — | YES |
| Lease-checked runtime (standby) | `src/mcp/server.py:101`, `src/api/core.py:88` | E7 D6 | `create_core()` starts the maintenance runtime in STANDBY if the app already holds a fresh `runtime_lease` — event jobs still run, periodic dispatch stays with the owner. Never a second dispatcher. | `settings.runtime_lease_ttl_seconds` | `180.0` | YES |
| Per-call telemetry journal | `src/mcp/server.py:140` | D8/E5 | Every tool call (reads included) emits an `mcp_tool_call` structlog event — the pull-discipline measurement stream. | — | — | YES |
| Guided self-correction on bad action | `src/mcp/server.py:152` | E7 spec §4 | An unknown action raises a ValueError listing the valid actions. | — | — | YES |
| Server instructions steer pull-first behaviour | `src/mcp/server.py:116-123` | E7 | The FastMCP `instructions` string tells the calling model to call `ice_context` BEFORE grepping the codebase or asking the user. | — | — | YES |
| `ice://session-start` resource | `src/mcp/server.py::session_start` | E4, E7 | Renders slots + up to 5 registered projects' where-was-I blocks (no session summary since 2026-10-27). A broken repo warns and is skipped rather than killing the resource. | — (limit 5 projects) | 5 | YES |
| 10 tools (6 composite + 4 action-multiplexed) | `src/mcp/server.py:161-451` | E7 | See the MCP COVERAGE section below for the per-tool mapping. | — | — | YES |

### L. `src/coding/code_graph.py` — E1b static code graph

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Python AST extraction into the ONE codex | `src/coding/code_graph.py:188` | E1b (D2/D3) | Modules, classes and functions become `CodexEntity` rows with `source='static_analysis'`, canonical `"{slug}:{module}.{qualname}"` casefolded, `file_path`, `line_start/end`, `signature`, docstring FIRST LINE. Pointers, never bodies. | — | — | YES |
| Derived-memory hygiene | `src/coding/code_graph.py:1-24,288-295` | E1b | Code rows are decay-exempt, journal-free (no CodexEvents — a re-parse would bury T-track signal), keep empty aliases so chat mentions can't attach, carry NO embedding, and are excluded from conversational retrieval unless the query's project matches. | — | — | YES |
| Deterministic per-project batch id | `src/coding/code_graph.py:51` | E1b rev 5 | `uuid5("ice:code-graph:{project_id}")` — this is the "code-graph allowance" the orchestrator's `_codex_scope_sets` admits for project-scoped retrieval. | — | — | YES |
| `imports` edges | `src/coding/code_graph.py:482-486` | E1b | module → module, project-internal only. | `settings.code_graph_resolved_confidence` | `1.0` | YES |
| `calls` edges, best-effort static resolution | `src/coding/code_graph.py:403` | E1b (D2) | Resolves same-module names, `self.` methods, imported names, `module.attr` on imported project modules, and a unique-name-anywhere heuristic. No type inference. | `settings.code_graph_heuristic_confidence` | `0.6` | YES |
| Heuristic-ratio deferral signal | `src/coding/code_graph.py:387-392` | E1b rule 2b | Bootstrap logs the heuristic fraction; the ">60% ⇒ tighten to imports-only" rule is LOGGED, NOT ENFORCED. | — | — | N-A (logged only) |
| Ignore set + file cap | `src/coding/code_graph.py:44,208` | E1b spec §4 | Default ignores (.git, .venv, node_modules, models, data, logs, …) plus per-project `settings["ignore"]`; the walk refuses past the cap with a WARNING. | `settings.code_graph_max_files` | `20_000` | YES |
| Incremental delete-and-recreate sync | `src/coding/code_graph.py:317` | E1b D5 | Vanished symbols and files are hard-deleted with their edges (derived memory is regenerable); surviving canonicals update in place so ids and inbound cross-file edges stay stable. Entities flush BEFORE edges. | — | — | YES |
| Cross-process advisory lock | `src/coding/code_graph.py:330` | E11 D4 | `pg_advisory_xact_lock(hashtext(project_id))` — at most one reparse of a project at a time across app + `ice-mcp`, since the deterministic entity ids would collide. | — | — | YES |
| Syntax-error tolerance (keep the last good map) | `src/coding/code_graph.py:342-356` | E1b rev 12 | A broken file is usually mid-edit: no symbol deletions, no edge rebuild; the module entity is stamped with `parse_error` and a WARNING is logged. | — | — | YES |
| Full sync + stale sweep | `src/coding/code_graph.py:372` | E1b | Bootstrap/force-full: sync every discoverable file then drop derived rows whose file no longer exists. | — | — | YES |
| Symbol lookup rows | `src/coding/code_graph.py:498` | E1b spec §4 | Exact canonical, then `.suffix` and `:suffix` LIKE matches (escaped), shortest-name first, ≤10 rows; an attached project's rows rank first. | — | — | YES |

### M. `src/coding/reconciler.py` — E3 reconcile-on-commit + E11 reconcile-on-read

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Commit work-unit handler | `src/coding/reconciler.py:68`, registered at `src/api/core.py:94-95` | E3, C7 seam | The `commit` work unit becomes a `project_reconcile` job — nothing runs inline. Registered in `create_core()`, so BOTH boot paths (app and headless `ice-mcp`) get reconcile-on-commit. | — | — | YES |
| One reconcile pass | `src/coding/reconciler.py:99` | E3 D5 | Per commit range since `last_reconciled_commit`: changed-file incremental re-parse → hash-gated fact re-derive → task linking → cue-gated decision extraction → advance the state row. | — | — | YES |
| Unknown-base full re-parse fallback | `src/coding/reconciler.py:141-154` | E3 §4 | A force-push/history rewrite (or no anchor) falls back to a full sync + full fact derive. | — | — | YES |
| Root reachability tracking | `src/coding/reconciler.py:79` | E3 §4 | Sets/clears `project.settings["unreachable"]` so tools can say "stale" instead of silently serving an old graph. | — | — | YES |
| Commit→task linking | `src/coding/reconciler.py:167-183` | E3 D5 step 3 | The range's commits attach to the active task (or the most recent pending one), merging changed files and stamping `state.last_task_id`. | — | — | YES |
| Cue-gated decision extraction from commit messages | `src/coding/reconciler.py:187-200` | E8 | Each commit message is checked by `decision_cue`; a hit enqueues the gpu-lane `decision_extract` job. The LLM never runs in the reconcile job itself. | `settings.reconcile_max_commits_scanned` | `20` | YES |
| Poll fallback (HEAD drift + marker file) | `src/coding/reconciler.py:216` | E3 D5 | Every registered project is checked; reconciles when the hook's `$GIT_DIR/ice_pending_commit` marker exists or HEAD drifted. The ≤10-min lag path when the hook was declined. | `maintenance_intervals["project_poll"]` | `600` s | YES |
| Reconcile-on-read (working-tree freshener) | `src/coding/reconciler.py:279` | E11 | Makes the code graph match the working tree at read time — the case neither commits nor polling covers (long in-session editing with no commits). Called by the SERVICE layer only; episodic reads never trigger it. Never advances `last_reconciled_commit`. | `settings.reconcile_on_read` | `True` | **YES** |
| Freshen throttle | `src/coding/reconciler.py:294-298` | E11 | Per-process, per-project: at most one `git status` per interval under a burst of agent reads. | `settings.reconcile_on_read_min_interval_seconds` | `2.0` | YES |
| Dirty-set signature short-circuit | `src/coding/reconciler.py:266,309-312` | E11 | A sha1 over (path, mtime_ns, size) — an unchanged digest means the same edits are already in the graph, so the reparse is skipped. | — | — | YES |
| Large-dirty-set warning (not a cap) | `src/coding/reconciler.py:313-315` | E11 D5 | Warns past the threshold; deliberately never caps — a Z1 signal. | `settings.reconcile_large_dirty_set` | `50` | YES |
| Rename-aware dirty detection | `src/coding/reconciler.py:243` | E11 | `git status --porcelain` parsed so a rename contributes BOTH sides (old path deletes, new path creates); ignore-filtered, `.py` only. | — | — | YES |

### N. `src/coding/project_facts.py` — E9 derived project facts

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Six deterministic fact parsers, no LLM | `src/coding/project_facts.py:277` | E9 (D9), E6 | Each yields ONE `codex_entities` row, `entity_type='project_fact'`, `source='derived'`, structured `properties` + human `description` + file pointers. | — | — | YES |
| dependencies | `src/coding/project_facts.py:48` | E9 | `pyproject.toml` declared deps + resolved versions from `uv.lock`, plus `package.json` deps. | — | — | YES |
| db_schema | `src/coding/project_facts.py:95` | E9 | Walks every .py for `__tablename__` classes → tables, models, columns, file; plus the computed alembic head. | — | — | YES |
| commands | `src/coding/project_facts.py:150` | E9 | Makefile targets, npm scripts, pyproject entry points. | — | — | YES |
| config_surface (KEY NAMES ONLY) | `src/coding/project_facts.py:183` | E9 D9 | `BaseSettings` field names + `.env`/`.env.example` key names. Values are NEVER stored. | — | — | YES |
| infrastructure | `src/coding/project_facts.py:217` | E9 | Regex-parses docker-compose (no yaml dependency) into services with images and ports. | — | — | YES |
| data_shapes | `src/coding/project_facts.py:255` | E9 | Top-level keys of up to 10 `*schema*.json` files under 200 kB. | — | — | YES |
| Content-hash gating + changed-file skip | `src/coding/project_facts.py:287,297` | E9, E3 D5 step 2 | On the reconcile path, parsers whose source files did not change AND whose unit exists are skipped; the sha256 over the source files gates the write either way. A parser that now returns nothing DELETES its stale unit. | — | — | YES |
| Parser failure isolation | `src/coding/project_facts.py:315-320` | E9 | One throwing parser logs a WARNING and the other five still run. | — | — | YES |

### O. `src/ingestion/` — conversation import (F10) + raw slicing (F14)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Replay engine (history lives through the pipeline) | `src/ingestion/importer.py:142` | F10 D1 | Per turn pair: store the episodic turn with its ORIGINAL timestamp + gap-derived session, run the REAL `evaluate_turn` post-flight chain (density → summary → facts → procedural → decision), then cluster the conversation and summarise at the end. Mature memory, not an archive. | — | — | YES |
| Four decay policies | `src/ingestion/importer.py:62` | F10 | `hybrid` (default: ≤30 d preserved + 14 d immunity, older fast-forwarded with aging counted from the threshold so there is no cliff), `preserve`, `fast_forward`, `fresh`. Fast-forwarded scores floor at the cold threshold — the importer never deletes a row it just created. | `settings.import_recent_days` / `import_immune_window_days` / `decay_daily_unaccessed` / `decay_daily_creative` / `decay_cold_threshold` / `decay_creative_floor` | 30 / 14 / 0.95 / 0.99 / 0.05 / 0.3 | YES |
| Two-level idempotency (resume) | `src/ingestion/importer.py:132,180-190,258` | F10 D4/D8 | A fully-replayed conversation is recorded by content hash and skipped; a mid-conversation kill re-runs it and per-turn keys dedupe. Deterministic conversation ids via `uuid5(NS_ICE_IMPORT, provider:source_id)`. | — | — | YES |
| Message merge + user→assistant pairing | `src/ingestion/importer.py:101` | F10 rev 13 | Consecutive same-role messages merge with `\n\n`; a trailing user turn pairs with an empty assistant half; a leading assistant turn is skipped and COUNTED in the report. | — | — | YES |
| Yield-to-live-chat gate | `src/ingestion/importer.py:219-223` | F10 | The engine sleeps between turns while `runtime.generation_in_flight` — never replays into the pipeline behind a live stream. | — | — | YES |
| Self-re-enqueueing sliced job | `src/ingestion/importer.py:369` | F10 rev 9 | Each `import_replay` dispatch replays one slice then re-enqueues the next, so an hours-long import never starves live chat. End-of-run summaries fire only on the final slice. | `settings.import_slice_budget_seconds` | `600.0` | YES |
| Per-turn failure isolation | `src/ingestion/importer.py:241-245` | F10 | One bad turn rolls back and increments `failed_turns`; the run continues. | — | — | YES |
| Ghost-conversation override | `src/ingestion/importer.py:196-198` | C12b | `conversation_id_override` replays a single source into an already-created conversation — how a pasted chat log becomes a document-owned ghost conversation. | — | — | YES |
| ChatGPT export adapter | `src/ingestion/formats.py:148` | F10 D2 | Mapping tree walked parent-ward from `current_node`; other branches counted (`branch_messages_skipped`), not imported; hidden messages dropped. | — | — | YES |
| Claude export adapter | `src/ingestion/formats.py:215` | F10 rev 6 | `chat_messages` includes abandoned edit branches; the live path is the parent chain from the latest-created message. Flat `text` preferred over block join. | — | — | YES |
| DeepSeek export adapter | `src/ingestion/formats.py:291` | F10 rev 5 | Mapping tree with NO `current_node` — at a branch, follow the child whose subtree holds the latest `inserted_at`. REQUEST/RESPONSE fragments only; THINK/SEARCH/TOOL_* dropped. | — | — | YES |
| Generic JSONL adapter (two shapes) | `src/ingestion/formats.py:360` | F10 rev 7 | `{role, content, timestamp}` per line, OR the pair shape `{prompt, response, timestamp}` — the shape ICE's own historical exports use. Groups by `conversation`/`conversation_id`. | — | — | YES |
| Format sniffing | `src/ingestion/formats.py:430` | F10 D2 | Extension + first-byte + structure detection; unknown structure raises an error NAMING every supported shape. `.txt`/non-JSON routes to the raw slicer. | — | — | YES |
| Timestamp synthesis with honesty flags | `src/ingestion/formats.py:102` | F10 §3, T-honesty | Forward/back-fills missing times from anchors, end-anchors when there are none at all, clamps inverted times monotonically, and flags `ts_synthesized` for the report. | — | — | YES |
| Raw-dump slicing v2 (seam reconciliation) | `src/ingestion/raw_slicer.py:164` | F14 D6 | Overlapping word-window slices, one bg-model turn extraction per slice, then ONE open seam call per adjacent pair that sees A's tail + B's head + the raw overlap and returns the corrected boundary. Replaces the v1 "amnesia method" cold guessing. | `settings.raw_slice_tokens` / `raw_slice_overlap_words` / `raw_slice_seam_turns` | `2667` / `200` / `3` | YES |
| Cross-dump dedup + synthetic times ending at mtime | `src/ingestion/raw_slicer.py:138,152` | F14 | Normalized-alnum dedup sweep; timestamps spaced 1/min backwards from the file mtime, every turn flagged `ts_synthetic` so T-timelines caveat those dates. | — | — | YES |
| Loud unparseable-slice fallback | `src/ingestion/raw_slicer.py:84` | F14, G29 | On any parse failure the whole slice is stored as ONE user turn — and says so at WARNING, because a silent failure turns a conversation into an undifferentiated blob. Uses G29's shared `parse_array` salvage. | — | — | YES |

### P. `src/ingestion/documents/` — document ingestion (C12)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| A document IS a conversation | `src/ingestion/documents/ingest.py:84` | C12 | Sections become turns of the document's own conversation, so C6 scoping, C4 summaries, C2/C3 chunk retrieval, C5 clustering and the codex/procedural chain all apply for free. No new retrieval leg. | — | — | YES |
| Section building via the shared chunker | `src/ingestion/documents/ingest.py:47` | C12, C2/C3 | Blocks → sections with the shared sentence/code-aware greedy packer. Two blocks are NEVER merged, so a section never straddles a page/slide/heading/sheet. | — | — | YES |
| Provenance header inside `raw_text` | `src/ingestion/documents/ingest.py:64` | C12 | `[title · p.7 · section 3/40]` rides inside the stored text so BM25 finds the filename, the assembler renders it unchanged, and re-embed reproduces it deterministically. | — | — | YES |
| Per-section idempotency + slice deadline | `src/ingestion/documents/ingest.py:78,112` | C12 | A crash costs only uncommitted sections; a deadline ends a slice with `complete: False` for the job to re-enqueue. | — | — | YES |
| Sections deliberately NOT flagged `is_document` | `src/ingestion/documents/ingest.py:167-179` | C12 trap 1 | The vector leg excludes `is_document` rows expecting chunks instead — but a section is already chunk-sized so no chunks exist, and the row would be represented nowhere. | — | — | YES |
| One-sitting section timestamps | `src/ingestion/documents/ingest.py:123` | C12, C5 | Sections stamped seconds apart so `resolve_session_id` keeps them in one session and C5's session affinity clusters them together. | `settings.document_section_seconds` | `1` | YES |
| Model-based document/transcript detection | `src/ingestion/documents/kind.py:91` | C12 D6, G28 | Head+middle+tail sample judged by the background model (STRUCTURE of the exchange, not speaker labels) — explicitly replacing `raw_text.count("Assistant:") >= 3`. Enum-constrained response, bare top-level enum (an object wrapper truncated every answer). | `settings.document_blob_kind_sample_chars` | `1500` | YES |
| Asymmetric failure default | `src/ingestion/documents/kind.py:91-125` | C12 D6 | Any model failure ⇒ DOCUMENT, deliberately: a document run through the slicer is MANGLED (invented turns stored as memory), a transcript ingested as a document only loses role structure. | — | DOCUMENT | YES |
| Swappable extraction engine | `src/ingestion/documents/extract.py:31` | C12 D10, Track F | `builtin` = the pure-python parsers. `tika`/`docling` are the reserved OCR-container branches. | `settings.document_extraction_engine` | `"builtin"` | YES (builtin); tika/docling **NO** |
| Format parsers | `src/ingestion/documents/parsers.py:120-346` | C12 D9 | pdf (pypdf, per-page blocks), docx (heading-grouped + tables), pptx (per slide incl. speaker notes), xlsx (per sheet), csv/tsv (delimiter-sniffed), html (bs4), plain text + ~45 source extensions. | — | — | YES |
| Scanned PDFs REFUSED, not silently empty | `src/ingestion/documents/parsers.py:151-156` | C12 D9 | 0 extracted characters raises with the page count and points at the Track F OCR item. | — | — | YES |
| Explicit unsupported-format refusals | `src/ingestion/documents/parsers.py:68,101` | C12 D9 | .doc/.rtf/.odt/.epub/images refuse with a message naming what IS supported. | — | — | YES |
| Tables DESCRIBED, not dumped | `src/ingestion/documents/parsers.py:245,271` | C12 D11 | Schema + per-column stats (min/max/mean, date range, top distinct values, null count) plus a deterministic head+spread row sample as markdown — deterministic so re-ingest keeps the same idempotency keys. | `settings.document_table_sample_rows` / `document_table_max_render_cols` / `document_table_top_values` | `50` / `30` / `5` | YES |
| Watch folder (`ingest_inbox/`) | `src/ingestion/documents/watch_folder.py:63` | C12, G13 | A cadence runtime job (the honest replacement for the never-started `drop_zone.py` watchdog, which also loaded a SECOND classifier). Scans, ingests through the document service, moves to `processed/` or `failed/`. Dropped files are enabled in NO conversation. | `maintenance_intervals["ingest_folder"]` / `settings.document_watch_files_per_run` | `900` s / `1` file | YES |
| Settling check before ingesting | `src/ingestion/documents/watch_folder.py:41` | C12 | A file whose mtime is younger than 5 s is still being written and is skipped. | — (`min_age_seconds=5.0`) | 5.0 s | YES |

### Q. `src/paths.py` — install-root anchoring (G31)

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| One install root for ICE's own artifacts | `src/paths.py:76` | G31, TRAPS #10 | `REPO_ROOT` resolved once at import from `src/paths.py`'s parents — closes the class of bug where `.env`, the model registry, the NER checkpoint, the classifier checkpoint and the label schema resolved against the CWD and silently fell back (a 52.7→34.1 entity-count drop and a `qwen2.5:7b` word-salad fallback both traced here). | — | — | YES |
| `ICE_HOME` override | `src/paths.py:61` | G31, E7, Track F | The ONE override, resolved before import, for Track F's packaged app and the headless `ice-mcp` boot. | `ICE_HOME` env var | unset | **NO** |
| The rule: ICE artifacts anchored, USER material not | `src/paths.py:35-39` | G31 | `coding/project_facts.py` and `coding/code_graph.py` walk a repo the user points ICE at — anchoring those would be a bug, not a fix. | — | — | YES |

---

## 1. MCP COVERAGE

### Per-tool mapping (tool → service function → capabilities reached)

| MCP tool / action | Calls | Capabilities reached |
|---|---|---|
| `ice_context(task, conversation_id, budget, project)` | `mcp/server.py:161`, `retrieval_svc.context_for` | The whole retrieval stack. Optional `conversation_id` resolves that conversation's scope; optional `project` selects one registered project's eligible chats and their enabled documents as a closed set. They cannot both be supplied. A resolved project enables only its own E8 constraints and E11 working-tree freshen; neither selector leaves shared non-private retrieval without project decisions. |
| `ice_why(name)` | `graph_svc.entity_view` + `graph_svc.entity_timeline` (`server.py:182-183`) | The entity's current and replaced facts, aliases, properties, ≤20 links + ≤20 backlinks, and its replaced-fact timeline (CODEX_V4). |
| `ice_recent(conversation_id, limit, project)` | `retrieval_svc.recent_turns` (`server.py:196`) | Recent episodic turns, G16 privacy-guarded; project mode spans all of a project's conversations. |
| `ice_conventions()` | `retrieval_svc.conventions` (`server.py:206`) | Active procedural patterns with confidence + reinforcement counts. |
| `ice_where(symbol, project)` | `graph_svc.where_symbol` → `code_graph.where_symbol_rows` (`server.py:219`) | E1b code graph (file:line, signature, docstring), codex name/alias fallback, **and an E11 working-tree reparse of the resolved project (a WRITE)**. |
| `ice_remember(text, target)` | `bookmarks_svc.remember_note` OR `slots_svc.append_to_slot` (`server.py:232-233`) | Bookmarked/decay-immune/lossless note in the MCP-notes conversation **plus a `facts_extract` job enqueue**; or a versioned, G14-capped slot append recorded as `mcp_edit`. |
| `ice_slots(list/get/set)` | `slots_svc.list_slots` / `get_slot` / `update_slot` (`server.py:258-268`) | All three C9 tiers, with `projects_svc.resolve_project` for the project tier. **No `initialize` action.** |
| `ice_graph(view/edit/edges/timeline/diff)` | `graph_svc.entity_view` / `entity_edit` / `edges_list` / `entity_timeline` / `entity_diff` (`server.py:284-292`) | Full codex read surface + the journaled description write (`source="mcp_edit"`, derived payload regenerated). |
| `ice_bookmarks(list/add)` | `bookmarks_svc.list_bookmarks` / `bookmark_turn` (`server.py:448-450`) | Bookmark listing; bookmarking promotes to lossless + decay-immune **and enqueues `facts_extract`**. |
| `ice_control` — 26 actions (`server.py:344-426`) | see below | The control plane. |

`ice_control` actions and their targets: `scope_get`/`scope_set` → `scoping_svc`;
`review_list`/`review_approve`/`review_reject` → `review_svc` (approve APPLIES:
slot updates, cluster creation, entity merges, forget; legacy edge-conflict items refuse as archived);
`registry_view`/`registry_edit` → `registry_svc`; `project_register`,
`project_list`, `project_status`, `project_goal` → `projects_svc`;
`project_reconcile` → `coding.reconciler.reconcile_project` directly; `arch_doc`
→ `graph_svc.render_architecture_doc`; `decisions_list`/`decisions_add`,
`task_add`/`task_list`/`task_status` → `projects_svc`; `delete_conversation`,
`forget_propose` → `conversations_svc`; `import_status` → `ingestion_svc`;
`document_list`/`document_status`/`document_add`/`document_enable`/`document_disable`
→ `documents_svc`.

### Reachable ONLY through the HTTP proxy / REST / CLI — NOT through MCP

1. **The entire chat pipeline.** `POST /v1/chat/completions` is the only path that
   classifies a live turn, assembles a prompt (`prompt_assembler.py`), routes to a
   model, streams, stores the turn (`main.py:213 store_turn_async`) and enqueues
   `post_flight` (`main.py:331`). MCP has no equivalent — see the write-path answer below.
2. **C11 chat commands** (`/remember`, `/slots`, `/bookmark`, `/search`, `/scope`,
   `/forget`, `/delete-conversation`) — `src/api/chat_commands.py:45`. They reach the same
   services, but only from inside a chat message.
3. **Starting an import.** `POST /user-control/import` (`user_control.py:190`) and
   `scripts/ice_replay_import.py`. MCP exposes `import_status` only — its own docstring
   says so (`server.py:330`).
4. **Deleting a document.** `DELETE /user-control/documents/{id}` (`user_control.py:250`).
   No MCP action.
5. **Slot initialization.** `POST /memory-slots/initialize` (`memory_slots.py:81`).
6. **Manual label correction (C3).** `POST /user-control/batch/override-tags`
   (`user_control.py:110`) — the curated-label feed for fine-tuning.
7. **Explicit cluster creation and turn assignment (C5).**
   `POST /user-control/clusters`, `PUT /user-control/clusters/{id}/assign`
   (`user_control.py:163,167`).
8. **Model registry refresh and delete.** `POST /user-control/model-registry/refresh`,
   `DELETE /user-control/model-registry/{name}` (`user_control.py:273,282`). MCP has view
   and edit only.
9. **The commit-notification endpoint.** `POST /user-control/projects/{ref}/commit`
   (`user_control.py:146`) — the git hook's target.
10. **Latest-turn lookup.** `GET /user-control/conversations/{id}/latest-turn`
    (`user_control.py:260`).
11. **CLI-only front doors:** `scripts/register_project.py` (which, unlike MCP, *requires*
    an explicit `--hook`/`--no-hook` choice), `scripts/ice_add_document.py`,
    `scripts/ice_replay_import.py`.

### Reachable ONLY through MCP — NOT through the HTTP proxy

1. **The whole codex-graph read/write surface.** `ice_graph` view/edit/edges/timeline/diff
   and `ice_why`. There is NO REST router for `services/graph.py` — `entity_view`,
   `entity_edit`, `edges_list`, `entity_timeline`, `entity_diff` are referenced only from
   `src/mcp/server.py`.
2. **Symbol lookup (`ice_where`).** `where_symbol` has exactly one caller: `server.py:219`.
3. **The rendered architecture document.** `render_architecture_doc` has exactly one
   caller: `server.py:380`.
4. **Everything in the project/coding control plane except the commit hook endpoint:**
   `project_register`, `project_list`, `project_status`, `project_goal`,
   `project_reconcile`, `decisions_list`, `decisions_add`, `task_add`, `task_list`,
   `task_status`. No REST equivalents exist (only `scripts/register_project.py` covers
   registration).
5. **Review REJECT.** REST has `POST /review-queue/{id}/approve` but no reject endpoint;
   `review_svc.reject` is reachable only via `ice_control action="review_reject"`.
6. **The session-start welcome-back block over ALL projects.** `ice://session-start`
   (`server.py:479`) is the only caller of `retrieval_svc.session_start_block`. (The chat
   path injects only the *current* project's block via `chat_session_start`.)
7. **`ice_remember` note capture.** `bookmarks_svc.remember_note` has one caller,
   `server.py:232` — REST can bookmark an existing *turn* but cannot store a free-text note.
8. **`ice_context` / `ice_recent` / `ice_conventions` as APIs.** `context_for` is otherwise
   reachable only from inside a chat message (`/search`); `recent_turns` and `conventions`
   have no REST endpoint at all.

### Does MCP trigger the write / extraction path?

**No, it is not read-mostly — it writes a great deal, but it never runs the
chat-turn post-flight.** Concretely:

*Extraction/pipeline work MCP DOES trigger:*
- `ice_bookmarks action="add"` → `bookmark_turn` → `runtime.enqueue("facts_extract", priority=True)` (`bookmarks.py`) — the standalone facts stage.
- `ice_remember target="bookmark"` → `remember_note` → writes a new `EpisodicMemory` row and enqueues the same `facts_extract` job.
- `ice_control action="document_add"` → `documents_svc.add_document` → runtime job `ingest_document` → `ingest_document()` → **`post_flight.evaluate_turn` per section** (`ingest.py:129`), i.e. the FULL chain: density → summary → facts → procedural → decision, plus clustering and the conversation summary. A `transcript` blob additionally runs the F14 bg-model slicer and `importer.import_conversations`, which also calls `evaluate_turn` per turn.
- `ice_control action="project_register"` / `project_reconcile` → full code-graph write, fact derivation, and `runtime.enqueue("decision_extract", ...)` — an LLM stage.
- `ice_context` (project-scoped) and `ice_where` → `freshen_working_tree` → `CodeExtractor.sync_files`, which **writes and deletes codex entities and edges under an advisory lock**. Two nominally "read" tools mutate the graph.

*Other direct writes:* `ice_slots set`, `ice_remember` slot branch, `ice_graph edit`
(journaled CodexEvent, `source="mcp_edit"`), `ice_control scope_set` (including the G16
`is_private` re-sync across every turn of a conversation), `review_approve` (merges
entities, expires edges, applies `/forget`, writes slots, creates clusters),
`delete_conversation` (destructive, dry-run available), `forget_propose` (queues),
`document_enable` (can permanently trip the irreversible knowledge-promotion latch),
`registry_edit`, all task/decision/goal writes.

*What MCP CANNOT do:* store a live chat turn. There is no MCP tool that takes a
prompt+response pair, stores an `EpisodicMemory` row for it, and enqueues the
`post_flight` job — that path exists only in `main.py:213/331`. So the answer is:
**MCP reaches the extraction machinery through three side doors (bookmark, note,
document/transcript ingest) and through the coding core, but the conversational
write path itself is proxy-only.**

---

## 2. THE CODING CORE (`src/coding/`, ~1,200 lines)

**What it is.** A per-project static map of the user's own repositories, stored in
the SAME codex tables as conversational memory but namespaced and marked
`source='static_analysis'` (code symbols) or `source='derived'` (project facts).
Three files:

- **`code_graph.py` (537 lines, E1b).** A Python `ast` extractor. Modules, classes,
  functions become `CodexEntity` rows keyed `"{project_slug}:{module}.{qualname}"`
  (casefolded), carrying `file_path`, `line_start/end`, `signature`, and the docstring's
  first line — **pointers, never bodies**. Two edge types: `imports` (module→module,
  project-internal) and `calls` (resolved statically: same-module names, `self.` methods,
  imported names, `module.attr` on imported project modules, plus a unique-name-anywhere
  heuristic), tagged `extraction_confidence` 1.0 or 0.6. Rows are decay-exempt,
  journal-free (no CodexEvents), embedding-free, alias-free, and share one deterministic
  per-project batch id that is exactly what the retrieval orchestrator's
  `_codex_scope_sets` admits for project-scoped queries.
- **`project_facts.py` (352 lines, E9).** Six deterministic no-LLM parsers producing one
  `project_fact` entity each: dependencies (+resolved versions from `uv.lock`), db_schema
  (ORM tables/columns + alembic head), commands (make targets, npm scripts, entry points),
  config_surface (**key names only — values are never stored**), infrastructure (compose
  services/images/ports), data_shapes (`*schema*.json` top-level keys). Writes are
  content-hash gated; a parser that stops returning anything deletes its stale unit.
- **`reconciler.py` (320 lines, E3 + E11).** Keeps the map in step with reality via three
  triggers (below).

**How it is triggered — all three paths are wired and live:**

1. **On commit (the design).** A consent-installed `post-commit` hook curls
   `POST /user-control/projects/{id}/commit` → `projects_svc.notify_commit` →
   `runtime.notify_work_unit("commit", …)` → the handler registered at
   `src/api/core.py:94-95` → the `project_reconcile` cpu-lane job. If the POST fails the
   hook writes `$GIT_DIR/ice_pending_commit`. **The hook is OFF by default** —
   `install_git_hook=False` (`projects.py:86`); the MCP tool description explicitly says
   to ask the user first.
2. **On a poll (the fallback).** `project_poll` runs every 600 s
   (`config.py:107`), reconciling any project with a marker file or HEAD drift.
   This is on by default and is what makes the core work with no hook.
3. **On a read (E11, on by default).** `freshen_working_tree` is called from the SERVICE
   layer — `graph.where_symbol` (`graph.py:189-192`), `retrieval_svc.context_for` under a
   project scope (`retrieval_svc.py:131-142`), and the arch-doc render (`graph.py:217`) —
   so every adapter inherits it and episodic reads never pay for it. Cheap gate
   (`git status --porcelain`) → 2 s throttle → mtime/size signature short-circuit → the
   same incremental `sync_files`. It never advances `last_reconciled_commit`.

**What a reconcile pass does** (`reconciler.py:99`): changed-file incremental re-parse →
hash-gated fact re-derive → link the range's commits to the active task (falling back to
the newest pending one) → run `decision_cue` over up to 20 commit messages and enqueue
the gpu-lane `decision_extract` for hits → advance `ProjectState`. Unknown base
(force-push/history rewrite) falls back to a full re-parse. An unreachable root sets
`project.settings["unreachable"]`, which `project_status` and the arch-doc render both
surface rather than silently serving a stale graph.

**What is reachable and how:** everything above is reachable through
`ice_control` (`project_register`, `project_reconcile`, `project_status`, `arch_doc`,
`decisions_*`, `task_*`) and through `ice_where`/`ice_context`; registration is also
available as `scripts/register_project.py`. The commit endpoint is the one REST surface.
The payoff surfaces are: `ice_where` (file:line answers), E8 constraint injection into
explicit pulls (`retrieval_svc.py:36`), the E4 where-was-I block on `ice://session-start`,
and the rendered architecture doc.

**What is dormant:**
- `replay_git_log` — accepted, stored, echoed, read by nothing (see DEAD OR INERT).
- The heuristic-ratio tightening rule (`code_graph.py:387-392`) is logged, never enforced.
- Only Python is implemented; the `CodeExtractor` class is explicitly the language seam
  for a future tree-sitter extractor (`code_graph.py:22-24`).
- `origin="project"` is a valid document origin (`documents.py:38`) that no caller ever
  passes — the project↔document link is declared but unused.

---

## DEAD OR INERT

| Thing | Where | Evidence |
|---|---|---|
| `replay_git_log` git-log replay | `src/services/projects.py:86,108,135`; `src/mcp/server.py:368`; `scripts/register_project.py:42` | The flag is written into `project.settings["replay_git_log"]` and echoed in the report. `grep -rn replay_git_log src/ scripts/` returns only the writes — **nothing ever reads the key**. Its own docstring says "honored when F10's importer lands". |
| `tika` and `docling` extraction engines | `src/ingestion/documents/extract.py:23,40-45` | `extract()` raises `NotImplementedError` for any engine that is not `builtin`. Setting `document_extraction_engine` to either makes every document ingest fail. |
| Heuristic-ratio "tighten to imports-only" rule | `src/coding/code_graph.py:387-392` | The ratio is computed and logged; the comment says "Logged, not enforced". No branch consumes it. |
| `origin="project"` document origin | `src/services/documents.py:38` | Present in the `ORIGINS` tuple. Grep across `src/` and `scripts/` finds only `origin="watch_folder"` and the default `"upload"` ever passed. `"paste"` likewise has no caller. |
| `ICE_HOME` override | `src/paths.py:61-63` | Read once at import; unset in this repo. Live only for Track F's packaged app / a relocated install. |
| Non-Python languages in the code graph | `src/coding/code_graph.py:22-24,208` | `iter_python_files` globs `*.py` only; the tree-sitter seam is a comment. |
| `--http` MCP transport | `src/mcp/server.py:503,511` | Implemented, but stdio is the default and the harness path; nothing else in the repo uses streamable-http. |
| Review-queue REJECT over REST | `src/api/routers/user_control.py:176-183` | `approve` has an endpoint, `reject` does not. `review_svc.reject` is MCP-only. |
| `parent_message_id` branching seam | `src/memory/models.py:75` | Nullable self-FK; no chat/import-ingestion writer or retrieval traversal. State-copy portability can round-trip externally populated links, but provider conversation imports flatten branches. Cold rows do not carry the pointer. v3 working store audit 2026-09-23: 0/180 non-NULL; do not credit it as active lineage. In `ice-server` versions of a chat are conversations instead (R3 piece 1.8). |
| `install_git_hook` | `src/services/projects.py:86,122` | Default `False`; the MCP description tells the model to ask first. The 10-min poll is what actually runs unless the user opts in. |

---

## SURPRISES

**More complete than expected**

- **The C10 deletion cascade is exhaustive and honest.** 15 stores enumerated, a manifest
  identical between dry-run and real runs, corroboration analysis so a fact supported by
  another conversation survives, user-authored notes protected from cascade, husking rather
  than hard-deleting entities so the audit trail lives, and a hard-coded caveat string
  admitting logs are not redacted. `conversations.py` is 561 lines for one delete.
- **The document subsystem is a full second ingestion pipeline**, not a file store: 6
  format families, described-not-dumped tables with column statistics, scanned-PDF
  refusal, a model-based document/transcript decision that explicitly obeys the G28
  invariance rule, a live per-conversation enable toggle, an irreversible
  knowledge-promotion latch, and a watch folder wired into the runtime cadence.
- **E11 reconcile-on-read is ON by default and mutates the graph from read paths.**
  `ice_where` and a project-scoped `ice_context` reparse the working tree under a Postgres
  advisory lock before answering. Cheap-gated and throttled, but it means two "read" tools
  are writers — worth knowing for any experiment that counts writes.
- **Three format adapters were reverse-engineered from real exports**, including Claude's
  edit-branch structure and DeepSeek's `current_node`-less tree, each with a
  `branch_messages_skipped` count so nothing silently disappears.
- **`ice-mcp` boots the whole stack itself** (docker compose up, lease-checked runtime,
  standby coordination with the app) — it is a real second entrypoint, not a shim.

**Less complete than expected**

- **REST and MCP have diverged badly.** The graph surface, symbol lookup, arch doc, all
  project/task/decision operations, review-reject, session-start and free-text notes are
  MCP-ONLY; import-start, document-delete, slot-initialize, label correction, cluster CRUD
  and registry refresh/delete are REST-ONLY. Neither adapter is a superset. A Track F UI
  built on REST would be missing the entire coding core.
- **`constraints_for_task` (E8's do-not-touch payoff) fires only on project-scoped
  EXPLICIT pulls.** Its single caller is `context_for` in `retrieval_svc.py`, and
  `main.py` calls the orchestrator directly. A constraint reaches a coding agent
  via `ice_context` or `/search` when that pull resolves the matching project;
  projectless pulls and ordinary chat turns do not receive it.
- **`services/documents.py` hosts a runtime job.** `JOBS["ingest_document"]` points at
  `src.services.documents:run_document_ingest` (`runtime.py:111`) — the only place the
  supposedly HTTP-free service layer is also a worker entry point.
- **Manual cluster assignment now writes the membership link** used by retrieval
  and clustering, retaining the legacy primary pointer for compatibility.
- **The `full_sync` path re-walks the entire tree twice on registration**
  (`code_graph.py:372` then `project_facts.derive_project_facts`, which does its own
  `rglob("*.py")` twice more in `_parse_db_schema` and `_parse_config_surface`) — four
  full tree walks to register one project.

---

## Corrections — 2026-08-16

The inventory was built 2026-08-15 and this session changed or disproved several
entries. **Where this section conflicts with the tables above, this section
wins; where it conflicts with the code, the code wins.**

| Entry above | Correction |
|---|---|
| Per-leg attribution readable only inside the coverage path | **Fixed.** `producing_legs` now rides on `leg_budget_share`, which fires on every retrieval. Also completes G46's second half — `_apply_rrf` stamped only the FIRST leg, so `bm25` (first in the dict) masked vector; legs now join as `bm25+vector`. What read as `{'bm25': 4}` is really `{'bm25+vector': 4}`. |
| Maintenance agent Tier-0 name-collision channel is structurally impossible | **Fixed.** Replaced with `merge_key()` — casefold, split digit/letter runs, collapse separator punctuation, **token order preserved**. 20 real groups on the seeded arm. Sorting tokens adds 11 groups of which two are converses. |
| `codex_node_promotion` default OFF | Still OFF, and now known **inert**: 0 `entity_merged` events across a 586-turn run. Every promotion candidate was an in-flight endpoint; the guard fired 98 times. |
| `PROPERTY_RELATIONS` (51 words) described as a gate | **Not a gate.** 50 edges use property relations against 9,602 open-vocabulary ones, and open-vocab facts render identically in the context payload. It is a storage *style*. The earlier claim that it destroyed facts is withdrawn. |
| Relation supersession | **Changed.** `handle_triplet` superseded whenever a relation was absent from `MULTI_VALUED_RELATIONS`, so every open-vocabulary relation retired its predecessor. Now supersedes only for relations *known* single-valued. |
| `codex_relation_canonical_threshold` 0.82 | **Now 0.90**, and `known_relations()` is fed forward within a turn. |
| Procedural `is_active` requires `reinforcement_count >= 3` | **Second path added:** `procedural_min_cited_turns` (10). 29 of 61 patterns on the existing arm would activate, against 1 today. |
| `is_unusable_entity_name` refuses non-alphabetic names | **Changed.** Now refuses only names with no letter **and** no digit. It was deleting 94 numeric entities per run — years, GPAs, scores. |

### New in this session

> ⚠ **CODEX_V4 (2026-10-16): the edge / claim / extractor rows in this dated section describe deleted code** (ledger: [CLEANUP.md](CLEANUP.md); code at `8079eb2`). The live codex is §3 (write) and §8 (read) above. Rows about other subsystems still hold.

| Feature | Where | Roadmap id | What it does | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Fragment origin provenance | `src/retrieval/orchestrator.py:84`, `src/retrieval/evolution.py:75` | G48b | Carries source-turn IDs on codex, procedural and timeline fragments. A timeline credits only visible originals behind its displayed lines after length caps and scope filtering. The typed scorer records the first earning leg at its actual final-prompt rank. | — | — | YES |
| Clause-shaped relation demotion | `src/workers/codex_extractor.py` | G49 | A relation longer than N words is demoted, never dropped. | `codex_relation_max_words` | `5` | YES |
| Deterministic entity merge key | `src/workers/maintenance_agent.py` | G50 | Tier-0 auto-merge of spelling variants with no model and no review. | — | — | YES |
| In-flight endpoint protection | `src/workers/codex_extractor.py` | G44 | Stops promotion deleting the endpoint of the triplet being written. Fired 98 times in 586 turns. | — | — | YES |
| Z2-mini answer harness | `scripts/z1/answer_probes.py` | Z2 | Retrieve → assemble → generate an answer. The half no recall number measures. | — | — | N-A |
| Paired blind judge | `scripts/z1/judge_answers.py` | Z2 | Head-to-head arm comparison with a fixed reason taxonomy; writes partial state after every probe. | — | — | N-A |

| Bounded reconciliation source | `src/workers/codex_extractor.py::make_llm_reconciler` | G62 | Complete source input or explicit review; exact complete decision parsing. | `codex_reconcile_input_tokens` | `8192` | YES |

| Explicit conflict resolution | `src/services/review.py::approve`, REST review approval, MCP `ice_control` | G62 | `keep_edge_ids` explicitly retains both/one/neither; validates pair, journals expiries, refreshes payloads. | — | — | YES |

| Writer-supplied speaker boundaries | `src/memory/source.py`, API/import/document/note writers; recent prompt reader | G76 | Raw hash plus role offsets prevent quoted role markers from changing authorship. Legacy/malformed metadata yields unknown. Preserved through cold lifecycle. Attributed sentence extraction consumes these boundaries. | — | — | YES for new writes/raw recent reads |

### v3 selected-context retention (2026-09-13)

> ⚠ **CODEX_V4 (2026-10-16): the edge / claim / extractor rows in this dated section describe deleted code** (ledger: [CLEANUP.md](CLEANUP.md); code at `8079eb2`). The live codex is §3 (write) and §8 (read) above. Rows about other subsystems still hold.

| Feature | Implementation | Control/default | Active |
|---|---|---|---|
| Exact fact exposure | `memory/usage.py`, chat after evidence eviction and explicit context service; unique rendered `origin_edge_ids` increment usage and last-access time | `retrieval_strengthen_writes=True`, `codex_retention_increment=0.15`, `codex_retention_cap=10` | YES; prepared/returned context, not answer use; cached note-only edges not attributed yet |
| Bounded retention ranking | `_edge_trust`: extraction quality gates entry, then retention/recency ranks; quiet supported edges remain eligible | `codex_retention_rank_weight=0.5` | YES; not calibrated truth |
| Distinct source observation | `_observe_edge` ignores repeated original/observed batch; another batch may promote pending status | `observed_batches`, separate from usage | YES; source-role independence still requires claim repair |

### v3 attributed sentence claims (2026-09-14)

> ⚠ **CODEX_V4 (2026-10-16): the edge / claim / extractor rows in this dated section describe deleted code** (ledger: [CLEANUP.md](CLEANUP.md); code at `8079eb2`). The live codex is §3 (write) and §8 (read) above. Rows about other subsystems still hold.

| Feature | Implementation | Control/default | Active |
|---|---|---|---|
| Source sentences independent of entity recognition | `CodexClaim`, `CodexClaimLink`; extractor template includes exact `source_sentence`, role units processed independently, paragraph context retained; native1024 embedding + lexical index. In template mode explicit nullable subject/relation/object fields with an original quote (literal or uniquely resolved by case/whitespace alignment back to original bytes) become a source-only claim, never a graph assertion; all keys required, other nonnull fields nonblank strings, malformed fields retry; unsupported quotes preserve original evidence without graph writes. | `codex_sentence_claims=True` | YES for new extraction; no automatic legacy backfill |
| Direct claim search | `orchestrator._codex_claims` in normal and wide-net paths, before global reranker/packing; source/hash/privacy/scope checked. Approved2026-10-11 warm-link/preserved-cold membership projection uses the existing positive/exclusion filters and warm precedence.38 deployed native controls and six paired actual warm reads pass; complete qualified role unit survives budget pressure | `codex_claim_candidate_limit=64`; existing RRF constant | YES for eligible warm/cold sources; constrained NULL-unknown cold membership withheld, known-empty preserved. No new model/cap/trust change |
| Exact claim/source containment | `orchestrator._enforce_token_budget` using `ContextFragment.claim_source_row_id`, `.claim_excerpt` and `.source_note_row_id` | No new knob; existing retrieval budget and collapse settings | YES; a claim is omitted only when the same source row's admitted episodic or complete-original note literally contains its excerpt. One-source original notes and complete episodic fragments share one prompt slot; the attributed note wins when it fits. Supported generated notes and partial excerpts remain distinct. |
| Claim context preservation | `claims.claim_representation`; literal substring NLI no longer shortens source paragraphs. Both claim/graph readers resolve the complete authoritative role unit for positive, withheld and legacy claims: global author approval cannot justify showing only a questioned subparagraph | Existing source hashes/offsets; `needs_author_context` receipt | YES; old substring proof alone cannot discard conditions. Shared NLI still verifies turn/note assertions below |
| Edge-proposition source gate | `relation_support.verify_relation_pairs`, `codex_extractor.extract_codex`, `CodexClaimLink.relation_verification`; complete attributed paragraph → verbalized triple before graph write; withheld quotes remain searchable | `codex_sentence_claims=True`, same pinned NLI model/0.95 threshold | YES for new attributed extraction; explicit claims-off mode retains warned legacy unverified writes, old graph not replayed |
| Author-assertion admission (v3, 2026-10-10) | `memory.assertion_support.review_assertions`, `codex_extractor.extract_codex`; existing general BG model reasons over each complete original role unit, proposition and exact subject/relation/object/polarity tuple after NLI. author_assertion_arguments_v3 requires typed subject/object/qualifier matches plus assertive/qualified report and affirmative support; mismatched tuple abstains, a true boolean cannot override false argument matches or question/hypothesis. Versioned source/quote/proposition/argument/prompt/policy receipts on existing claim/link JSON; uncertainty retains originals | `codex_assertion_check_enabled=True`; input8192/context32768/output4096, batch12; existing E4B, no extra resident model | YES for new shared-mode extraction; dedicated reasoning explicitly unknown/unqualified. Focused42 native controls/two actual writer paths qualify mechanics with controlled extraction/NLI; independent precision and answer/cost gains remain open |
| Author-check observation counters (v3) | `seed_v3.py` records supported/not-asserted/unknown claim-proposal receipt counts and gate state; `report_v3_replay.py` distinguishes observed/invalid/unobserved turns | Replay pins new author-check settings; unchanged originals | YES for new child traces; old r4 author observations remain unobserved, not zero failures |
| Source-qualified canonicalization recovery (v3) | `codex_extractor.extract_triplets` retains positive source predicate/quote; `extract_codex` verifies canonical and raw propositions independently, prefers supported canonical, otherwise supported raw, at most one write per proposal. Chosen proof records all relation identities; same-batch variants are not corroboration | Existing cosine/confidence/negation settings unchanged; same NLI/author gates | YES for new attributed extraction; actual real-NLI/E4B writer/readers qualify two synthetic cases; corpus answer/context benefit unqualified |
| Claim deletion | Conversation FK cascade; explicit turn-forget by stable episodic ID; absent/edited sources never render | shared conversation/forget services | YES; archive retains claims and reader resolves warm state first |
| Graph-source deletion and rebase | `services/conversations.py::_edge_source_plan`, `_apply_edge_source_plan`; warm/cold source and `edge_added`/`edge_strengthened` provenance | C10/G76 | YES; deleting primary support re-points the edge at a current linked quote if one survives (else newest original), deleting secondary support prunes it, and last-support deletion expires the edge. Read events are never support. Historical extraction-confidence maxima cannot yet be decomposed by source. |
| Graph source-level scope and quote | `retrieval/orchestrator.py::_codex_scope_sets`, `_edge_source_batch`, `_fact_line`; primary and independently observed warm/cold batches | G76 | YES; a surviving allowed source makes a shared edge visible, its current linked quote and recorded time are rendered, and that batch receives origin credit. Private, excluded, missing and future sources cannot authorize the line. Legacy edges without current linked quotes remain labeled unverified. |
| Foreground/extraction model separation | `extract_codex` does not pass foreground `model_used` as extraction override; explicit arm overrides remain in `extract_triplets` | existing specialist setting | YES |

| Graph source rendering | `orchestrator._fact_line`, `_render_codex_entity`, tag enumeration; linked attributed evidence replaces cached relationships; exact rendered edge IDs; negative facts remain non-navigable | Existing graph scope/time/trust controls | YES; legacy relations/notes explicitly unverified |
| Graph/source context sharing (v3,2026-10-12) | `orchestrator.py::_graph_quote_requirements` and `ContextFragment.source_quote_requirements/source_quote_text_sha256`; `prompt_budget.py::_graph_quotes_covered` | No new setting; default-empty metadata cannot suppress graph evidence. Existing final budget/trust/scope remain | YES for completely mapped graph quotations whose same-row complete originals survive final packing. Unique names/notes/types/dates and partial/missing/stale/legacy coverage retain the graph.18 permanent controls and three installed-component reads pass; two authored prompts save181/280 tokens, not an answer-quality result |
| Cold restoration preserves evidence | `_resurrect_cold_hits`; archived vector reused, NULL vector retained with warning; unknown timestamp provenance remains unknown | `retrieval_strengthen_writes=True` | YES for selected cold hits with conversation identity |

### v3 turn representation support (2026-09-19)

**Measured v3 r4 limit, 2026-10-07:**986/986 nonempty turn summaries have
unknown/SupportInputError verdicts and0 approved substitutions;9/980 abstracts
have positive support. The512-token complete-pair gate is active, but summary
compression is inert on this corpus. Keeping originals is working; compact
summary utility is unqualified. See [the aggregate evidence](PROVENANCE.md#2026-10-07--v3-completed-r4-development-campaign).

| Feature | Implementation | Setting/default | On by default? |
|---|---|---|---|
| Independent summary and abstract verification | `summary_support.py` creates original-role tokenizer windows and cited complete assertions; v2 proof composition merges only exact overlapping/adjacent cited intervals within one source unit, keeping roles/gaps/corrections. Post-flight stores separate proofs; shared readers check source/candidate/policy/every verdict. Exact supported v1 proofs remain usable under their known unchanged contract | Existing `source_support_threshold=0.95`, complete cited pair max512 tokens; windows target224 tokens including attribution | YES for newly evaluated turns; legacy missing/unknown verdicts use raw. Full summary completeness/answer gain remains unqualified |
| NLI uncertainty preserves evidence | Overlength combined citations, missing authority, model error or unsupported assertions retain originals. Optional abstract failures are independent. Exact original-only caches survive an added support-method policy | Shared support verifier; no silent truncation or OR voting | YES; bounded compression now implemented, corpus completeness/answer benefit unqualified |

### v3 source-content selection repairs (2026-10-08)

| Feature | Implementation | Setting/default | On by default? |
|---|---|---|---|
| Recent speaker budget sharing | `prompt_assembler::get_recent_turns` assigns unused short-speaker share to the other speaker before clipping | Existing recent-window and per-turn caps unchanged | YES; both oversized roles retain the existing bounded split |
| Lexical document chunk selection | Both `_bm25_episodic` SQL shapes carry `is_document` into the existing representation/chunk chooser | Existing document flag, chunk ranking and retrieval token budget | YES; actual retained-source control restores a required value at766/2048 evidence tokens, no cloud answer claim |

### v3 batch-source notes (2026-09-21)

| Feature | Implementation | Setting/default | On by default? |
|---|---|---|---|
| Batch semantic support and freshness | `batch_summarizer`, `summary_snapshot::batch_snapshot_readable`; output-bound source manifest plus original note parts, source changes during generation abort coverage writes | existing support policy, `batch_summary_max_tokens=1200` per note | YES for rebuilt/new caches; legacy withheld |
| Complete batch requests and embeddings | Full provider request plus output bound; whole evidence or no checkpoint. Long composed embeddings pool all spans | existing serving/token settings | YES; compression of long uncertain sources remains open |
| Query-selectable own batch parts | `BatchNote`, `batch_summarizer::_index_summary_parts`, `orchestrator::_batch_summary_lookup`; derived per-part vectors and source IDs are checked against the current complete parent manifest before ranking/reading. A valid unindexed parent temporarily retains the complete aggregate. Single-source original parts carry their row ID into final-budget containment. | `retrieval_batch_summary_limit=3`; shared Qwen encoder | YES after migration; complete originals are never cut |

| v3 archive collision preservation | `workers/decay.py::apply_decay` locks selected sources and updates every transferred cold field before deleting live evidence | no flag | YES; broader archive metadata parity still open |

| v3 cold representation/identity parity | `ColdStorage`, `decay.py`, `_cold_lookup`, `_resurrect_cold_hits` retain current support verdicts, coverage, abstracts, lossless/raw choice, session, intents, context and original idempotency key | nullable archive metadata; legacy defaults preserve raw | YES for newly archived rows; no inferred backfill |
| v3 cold batch eligibility | `ColdStorage.is_document/decay_score`, `decay.py`, `batch_summarizer.py` preserve known document status and original decay for all-cold or mixed batch generation; NULL legacy status is not guessed eligible | nullable archive metadata, 5-source floor | YES for newly archived rows |
| Retrieval failure privacy | `_leg_degraded` logs leg, exception class and SQLSTATE, never exception strings containing raw SQL parameters | no flag | YES; still warns every failure and rolls back database errors |

| v3 cold cluster and batch visibility | `decay.py` snapshots link membership/primary cluster; cold retrieval applies positive/excluded cluster and explicit batch constraints before ranking, restoration links only existing clusters | NULL=legacy unknown, []=known-unlinked | YES; unknown membership withheld only under cluster constraints |

| v3 archived excerpts | `ColdChunk`, `decay.py`, `_cold_chunk_candidates`, `_resurrect_cold_hits` preserve original chunk IDs/text/vectors across archival and restoration; up to3 complete excerpts per eligible cold parent compete in packing | existing time/scope/write gates; no generation | YES for new archives; legacy chunks cannot be inferred |

| v3 summary source continuity | `SUMMARY_SOURCES_SQL`, summary readers and rolling-note writer share warm+cold sources; live duplicate ID wins; cold batch coverage FK survives restore | same output/source/policy manifest gate | YES; unchanged storage moves preserve cache, real changes invalidate it |

### v3 evaluation instruments (2026-10-01)

> ⚠ **CODEX_V4 (2026-10-16):** rows here naming `_codex_claims`, claim fields or graph legs describe deleted code; the instruments now record `codex_facts` / `origin_facts`.

These are explicit research commands, not default proxy features. Their path
checks do not establish an answer-quality result.

**Completed v3 r4, 2026-10-07:** all five stages now have complete-diagnostic
status (1471 turns/259 prompts/117 admitted occurrences). Successful cloud
answers456/468; judge qualification and semantic source-use audits remain open.
The original r4 replay counter named `summary_support_unknown` incorrectly read
container presence: its zero must not be credited. Current schema2 derives
nested summary/abstract status/reason counts with explicit candidate denominators;
the immutable r4 report is retained. Exact-value content review now distinguishes
missing, retained and unobserved text from source-ID credit and semantic support.
At scored prompts, procedural and cold selected fragments are0;95 procedural
patterns/2 active exist, whereas the cold store is empty. Twenty-one maintenance
agent calls make0 model decisions because the touched reconciliation sources
have synthetic dates and fail authority eligibility. These are corpus-specific
limits, not removed or globally dead features. The remaining repairs and new
bare-vector/additive/subtractive conditions in
[V3_POST_RESEED_REPAIR](specs/V3_POST_RESEED_REPAIR.md) still need a qualified
final runner. Core repair packages now have bounded mechanism/keep dispositions;
their independent semantic and answer/token utility is not thereby qualified.

| Feature | Where | Roadmap id | What it does (plain) | Setting | Default | On by default? |
|---|---|---|---|---|---|---|
| Representation status report | `scripts/z1/report_v3_replay.py::summarize`, `::representation_support` | Z1/G55 | Independent summary/abstract candidate/status/reason denominators and trace/reporter hashes; new output only, or byte-stable verified current-report resume. Original r4 zero is not rewritten. | `--out` | stdout or explicit private derived path | NO — explicit research command |
| Offline repaired input preparation | `experiments/v3_repair/prepare_inputs.py::prepare` | Z1/Z2 | Freezes352 development pairs/73 reviewed keys separately from B/C's1444 final pairs; binds each legacy reference, original/archive match limits and500 oracle keys. Complete-history tuning reserve, exact replies/clocks and scorer-only task/metric keys persist; per-partition rank eligibility is5 tuning/2 validation, not73 recall questions. Atomic locked immutable products resume without overwrites; final sources and execution remain unqualified. | `--out` under private `logs/` | No implicit replay, DB or model/API calls; ready flags false | NO — explicit offline research command |
| Static tuning consumer candidates | `experiments/v3_repair/settings_inventory.py::build_inventory` | Z1/G29 | AST reads/aliases/Settings parameters/literal getattr and dynamic gaps; relevant numeric/boolean/weight defaults and resolved values stay private. All deltas/cost/verdicts remain unmeasured until actual consumer controls. No static hit becomes a live-effect verdict. The separately qualified fallback-diversity consumer is not a tuning result. | Invoked by offline preparation |173 current candidates; retired procedural threshold remains without a static reader | NO — offline inventory, not runtime behavior |
| Repaired development replay adapter | `experiments/v3_repair/run_development.py`; `seed_v3.run` keyword-only selected plan | G72/Z1 | Reuses real sequential preparation/store/post-flight/job schedule and checkpoints for251 tuning turns/67 source-reviewed keys. Plans validation101/6 separately, with replay locked until qualified tuning/freeze. Owned isolated DB, exact byte identities, automatic resume and existing progress; no old r4 rewrite or cloud answers. | `--inputs`, private `--run-dir`, optional `--run` | No-call plan;10-turn/probe checkpoints; explicit continue/degradation policy | NO — manually launched research adapter |
| Repaired development source/task audit | `experiments/v3_repair/audit_development.py::audit` | G55/G40 | Validates complete selected trace and immutable key/plan bytes; splits precise source-rank diagnostics from other task coverage. Exports exact original bodies and **pending** content-review template; IDs/expected answers never imply semantic support. | Completed selected `--run-dir`, separate private `--out` | No DB/model/API call; no qualified answer or content grades | NO — explicit offline command |
| Supplemental judge-source preparation | `experiments/v3_repair/prepare_scorer_context.py::prepare` | G55/G65 — distinguish available source content from reliable answer grades | Validates the complete producer and supplemental originals, then projects judge evidence without changing saved answers, answering messages, costs, labels or retrieval gold. Later/optional context is not an all-required retrieval target. Optional source-bound editorial contracts reach absolute/both-order grader payloads as separate requirements/qualifications, excluding arm/measurement/verdict data. Criteria affect task keys; legacy payloads remain unchanged. Native grader validation, immutable plan/completion receipts and exact-input resume preserve old artifacts. | Explicit completed `--answers`, `--scorer-context`, optional `--content-contracts`, `--development-run`, separate private `--out` | No DB/model/API calls or grading execution; judge qualification remains pending | NO — explicit offline research command |
| Bounded read-side tuning-coordinate seal | `experiments/v3_repair/tuning_plan.py::coordinates`, `::applied`, `::plan` | Z1/G29 | Current resolved budget/allocation/candidate/ranking mechanisms generate one-policy coordinates. Actual derived budget/recent callers qualified in focused controls; ledger deltas/cost/verdict remain unmeasured. Trust/gate/aging stages pending; no full executor or promotion. | Prepared `--inputs`, separate private `--out` | No-call plan; unchanged current defaults; execution/score-ready false | NO — offline planner and controlled override helper |
| Resumable local read-coordinate collection | `experiments/v3_repair/run_tuning_contexts.py::setup`, `::prefix_state`, `::collect`; `reader_adoption.py::build`, `::validate_runtime` | Z1/G55/G72 | Complete producer/seal/code/source guards before models; exact historical snapshots, read-only four-arm preparation, actual hard-cap propagation and content-hashed per-question cache. Restores/verifies final producer state on interruption and complete-cache reuse. Optional exact registered reader transition separately binds frozen writer and current reader, all prefix dumps and source identities; the 2026-10-14 profile also registers the two qualified research scoring helpers, preserving the native writer digest. Default old-code refusal remains. Actual SQL controls use controlled encoder/classifier; corpus quality remains unmeasured. | Complete tuning `--development-run`, sealed `--tuning-plan`, explicit `--coordinate`, separate `--out`; optional separately sealed `--reader-adoption`; default planning, manual `--run` | Validation locked; no writer replay, cloud calls, qualified grades or tuning promotion | NO — explicit research collector |
| Full-arm tuning coordinates | `experiments/v3_repair/run_full_arm_coordinates.py::setup`, `::collect`, `::compare` | Z1/G29/G55 | Collects only the full-ICE arm for every sealed read coordinate (the four-arm baseline already holds the controls), about 3x faster. Extends the unchanged collector's identity with `arms=["full"]` and its own fingerprint, so producer/code/profile still equal the baseline's; patches the arm list only for the call, and full runs first inside a rolled-back read-only transaction. Comparison counts changed full prompts/sources/gates per coordinate against a repeated-baseline floor. No answer quality. | Same producer/plan/profile arguments as the collector, root `--out`, optional repeatable `--coordinate`; `--compare-baseline` for reports | Planning by default; manual `--run` | NO — explicit research collector |
| Independent bare-vector control | `experiments/v3_repair/bare_vector.py::chunk_turns`, `::select`, `::tune` | Z2 | Role-tagged original messages, ICE's embedder with plain encoding, cosine order, same-message overlap skip, packing to the matched memory budget; no ICE mechanism. Development tuning froze whole messages, no k cap (64/67 reviewed-span availability vs full ICE 60-61). Prompt-envelope integration pending (Z2 build) | `--originals`, `--baseline`, `--ledger`, `--out` | — | NO — research control |
| Tuning verdicts against the noise floor | `experiments/v3_repair/tuning_results.py::analyse` | Z1 | Pairs graded answers per occurrence with the baseline; noise floor from repeated identical prompts; applies the pre-registered rule (quality beyond the floor, or equal quality with ≥10% fewer median tokens). Diagnostic; promotes nothing | `--reports`, `--out`, `--preview` | — | NO — research tool |
| Matched local read-coordinate report | `experiments/v3_repair/compare_tuning_contexts.py::load_contexts`, `::compare` | Z1/G55/G29 | Validates complete units/aggregate/common producer and scorer metadata before token/gate/source deltas; precise ranks only for reviewed eligible cohort. Optional source-bound role/hash/offset requirements report literal loss independently of source-ID hits. No positive grade from retention. | Complete `--baseline`/`--candidate`, same `--development-run`, separate private `--out`; optional source-only `--source-units` | No DB/model/API call; semantic/answer grades unmeasured, promotion not performed | NO — explicit offline derived report |
| Bounded diagnostic tuning answers | `experiments/v3_repair/run_tuning_answers.py::plan`, `::execute`, `::validate_answers` | Z1/G55/G65 | Complete same-producer collections; baseline plus at most two explicit survivors from one read stage. Actual SDK/native atomic attempt/cache policy, scoped sessions and exact input/source/task/body checks. Full private fault journals bind frozen occurrence and durable attempt/input context inside native recovery; journals verify before SDK even on complete-cache reuse. Separate immutable coordinate/arm grading inputs preserve native caches. | `--development-run`, `--baseline`, repeatable `--candidate`, private `--out`; default no-call plan, manual `--run` | GPT-6-Luna Responses; max output1500/provider-default temperature; two bounded isolated attempts. Diagnostic only; no judge calls, promotion or writer replay | NO — explicit research bridge |
| Source reader exposure/frequency audit | `experiments/v3_repair/report_reader_usage.py::report`, `::count_usage` | G70/G55 | Complete audited producer/optional matched coordinate; row/batch aliases coalesce, stages/final text visibility and per-source frequencies/zero observed reads remain arm-specific. Edge lineage and fragment versions are separate from stored artifact IDs; eligible/derived/recent/slot inventories and answer use stay unobserved. | `--development-run`, optional `--collection`, separate private `--out` | Offline/no models; no old source-text overwrite or corroboration write | NO — explicit partial research counter; final granular capture pending |
| Complete private fault observer | `experiments/v3_repair/fault_receipts.py::FaultRecorder` | G70/G67 | Full sanitized message/chain/group/stack plus declared context/safe provider receipt, private fsynced hash chain. Re-raises the same exception for existing bounded policies; does not capture already swallowed errors or retrofit the running producer. | Explicit wrapper call/context, private path and immutable run identity | No new retry or automatic production hook; credentials/locals/headers excluded | NO — qualified observer seam, final dispatcher/provider/internal-log integration pending |
| Complete named tuning disposition export | `experiments/v3_repair/export_tuning_ledger.py::export`, `::build` | G29/G70 | Every sealed numeric candidate gets current/default/read-site/trial/stage/dependency/replay disposition:13 read-grid,29 conditional,130 held,1 retired. Ledger revision2 adds exposure amounts and graph cap/rank coupling; original export preserved. Sixteen fixed maintenance controls remain explicit. | `--tuning-plan`, separate private `--out` |30 coordinates, no call/selection; held semantic safety/model profile unchanged | NO — offline ledger, not173 trial configurations |
| Chronological retention preparation | `experiments/v3_repair/lifecycle_plan.py::build`, `::decay_events` | G67/Z1 | Actual registry/cadences/safe lifecycle values bind daily/half-life/threshold horizons, exposure/cap sensitivities and ordered three-job events. Reports96-cycle/six-day endpoint omissions; native controls show eligibility/cold-crossing inequivalence. The separate ten-job gap adapter now executes native cadence groups; final parent integration remains pending. | Explicit start/end/time provenance and private `--out` | No job/model/DB mutation; current runtime/defaults unchanged | NO — offline research planner; no tuned decay result |
| Native chronological maintenance gap | `experiments/v3_repair/chronological_maintenance.py::identity`, `::drain` | G67/G70/Z1 | Ten actual registry functions/signatures, per-job anchors and exact serial cadence groups; before/after semantic observations and native bounded recovery. Version3 adds scoped logged-caught-exception receipts and their instrument hash to the prior grouped1..32 checkpoint policy. Every job still runs; drain end/outage publish complete groups; interruption restores the complete durable prefix. Unlogged swallowed errors and semantic utility remain unqualified. | New isolated parent `Checkpoints`, trace/state/recovery/fault observer, until-clock/provenance, enabled jobs and explicit checkpoint_every_groups | Default1 group per checkpoint; no CLI/automatic adoption; disabled jobs retain ledger; current manual producer unchanged | NO — research integration seam; final condition/retention qualification pending |
| Chronological source-event contract | `experiments/v3_repair/chronological_sources.py::build`, `::frozen_tuning_view`, `::runtime_projection`, `::validate_prefix` | G67/G70/Z1 | One complete history interleaves bound originals and reviewed probes at their cutoffs. Explicit clock provenance/replacement times, deterministic event prefixes and source/key drift guards; runtime projections omit scorer keys. The frozen tuning view validates the registered reader profile, original full source hash and actual producer audit without rebuilding old preparation. No ingestion, jobs, model/DB call or semantic-quality qualification. | Explicit history/source/probe/clock arguments or completed tuning producer/coordinate/profile | No CLI; synthetic imports require simulated clock; validation stays reserved | NO — research source/identity seam; final condition/clock qualification pending |
| Exact claim/procedure fragment identities (v3) | `src/retrieval/orchestrator.py::ContextFragment`, `::_procedural_lookup`, `::_codex_claims`; `scripts/z1/seed_v3.py::fragment` | G70 — count the actual stored procedure/claim instead of guessing from shared wording | Default-empty immutable metadata retains real row IDs through replacement/fusion/packing. Six paired native current/candidate reads preserve SQL/text/scores/tokens/budget results; human-approved deployed bytes match. Nonempty IDs serialize with a separately named rendered-text hash. Additional retrieved producers are qualified in the next row; stored semantic versions remain unqualified. | `stored_artifact_ids`; no setting/model/query/write/trust change | Procedure/claim constructors supply IDs; other paths use the next row | YES for claim/procedure metadata; research reporting remains explicit |
| Exact remaining retrieved identities (v3) | `src/retrieval/orchestrator.py` native warm/cold/chunk/note/graph constructors; `src/retrieval/evolution.py::build_entity_timeline` | G70 — count a selected chunk/note/graph row instead of every candidate sharing its source | Actual row IDs and canonical composite note keys follow selected text, compatibility roots and capped graph/timeline contributors. Added existing-ID SQL projections preserve query count/predicates/order/limits; text/scores/packing/scope/trust remain unchanged. Human-approved exact candidate passes15 authored,82 existing candidate controls and six retained-store panels; applied focused52 pass, old35 tables/artifacts preserved. Standing blocks, stored versions and inventories remain unqualified. | Existing default-empty `stored_artifact_ids`; optional internal collectors; no model/write/trust setting change | Metadata supplied by the named native producers; empty-window notices remain unmapped | YES for retrieved metadata; final granular accounting remains pending |
| Final native prompt-block identities (v3) | `prompt_assembler` native recent/slot/bookmark/fold collectors; `prompt_budget::BudgetedPrompt.artifact_blocks`; `memory_preparation::prepare_memory_context` | G70 — count only the recent pair or whole note actually supplied after eviction | Human-approved optional row collectors and final fresh ledger preserve model messages/budgets/decisions. Eleven deployed controls and two passive retained-store panels pass. Explicit bookmark metadata is required; ordinary callers without it remain unknown. Metadata stays outside model context. | Appended default-empty field; optional selector/parity arguments | No model/query/write/trust change; actual native recent/slot/fold IDs | YES for final observer metadata; bookmark identity requires forwarding |
| Sampled live stored-row catalogs (v3) | `experiments/v3_repair/artifact_inventory.py::capture/validate`, `chronological_replay::preparation/write_source` | G70 — include a stored row that never reaches context | Isolated serial research capture before reads and after original writers;13 tables, exact/composite physical keys and logical archive IDs. Payload versus non-vector state hashes separate text changes from decay/access. Passive7805-row catalogs match frozen counts and preserve35 tables. | Isolated DB marker required; complete catalog identity | Lifetime write events/all-query eligibility/semantic equivalence stay unobserved | NO — research parent only |
| Lossless native catalog file reuse (v3) | `experiments/v3_repair/catalog_store.py::persist/load/Reader/verify_trace`; `chronological_replay::emit`; `native_reader_usage::report` | G70 — preserve zero-read row counts without repeating a complete catalog per arm | Exact complete catalogs use content-addressed deterministic gzip files, durably published before references. Resume validates committed files; offline counting uses a two-catalog cache and binds used file receipts. Old inline counts and actual7805-row decode match exactly. Focused capture/recovery checks and1329 full smoke/dynamics checks pass; exact code remains fixed. | New native parent identity binds storage policy and module bytes | Full row/version/unknown-denominator semantics unchanged; no SQL/model/memory-policy change | NO — new isolated research parent only |
| Native source/artifact frequency bridge (v3) | `experiments/v3_repair/native_reader_usage.py::adapt`, `::report`; existing `report_reader_usage.py::count_usage` | G70 — distinguish real original-request exposures from diagnostic repeated reads | Validates complete native events and final recovery/store/trace binding offline. Native visibility requires the actual evidence ledger/block/acknowledgement; identical current-question/history text earns no evidence credit. Counts explicit IDs/evidence and final-block versions, plus deduplicated final-context union. New-parent catalogs add sampled live/zero-context opportunities; absent receipts, all-query eligibility, true lifetime writes and answer use stay unknown. Legacy default accounting is unchanged. | `--chronological-run`, separate private `--out` | Four diagnostic arms and actual full-only preflight channel; no replay/DB/model calls | NO — explicit offline research command |
| Quiet-query aging clock (v3) | `experiments/v3_repair/chronological_sources.py::build`, `chronological_replay.py::run` | G67 — run due maintenance before a quiet later probe without rewriting old source dates | Optional complete simulated probe-time map uses source-event contract v2. Native interrupted three-hour control retains gap anchors/six due calls. A separate actual-writer two-source67-day simulated panel runs3216 calls of the three unchanged decay cadences: originals naturally cold, roles/dates/order exact, bounded cold reach and byte-stable completed resume; zero degraded workers. All-ten-job semantic quality, >40-turn retention and answered correction precision remain unqualified. | Optional `probe_times`, explicit `clock_basis="simulated"`; no production setting/default change | No-map source plan v1 preserved; replacement source clocks refuse | NO — explicit research API; not independent vector gain, half-life tuning or final launch |
| Native chronological full-memory parent | `experiments/v3_repair/chronological_replay.py::run`, `::write_source`, `::read_probe` | G67/G70/Z1 | New isolated history: successful actual bootstrap anchors, exact pre-source job draining, native preparation/exposure, recorded-reply importer and writer, question-only read-only diagnostic preparations and complete event/store/trace checkpoints. Probe cutoffs also retain immutable native evaluation dumps under bound event keys. Checks raw roles/ordinal/source authority and frozen classification; completed resume skips writer/reader work. Logged caught faults retain native fallback decisions. Fifteen focused controls,1185 regressions, unchanged actual local-model callback paths and earlier-cutoff restore pass; semantic quality unqualified. | Explicit complete source plan/inputs, private new root, configured isolated DB; writer digests and classifier/schema files bound, other local weight identity explicitly unqualified | Research API only, full writer condition; four diagnostic reader arms; supplied clocks only; replacement clocks refuse | NO — final manual/cloud launcher, whole-mechanism ablations and retention work pending |
| Independent answer review packet | `scripts/z1/answer_review_packet.py::build_packet`, `::main` | G65/P8 | Frozen full-answer disagreements plus fixed-seed stratified controls; complete evidence, hidden grades/arms, grouped pre-label qualification reservation, six readable batches and separate human labels. Immutable packet/input/policy/code hashes verified on identical rerun. Terminal processing may be complete despite retained faults; failed/ungraded cases never enter the common cohort. | `--answers`, three `--contrast`, private `--out-dir` | r4:36 disagreements+24 controls,20 reserved/40 development; human labels pending | NO — explicit offline command; no model/API/DB |
| Required evidence-content audit | `scripts/z1/evidence_content.py::audit_probe`, `::main` | Z1/G55/G70 | Reviewed exact source role/hash/offset requirements; stage-by-stage literal survival separate from semantic support. Complete native attributed JSON bodies are decoded once; arbitrary source escapes and separate roles are preserved. Missing old stage text stays unobserved; correct replies do not imply memory use. Context-bound manual semantic receipts are optional; richer tasks still need qualification. | private trace/review, `--arm`, `--out` | no implicit annotations or model calls; versioned literal interpretation | NO — explicit offline command |
| Reviewed metric and age contract (v3) | `scripts/z1/metric_contract.py`; actual consumers `prepare_inputs.development_keys` and `score_frozen_answers.collect/report` | G40/G55 | Reviewed task/scope and source/age identity select single-source lookup rank eligibility; all other source spans remain diagnostics. Own-arm absolute reports separate older/before/unknown-age, task/scope, uncertain/pending/unavailable grades and dependent families. No gold label enters runtime ranking or preference input. | Scorer-only reviewed labels; hashed helper identity | Strict existing9-task vocabulary; semantic qualification remains required | NO — explicit preparation/diagnostic command |
| Declared local model preparation identity (v3) | `experiments/v3_repair/prepare_inputs.py::local_model_profile`, `::prepare` | G27/Z1 | Safe role/pin/model/revision/checkpoint/schema allow-list joins immutable identity; changed E4B/extractor/NLI identities refuse old seal before writes. Unset pins are unresolved. No Settings/credential dump or weight/runtime/quality qualification. | Existing local settings; no new default | Research pair retained; readiness flags false | NO — offline preparation only |
| Sequential source-time replay | `scripts/z1/seed_v3.py::run`, `::due_maintenance`, `::semantic_state` | Z1/G55 | Prepares each recorded turn, stores its existing reply, runs post-flight and ten periodic memory jobs; read-only full/no-Codex/vector/recent observers freeze checkpoint prompts and rank/evidence traces. Preserves initial summaries/abstracts/source hashes and exact changed semantic rows before/after jobs, with explicit observed tables and separate observer/job timings; vectors/original bodies remain in full snapshots. Pins synthetic/original timestamp provenance per history. | CLI plus isolated `DATABASE_URL`/`ICE_TEST_DATABASE` | `existing` panel: 255 base prompts, original categories 124 candidate golds  + 131 unmapped; admission requires reviewed labels, optional four reviewed repeats; source clock and jobs enabled; two histories have simulated dates | NO — explicit isolated command |
| Campaign snapshot identity | `scripts/z1/snapshot.py:93` | Z1/G72 | Validates ordered complete replay, matching table counts and row hashes; saves/restores all 35 ORM tables. Same-count row changes fail identity. | `save --trace` | No trace binding unless supplied; unbound snapshots are development-only | NO — explicit isolated command |
| Frozen cloud answer campaign | `scripts/z1/answer_as_of.py:209`, `experiments/lme/cloud_provider.py:276` | Z1/G66 | Accepts complete as-of traces and reviewed expected-answer/source labels, then answers the same chosen probe IDs for each arm; source-reviewed key overrides preserve the catalog key and both stay outside answering input; optional reviewed question families retain separate cutoffs and declared dependence; exact input/evidence receipts, adapter/endpoint identity, per-answer durable resume and preserved failures; completed outputs are byte-stable on read-only resume, successful calls clear reservation faults, and a closed old-runner transition admits completed historical files only. Explicit provider noncompletion is rejected; bounded text-free status/ID/model/incomplete-reason/error-code/numeric-usage receipts survive success and failed attempts (missing fields unknown). Success clears stale failure receipts; original r4 provider reasons remain unobserved. | `--profile`, validated private review files, `--resume` | `opencode-luna6`, actual provider-default temperature; no cloud call under `--plan`; error answers are not completed work | NO — explicit command, review gated |
| Independent absolute cache and separate preferences (v3) | `scripts/z1/score_frozen_answers.py` | G65/G66 | Exact answer/question/reference/complete-source/cutoff/rubric/provider tasks grade once, without comparator or arm labels; both-order preferences use separate tasks and cannot regrade. Plans/report bind independent grade receipts and preserve reviewed task/age/error denominators; mismatched arm source/repeat metadata refuses calls. Missing status/errors stay ungraded and order disagreement stays uncertain. Two durable attempts, completed byte-stable reuse and isolated/fresh-outage handling. | `ICE_JUDGE_PROFILE`; `--answers`, `--cache-dir`, `--mode`, `--run`, `--resume` | Explicit profile; default planning, SDK retries0, max attempts2; human/rubric qualification pending | NO — separate explicit diagnostic path, not r4/default campaign |
| Expected-answer and paired judge | `scripts/z1/judge_answers.py::judge_one`, `judge_answers.py::main` | Z1/G65 | Preflights every declared pair, grades complete dated originals/expected answer at historical question time in both orders; persists each order, resumes successful first orders, preserves disputes/failures and stops outages; explicit non-stop/incomplete provider status cannot become verdicts. Scope/task strata report grades, paired correctness and prompt cost with empty/unreviewed cells and dependent families. Stage-only profiles reuse the cloud adapter and bind model/profile/endpoint/transport identity; raw orders retain response IDs/usage/status. | `ICE_JUDGE_PROFILE`; legacy `PROBE_MODEL`; CLI arm files, `--out`, `--resume` | New manual/current r4 `opencode-muse13` Responses; explicit `opencode-deepseek-v41-flash` alternative, no model fallback; two persisted attempts, SDK retries0; independent qualification pending | NO — explicit command |
| Manual v3 campaign | `scripts/z1/run_v3_campaign.py:327`, `campaign_progress.py:23` | Z1/G55 | One entry point orchestrates five stages with locks/status/private logs and artifact receipts, including reviewed outcome strata; read-only terminal stage/arm bars track processed/durable turns, checkpoint probes, successful answers and judge orders, including one saved order after a failed second call; fresh persisted execution failures allow two total child attempts; new manual bundles continue isolated model failures with degraded originals/ungraded cloud records, two post-flight/cloud attempts and one periodic attempt per due cadence; three successive local transport failures (cloud: exhausted questions) pause as an outage; seed process retries restore checkpoints; cloud quota/authentication, identity/resource/unknown errors pause with saved state and attempt/pause receipts; clones current memory-table schema only, no production rows; packet identity/source bounds are checked before expensive replay; valid labels require complete cutoff/recent review and task/knowledge scope; status separates missing source reviews from unset/invalid/uncertain verdicts. | `--run-dir`, `--init`, `--run`, `--stage` | Status only; no implicit seed/API; full campaign operator is the maintainer; readiness validates frozen trace/labels without cloud calls | NO — explicit manual command |
| Durable replay and as-of recovery | `scripts/z1/replay_checkpoint.py::Checkpoints`, `seed_v3.py::run` | Z1/G72 | Saves all 35 tables + fsynced trace prefix, identities and cadence; verifies code/settings/corpus/classifier/local-writer manifests, archives unfinished tail, restores/replays uncommitted work; separate immutable query snapshots survive rolling cleanup. | `--resume`, `--checkpoint-every`, `--checkpoint-dir` | New manual bundles every completed turn; standalone default10 plus question/conversation boundaries; retains current/prior generation and fault receipts/streaks/cadence; completed seed does not rewrite trace | NO — explicit replay command |
| Isolated model-failure diagnostics | `worker_recovery.py`, `cloud_recovery.py`, seed/answer/judge runners | Z1 | Complete original turns and degraded derivatives have separate status; bounded call reservations survive interruption, explicit ERROR rows stay ungraded, reports split clean/degraded-gold/other cases, critical faults and repeated outages pause. | `worker_failure_policy`, `cloud_failure_policy` in manual config; standalone CLI flags | New manual `continue`; standalone `strict`; two post-flight/cloud attempts, one periodic attempt per cadence, local outage at three transport failures; cloud outage at three exhausted questions | NO — isolated instrument; default in newly initialized manual bundles |
| Reviewed instrument-only continuation | `prepare_worker_continuation.py`, `replay_checkpoint.py::continuation`, `instrument_repairs.json` | Z1 | Preserves each frozen store/trace prefix and verifies an ordered chain of exact registered instrument code transitions against checkpoint Git provenance; earlier receipts/archives retained; unchanged writers/settings/models/inputs/plan/database mandatory; SQL verification still runs, trace/report record boundaries. | Explicit preparation command, then usual resume | Absent unless exact reviewed receipt/archive supplied; no general ignore-hash flag | NO — explicit isolated repair command |
| Hash-proven completed cloud input recovery | `scripts/z1/answer_resume.py`, `answer_resume_repairs.json`, `repair_judge_inputs.py` | Z1 | Completed-answer compatibility is read-only and requires an exact registered runner transition, unchanged input/profile identities and frozen prompt receipts; inspected telemetry-only runner/adapter/helper revisions use exact component hashes and closed transitions for finished byte-stable reads, never API calls or partial continuation; private recovery removes false success-disposition fields only if both files reconstruct original judge-pinned hashes, with campaign/answer/judge locks and durable archive/receipt. Judge state/identities are untouched. | `--resume` for completed outputs; explicit repair `--run-dir`, `--apply` | Repair defaults to read-only verification; old partial files/changed inputs/providers remain refused; no model calls/regrading/reseed | NO — research instrument; explicit repair only |
| As-of prompt control integrity | `seed_v3.py::prepare_with_trace` | Z1 | Recent-only retains shared recent budgeting but bypasses all search/nearest-era/wide-net helpers; vector-only suppresses temporal notes and stays on the normal warm-vector leg under low confidence; full/no-Codex helper behavior retained. Assertions reject contamination. | Manual/standalone replay prompt arms | Four matched arms unless explicitly disabled; isolated instrument, no production change | NO — explicit replay command |
| Independent recent-to-old outcome report | `experiments/v3_repair/report_retention.py` | G55 — meaningful temporal scoring: missing or uncertain grades cannot prove forgetting | Rebuilds the native absolute report from its sealed answers/plan/cache. Declared unchanged-fact families pair within history and arm; changed questions/sources or missing phases remain unresolved. Reports grade transitions, resolved denominators and paired prompt costs; zero families yields no estimate. Immutable output and input hashes preserve cache/progress. | Explicit `--answers`, `--score-report`, private `--out` | Offline; no model/API/DB or grade-key changes; diagnostic only | NO — manual research command; final correction/multiple-lag policies remain separate |
| Small recent-to-old development repeats | `scripts/z1/development_repeats.py:24`, `development_repeats.py:115` | Z1/G55 | Source-reviewed native questions repeat once at a later section cutoff; packet hashes pin replay/answer resume; per-arm before/after grades, token and source-presence changes retain unresolved phases and dependent families. | Private `development-repeat-review.json`; manual coordinator detects it; standalone `--development-repeat-review` | Absent unless supplied, max four unchanged-fact families; current private selection two families/four occurrences, recent controls excluded from old-memory strata | NO — explicit research packet; not final semi-LSREP |
| Answer-judge calibration | `scripts/z1/calibrate_answer_judge.py:165` | Z1/G65 | Uses the actual judge request/rubric in both orders, maps grades back to answer identity, reports grade/preference agreement and order bias; separates authored controls from human-reviewed real pairs. | `--packet`, `--out`, `--plan`, `--resume` | Twelve authored controls available; incomplete/error runs remain diagnostic; no automatic qualification | NO — explicit command |
