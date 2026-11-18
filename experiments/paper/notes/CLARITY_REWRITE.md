# Paper 1 — one framing, one vocabulary, three versions (2026-11-18)

Paper 1 = LSREP + frozen ICE v2. **No number, claim or experiment changes** — every figure is
copied from `arxiv/ICE_paper_v2.tex`. What changes is what the paper says it is, the order it
says it in, and the words it uses.

| Version | File | Format | Use |
|---|---|---|---|
| Canonical (arXiv v1 = 37 pp, 15 Sep 2026) | `arxiv/ICE_paper_v2.tex` | article, named | arXiv **v2** when rewritten; README links its PDF |
| Workshop | `submissions/trust4rsi-aaai27/ICE_paper_trust4rsi.tex` | AAAI-27 kit, anonymous, 8 pp + unlimited appendix | Trust4RSI-Agent @ AAAI-27, due **20 Nov 2026 AoE**, non-archival |
| Journal | `submissions/dmlr/ICE_paper_dmlr.tex` | DMLR template, named, no page limit | DMLR, after the canonical rewrite |

## 0. What kind of paper this is — say it once, keep it everywhere

The drafts oscillate between two identities: the **systems paper** it started as (TMLR, July:
"here is ICE") and the **evaluation paper** it became (JMLR, October: "here is LSREP"). A reader
who meets "ICE's architecture" in one section and "the protocol is the contribution" in the next
cannot tell what is being claimed. From now on, one identity:

> **An evaluation-methodology paper, demonstrated on one audited system.** LSREP is the subject.
> ICE v2 is the specimen it is demonstrated on — described fully enough to audit, never sold.
> The results are what the method reveals about the specimen, including where the specimen fails.

A second, distinct contribution follows from that — and it is what separates paper 1 from papers
2 and 3: **a case study of evaluation pitfalls, found by turning the method on the author's own
system.** Each pitfall is one an ordinary evaluation would have fallen into, and each is shown with
the number that exposes it (§5). Papers 2 and 3 are the *next, better measurement* (more systems,
synthetic histories, matched comparisons); paper 1 is *how to measure, and what goes wrong when
you don't*. It is self-critical, not accusatory: every pitfall is demonstrated on ICE v2.

## 1. What the reviewers hit (NORA, 6 Oct 2026 — 6 / 3 / 2)

- Undefined internal vocabulary (DDZ5 listed ~15 terms; 5 survive in the long version, two of
  them in its abstract) — and more that no reviewer listed: the paper was written in the
  vocabulary its author and their tools share, not a newcomer's.
- ICE never introduced before use; a "v3" aside that confuses (9CNc).
- No motivating example up front; memory format and target systems unstated (9CNc).
- Sentences that argue instead of report ("The answers bound the contribution") (9CNc).
- Scope found by the reader, not stated by the author: one person's four conversations, one
  baseline (HWKm — the reviewer who rated it above the bar).

## 2. Rules for every version

0. **The title never changes**, in any version: *LSREP: A Longitudinal State-Replay Protocol for
   Evaluating Conversational Memory, with ICE v2 as an Audited Local-First Architecture* — it is
   on arXiv, Google Scholar, the author's CV and a citation. The content changes; the identity
   does not (decided 2026-11-18).
1. **One identity** (§0) in every section, every caption. "ICE's contribution" language goes.
2. Every technical term is defined in plain words at first use, or replaced by plain words. The
   glossary (§3) is the single source; no version invents its own phrasing. The appendix carries
   the full glossary as a table.
3. ICE is introduced in one plain paragraph before any result that mentions it.
4. The Tuesday→Thursday example is on page 1 and is reused wherever a definition needs it.
5. Scope is stated in the introduction as a design fact: one person's four histories; one
   baseline; frozen v2 at tag `v2-paper-eval`. Not apologised for — it is what the experiment is.
6. No "v3" anywhere in the body.
7. Report, don't argue: short declarative sentences; numbers carry the claims.
8. **Main text = what a reader needs to follow the argument. Everything else → appendix**: the
   implementation reference, adapter and run details, every sensitivity table, the full ablation,
   the category ledger, published-system context, model names beyond first mention, the v1 pilot.
9. Every section answers the same question, in the same order: *what does this view reveal that
   an end-of-history score would not?*

## 3. Glossary — every insider term → what the paper says instead

**Core terms (defined once, early, in a short "Terms" paragraph):**

| Term | Plain definition |
|---|---|
| history | one person's conversation with an assistant, as an ordered list of turns |
| checkpoint | a point in the history at which the replay stops and asks questions |
| probe | a question asked of the memory system; the same probe is asked again at every later checkpoint |
| observation | one probe asked at one checkpoint (one answer, one score) |
| reference answer | the expected answer, written only from the history up to that checkpoint; it changes when the history revises the fact |
| memory state | everything the system has stored at a checkpoint (records, indices, graph, metadata) |
| lifecycle schedule | the maintenance the system is allowed to run between checkpoints (ageing, summarising, consolidating), declared in advance |
| fragment | one retrieved piece of stored text placed in the prompt |
| retrieval method (was "leg") | one way of searching memory: keyword search, vector search, graph traversal, … ICE has six |
| fusion / RRF | reciprocal rank fusion: a standard rule that merges several ranked lists using rank positions only |
| token budget | the maximum number of (estimated) tokens of memory ICE may put in the prompt |
| vector baseline (was "vector-RAG") | every turn embedded; the 30 turns most similar to the question go into the prompt; no token limit and none of ICE's other mechanisms |
| execution audit (was "fidelity audit") | checking, from logs and the database, whether each mechanism actually ran and what it supplied |

**Replacements in running text:**

| Was | Becomes |
|---|---|
| ordinary-density data sets | datasets A, B and D — turns of ordinary length |
| dense / density stress case / density failure | dataset C, whose turns are long pasted documents and code; there 30 retrieved turns become an ≈88,000-token prompt and the baseline's prompt overflows |
| unbudgeted baseline | the baseline, which has no token limit |
| Codex graph | a knowledge graph of entities and their relations, with the period each relation held (ICE's name for it is the Codex; unrelated to OpenAI's Codex) |
| unfused lexical leg | adding keyword search without any rule for merging its results with vector search |
| sequential bonuses, foreign-session caps, source-type diversity | post-retrieval adjustments (small score bonuses; at most three fragments from any other conversation) — appendix |
| prefix-grounded references | reference answers written only from the history up to that checkpoint |
| reinforcement / query side effects | retrieving a memory strengthens it against ageing, so the evaluation's own questions change later state; LSREP records this |
| decay (access-weighted) | ageing: unused memories lose weight daily; retrieved ones lose less |
| anonymised answers (judging) | the judge sees answers without knowing which system produced each |
| generalist / MoE / routing | one general answer model versus routing each question to a specialised model; main text reports the general model, routing goes to the appendix |
| oracle / full-S (LongMemEval) | "relevant sessions only" / "full history, with distractor sessions" |
| abstention questions | questions whose correct answer is "this was never mentioned" |
| multi-session / temporal-reasoning questions | questions whose answer needs facts from several sessions / reasoning about dates and order |
| unexercised mechanism | a mechanism that never triggered in this evaluation |
| defective | runs but fails (e.g., raises a database error and returns nothing) |
| contributing / inconclusive | ran and changed the result / ran but its effect could not be measured |
| buildup / cumulative ablation | adding mechanisms one at a time to the vector baseline and scoring each step |
| missing-score fallback, sibling substitution, failed-answer assignment | how unanswered or unscored cases are counted — main text: one sentence; detail → appendix |
| complete-case | only the pairs where both systems produced a scored answer |
| probe-cluster bootstrap | confidence intervals that resample whole probes (with all their repeats), because repeats of one probe are not independent |
| net superiority | share of observations where ICE scored higher minus share where the baseline did |
| discordant pairs | questions one system got right and the other wrong |
| adapter | the code that feeds a benchmark's sessions into ICE and asks its questions |
| run-enablement changes | two operational changes needed to run the frozen code (background-model address; embedder on GPU, output agreement 0.99986); no logic changes — appendix |
| HyDE | query rewriting (generating a hypothetical answer to search with) — switched off in this run |
| BM25 / ts_rank | keyword search (PostgreSQL's built-in ranking; the code calls it BM25 but it is not BM25) — appendix |
| pre-flight / post-flight | before the answer (classify, retrieve, assemble) / after it (store the turn, extract memories) |
| memory slots | short, user-managed facts always included in the prompt |
| lossless flag | whether a turn is later injected verbatim or as a summary (the raw turn is always stored) |
| context-reliance label, Zero_Shot, … | a classifier label for whether a message needs memory — appendix |
| trained NER checkpoint / MicroNER | a trained named-entity recogniser that extracts entities for the knowledge graph — appendix |
| descriptive exception | the one category where ICE scored higher (abstention); not statistically confirmed |
| family-related judging bias | bias when the judge model comes from the same family as the answer model |
| "the v2 retrieval budget is live" | the token budget ran |
| Muse Spark 1.3, gpt-5.6-luna, OpenCode Go, gemma/Qwen tags, SGLang, AWQ | named once in setup; full stack table → appendix |
| FastAPI, PostgreSQL/pgvector, Celery/Redis | "a local server with a PostgreSQL database" in main text; stack → appendix |

## 4. The flow every version follows

1. **Introduction** — the Tuesday→Thursday example; why end-of-history scores miss it; why a
   credited mechanism may not have run; contributions (LSREP; execution audit; pitfalls case
   study on ICE v2); scope stated; findings in brief.
2. **Related work** — endpoint benchmarks; memory architectures; LLM judges. One paragraph each,
   each ending with what LSREP adds.
3. **LSREP** — terms; what is replayed; what is recorded per observation; evolving reference
   answers (example again); the validity conditions as a short checklist; what a system must
   expose to be evaluated (any system that can ingest turns, answer and be reset — a vector index
   qualifies).
4. **The system under test** — ICE v2 in one plain paragraph and one figure; the baseline; what
   "frozen" means.
5. **Setup** — the four histories (table); answer model and judge; LongMemEval matched setup;
   statistics in two sentences (detail → appendix).
6. **What the replay shows** (RQ1) — A, B, D indistinguishable; C overflow; how
   unanswered cases are counted changes the headline.
7. **What the execution audit shows** (RQ2) — table: mechanism | ran? | supplied | effect.
8. **What the public benchmark shows** (RQ3) — decisive loss; which question types; context use.
9. **Evaluation pitfalls this case exposes** (new section) — §5 below.
10. **Limitations and conclusion** — short; scope repeated as fact.
11. **Appendix** — full glossary; implementation reference; adapter and run details;
    sensitivity analyses; full ablation; category ledger; published-system context; stack table.

The workshop version keeps 1–10 inside 8 pages by moving detail, not by compressing sentences.
The canonical and DMLR versions keep the same order with fuller sections.

## 5. The pitfalls section (new) — each with the number that exposes it

1. **Crediting a mechanism that never ran.** ICE v2's documentation lists six retrieval methods;
   the audit finds procedural retrieval raising a database error and returning nothing, document
   retrieval empty, query rewriting switched off. An ablation "showing no effect" for those means
   nothing — they were not there to have one.
2. **Scoring only at the end of the history.** The Tuesday→Thursday case: the same retrieved fact
   is right at T₁ and wrong at T₂. An end-of-history benchmark observes one of the two.
3. **Letting the evaluation's own questions change the state.** Retrieval strengthens memories;
   replaying a checkpoint without the earlier probes is a different trajectory.
4. **How unanswered cases are counted can decide the result.** The vector baseline failed to
   produce an answer 130 times (scored as 1); ICE produced 1,211 scored answers. Counting failures
   gives ICE +0.396; dropping them (complete-case) gives +0.046 — a different conclusion from the
   same runs.
5. **Comparing a capped system with an uncapped baseline and crediting the cap.** Dataset C's gap
   (+3.097) is a contrast of whole configurations; the ablation step for the budget alone is
   −0.08 with an interval spanning zero.
6. **One aggregate hides opposite behaviours.** Overall LongMemEval −26.5 points; abstention +20.0;
   multi-session −52.9.
7. **Placing a number next to published leaderboard scores.** The vector baseline's 69.5% sits
   near published system scores, but answer model, judge and prompts differ; no ranking follows.
8. **A non-official judge.** The judge is not LongMemEval's official one; comparisons are
   internal to one stack.

## 6. Workshop version — abstract and introduction (DRAFT, reviewed by the author 2026-11-18)

Framing for Trust4RSI-Agent's own topics: *stateful long-horizon testbeds*, *continuous
monitoring rather than one-off benchmarking*, *structured traces attributing an outcome to the
update that caused it*, *consolidation and forgetting*.

### Abstract

Memory-equipped assistants change their own state as they are used: they store new facts, revise
old ones, let unused memories fade, and strengthen the ones they retrieve. A benchmark that asks
its questions once, at the end of a fixed history, cannot tell whether such a system updated a
changed fact at the right time, or whether the mechanism credited with an answer ever ran. We
present LSREP (Longitudinal State-Replay Evaluation Protocol), a testbed that replays a
conversation in order, rebuilds the memory state at successive checkpoints, asks the same questions
again at each one, and changes the expected answer when the conversation revises a fact. With every
score it records the context the system actually supplied and which of its mechanisms executed. We
apply LSREP to ICE v2, a local memory layer that sits between a chat client and a language model,
on four long conversation histories from one person (1,985 turns; 219 questions asked 1,211 times
across 52 checkpoints). On three of them ICE v2 scores the same as a plain vector-search baseline
(mean difference +0.002 on a 1–5 scale). On the fourth, whose turns are long pasted documents, the
baseline — which has no token limit — overflows and fails, while ICE does not. The execution audit
finds several ICE mechanisms broken or never triggered, so no result can be credited to them. On
the public LongMemEval benchmark, under the same answer model and judge, ICE v2 loses decisively
to the baseline (43.0% versus 69.5%), mostly on questions that combine several sessions or reason
about time. Each view exposes a failure the others hide, and together they show eight evaluation
pitfalls that an end-of-history score would have fallen into.

### 1 Introduction — as drafted (see the .tex for the current text)

## 7. Status and rules added during the work (2026-11-18)

**Where to edit:** the paper lives in `arxiv/body.tex`. `arxiv/ICE_paper_v2.tex` (arXiv) and
`submissions/dmlr/ICE_paper_dmlr.tex` (DMLR) only set the template, title page and four hooks
(`\GenDir`, `\PaperBib`, `\PaperKeywords`, `\BroaderImpact`); template-neutral tools are in
`arxiv/shared_preamble.tex`. The split changed nothing in the arXiv output (pdftotext md5 identical).
The workshop version (`submissions/trust4rsi-aaai27/`) is a separate, shorter text — never the source
for the canonical, which is rewritten from its own full text so it is not constricted by 8 pages.

**Done in the canonical:** abstract and introduction; related work; LSREP (terms, state equation in
words, three probe kinds, observation-record table); the system section; setup; results (RQ titles by
what each view shows, "execution audit" throughout, every "leg" and density term replaced); a
three-views synthesis table; the pitfalls (now one table); limitations, future work and conclusion
trimmed; glossary (Appendix A); Broader Impact Statement. Verified after every step with
`notes/check_numbers.py`: 0 numbers that the pre-rewrite source does not state.

**Rules added:**
8. **ICE is described as claims for LSREP to check, never as a product.** The system section opens
   with the ran-versus-helped rule and the "mechanisms as testable claims" table; each subsection
   says why the evaluation needs it; the implementation appendix is "what the audit checked against".
   The middle of the paper must not switch from "how to evaluate" to "what ICE is".
9. **No equivalence language.** The A/B/D result is "no detectable difference" (+0.002, interval
   spanning zero, not an equivalence test) — never "indistinguishable", "the same as", "matches",
   or "tie" (per-observation tie counts excepted).
10. **The title never changes** (rule 0) — applies to every venue version.
