# FINAL — Full experiment redo (evaluation redesign)

> **Closed 2026-12-21 — a record now, not a plan:** FINAL ran to this contract. The experiments are finished; results in
> `experiments/final/results/ALL_RESULTS.md`, the run record in [PROVENANCE](../PROVENANCE.md), the paper in `experiments/paper_single/`.

**⚑ Current contract, 2026-10-27:** §2.1, [FINAL_PREREGISTRATION.md](FINAL_PREREGISTRATION.md)
(r2) and [Z3_DECISIONS.md](Z3_DECISIONS.md) D10–D13. Where any older text in this file
disagrees — answerer, judges and their families, providers, budgets, local answering — those
win; the older text is kept as the record. **Revision 5 (2026-11-01):** the memory decision is
measured (MDM, MDF, NMH, POS — no-memory controls on S1–S8 and LoCoMo, gate breakdown and read
seconds on every read) and LoCoMo is never dropped — the pre-registration's top and §5; the drop
order further down this file is superseded.

**Correction, maintainer 2026-10-15:** the 2026-10-09 paragraph below conflates
Z2 with FINAL. **Z2** (semi-LSREP on B and C, read-time ablations, background-
content audit, LongMemEval oracle) is specified in [Z2_EVALUATION](Z2_EVALUATION.md)
and is not the paper experiment. **FINAL** remains the paper experiment after Z2,
the fix pass and Z3. It reuses Z2's question machinery (cited two-family ledger,
computed evolving ground truth, type quotas), replay, read-pass and scoring
runners; its inputs are the FINAL-sealed B/C question families, the
maintainer's other v1 conversations (private, reported separately) and public/
synthetic data, with a second untuned judge. Its data roster and public adapters
are decided at Z3. §2.4/§2.5 below are adopted and extended by Z2_EVALUATION.

**Current v3 scope and execution decision, 2026-10-09:** the maintainer's
requested Z2 is now semi-LSREP on both original paper histories B and C with full
memory lifecycle, repeated cutoff-reviewed questions and additive plus
leave-one-out ablations, followed by LongMemEval oracle. Both warm-vector
and independent bare-vector controls are required. The authoritative current
contract is [V3_POST_RESEED_REPAIR](V3_POST_RESEED_REPAIR.md), after evidence-led
repairs and tuning. It supersedes this historical broad FINAL roster, provider
exclusivity and run sequence for current v3; no full LME-S haystack campaign is
planned. Local background and explicitly selected cloud answer/judge profiles
remain separate. Frozen v2 paper experiments and their historical results are
unchanged. The old multi-family-every-answer and night/cost assumptions below
do not silently expand the new agreed experiment; current judge qualification
and disagreement review are specified in the new contract. Both histories use
the same complete ablation/control roster, isolated state and separate results.
They are excluded from new tuning; two other development histories supply352
original pairs. Offline input preparation exists; the tuning/final campaign
runner and final through-cutoff source review remain readiness work.

Assumes decided specs: `T_temporal.md` (temporal probes exercise T-track modes; the
`timescope` ablation flag exists). Grounded in: the FINAL/H sections of ROADMAP.md,
`experiments/mature/results/*paper_summary_full.md` (both variants),
`experiments/unmature/results_phase2/paper_summary.md`,
`experiments/flaw_ablation/buildup/paper_summary.md`, at commit `443533a`.

**Execution order:** FINAL runs LAST (after Z1) — this spec is written now so the
design thinking is pre-paid. Nothing here is implemented before Z1 passes.

**What the redo must fix (the four criticisms + two audit additions), stated as
design requirements:**

| # | criticism / gap | design answer (section) |
|---|---|---|
| 1 | Straw-man baseline (no frontier comparison) | `cloud_longctx` (frontier model on the $20/month tier — the exact product the criticism names) + `full_ice_cloud` (the same model WITH ICE) + LongMemEval external anchor (§2.3, §2.8, §2.9) |
| 2 | Terrible ROI (4.26 vs 4.25 excl. ice_dev) | budget-parity conditions + per-dataset CIs — measure the post-rework system honestly; if the delta is still ≈0, the paper says so (§2.6) |
| 3 | Misleading token-efficiency claim (22,411 vs 21,025) | identical context budget for ICE and baseline by construction; efficiency reported as quality-at-equal-budget (§2.6) |
| 4 | Half-baked ablation (1 dataset, weaker judge) | subtraction ablation on ≥2 datasets with the SAME judge as the main runs (§2.7) |
| 5 | Time axis never measured (Track T) | temporal probe class on ≥2 datasets; auto-generated with perfect GT on synthetic (§2.4) |
| 6 | GT errors + untrusted 70% hallucination metric | ledger-based GT by construction (synthetic), citation-verified GT (personal sets), negative probes replace the hallucination % (§2.5) |

> **[rev 2026-07-25] — CLOUD PROVIDER SWAP + PER-CONDITION RUN LAYOUT (user decision;
> supersedes the Ollama-Cloud clauses in D6 and in the 2026-07-10 line below).**
> Recorded BEFORE implementation per README rule 12. Six changes:
>
> 1. **Provider = OpenRouter (paid credits), not Ollama Cloud.** Reasons (user): any
>    model reachable through one API; a **hard credit cap** (~₹5,000 ≈ $60 total)
>    instead of a recurring subscription; no local VRAM contention; and **prompt
>    caching** with OpenRouter *sticky routing* keeps caches warm across calls —
>    decisive for the judge (one rubric × ~4,500 calls) and `cloud_longctx` (the same
>    long history re-sent per probe). D6's "one Ollama Cloud paid month ≈ $20 flat" is
>    **void**; the cost model is metered-per-token now (see 3).
> 2. **Ollama Cloud free tier survives for ONE-OFF calls only** — B1's disagreement
>    tiebreak, synth spot-fills, ad-hoc checks. NOT for FINAL runs: limits are
>    unpublished and revisable, session quota resets ~5 h, weekly caps, **1 concurrent
>    model**, metering is by **GPU-time not tokens**, and a shifting free tier cannot
>    give the pinned, manifest-recorded model a paper requires (reproducibility).
> 3. **Cost reality (grounded 2026-07-25): the budget is NOT the constraint.**
>    DeepSeek-V4-Flash on OpenRouter ≈ **$0.09/M in, $0.18/M out, cache hits $0.0028/M
>    (~98% off)**. Estimated FINAL total ≈ **$5–10** (judge <$1 with the rubric cached;
>    `cloud_longctx` ~$2–5; `full_ice_cloud` ~$1; GT-gen ~$0.5) — ~6× headroom inside
>    the ₹5,000 cap. Consequence: **do not reflexively pick the cheapest judge.** Run
>    D8's calibration gate first; if the cheap judge clears κ, keep it; if not,
>    escalating costs ~$10, not the budget. (Gemini-3.6-Flash at $1.50/$7.50 per M ≈
>    $27 for judging alone — affordable but unjustified unless calibration demands it.)
> 3c. **PIN REVISIONS, NOT NAMES, IN EVERY MANIFEST (2026-07-26).** "exact version strings" in
>    (4) below means the **revision SHA**, for local weights as much as cloud models. A community
>    quantization can be re-uploaded, silently revised, or deleted, so `cyankiwi/gemma-4-26B-A4B-
>    it-AWQ-4bit` is not a reproducible reference — that repo *at revision `0ef577a5…`* is. HF
>    already stores it as the `snapshots/<sha>` directory name, so it is free to capture. The
>    manifest records: repo + revision, quantization method, serving engine + version, and the
>    sampling parameters. Same for the embedder, whose identity silently defines every stored
>    vector. Running ledger with the values captured so far: **[docs/PROVENANCE.md](../PROVENANCE.md)**.
>    Note this does NOT touch scored results — FINAL's judge and GT generation are cloud
>    full-precision — but it does cover the local answerer conditions, where the rule is to serve
>    the SAME model across conditions so quantization stays a constant in the ICE-vs-baseline
>    delta rather than a confound.
> 4. **Judge/longctx model roster stays deferred to run time** (empirical-deferral (a)
>    holds, new provider): pick the strongest instruct model and the strongest
>    long-context model available on OpenRouter *then*; record both + exact version
>    strings in the run manifest.
> 5. **Per-condition run layout (user): `experiments/final/<dataset>/<condition>/`,
>    local and cloud lanes running in PARALLEL.** Exp-2 ran all conditions in one pass;
>    separating them means (a) the GPU never idles while the cloud judges — different
>    resources, (b) one condition's calls run contiguously, which is exactly what
>    maximizes prompt-cache hits + sticky routing, (c) a single condition can be re-run
>    or re-judged without disturbing the rest, (d) each condition carries its own
>    manifest. §2.9's runner architecture and §2.3's "own artifact dir" already lean
>    this way — this makes it the mandated shape, plus a **shared cloud pacer /
>    budget-guard** across lanes (one hourly call budget + a hard credit ceiling).
> 6. **Config seam:** §3's provider-agnostic knobs (`cloud_base_url`,
>    `cloud_api_key_env`, `cloud_hourly_call_budget`, `allow_personal_cloud`) are
>    already sufficient — OpenRouter is an OpenAI-compatible base_url + key. Add
>    `cloud_model_judge`, `cloud_model_longctx`, `cloud_credit_ceiling_usd`.
>    **`allow_personal_cloud` (default False) still gates every personal-memory byte** —
>    the provider swap changes nothing about privacy.
>
> 7. **CLOUD IS EXCLUSIVE TO FINAL (user, hardened 2026-07-25).** Every other phase —
>    B1's labeling AND its tiebreak, NER, synth generation — is **100% local** (see B1
>    rev 2026-07-25). FINAL is "the final shot": the entire ₹5,000 cap backs the judged
>    runs and the frontier baseline, nothing else.
> 8. **DUAL JUDGE — every probe is judged TWICE by two DIFFERENT model families
>    (user, 2026-07-25).** Single-judge scoring carries two documented biases this
>    kills: (i) **self-preference** — a judge systematically favours text from its own
>    family, which is fatal here because `cloud_longctx` and `full_ice_cloud` are
>    *answered by* a cloud model; (ii) idiosyncratic rubric drift. Rules:
>    - **⚑ Superseded 2026-10-27 (Z3 D13):** answerer Muse 1.2 and judge Muse 1.3 share a family
>      by decision; the bias is measured (cross-family judge on ~300 answers, blind human
>      sample) and cancels in paired comparisons, since every condition shares the answerer.
>    - **The judge must never share a family with the answerer.** If DeepSeek-V4-Flash
>      answers `cloud_longctx`/`full_ice_cloud`, DeepSeek must NOT be a judge of those
>      conditions. Record the answerer↔judge family matrix in the manifest and assert
>      disjointness at run start (fail loud, don't warn).
>    - **Two judges of different families score every probe** (e.g. a Gemini-class and
>      a Qwen/Llama-class model on OpenRouter — exact roster deferred to run time per
>      empirical-deferral (a)).
>    - **Inter-judge agreement (κ) becomes a REPORTED statistic**, alongside D8's
>      existing anchors (auto-score agreement, κ vs the human-audited set, the 5% audit).
>      D8's calibration gate now applies **per judge**: a judge failing κ is replaced,
>      not averaged in.
>    - **Score of record:** where the two judges agree, that score stands; where they
>      disagree, the auto-score decides if one exists (synth fact/negative probes),
>      else the disagreement is surfaced for the human audit sample and reported as a
>      disagreement rate. **Never silently average two judges into a mean** — that
>      hides exactly the disagreement the second judge was added to expose.
>    - Cost impact is negligible (judging ≈ 2 × <$1 with the rubric cached); this is
>      the single cheapest credibility upgrade available and it directly answers
>      criticism #4 ("weaker judge").
>    - **Same anti-bias logic applies to any other generative role** where one model
>      could grade or generate for itself — notably **evolving-GT generation must not
>      use a judge family** (GT-generator, judge A, judge B = three distinct families
>      where reachable). *(Maintainer, 2026-10-28: this binds the private ground truth,
>      written by DeepSeek / MiMo. The synthetic set's ground truth is its plan, not a
>      model's reading, so the models that write its conversations are free of it.)*
>
> Unchanged by this rev: which work is local vs cloud (the roadmap's AI-usage map),
> D8's anchors themselves, budget parity, the synthetic/LME datasets.

> **[rev 2026-07-25b] — EXPERIMENT-DESIGN NOTES CARRIED OVER FROM THE B1 SESSION
> (user, recorded for when FINAL's turn comes; nothing here is built yet).** These came
> out of reviewing why the previous experiments under-measured, plus a costing argument
> about who generates what. Four items:
>
> 1. **Probe diversity has a definition now, and the old probes failed it.** The user's
>    critique of the previous runs: *every probe was retrieval-shaped* ("what did I say
>    about X"), and the four seed conversations weren't diverse either. Two consequences.
>    (a) **Gating failure was unmeasurable.** If every probe needs memory, retrieving is
>    always right, so "retrieved when it shouldn't have" cannot be scored — and that is
>    precisely what B2's posterior and B1's 4-signal head changed. FINAL needs
>    **Zero_Shot control probes that must NOT trigger retrieval**, or the headline
>    improvement is invisible. (b) **Diversity becomes a coverage matrix, not a vibe:**
>    schema v2 gives 13 intents × 4 context signals; enumerate the *valid* cells
>    (Casual_Banter × Needs_Memory is real, Null_Noise × High_Complexity is not), quota
>    each, and audit coverage. This is the same artifact Z1-prep's coverage-matrix stage
>    wants, so build it once. Probe families beyond retrieval: **synthesis** (facts from
>    two distant turns), **temporal** (as-of / evolution — now a first-class label),
>    **absence** ("did I ever mention X" where X never occurred — catches false-positive
>    retrieval), **preference application** (procedural memory), **contradiction/update**
>    (what is current after a revision), and the **Zero_Shot controls**. The seed
>    conversations must span the intent space too, not just the topic space.
>
> 2. **Synthetic conversations: script the ground truth FIRST, then generate the
>    dialogue from it.** The user's objection to two-model roleplay is correct — "the ai
>    in that, it itself might not remember correctly", so a transcript generated freely
>    and *then* read for ground truth inherits every drift the generator introduced. The
>    fix inverts the order: (i) author a structured **fact ledger** — entities,
>    decisions, preferences, each with a timestamp *and a revision history* ("chose
>    Postgres in March → switched to SQLite in May because X"); (ii) generate each turn
>    feeding the generator only the facts legal at that point in the timeline; (iii) GT
>    is then **known by construction**, never recovered by re-reading. **Evolving GT
>    falls out for free** — the revision was scripted, so the correct answer at any point
>    is a lookup, not an inference. Two-model roleplay still helps naturalness (one
>    plays human, one the assistant) but neither model is the source of truth, which
>    also kills the failure mode where the "human" invents a fact the ledger never had.
>
> 2b. **THE USER-ROLE MODEL GETS A DIFFERENT PERSONA PER CONVERSATION (user, 2026-07-26).**
>    In the two-model generation loop, the model playing the *human* must be given a fresh
>    persona each time — age, occupation, temperament, writing habits (an older man who types
>    in full sentences and over-explains; a hurried student who sends three fragments in a row;
>    someone who never capitalises and abbreviates everything). **Reason, in the user's words:
>    it relieves the straw-man problem of single-authored conversations.** A generation loop
>    without this produces N conversations in ONE voice, so the evaluation only ever measures
>    the system against a single writing style, and any result generalises no further than that
>    style. That is the same criticism levelled at the straw-man baseline (§ criticism 1), just
>    pointed at the dataset instead of the comparison.
>    Practical requirements: persona is sampled per conversation and RECORDED in the manifest
>    (so a per-persona score breakdown is possible — if ICE only works for one voice, that must
>    be visible, not averaged away); personas vary **typing behaviour**, not just biography,
>    since the classifier and retrieval see surface form; the persona is given ONLY to the
>    user-role model, never to the assistant-role model or the judge, or the assistant is
>    effectively told the answer. The same reasoning applies to the hand-authored probe sets —
>    prompts written entirely in one register test one register.
> 3. **Who generates what — decided on the user's LIMITS argument, not on quality.**
>    Claude subagents (spawnable on the user's plan, isolated cold context, background,
>    model selectable haiku/sonnet) are genuinely usable for *small, judgment-heavy*
>    work. But: **plan usage is a shared resource with the user's own working sessions.**
>    Their words: if GT or judging eats the daily/weekly limit, "then i cant really work
>    with you right", and hitting the cap mid-run loses the rest of the week for both the
>    experiment *and* development. That is a scheduling constraint no quality argument
>    overrides. Therefore: **probe generation → subagents are plausible** (low volume,
>    high judgment, restartable, no deadline coupling). **GT / evolving GT → OpenRouter
>    credits**, because the 4-conversation evolving/corrected-GT script plus its JSON
>    output is high-volume model usage and must not compete with the user's ability to
>    work. **Judging → OpenRouter credits**, and the user notes the judging script has
>    historically finished in **under ~10 h running LOCALLY**, so on cloud it is neither
>    slow nor expensive — it is a smaller job than its prominence suggests. This
>    *narrows* rev 2026-07-25's "cloud is exclusive to FINAL": the exclusivity holds, and
>    within FINAL the split above is now explicit.
>
> 3b. **`experiments/curation_files/` — hand-written probes, reusable, do NOT ask the user to
>    rewrite them.** 58 files = 19 conversations x 3 checkpoints (`EC-<hash>-TURN<n>.json`; same
>    hash = same conversation, `<n>` = split turn), 649 probes raw. Probes repeat across a
>    conversation's checkpoints, so dedupe **by probe TEXT** -> **252 unique**. Do not dedupe by
>    "keep the largest-suffix file", which drops 32 unique probes (the biggest checkpoint is not
>    always the one with the most probes: EC-cca73c87 has 27 at TURN29 and 5 at TURN61). Each
>    probe carries `user_injected_prompt` + `expected_answer` against a `historical_context_block`
>    — i.e. they already have the shape FINAL's evolving-GT design wants, authored by hand.
> 4. **Shared asset already built (B1, 2026-07-25):** `scripts/classifier/pipeline/
>    stitch_icedev.py` produces `data/labeled/v2/icedev_stitched_dialogue.jsonl` — the
>    six ICE-N DeepSeek chats merged into ONE chronological conversation (3,473 turns,
>    2026-06-04 → 07-03), written in the JSONL dialogue shape `formats.parse_jsonl`
>    already accepts, so FINAL can feed it straight through the F10 import engine. It is
>    a **real** long-project memory test — months of continuous work with genuine
>    callbacks across chat boundaries — and needs no synthetic generation at all.

User decisions (2026-07-10; **cloud-provider + judge-tier clauses SUPERSEDED by the rev
above**): cloud via ~~**Ollama Cloud free tier**~~ **OpenRouter paid credits** (superseded by the rev-1 decision at the top of this file; the free tier survives only for one-off calls) — rate-limited handling still applies, fine —
the runner is resumable by design); **synthetic publishable dataset required** (private
sets can't be replicated by reviewers); **LongMemEval yes** ("would love that", spec
provides the mechanical how); **compute = one laptop, intermittent, ~a week of nights
total, not always on** → per-condition modular runs, probe-level resume everywhere;
**judge = biggest model reachable via Ollama cloud tier** (+ optional Claude lane if
the user gets access — seam only, no dependency); **better ground truth is mandatory**.

---

> **⚠ C16 (2026-07-29) — FRAGMENT ATTRIBUTION AND THE TOKEN CLAIM.** Two things
> FINAL must inherit rather than rediscover:
>
> *(Criticisms 2 and 3 in the table above already record the 4.26-vs-4.25 ROI and
> the 22,411-vs-21,025 token numbers. C16 did not rediscover those — it found the
> **ruler** underneath them, and built the instrument to re-measure.)*
>
> 1. **Report per-`leg`, not per-`source_type`.** Eight retrieval mechanisms
>    (`bm25`, `vector`, `chunks`, `codex`, `procedural`, `batch_summary`,
>    `cold`, `wide_net`) reported as five `source_type`s, five of them collapsing
>    into `"episodic"`. That is why Exp 2 could state Codex contributed 3.3% of
>    fragments and say **nothing** about which mechanism produced the other 96%.
>    `ContextFragment.leg` now carries the specific mechanism; use it.
> 2. **The token comparison must use a real tokenizer for both arms, and be
>    reported as a paired median + win-rate.** Exp 2 measured both arms with
>    `words × 1.33`, which overcounts plain prose ~20% (the baseline's shape) and
>    undercounts ICE's stamped turn format ~1.68× (ICE's shape) — the ruler
>    leaned one way. And its headline −25.2% was a mean of means over a set
>    containing one conversation where the baseline OOM'd; excluding it, ICE cost
>    **+6.6% more**. See PROVENANCE's C16 section.


## 1. Decisions

- **D1: One dataset, one memory build, one DB snapshot — conditions differ only at
  query time.** Per dataset checkpoint, LSREP replay builds the mature DB ONCE; a
  `pg_dump` snapshot is taken; every condition restores the same snapshot before its
  run. Kills replay re-runs (the exp2 week-eater), guarantees identical memory state
  across conditions, and makes any condition re-runnable in isolation (the user's
  "separate scripts per condition" requirement — which is hereby a hard rule: **no
  mega-script**; comparisons are assembled afterward from per-condition artifacts).
- **D2: Probe-level resume is universal.** Every stage (generation, answering,
  judging) appends to a JSONL keyed by `(dataset, condition, probe_id, stage)` and
  skips already-done keys on restart. A laptop that sleeps mid-run loses nothing.
- **D3: Budget parity.** `vector_rag` and `full_ice` receive the SAME total context
  budget per probe (the C16-derived budget for the routed model). The baseline fills
  it with top-k chunks; ICE fills it its way. Efficiency claims become "quality at
  equal budget" + "tokens actually used ≤ budget" — criticism 3 cannot recur.
- **D4: Datasets are scored separately; no pooled headline.** Pooling hid the
  ice_dev distortion (4.27 pooled vs 4.26/4.25 fair). Per-dataset tables with
  bootstrap CIs; the paper's summary table is per-dataset rows, not one number.
  ice_dev is retired to a stress-test appendix (the baseline-collapse story), never
  pooled again.
- **D5: The synthetic set is the headline reproducibility artifact.** Planted-fact
  generation (§2.2) with a machine-readable fact ledger = ground truth by
  construction (zero GT labeling errors — the user's #1 judge complaint), auto-
  generated probes including every temporal class, and the whole thing (generator +
  seed + transcripts + ledger + probes) ships in the repo. Private sets stay as
  ecological-validity evidence; the synthetic set is what reviewers replicate.
- **D6 (FINAL revision 2026-07-10 — user cost-comfort decides): the cloud lane
  is ~~one Ollama Cloud PAID MONTH (~$20 flat)~~ **an OpenRouter credit top-up (min purchase $5, +5.5% purchase fee, credits may expire after 1 year)** — see
  the re-costing note at the foot of §2.10; metered
  APIs are an optional appendix, default off.** Reasoning: for a student, flat
  and predictable beats metered foreign-currency billing — and the design keeps
  the cheaper lane rigorous anyway: the judge is **calibration-gated** (D8:
  κ vs the human-audited set + agreement vs the ledger auto-scorer — judge
  trust is *measured*, never assumed), and the frontier baseline stays credible
  because the paid tier serves frontier-class open models (DeepSeek-V3.1-class,
  100B+). Rhetorically this is exactly right: criticism #1 literally says
  "just pay $20/month for an off-the-shelf product" — that product is now the
  baseline. Scattered earlier cloud needs (B1's two-labeler pass, synth
  generation if not adjacent to the FINAL month) ride the FREE tier with
  resumable pacing; if that proves too slow, a second paid month is a bounded
  +$20 (worst case $40 total, ever). **The Anthropic/OpenAI adapter seam stays
  built and OFF** — if ever funded (~$5–10 suffices), it runs a ~100-probe
  prestige appendix (Claude judge + Claude longctx) with prompt caching
  required; skippable forever without touching any conclusion. Pro/Claude Code
  remains the user's interactive coding lane only — never the harness's, so
  nothing clashes. Personal datasets still require the explicit per-run
  `--allow-personal-cloud` flag (default off) regardless of provider.
- **USER-REQUIRED (rule 11):** (a) ~~subscribe one Ollama Cloud paid month~~ **load an OpenRouter credit top-up (~$20 is ample — see §2.10's re-costing)** when
  FINAL begins + set a cancel reminder (effectively one-time ~$20); (b)
  laptop-on nights (~a week, fully resumable); (c) the `--allow-personal-cloud`
  decision per run; (d) OPTIONAL and freely skippable: a small Anthropic API
  key (~$5–10) for the prestige appendix (**a Pro subscription is not API
  access** — it stays your coding lane).
- **D7: MoE runs only if it earns its slot.** Pilot gate: 50 stratified probes,
  specialist pool vs generalist; run the full `*_moe` conditions only if the pilot
  shows ≥ +0.15 mean score. Otherwise the redo drops MoE and the paper reports the
  pilot honestly. (Exp1 −0.04, Exp2 −0.02: burning nights on a known-neutral
  condition is the old mistake. B3/F15 precede FINAL in the roadmap; the pool this
  gates on is whatever they produced.)
- **D8: Judge validity is itself measured.** Three anchors: (a) the synthetic set's
  ledger allows EXACT auto-scoring for fact probes — the judge is scored against it
  (agreement = judge calibration, reported); (b) the existing 1,211 human-audited
  Exp2 probes re-judge under the new judge → κ vs human; (c) 5% of new-run probes
  get a human spot-check queue. Gate: κ ≥ 0.6 and synthetic agreement ≥ 0.85, else
  escalate judge model and re-run judging only (cheap — D2 keys by stage).
- **D9: Hallucination% is replaced.** Two measurable substitutes: **negative-probe
  pass rate** (questions about facts that provably never existed — ledger-backed on
  synthetic, authored on personal sets; a pass = the system says it doesn't know)
  and **unsupported-claim rate on the audited 5%** (human-verified). The old global
  judge-guessed hallucination number is never reported again.
- **D10: G19 gate before any run.** `configurable_orchestrator.py` is audited
  against the post-rework orchestrator (or its flags folded into the parent,
  settings-driven — preferred). An ablation harness that silently diverged from the
  real system makes every ablation a lie; this is a hard prerequisite, sequenced
  with Z1.
- **D11: Temporal scoring uses the existing "Temporal Score Quality" hook** but
  becomes a first-class probe class with its own table (as_of / range / evolution /
  which-is-current), not a post-hoc judge dimension.
- **Empirical deferrals (rule 2b):** (a) exact Ollama-cloud model roster at run time
  — pick the largest instruct model available on the tier for judge, and the largest
  long-context model for `cloud_longctx`; record both in the run manifest. (b) MoE
  pool composition — comes from B3/F15; the gate (D7) is the decision rule. (c) If
  LongMemEval's official judge prompts require an OpenAI model unavailable to us,
  the decision rule is: reuse their prompts verbatim on our OpenRouter judge and
  report ours as "protocol-adapted" (never silently substitute).

---

## 2. Algorithm & design

### 2.1 Datasets

**⚑ FINAL private LSREP corpus — locked by the maintainer, 2026-10-26 (supersedes the
private rows of the 2026-10-15 roster below).** A few private histories alongside a larger
synthetic set (designed next). Each history is one conversation replayed into its own store
— nothing is stitched or replayed cross-chat. Ids and sizes: `docs/PRIVATE_CONTEXT.md`
[PRIVATE:final-private-roster]; histories are registered in `experiments/z2/histories.py`.

| History | Pairs (sessions on the Z2 clock) | Reused from Z2 | New work |
|---|---|---|---|
| **B** — v2 Dataset B, long-form world-building | 1,119 (45) | ledger, FINAL-sealed 40% of families, answer keys | **replay again** on the fixed system (~11 h); labelled a development history (Z2 fixes were made on B evidence); **pooled into LSREP private with that role disclosed** (2026-10-28) — no hyper-parameter sweep ran on it, its FINAL questions are sealed |
| **A** — v2 Dataset A, fan-fiction continuation | 290 (12) | — | ledger + questions; untouched by tuning and Z2 — the cleanest private test |
| ~~**D** — v2 Dataset D, academic/personal planning~~ | 251 (10) | — | **dropped from FINAL 2026-10-28** (maintainer): v3's hyper-parameters were tuned on it, a deeper fit than B's testing role; no questions, replay or review |
| **Laptop decision** — the hardware/laptop decision chat (101 pairs, March–April; history `LAP`). Approved by the maintainer 2026-10-26 in place of the long DeepSeek thread first chosen, which opens as the excluded personal conversation (same first message; reserved validation history) and is **never used** | 101 (5) | — | ledger + questions; replayed alone |
| **Software project** — ERP timetable work project | 128 (5) | — | ledger + questions; a technical domain that is not ICE |
| **ICE2** — the chat continuing C's project (added 2026-10-31, pre-registration revision 4) | 331 | — | ledger + questions; replayed alone; C's kind of history (paste-heavy, technical) without C; added after Z2's C results, disclosed |

**Dropped, with reasons:** the **stitched ICE project chat** (maintainer, 2026-10-26) — BEAM's
public ~1M-token conversations cover long-horizon scale with human-validated questions and no
ledger work, while the stitched chat would be FINAL's largest prep job (~4.8M tokens of ledger)
and can never be released; the Linux-setup chats (25/37/51 pairs) and the short laptop chat
(21 pairs) — on the Z2 clock (25-pair sessions; first ask ≥ 40 turns after the fact)
they yield almost no valid questions, and their value was cross-chat; the saga review chat
(overlaps B); the other ICE chats (same subject as the stitched history); the personal and
off-topic chats (excluded); chats under ~15 pairs. Releasing any private history is a later
paper's work and needs heavy redaction.

**⚑ BEAM portion — decided by the maintainer, 2026-10-26.** [BEAM](https://arxiv.org/abs/2510.27246)
(ICLR 2026; CC-BY-SA-4.0) replaces the stitched ICE chat as FINAL's long-horizon set. Run
**natively**: each conversation is replayed through ICE's write path (the Z2 replay
machinery), then its 20 probing questions are asked once, after the last turn, and scored
with BEAM's nugget protocol (non-official judge, labelled) beside the Muse grade. It is not
LSREP — there are no mid-conversation cutoffs; the synthetic set covers that. Portion:
**128K tier all 20, 500K tier 10 of 35, 1M tier 10 of 35, no 10M** (replay ≈ 1 + 2 + 4
days at B's rate) — chosen by a fixed seed, balanced over BEAM's categories, before any
result is seen. Exact conversations and file hashes: `experiments/beam/MANIFEST.json`.
**Trimmed 2026-10-28 (maintainer):** the 1M tier is dropped and the 500K tier keeps 5 of its 10
(1 Coding + 1 Math + 3 general, drawn from the 10 with seed 20261028 — `select.py --trim`), so
BEAM is 25 conversations (≈ 1 + 1 replay days). FINAL already runs many evaluations, and B and other
histories reach ~1M tokens. BEAM is scored its own way (nuggets) and carries the full-history upper
bound on the 500K tier (Muse 1.2 in its own 1M window; on the 128K tier long context's 256K window
already holds whole conversations — pre-registration §4, §6).

**⚑ BEAM conversations chosen** (seed 20261026, revision `3205395e`; ids and hashes in
`experiments/beam/MANIFEST.json`; regenerate or verify with `experiments/beam/select.py`):

- **128K tier (BEAM split `100K`), all 20** — 2,866 user messages: Building a Personal Budget Tracker Web App in Python and Flask (Coding); Developing a Weather Forecast App in JavaScript with OpenWeather API (Coding); Building a Portfolio Website with HTML, CSS, and Bootstrap (Coding); Exploring the Geometry of Triangles (Math); Understanding the Basics of Probability (Math); Building a Portfolio-Ready Resume that Passes Any Applicant Tracking System (Writing Assistant & Learning); Mastering the Art of Persuasive Academic Essay Writing (Writing Assistant & Learning); Crafting a Standout Cover Letter for Competitive Job Markets (Writing Assistant & Learning); Designing a Multi-Purpose Personal Statement for Global Opportunities (Writing Assistant & Learning); Developing a Self-Editing System for Lifelong Writing Improvement (Writing Assistant & Learning); Deciding Whether to Use AI to Automate Hiring in My Company (Philosophical or Ethical Discussion); Considering Whether to Believe in and Live by the Idea of Free Will (Philosophical or Ethical Discussion); Selecting a Must-Read Fiction Series for Winter Evenings (Asking Recommendation); Finding the Best Streaming Movies for a Family Weekend (Asking Recommendation); Choosing Comfortable and Stylish Sneakers for Daily Wear (Asking Recommendation); Personal Finance for Everyday Life (Lifestyle); Time Management for a Balanced Life (Lifestyle); Recovering from Workplace Burnout and Chronic Stress (Therapy and Emotional Support); Creating a Legally Valid Will and Estate Plan (Legal and Administrative); Applying for a Patent to Protect a New Invention (Legal and Administrative).
- **500K tier, 10 of 35** — 5,311 user messages: Finding the Perfect Smartphone for Photography and Gaming (Asking Recommendation); Building a Successful Startup (Business & Entrepreneurship); Building a Real-Time Chat Application with Node.js and Socket.io (Coding); Creating an AI-Powered Resume Analyzer with Python and NLP (Coding); Exploring Performing Arts: Acting, Theater, and Dance (Education & Learning); Understanding and Managing Chronic Illness (Health & Wellness); Filing for a Marriage-Based Green Card in the United States (Legal and Administrative); Diving into Analytic Geometry (Math); Exploring Conic Sections in Depth (Math); Coping with Post-Breakup Emotional Pain and Relationship Trauma (Therapy and Emotional Support).
- **1M tier, 10 of 35** — 10,387 user messages: Landing Your Next Job: From Resume to Job Offer (Career and Professional Development); Creating an Autonomous Stock Trading Bot (Coding); Implementing a Custom Image Captioning Model (Coding); Mastering a New Language for Real-World Communication (Education & Learning); Navigating the World of Cryptocurrency (Financial Investment); Selling Your Home for Maximum Value (Home & Real Estate); Exploring Non-Euclidean Geometry (Math); Solving Ordinary Differential Equations (ODEs) (Math); Strengthening Communication in Romantic Relationships (Relationship & Family); Preparing for a Week-Long Hiking and Camping Adventure in Patagonia (Trip Planning).

**⚑ Synthetic LSREP set — decided by the maintainer, 2026-10-26.** Eight conversations that
cover what BEAM and LongMemEval cannot: questions asked **during** the conversation with
answers as of that point, human writing styles, the traps Z2 found, and exact control of
when facts appear and change. BEAM's simulated users write polished text (8,586 user
messages: median 52 words, 3.5% all-lowercase, 1.4% chat slang) where the private
histories do not (B 55% lowercase / 15% slang, A 92% / 0%, D 63% / 16%).

Each conversation has a **type** in the classifier's own taxonomy
(`data/labeled/label_schema.json`): a majority topic/intent/context mix, plus ~10% of turns
that need no memory (`General_Reference_&_Trivia` / `Casual_Banter` / `Null_Noise`) and a few
`Needs_Live_Info` turns, so the memory gate is exercised everywhere.

| # | Targets | Pairs | Writing style | Majority topics | Majority intents | Majority context |
|---|---|---|---|---|---|---|
| S1 | changing decisions — updates, corrections, reversals, asked as of each checkpoint | 400 | terse lowercase, typos | Admin_&_Productivity, Business_&_Finance | Strategic_Planning, Decision_Making | Needs_Memory, Temporal_Recall |
| S2 | who said what — assistant suggestions vs user decisions, hypotheticals, rejected options | 300 | rambling run-ons | Business_&_Finance, Creative_&_Media | Ideation, Decision_Making | Needs_Memory |
| S3 | pasted material — long documents, logs and code; pasted text is not "said" | 200 | formal | Software_&_Tech, STEM_&_Academics | Troubleshooting, Analysis_&_Summarization, Code_Change, Utility_Formatting | Needs_Memory, High_Complexity |
| S4 | long retention — facts planted early, never repeated, asked 100 / 300 / 600 / 1,000 turns later | 1,200 | mixed (style shifts by session) | Lifestyle_&_Health, Social_&_Relationships, Creative_&_Media | Open_Exploration, Factual_Retrieval, Generation, Emotional_Processing | Needs_Memory |
| S5 | time — real calendar gaps, relative dates, durations, event order across sessions | 500 | casual | Lifestyle_&_Health, Admin_&_Productivity | Strategic_Planning, Factual_Retrieval | Temporal_Recall |
| S6 | standing preferences and instructions that must persist; some changed later | 300 | terse | Lifestyle_&_Health, General_Reference_&_Trivia | Generation, Utility_Formatting | Needs_Memory |
| S7 | topic hopping — four interleaved projects with same-shaped facts (scoping, distractors) | 600 | casual | Software_&_Tech, Creative_&_Media, Business_&_Finance, Lifestyle_&_Health (+ Meta_AI, World_&_Current_Events) | mixed, incl. Analysis_&_Summarization | Needs_Memory |
| S8 | **style twin of S1** — the same fact plan written formally and polished; S1 vs S8 measures style invariance directly | 400 | formal, polished | as S1 | as S1 | as S1 |

**⚑ How the simulated assistant knows the conversation — decided by the maintainer,
2026-10-26.** Every conversation is far larger than any window (S3 ~163K … S4 ~977K tokens at
B's ~814 tokens per pair; real chats such as B, ~911K, outgrow real chatbots' windows too), so
the assistant never gets the whole history. Each turn it gets a short **briefing built from the
flow plan — never from the probes** (questions must not steer the conversation, and answers
re-said just before a question would make recency alone look as good as memory): only the
**local** facts — already said (nothing ahead), current value only (nothing outdated), marked
by who said them (the user decided / the assistant suggested / the user turned down), active in
this or the previous session or due again in this session; a fact the plan never touches again
(S4's retention facts) drops out once said. It also gets this session's beats, the last 8
exchanges word for word, the user's new message and any suggestion the plan schedules for the
turn, and is told to use the briefing for consistency, not to recap it. The simulated user gets
the plan, the style card, the last 5 exchanges and the items due. Checks per turn: every planted
value present on its side; no outdated value of a briefed fact in the reply; a never-again fact
never reappears; a failing turn is regenerated. The prompt stays a few thousand tokens, so the
assistant runs on whatever free or cheap cloud model is available at the time, else locally
(Mistral-family models, ~1–1.5 GPU days for all nine).
**Revised 2026-10-28 (maintainer): both sides on the cloud** — MiMo-V2.6-Flash writes the user,
DeepSeek V4.1 Flash the assistant (plain text, thinking off; the user side picked in a trial of
both, `experiments/synth/speaker_trial.py`), about $10 for all nine. The trial found the
simulated user inventing specifics the plan never gave (an offer salary turns before the plan's
own) and saying planned values early from the persona and beats, so: planned values not yet due
are hidden from the persona and beats; a user message with a planned value before its turn, a
number outside pasted material that nothing given contains, or an echo of its instructions is
regenerated; pasted values appear word for word; a planned suggestion leads the assistant's
instructions; up to 8 tries. A turn still unverified is recorded for the maintainer (or a local
model) to fix by hand. A value of four words or more may be said in other words if its key parts
appear (its numbers, capitalised words and the content words of its first clause). After the
maintainer's read of 20 S1 turns (repetitive turns, announced facts, the assistant bringing up
what was not said yet, long structured replies): the user is given the beat for where the
session should be now and told to move on, work items in rather than announce them, and
sometimes be brief, disagree or change topic; a hidden value reads as a plain phrase (a bracketed
"not said yet" made the user act out withholding it); a repeated user message is regenerated;
the assistant no longer sees the beats and keeps quick replies short. Not checked, by design:
whether the assistant's advice is right — the answer key is the plan, and the assistant's words
count only where the plan has it suggest.
**Round 4 (2026-10-28, after the maintainer's round-3 review):** plain-text prompts (MiMo answered
JSON in JSON); a DeepSeek checker reads each user message for invented specifics, contradictions,
broken character and repeats; the assistant only chats; questions about a fact due in a turn that
never verified are dropped (logs/final-synth/<id>/asks.json, excluded.json). Sample: no leaks, no
invented titles, no reminder offers; 7-8% of turns unverified (scattered: long dates or phrases not
written out, values said early, a missed suggestion, checker contradictions).
**Round 5 (after the round-4 review):** an item not found word for word is judged by the checker by
meaning (a date in another format, a rejection in other words); a first value said early is allowed
(only a changing fact's later value is too early); the checker also reads each reply (follows the
message, continuity, nothing outside the chat) and checks continuity and role reversal over the
last 10 exchanges; hidden values show as "…"; the user knows whether a message ends the day. A turn
that never verifies STOPS its conversation (never kept; relaunched up to 3 times, then repaired by
hand via repair-<turn>.json) — the dropped-questions rule of round 4 is withdrawn: every kept turn
is verified, so FINAL reads the committed asks.
**Round 6 (after the round-5 review, conditional approval):** every model sees ~30K tokens of the
conversation (was 5-10 exchanges: the models invented memories), its start moving 20 turns at a time so
each prompt starts like the last and the provider bills that start cached (measured ~1/30 the price);
this turn's notes come after the history. A suggestion counts as turned down only once the user has;
the reply check sees what is established and flags invented memories, forgetting, factual errors and
self-contradiction; the user is told which topics are not settled yet; placeholders are rejected on
both sides; every problem needs an explicit yes; every rejected try is logged (attempts.jsonl) and the
review files show it (experiments/synth/review_sample.py). The full run goes in stages with a review
between them, never all at once.

About 3,900 pairs, ~2 days of replay. **Build:** (1) a structured plan per conversation —
persona, timeline, every planted fact with its introduce / change / correct turns, speaker,
and decided / suggested / hypothetical status — drafted by a fast model and checked by a
script for consistency; **the answer key is computed from the plan** (no ledger);
(2) turn-by-turn generation — a cheap cloud model plays the user from the persona, a style
card and the facts due that turn; another family plays the assistant; (3) verification —
every planted fact present at its turn, nothing contradicting the plan, failed turns
regenerated; questions phrased and checked by Z2's question machinery. Releasable. Size
the generation from 20 measured calls (TRAPS 148).

**⚑ Ablations — decided by the maintainer, 2026-10-26; S9 only since 2026-10-28** (B's run dropped:
its questions were not written per part, and Z2 already ran it). Leave-one-out (the 10 groups) on
**S9, a purpose-built ablation conversation**. S9: ~1,000 pairs, mixed styles, ~250 questions planned **per component
group** (~20–25 each), so every ablation has questions it should hurt — exact rare terms
(BM25), paraphrased recall (vector + reranker), facts linking across turns (codex), long
turns (summaries), the conversation fold (notes), how-to steps (procedures), the memory
decision (no-memory questions — gate), same-shaped facts in different topics (clusters),
"when" questions (temporal), one thing under two names (maintenance / entity merges).
Not on S1–S8 (a conversation built for one target leaves most groups with nothing to
measure), and not on a molded BEAM or LongMemEval conversation (20 and ~1 questions each;
molding needs our own ledger and discards the benchmark's validated questions). The 9-step
additive ladder is reported from Z2, labelled pre-fix development evidence. **Build-up on S9 too
(maintainer, 2026-10-26, Z3 D10):** the additive ladder runs on S9 in Z2's frozen order (~2 GPU days with local answers; ~0.3 of reads
once answers are on the cloud, Z3 D13).

**⚑ Public data — decided 2026-10-26.** LongMemEval-S as planned, unchanged: a
100-instance slice stratified by question type, native protocol and upstream prompts,
with the oracle evidence as a read-time control (no separate oracle replay). BEAM as
above. **MemoryAgentBench benched** — not run now; reconsidered once FINAL's measured
time is known. **LoCoMo — revised 2026-10-26 (pre-registration r2): a small, clearly labelled
extra table** (all 10 conversations, its own questions; ICE and the three memory systems; known
answer-key errors and the lenient common judge stated). **Scored the way memory papers score it
(2026-10-28):** Mem0's protocol — J with its judge prompt verbatim (Apache-2.0), F1, BLEU-1 —
on categories 1–4, category 5 excluded (1,540 questions); `experiments/locomo/grade.py`.
LongMemEval-S is scored by its own judge only (`oracle.py grade --upstream-only`). It is the common ground of memory
papers, so it makes ICE comparable; it is never a headline (histories fit one window).

**FINAL build list and run estimate (2026-10-26, v3).** Rates measured in Z2: replay ~34 s
per pair (B), read passes 4–16 s per context, local answers ~50–110 s (qwen3.8:27b, thinking).

*Data curation:*
1. Private A, laptop thread, software project (519 pairs; D dropped 2026-10-28): originals, two-family ledger + detail pass, changes, questions, forward-walk
   audit, **maintainer review** (USER-REQUIRED, a few hours). Cloud, ~3–5 days wall. B: none.
2. Synthetic S1–S9 (~4,900 pairs): plans (fast model + validator), generation, verification,
   questions from the plan; maintainer spot review. Cloud, ~2–3 days wall once built.
3. BEAM (25 conversations after the 2026-10-28 trim): convert to originals with session timestamps; probes and nuggets
   to asks. Local, hours.
4. LongMemEval-S: the 100-instance slice, pinned by seed. Local, hours.

*Machinery to build (sessions, while Z2 finishes; on branch `fix-pass`):*
5. Fix-pass GPU tests and merge (G79, G60, G75, B7, DB suites) — ~3–4 GPU days, after Z2's
   local stages.
6. FINAL runner: `run_z2.py` generalised to the history registry — every FINAL history and
   condition as resumable stages behind the one command.
7. Synthetic generator: plan schema + validator, user/assistant simulators with style cards,
   per-turn verifier, plan → answer keys, question phrasing (the largest new build).
8. BEAM adapter: replay, one end-of-conversation read, nugget scoring (0 / 0.5 / 1) and
   Kendall tau-b for event ordering.
9. LongMemEval-S: `oracle.py` generalised to haystack instances (per-instance store,
   question-time maintenance, `all_evidence` control).
10. Long-context baseline condition (newest history packed into a 256K-token window — maintainer,
    2026-10-28; was 37.5K while the answerer was local). What runs where — our data vs each public
    benchmark run its own way — is the table in FINAL_PREREGISTRATION.md §1 (2026-10-28).
11. ~~Second judge (Claude Haiku 5.5)~~ → cross-family judge on ~450 answers (a fresh non-Meta model picked at the time — local or a cheap cloud model — run as the last pass;
    `CROSS_JUDGE` in run_final.py, Z3 D13): D6a qualification with planted controls; agreement report.
12. Cloud-answerer subset (~200 answers) for answerer sensitivity.
13. FINAL report: per-dataset tables, never pooled.

*Added by pre-registration r2 (2026-10-26):*
14. Scoring r2: one judge verdict per answer — correct / partial / incorrect plus flags
    (outdated value, unsupported claim, abstained); M1 accuracy, M2 supported current accuracy,
    M3 cost per correct answer; evidence distance in tokens per question and in-window /
    out-of-window membership from the long-context prompt; evidence recall; McNemar + family
    bootstrap + Holm in `report.py`. Z2's 1–5 stays as a descriptive column.
15. A-Mem (MIT, agiresearch/A-mem) as the third memory-system baseline, same isolated env and
    envelope as Graphiti/Mem0; its LLM roles on our local models.
16. LoCoMo adapter (originals with its session dates, its questions as asks; the data
    download needs the maintainer's OK; licence unstated upstream — noted in the paper).
*State 2026-10-27 (branch fix-pass):* **14 built** — `experiments/z2/scoring.py` (also Z2's
headline, Z2 D6e), wired through grade.py / report.py / FINAL's report; plus the r2 analyses: the
cross-family judge (`crossjudge-*` stages), the cloud-answerer subset as a stage, the fidelity
audit's local inventory before the read passes, and the ground-truth chain without Muse
(`--tie-breaker none`, `--verifier mimo`). **15, 16, 17 built 2026-10-27** — A-Mem (the paper's
memory layer, pinned; `experiments/final/baselines/`), LoCoMo (`experiments/locomo/`, data pinned by
sha256), the full-history runner (`experiments/final/full_history.py`; waits for `UPPER_BOUND`).
Cloud volume added by LoCoMo: ~1,986 questions × (4 ICE conditions + 3 memory systems) ≈ 13,900
answers, graded.

17. Full-history upper bound on BEAM 128K: a cloud model with a ≥ 256K window answers every
    question from the whole conversation (one cached prefix per conversation, questions
    appended); the same model also answers ICE's `full` contexts for those conversations.

*Run estimate (GPU, continuous):* replays — B 0.5 d, private 0.5 d, synthetic ~2 d, BEAM ~2 d
(was ~7.3 d before the 2026-10-28 trim), LME-S ~4 d (≈ 9 d); reads ~2 d (~16,000 contexts); answers on the cloud (Muse 1.2, Z3 D13 —
~11,500 distinct prompts; were ~10 GPU days locally); S9 build-up ~0.3 d of reads (its ~2,300 answers on the cloud); LoCoMo (ICE ~1.5 d with its reads;
the three memory systems ~0.5–1 d — on LoCoMo only since 2026-10-28); synthetic generation (local)
~1–1.5 d. **≈ 14–17 GPU days of local work after the 2026-10-28 clean-up (the runner's planning meter
says ~20 until rates are measured) — ≈ 4½–5½ weeks at ~11 GPU hours a day.** Cloud: the private
ground truth inside Z2's cloud block; then one block — answers, the judge, the cross-family
sample, the cloud-answerer subset, the full-history upper bound — sized from real calls by
`experiments/z2/allowance.py` (TRAPS 148), ≈ 1–2 plan periods. Levers if it runs long: fewer main conditions on BEAM,
LME-S 100 → 50 (−2 d).

**Current roster, maintainer 2026-10-15 (supersedes the table below, kept as the
record).** Reported in separate tables, never pooled. *Native* = the dataset's own
questions and protocol; *LSREP* = ordered replay with checkpoints, cutoff-local
questions and evolving ground truth from the Z2 question machinery
([Z2_EVALUATION](Z2_EVALUATION.md) D4).

| Tier | Dataset | Use | Notes |
|---|---|---|---|
| 1 | Synthetic long-form conversations with a planted-fact ledger | LSREP, headline reproducible | ledger loads directly as ground truth; released if permissible |
| 1 | Maintainer's conversations: proposed groups (full stitched ICE project chat, creative saga with its review chat, the untouched fan-fiction history, two cross-chat decision/how-to groups, one software project) plus FINAL-sealed B/C families; roster in `docs/PRIVATE_CONTEXT.md` [PRIVATE:final-private-roster] | LSREP, private | aggregate results only, separate table, never published raw. The tuning history and the reserved validation history are excluded |
| 1 | LongMemEval oracle **and** LongMemEval-S | native | the field's standard; v2 trailed vector RAG here. S was excluded from Z2 only. Non-official judge, labelled |
| 1 | BEAM (ICLR 2026; 100K-10M-token conversations, 2,000 validated questions) | native, scale | 128K-1M tiers fully (B is ~0.73M and C ~1.2M tokens already); 10M sampled if replay speed allows. Replay cost scales with turn count, not tokens |
| 2 | MemoryAgentBench (ICLR 2026) | native, agent-memory benchmark | accurate-retrieval and selective-forgetting subsets only, ingested through the chat path; reported as conversational memory on an agent-memory benchmark, not as an agentic-memory claim (the MCP tool path is not evaluated) |

**Private conversation groups (proposed 2026-10-15; ids and sizes in
`docs/PRIVATE_CONTEXT.md` [PRIVATE:final-private-roster]):**

| Group | Size | Why |
|---|---|---|
| ICE project — full stitched chat (six chats) | 1,737 user turns, ~5.9M tokens, one month, real timestamps | longest real project memory; its first segment is Z2's C |
| Creative saga + a separate review chat | ~1.07M tokens; reviews span 71 days | evolving story facts referenced across two chats |
| Fan-fiction history (v2 paper's fourth set) | 290 pairs | untouched by tuning and Z2 |
| Laptop/hardware decision (two chats) | ~144K tokens | a decision that changes across chats |
| Linux setup (three chats) | ~370K tokens | how-to recall across separate chats |
| Software project (one chat) | 128 pairs | technical decisions and requirements |

The v2 paper's tuning history and the reserved validation history are excluded.

**Not used, with reasons:**
- *LSREP-adapted public datasets (LME, LoCoMo):* adapting public corpora to LSREP is
  protocol work for a separate LSREP study, not this system evaluation.
- *LoCoMo:* histories short enough to fit a long-context window, so it cannot show
  what memory adds; a public audit found about 6.4% of its answer key wrong and
  its common judge accepting about 63% of deliberately wrong, on-topic answers.
  LongMemEval-S and BEAM test the same abilities at more informative scale. It is
  cheap (10 conversations) and can be added with an audited key if a venue
  requires it.

Controls on every dataset: recent/window-only, budget-matched bare vector (whole
messages), ICE warm vector, full ICE. Third-party published scores are context
only, never ranked against these. Final sizes, licences and adapters are fixed at Z3.

| id | source | role | cloud-allowed |
|---|---|---|---|
| `flaw` | existing (1,119 turns, creative) | temporal-rich personal set (saga evolution = real evolution probes) | no (default) |
| `masters`, `shinchan` | existing personal | ecological validity | no (default) |
| `synth` | **new generator** (§2.2) | headline reproducible set; perfect GT | yes |
| `lme` | LongMemEval-S subset (§2.8) | external anchor vs published systems | yes |
| `ice_dev` | existing | appendix stress test only | no |

### 2.2 Synthetic dataset generator (`experiments/final/synth/`)

The reproducibility artifact. Design:

1. **Fact ledger first, text second.** A seeded generator produces a persona and a
   ledger of facts with lifecycles: `{fact_id, theme, value_v1, introduced_turn,
   revisions: [(turn, new_value, kind: revised|reversed|abandoned)], never_facts:
   [...decoys never stated...]}`. Themes span the label schema (project/technical,
   preferences, relationships, creative work-in-progress, admin/life) so MoE routing
   and intent gating are actually exercised. Targets: **≥1,200 turns across 8
   conversations, 4–6 simulated months, 60–80 tracked facts, ≥35% revised at least
   once, ≥15 never-facts.** Timestamps are scheduled (sessions on a calendar) so
   T-track sees real temporal structure.
2. **Turn generation with fact injection.** Per scheduled turn, the generator LLM
   (bg model or cloud tier) writes a natural user+assistant exchange that MUST
   express the scheduled fact operations. **Verification pass:** each scheduled fact
   value must appear (string/paraphrase check: value string or its NER-normalized
   form present) in the generated turn; on miss → regenerate (≤3 tries, then
   simplify the sentence template deterministically). The ledger is therefore true
   by construction.
3. **Auto-probes from the ledger** (no human labeling, no GT errors):
   current-value (`what is F now?` → last value), **as_of** (`what was F in
   <month>?` → value valid then), **evolution** (`how did F change?` → ordered value
   chain), **which-is-current** (present old value, ask if still true → must flag
   supersession), **negative** (ask about a never-fact → must say unknown),
   enumeration (all facts in a theme), cross-conversation (facts whose intro and
   revision live in different conversations — H1 finally measured). Probe phrasing:
   template + LLM paraphrase pass (paraphrases keep probe_id → GT mapping).
4. Artifacts shipped: `persona_seed.json`, `ledger.json`, `transcripts/*.jsonl`,
   `probes.jsonl`, and the generator itself. A reviewer reruns everything from the
   repo.

### 2.3 Conditions (each = one `run_condition.py` invocation, own artifact dir)

| condition | what | datasets |
|---|---|---|
| `control` | sliding window only, no memory | synth, flaw |
| `vector_rag` | tuned single-leg vector baseline at ICE's budget (D3) | all |
| `full_ice` | post-rework ICE via public `retrieve()` | all |
| `full_ice_moe` | + registry routing | D7 pilot gate first |
| `cloud_longctx` | the cloud lane's frontier model, full-history stuffing (as much as fits its window, newest-first) — the "just pay $20/month" baseline | synth, lme (+personal only with `--allow-personal-cloud`) |
| `full_ice_cloud` | **ICE's retrieval/assembly (identical to `full_ice`) with the SAME cloud model answering** — the memory-system head-to-head at equal answerer strength: ICE's ~20k curated context vs the stuffed window, same brain (new condition, user 2026-07-10; also pre-validates F11's cloud-models-in-ICE path) | synth, lme |

Answer model for local conditions: the same generalist for all (whatever Z1
promoted; record in manifest). MoE uses the registry. One answer per probe
(temperature 0.2, seeded) — the old runs' repetition-cleaning scripts existed
because of duplicate answering; don't recreate that problem.

### 2.4 Probe taxonomy & quotas (per dataset, authored where not auto)

factual-current 30% · temporal (as_of/range/evolution/which-is-current, evenly) 25% ·
anaphoric/ambiguous phrasing (H4 — human-authored, incl. the messy real style) 15% ·
cross-conversation (H1) 10% · enumeration/aggregation 10% · negative probes 10%.
Personal sets: existing probes are reused where they fit the taxonomy; temporal and
negative probes are newly authored (~40/dataset — flaw's saga evolution provides
ready evolution material). `lme` keeps its own question set/types unchanged.

### 2.5 Ground truth & judging

> **2026-10-29:** the judge, rubric and grading path are those of `experiments/z2/grade.py`
> (grade-2, Z3 D14, pre-registration r3 proposal); the text below is the earlier design.

- **GT:** synth = ledger (exact). Personal sets = regenerated GT with **citation
  requirement**: every GT claim carries source turn ids; an automated pass verifies
  the cited turns contain the claim's key strings (NER-normalized); failures go to a
  fix queue before any judging. (This is the "SOO many errors" fix — GT that can't
  cite its source doesn't enter the benchmark.)
- **Judge (final, per D6):** primary = the **strongest instruct model on the
  Ollama paid month that passes D8's calibration gates** (try largest first —
  DeepSeek-V3.1-class), temperature 0, fixed rubric prompt (1–5 +
  per-dimension flags: correctness-vs-GT, era-correctness for temporal probes,
  unsupported-claims list). The 5% human-spot-check stratum is the standing
  second opinion; the optional Claude appendix (D6) adds a third if ever
  funded. Fact/negative probes on synth are ALSO auto-scored from the ledger
  (exact/normalized match) — the judge's agreement with auto-scores is the
  calibration statistic (D8), gating whichever judge runs: **a judge that
  fails the gates gets swapped for a bigger one, so the cheap lane can never
  silently cost rigor.**
- **Score of record:** auto-score where it exists (synth fact/negative), judge
  elsewhere; human spot-check 5% stratified (existing `manual_evaluate.py` flow).

### 2.6 Metrics & statistics

Per (dataset, condition): mean score, 95% bootstrap CI (10k resamples), paired
win/loss/tie vs `vector_rag` (same probe), tokens-used distribution (honest full-
prompt counting both sides — exp1's corrected protocol, kept), SPF, negative-probe
pass rate, temporal-class table, judge-agreement stats. Significance: paired
bootstrap on score deltas; report the CI, not stars. **No pooled cross-dataset
headline (D4).** Longitudinal curves (score vs checkpoint) kept from exp2.

### 2.7 Ablation (subtraction, redesigned)

**2026-10-15:** Z2's ablations are development evidence (Z2 results get fixed
against), so FINAL repeats them on the frozen post-fix system: read-time
leave-one-out (and the additive ladder if answer limits allow) on the saved stores
of the synthetic set, LongMemEval-S and the private set. No new replays are needed for read-time ablations.

From `full_ice`, subtract one at a time: `rrf`, `chunk_retrieval (C2/C3)`,
`cluster_restrict (C5)`, `codex (A-track)`, `recency (C8)`, `timescope (T)`,
`dynamic_budget (C15/C16)`, `keyword_boost`. Datasets: **synth (full probe set,
auto-GT) + flaw (40-probe subset)** — two natures, same judge as the main runs
(criticism 4 dead). Runner = same `run_condition.py` with `--ablate <flag>` (the
post-G19 flag mechanism). Budget: 8 flags × ~490 probes ≈ 2–3 nights.

### 2.8 LongMemEval adapter (`experiments/final/lme/`) — the mechanical "how"

1. Fetch the LongMemEval dataset (HF hub; pin the revision in the manifest). Use the
   **S** variant, stratified subset of ~150 instances covering all question types
   (incl. its temporal-reasoning and knowledge-update types — they map 1:1 onto our
   temporal classes).
2. Per instance: create a fresh conversation set, **replay its haystack sessions
   through the LSREP/F10 ingestion path with the dataset's session timestamps** (ICE
   lives through them: post-flight, codex, clustering — same as any import), then ask
   the question through the normal `/v1/chat/completions` path.
3. Score with the benchmark's official protocol (its judge prompts, adapted per
   D-deferral c); report per-question-type accuracy next to the published numbers of
   long-context/Mem0/Zep-class systems from the LongMemEval results table (cite; we
   compare against *published* numbers, we don't rerun competitors).
   **⚑ RE-OPENED AS AN EXPLICIT USER DECISION, 2026-08-04 — not yet reversed.** The
   "published numbers" comparison is the weakest answer to criticism 1 and a reviewer
   discounts it correctly: different hardware, different base model, different judge.
   **A stronger option exists and costs nights rather than money** — Mem0, Letta/MemGPT
   and Graphiti (Zep's core) are open source and self-hostable, so they can be pointed
   at **the same local Ollama model** and fed the same haystack and probes, judged
   identically. That is a true head-to-head on identical hardware.
   **Cost, honestly:** ~a night per system to wire up and *verify it actually ran* (this
   project has repeatedly found subsystems that looked healthy and were dead), and
   fairness demands using their **defaults** with versions pinned in the manifest — a
   competitor you tuned badly is worse than no competitor, because it is the first
   thing a reviewer probes.
   **Recommendation if reversed: exactly ONE competitor, Mem0** (most-cited, most
   self-hostable), as a stretch arm — one run properly beats three run sloppily, and
   the fallback to published numbers loses nothing. ⚠ **This contradicts the sentence
   above, so it needs a rev note recording the reversal BEFORE any code is written**
   (README rule 12); otherwise a later session finds code doing what the spec forbids.
   ⚠ Also verify licensing/self-hostability first — it was recalled, not checked.
   **What is NOT possible either way:** ChatGPT's and Claude's memory features have no
   API for programmatic benchmarking. **State that as the reason** in the paper rather
   than leaving the omission to look like an oversight.
4. `vector_rag` and `cloud_longctx` run the same instances (baseline + frontier
   anchor on neutral, public data — criticism 1's clean kill).

### 2.9 Runner architecture (`experiments/final/`)

```
run_replay.py     --dataset X [--checkpoint N]      # build memory; pg_dump snapshot per checkpoint
run_condition.py  --dataset X --condition C [--ablate F] [--resume]   # restore snapshot, answer probes → answers.jsonl
run_judge.py      --dataset X --condition C [--resume]                # judge/auto-score → scores.jsonl
run_metrics.py    --dataset X                                          # tables + CIs → metrics.json
run_report.py                                                          # cross-dataset paper summary .md (per-dataset rows)
```
Every script: idempotent resume (D2), a `manifest.json` (git commit, model ids,
settings hash, dataset hash, timestamps), structured progress logging. Cloud client:
shared adapter with pacing/backoff (D6). Nothing imports experiment code into `src/`
or vice versa beyond the public API + configurable orchestrator.

### 2.10 Sizing (fits "a week of nights, laptop, intermittent")

Main runs: ~1,450 probes (synth 400, flaw 250, masters 200, shinchan 200, lme 150,
control extras 250) × ~4 local condition-passes ≈ 5,000 local generations ≈ 40–55
GPU-hours → 5–6 nights. Ablation ≈ +2–3 nights. Judging rides the cloud lane
(paced, resumable, zero GPU). ~~**Cost (plan of record): one Ollama Cloud paid month ≈ $20 flat**~~ — **VOID, see the re-costing immediately below.** It covered
judging (~4,500 calls), `cloud_longctx`, AND `full_ice_cloud` (~550 ICE-context
calls); worst case +$20 if B1's labeling can't ride the free tier. Optional
Claude prestige appendix: ~$5–10 of API credit for a ~100-probe subset. (The
metered-API estimate — $30–60 — stays recorded for comparison; the flat lane
won on predictability, and the calibration gates keep it equally rigorous.) Replay happens once per dataset (snapshots reused).
If the week overruns: the priority drop order is fixed — ablation flaw-subset first,
then `control` on flaw, then lme to 100 instances. Never drop: synth main runs,
budget parity, temporal probes, judge calibration.

---

#### ⚑ RE-COSTED 2026-08-04 against live OpenRouter prices — and the volumes SCALED

The old "$20 flat month" was a *subscription* shape. The plan is metered now, so the
cost is a function of tokens, and the volumes below are the **scaled** ones (the
earlier sizing under-counted the judge lane by half — the AI-USAGE MAP mandates a
**DUAL** judge, so every answer is scored twice).

**Live price used (checked 2026-08-04):** DeepSeek-V4-Flash on OpenRouter
**$0.068/M in · $0.137/M out**, 1M context — *cheaper* than the $0.09/$0.18 the
rev-1 block recorded in July 2026.

| lane | scaled volume | est. |
|---|---|---|
| judge — **×2, dual** | ~4,500 answers × 2 = **~9,000 calls** (rubric ~1.5k tok, cached ⇒ ~free; ~800 tok variable) | ~$0.75 |
| `cloud_longctx` | ~550 calls, full history per probe — the one genuinely large lane; sticky routing keeps the repeated history warm | $1–4 |
| `full_ice_cloud` | ~550 calls × ~8k assembled context | ~$0.35 |
| GT generation | ~1,000 calls | ~$0.20 |
| **subtotal** | | **$2.5–5.5** |

**Double for reruns/resume overhead, add a possible judge escalation (~$10) ⇒
realistic $10–20, worst case ~$30.** Against the ₹5,000 (~$60) cap that is 2–6×
headroom. ⚠ **The cap was a guard, never a forecast** — do not load ₹5,000 of
credit on the strength of it. OpenRouter's **minimum purchase is $5**; ~$20 is
ample for the whole of FINAL.

⚠ Purchase mechanics that affect *when* to buy: **+5.5% fee** on every credit
purchase ($0.80 minimum), no markup on inference itself, and **credits may expire
one year after purchase**. So buy once, near the run — not early and not large.

#### ⚑ FOUR DISTINCT MODEL FAMILIES ARE REQUIRED, not three (derived 2026-08-04)

**Superseded 2026-10-27 by Z3 D13** (one cloud answerer for every condition; judge and
answerer share the Muse family, measured).

The AI-USAGE MAP's rule is "two judges of different families, and no judge may share
a family with the answerer." Applying it to the actual condition set gives a
stricter constraint than it first reads, because **two conditions make a CLOUD model
the answerer**:

1. **local answerer** — whatever Z1/[A12](../ROADMAP.md#a12) promotes (Qwen- or Gemma-family today)
2. **cloud answerer** — the frontier model for `cloud_longctx` / `full_ice_cloud`
3. **judge A** — family ≠ 1, ≠ 2
4. **judge B** — family ≠ 1, ≠ 2, ≠ 3

⇒ **four distinct families minimum.** Consequence for A12: **choosing the local
model narrows the judge pool**, so the two decisions are coupled and the local
choice should be made knowing which cloud families remain available.

#### ⚑ PROVIDER SPLIT — OpenRouter for FINAL, NOT a coding subscription (2026-08-04)

Flat-rate coding subscriptions (e.g. OpenCode Go, $10/mo, OpenAI-compatible at
`https://opencode.ai/zen/go/v1/chat/completions`) are cheap and *technically* usable
here. **They must not serve FINAL.** Their own docs state the roster "may change as
we test and add new ones" — which is precisely the reason rev-1 rejected the Ollama
Cloud free tier: **a shifting roster cannot give the pinned, manifest-recorded model
a paper requires.** If the judge model is withdrawn, the results stop being
reproducible. Such a plan is the right tool for *unbounded exploratory coding*, and
the wrong one for a bounded, citable experiment.

## 3. Files & integration points

All new code under `experiments/final/` (+ `experiments/final/synth/`, `lme/`).
Reuse, don't rewrite: LSREP replay machinery (unmature/mature runners),
`manual_evaluate.py` flow, `generate_paper_summary.py` table style. `src/` changes:
**none** beyond what earlier roadmap items already landed — the experiment consumes
the public API and the (post-G19) configurable orchestrator. Settings additions:
`cloud_base_url`, `cloud_api_key_env`, `cloud_hourly_call_budget`,
`allow_personal_cloud` (default False).

## 4. Edge cases & failure modes

- **Laptop sleep / power loss mid-stage:** JSONL append + skip-done keys; a killed
  run resumes with zero loss. pg_restore is idempotent per snapshot.
- **Cloud 429 / tier exhaustion:** backoff + hourly pacer; judge lane can trail the
  answer lane by days without blocking anything (stages are decoupled).
- **Judge calibration gate fails (κ < 0.6):** escalate judge model, re-run
  `run_judge.py` only; answers are never regenerated for a judge problem.
- **Synthetic generation drift** (fact not expressed): verification-regenerate loop,
  deterministic template fallback at 3 misses — the ledger is never silently wrong.
- **LongMemEval instance too big for replay time:** per-instance turn cap with the
  instance id logged as truncated; excluded from headline lme numbers if truncated.
- **MoE pilot inconclusive (|Δ| < 0.15):** MoE dropped, pilot reported (D7) — the
  neutral result is a finding, not a failure.
- **Snapshot/restore version skew:** manifests carry the git commit + alembic head;
  `run_condition.py` refuses to run against a snapshot from a different alembic head.
- **Probe leakage:** probe generation reads transcripts only (never retrieval
  internals); paraphrase pass keeps ids; synth probes derive from the ledger, not
  from generated text.

## 5. Validation checklist (of the experiment machinery itself, before real runs)

Dry-run gate on a 10-turn mini-dataset committed as a fixture:
1. replay → snapshot → restore round-trip leaves identical row counts.
2. `run_condition.py --resume` after a mid-run kill produces no duplicate/missing
   probe ids.
3. Budget parity: baseline and ICE prompt token counts within ±2% of the same budget.
4. Honest token counting: recomputed from the actual assembled messages, both
   conditions, matches the logged numbers.
5. Ledger auto-scorer: hand-checked on 20 synth probes (incl. as_of and negative).
6. Judge rubric returns parseable JSON on 20 probes; calibration stats compute.
7. Ablation flag `--ablate timescope` produces byte-identical retrieval to
   `full_ice` for a non-temporal probe and different retrieval for a temporal one.
8. lme adapter: one instance end-to-end (replay → question → official-protocol score).
9. Manifest completeness: every artifact dir carries commit/models/settings/dataset
   hashes.
10. `run_report.py` regenerates all paper tables from artifacts alone (no live DB).

## 6. Look-ahead constraints

- **H1/H2/H4** are partially discharged here (cross-conversation probes, a second
  "user" via the synthetic persona, realism quotas) — update Track H notes on
  completion. **H3** (year-scale) explicitly NOT covered: the synthetic set is
  months-scale; note it as future work in the paper.
- **B3/F15:** the MoE pilot consumes their pool; keep `find_best_model` untouched by
  experiment code.
- **F10:** SHIPPED first (2026-07-20, commit `316e11f`) — the ingestion engine is
  live at `src/ingestion/importer.py::import_conversations(db, runtime, source,
  policy, *, run_id, classifier, embedder, llm, deadline, progress_cb)`, consuming
  an iterable of `NormalizedConversation`. FINAL's lme/synth adapters are consumers
  #2/#3: write them as new functions in `src/ingestion/` that yield
  `NormalizedConversation`s (dataset session timestamps as the turn `ts`, so the
  replay's sessions come out gap-derived), then call `import_conversations` — do
  NOT rebuild the replay loop, decay handling, or idempotency here. `fast_forward`
  is a settled policy string; `formats.py` is the pattern for a new adapter.
  Original note: the lme/synth replay adapters are F10's ingestion path exercised
  at scale — anything built here lands as reusable F10 machinery, not
  experiment-only code.
- **G23:** SHIPPED first (2026-07-19) — call `src/memory/backup.py::snapshot_db(out_path)` for per-checkpoint snapshots (pg_dump -Fc, host-else-container); do NOT rebuild the wrapper here. Original note: pg_dump snapshotting built here is G23's backup mechanism in embryo —
  share the wrapper.
- **Paper corrections block (roadmap intro):** the NER and corroboration-trap
  corrections must land in the paper text alongside the new results.

## 7. Traps

- **Don't pool datasets for headlines** — the single most damaging distortion last
  time (ice_dev's 1.23 baseline made 0.01 look like 0.4).
- **Don't re-run replay per condition** — snapshot/restore is the whole efficiency
  design; a condition that "just replays quickly" will eat the week.
- **Don't let the judge see condition labels** or fragment provenance — answers are
  judged blind, shuffled, with probe_id only.
- **Don't hand-fix GT in place** — every GT edit goes through the citation-verified
  regeneration path or it reintroduces the silent-error class.
- **Don't implement any of this before Z1** — FINAL measures the finished system;
  measuring mid-rework produces numbers that are stale before they're written.
- **Don't quietly swap judge/answer models mid-run** — manifest mismatch = new
  condition dir, full stop.
- **Don't expand the condition matrix** ("just one more variant") — the drop-order
  in §2.10 exists because the week WILL overrun; additions come out of that budget.
