# ICE architecture: dated notes, moved out 2026-12-22

Word for word from [`ICE_Architecture.md`](../ICE_Architecture.md) as it stood on 2026-12-22: the section on the development-era
measuring instrument (§1.3) and the change notes that had gathered after §14. Never edited; links are as they were there. What of it
still holds is in one table at the end of the live document.

## Section 1.3: the development-era measuring instrument

### **1.3 V3 historical evaluation instrument (2026-10-01)**

**Completed development run, 2026-10-07:** r4 processed1471 recorded turns,
259 as-of prompts and117 admitted occurrences in four answer arms. All five
stages finished diagnostically;456/468 answers returned,12 remain ungraded
incomplete completions. The cloud judge remains unqualified, and its absolute
grade for the same full answer differs across contrasts on36/111 fully graded
cases. Detailed [results and limits](PROVENANCE.md#2026-10-07--v3-completed-r4-development-campaign)
now supersede the prelaunch/paused state below. This run provides evidence of
long-term memory utility, not a certified accuracy, whole-product qualification
or an independent vector-baseline win. The next
[repair/tuning/Z2 contract](specs/V3_POST_RESEED_REPAIR.md) is a plan, not runtime.
Its P8 independent-review packet now exists:36 disagreement answers plus24
stratified agreement controls,20 qualification/40 development reserved before
labels with repeated families grouped. Six blinded batches retain complete
question/reference/source/answer evidence, separate mutable labels and verified
immutable hashes on rerun. Human labels and independent rubric qualification
remain pending; this does not newly qualify Muse.

The explicit `score_frozen_answers.py` diagnostic path now separates absolute
grading from preferences. Each exact answer/question/reference/complete-source/
cutoff/provider/rubric identity gets one private durable grade task, independent
of arm name or comparator. Both-order preferences use separate tasks, receive
no grades and cannot change them. Plans/report bind grade receipts; order
disagreement remains uncertain. Default is read-only planning; explicit run/
resume uses two durable attempts, retained terminal errors and fresh-outage
pauses. Completed caches/report are byte-stable. The historical r4 paired judge
and its saved verdicts remain unchanged; no automatic campaign integration or
human/model qualification is implied by controlled SDK checks.

**Reviewed task consumers,2026-10-10:** generated catalog `probe_type` remains
origin/target metadata. The scorer-only `metric_contract.py` preserves reviewed
knowledge/task labels, source-turn count and age cohort in independent reports
and offline development keys. Lookup-only, single-source private/assistant
history with reviewed older-source answerability is the rank-tuning cohort;
synthesis/multi-hop/temporal/procedural/negative/public/mixed tasks retain separate
coverage/semantic outcomes. Before controls and unknown age never inflate the
older-source strata. Own-arm reports preserve uncertain and absent grades,
overlapping task groups and dependent/unassigned families. New plans bind the
helper identity; old r4 artifacts remain unchanged. The73 development keys have
only5 tuning/2 validation rank-eligible occurrences; no calibrated answer result
or sufficiently powered retrieval optimization follows from those counts.
The [historical16-claim register](reviews/2026-10-10-v3-historical-finding-register.md)
also records suspended/withdrawn old findings and current empirical gaps without
borrowing old extractor percentages. Whole parent acceptance remains pending.

`scripts/z1/seed_v3.py` replays the selected recorded histories through shared
preflight/final preparation before storing each existing reply and running
post-flight. An isolated source clock covers Python/ORM and explicit SQL
time decisions. The ten periodic memory jobs use the production registry,
cadence and cycle cap, with a declared serial turn-boundary schedule. This
instrument does not reproduce asynchronous streaming, leases/GPU deferral or
idle session-end bursts. Source-time provenance stays explicit: two selected
text-export histories have simulated five-minute dates, while the third
matches original provider times. Simulated cadence is not real calendar
retention. Historical turns retain normal context-exposure
writes; diagnostic full/no-Codex/vector/recent probes are read-only observers and
freeze prompts for later cloud answering. Completion validates exact turn,
source and checkpoint identities; snapshots compare every table's row
fingerprint. Retrieval source rank/survival locates loss, while independently
reviewed expected answers and a calibrated blind judge are needed to establish
supported answers per prompt token. No complete quality run is implied by
short path checks. [Execution contract](specs/RESEED_PLAN.md) and
[current audit](reviews/2026-09-29-v3-reseed-harness-audit.md) own the coverage.
`calibrate_answer_judge.py` checks the campaign's actual cloud request and
rubric in both orders, separating authored controls from human-reviewed real
pairs. Its results never automatically qualify the judge. Cloud judging uses
stable provider sessions and supplies historical question/source dates.
V3 campaigns also judge both display orders, retaining raw grades/preferences.
Order disagreement yields an uncertain preference or affected absolute grade;
an API/schema error keeps the pair incomplete. Factual grades are primary.

`run_v3_campaign.py` provides one manual entry point for seed, snapshot,
answer, judge and report stages. Default invocation is status; initialization
creates private review packets without seeding or calling APIs. Replay recovery
pins code/settings/inputs and local writer manifest digests, saves all 35 tables
with a durable trace prefix, and retains independent query-time snapshots for
later as-of tuning. A completed seed resumes without changing its trace bytes.
Cloud stages pin transport/input identity and persist each answer/judge order;
a saved first order is reused even after a failed second call, and outages stop
with explicit resumable progress. Since 2026-10-03, the parent displays live
stage/arm progress from saved artifacts: processed and durable turns, checkpoint
probes, successful answers and judge orders. It does not change replay inputs
or writes; snapshot/report show indeterminate work. Explicit provider-truncated
answers/verdicts remain failures even when text or parseable JSON is present;
answer records retain available completion metadata (missing is unconfirmed).
The coordinator now retries fresh persisted local extraction/completion and
temporary connection/server failures once after2 seconds (two total attempts,
maintainer cap2026-10-04).
Each seed retry restores the verified recovery snapshot; cloud retries retain
successful prior calls/orders. Quota/authentication, identity/resource/unknown
failures pause visibly with saved state. Attempt receipts retain the policy;
Original-turn coverage and successful memory processing are separate contracts.
Since 2026-10-04 new manual bundles use `worker_failure_policy=continue` and
`cloud_failure_policy=continue`; standalone tools default to strict. Post-flight
has two local attempts, then keeps its original and any independent successful
derivatives with a degraded receipt. Periodic jobs get one attempt per due
cadence, retain committed partial changes in the trace and keep failed-attempt
time separate from successful cadence. Three consecutive transport failures
of one worker checkpoint the current turn before an outage pause. Responsive
malformed/truncated local outputs remain degraded but reset the transport streak
(correction 2026-10-05); their partial text is never accepted. Database,
source/provenance, preflight/probe and unknown failures remain controlled pauses.
Checkpoint state pins fault receipts/streaks; new bundles save each completed
turn. A copied70-turn store measured4.21/4.12s per full snapshot; future cost
grows with store size and this is not a whole-campaign latency result.

A reviewed instrument-only continuation can preserve a paused seed without
changing any writer. `prepare_worker_continuation.py` verifies all pinned files
against the checkpoint snapshot's Git version and a closed old/new code-digest
registry. Only an exact registered instrument transition may differ. It archives the immutable checkpoint
files and copies the committed trace prefix, never editing old identities.
Resume still requires identical settings/models/inputs/plan/database, verifies
the SQL restore and records each ordered instrument boundary in trace/report.
Distinct receipts preserve earlier repairs and prefix archives. Unregistered
code or writer changes remain refused. R4's control correction preserves 1434
originals/213 checkpointed prompts; the failed cutoff's provisional probes must
be rebuilt. Recent-only retains shared budgeting but skips the entire search;
vector-only excludes nearest-era notes and uses the normal warm-vector leg
under low confidence. Full/no-Codex temporal and fallback behavior is unchanged.
Degraded workers remain quality evidence, not repaired facts.

V3 manual paired judgments use the explicit `opencode-muse13` Responses profile
for new bundles/current r4; an available `opencode-deepseek-v41-flash` Chat
Completions profile is an explicit alternative. The coordinator supplies
`ICE_JUDGE_PROFILE` only to judge children, preserving the frozen seed's global
settings and its legacy PROBE_MODEL. The shared cloud adapter validates completion
status, sends the stable session/ICE user-agent and has no hidden SDK retries.
Judge/calibration identities bind model/profile/endpoint/decoding/transport bytes;
raw orders retain response IDs/usage/status. Status/report expose judge selection.
No automatic model fallback; independent v3 judge qualification remains pending.

Completed v3 answer artifacts are immutable on resume after frozen receipt
validation. Successful calls clear temporary reservation error metadata; only
actual failed unconfirmed requests can become degraded. A closed old/new
answer-runner registry admits completed historical outputs for read-only reuse,
with all other identities intact. New outputs also pin the compatibility helper
and registry bytes. Old partial outputs do not get this compatibility exception.
The2026-10-09 text-free completion telemetry revision has exact registered
runner/adapter/helper hashes for finished read-only reuse, with closed transition
composition and an actual-current-registry hash. Unknown component/profile/input
changes remain refused; this never permits calls under an old writer identity.
`repair_judge_inputs.py` can restore false success-disposition fields only when
both reconstructed files match the judge's original byte hashes exactly. It
locks the campaign/answer/judge, archives inputs and untouched judge state before
writing, and records restoration receipts; it cannot edit judge identities or
grades. Progress counts actual errors rather than stale success dispositions.

Cloud answers/orders reserve attempts durably before sending (two maximum,
including interrupted calls with unknown outcome). Isolated exhausted
transport/server/completion/verdict failures retain ungraded ERROR rows and
continue. Failed-answer pairs consume no judge calls. Three successive cloud
failures pause; quota/authentication/unknown errors pause immediately.
`processing_complete` marks every planned question attempted, while `complete`
requires all outputs successful. Diagnostic reports keep all planned cases,
cloud errors and clean/degraded/gold-source-failure strata. Fault metadata never
enters answer/judge prompts.
Cloud adapter generations and incomplete exceptions now retain bounded text-free
provider receipts: response ID/model/status, supplied incomplete reason/error
code and nonnegative numeric usage/reasoning/cache counters. Answer attempts and
raw judge errors preserve these independently from content; a successful retry
clears the failure receipt. Missing reasons stay unknown, so old r4 incomplete
responses cannot establish token-cap causality. No profile/cap/retry change.

Model quote copies are resolved by unique whitespace/case-equivalent matching
to original source spans; originals are never lowercased in storage. Unsupported
or ambiguous quoted rows cannot write graph assertions; their original chunk
remains an attributed searchable claim alongside valid rows. Missing/malformed
fields and truncated completions still fail. The
source-proof/need guards now reuse that original-copy aligner too. Exact copies
retain their existing priority; ambiguous distinct spellings and paraphrases
stay unknown. Alignment warns without source text and returns original bytes;
complete-source/leading-context NLI still checks both fixed frames. A matching
quote never supplies semantic proof by itself. Native
source-proof/need calls retain their owned model until idle drain, with provider
load/prompt/evaluation timings and a nonnegative unattributed provider residual
only for complete, finite and consistent durations. Missing/inconsistent timing
remains unknown; the residual is not identified as loading/thinking/queue time.
Serial seed exit releases owned models because
it has no live idle scheduler. The foreground generation flag starts only inside
the protected generation boundary, so disconnecting during initial status events
does not leave maintenance blocked.
The manual store clones current memory-table
DDL only, preserving production indexes/defaults; this does not certify the
historical fresh migration chain. Routing is controlled per-prompt automatic
selection without session stickiness, reported with gate probabilities and
shared foreground pressure. Source labels require cutoff/recent-history review
and explicit semantic task/knowledge scope. Exact answering messages accompany
each answer; source presence is not semantic support or proof of use.
Since 2026-10-03, each post-flight trace also freezes its initial summary,
abstract and original-body hash. Maintenance events preserve exact changed
semantic rows, including text/provenance before and after a rewrite or removal,
with an explicit observed table list. Vectors and repeated original bodies stay
in full snapshots. Observer time is measured separately from callable time;
this is private inspection evidence, not automatic semantic grading or a
complete transaction log. Status distinguishes completed source review from
remaining invalid/uncertain dispositions and independent judge qualification.
Both review packet kinds can supply a source-reviewed expected-answer correction
without changing the frozen catalog key. Answer records retain both keys;
neither is answering context. Reviewed natural repeats retain distinct cutoff
identities and optional semantic family declarations; reports distinguish
occurrences from declared families without inferring independent sample size.
Paired outcome reports consume the reviewed knowledge scope and semantic tasks:
absolute grades, resolved paired correctness and estimated prompt cost are
separate for each scope/task. Public-knowledge controls cannot hide a private
recall failure in the old probe-type total. Zero-case and unreviewed groups,
errors and uncertain grades remain visible. Task groups overlap and occurrences
within one declared family remain dependent; these reports do not qualify the
judge or demonstrate causal memory use.
A private development-repeat packet can add up to four reviewed unchanged-fact
families, each at a native recent cutoff and one existing later cutoff. The
manual entry point detects it automatically; replay/recovery pin its bytes and
answering requires that same review. Both phases use the four read-only prompt
arms. Recent controls stay separate from old-memory strata. Before/after
reports retain per-arm grades, unresolved/missing phases, token/source-presence
deltas and dependent family identity. This small development diagnostic is
not the final semi-LSREP schedule or a causal retention claim.
The [manual guide and measurement matrix](reviews/2026-10-01-v3-manual-campaign.md)
state remaining coverage, label and qualification limits.

**V3 post-reseed preparation,2026-10-09:**
`experiments/v3_repair/prepare_inputs.py` seals private original/review/code hashes
without a DB or model call. Two development histories contain352 recorded pairs
and73 reviewed keys, reserved67/6 by complete history before new outputs.
Keys carry reviewed metric contracts and separate partition counts; arbitrary
generated types cannot replace missing task intent or join single-source tuning.
Previously exposed development sources are not untouched users. Final semi-LSREP
reserves both paper histories B and C (1119/325 pairs), with isolated state and
the same complete additive/leave-one-out/lifecycle/vector-control roster; report
each history before aggregate. All792 legacy occurrences/128 families still need
new through-cutoff source/correction/repeat review. The planner reports archive
disagreements/incomplete byte-match coverage rather than rewriting originals.
Oracle-only scorer keys preserve500 official string/integer answers. All keys
stay separate from answering evidence. Atomic locked products and a final seal
verify unchanged resume; input/code/settings drift requires a new private bundle.
Safe declared local model roles/pins, classifier/schema paths and NLI revision
are bound too; string pin changes can no longer evade the numeric inventory.
Unset pins are unresolved. Downloaded weights, serving capacity and job quality
remain separately unqualified.
The173 static settings candidates have unmeasured live effects. This is input
preparation, not a repaired replay store, tuning or final campaign. Full aging,
condition-path/recovery controls and final runner remain readiness work in
[the current contract](specs/V3_POST_RESEED_REPAIR.md).

**V3 independent retention report, 2026-10-14:** the separate offline
`experiments/v3_repair/report_retention.py` validates the independent grader's
sealed plan, saved answers, report and grade receipts, then compares explicit
unchanged-fact before/after families within each history and arm. It preserves
unresolved grades and missing phases and reports paired costs separately from
correctness. It changes no prompts, grade keys or saved experiment artifacts.
Zero declared pairs yields no retention estimate. This covers the small
recent-to-old development policy, not the final correction/multiple-lag schedule.

**Selected repaired development adapter,2026-10-10:**
`experiments/v3_repair/run_development.py` reuses the sequential engine with
explicit expected counts/inputs/selected-plan identity. One whole tuning history
has251 turns/67 keys; validation101/6 is planned separately and execution-locked
until qualified tuning/freeze. Marker-checked isolated schema provisioning,
installed writer digests, read-only four-arm observers and artifact-based progress
remain shared with the existing harness. Identical manual commands resume; no
old writer store is upgraded in place. This is not the final runner or a new
quality result. `audit_development.py` checks complete trace/key identity and
reports admitted lookup ranks separately from other task coverage; it exports
pending required-content reviews, never positive semantic grades from IDs.
The subsequent 2026-10-13 editorial review covers all 67 development occurrences:
66 permit equivalent meaning and one requires exact identity. Its private ledger
binds source roles, hashes, offsets and cutoffs while preserving frozen metric
labels. Scoped saved-prompt review distinguishes equivalent excerpts, alternative
support and conflicting advice; it does not establish whole-context precision
or answer quality. `scripts/z1/evidence_content.py` decodes complete native
attributed JSON source strings once for literal observations, preserving code
backslashes and role boundaries. Supplemental judge-source projections use
`prepare_scorer_context.py` with immutable preparation/completion receipts and
the native independent grader's collector. They preserve answering inputs and
answers. Optional `--content-contracts` validates the separate editorial ledger
and supplies arm-blind requirements/qualifications to absolute and both-order
grading, with source-bound exact alternatives and criteria-dependent task keys.
Uncontracted inputs retain their original payloads. The criteria are diagnostic,
unblinded guidance rather than original source facts or positive grades. Independent
qualification and repaired-writer semantic acceptance remain separate gates.
`tuning_plan.py` seals bounded read-side coordinates and a consumer ledger;
live deltas/costs remain unmeasured, source-dependent stages pending, and the
full resumable tuning executor remains to implement.
`run_tuning_contexts.py` now implements the local read-coordinate stage: complete
producer and policy guards, exact prefix restores grouped by unanswered cutoff,
read-only four-arm preparation and content-hashed question units. Historical
reads restore the committed final producer state even after interruption or
complete-cache reuse. Short actual SQL/snapshot controls qualify recovery and
cap propagation with controlled encoder/classifier output; native corpus
content, answers, grading and promotion remain unqualified. No writer replay,
new resident model or default policy is introduced by this collector.
After the approved summary-support, graph-argument, extraction and retry changes, ordinary old-code
collection still refuses. The optional `reader_adoption.py` profile binds only
the exact five approved old/new file transitions, unchanged remaining
producer/coordinate code, all original prefix dumps,
trace/settings/model identity and current reader/instrument bytes. The collector
revalidates it before restore, even complete-cache reuse, and separately records
the frozen writer and current reader. It never relabels old proofs as new writer
outcomes or replays the251 turns. Unknown edits still refuse. No tuning readiness
or quality result follows from sealing this profile.
The 2026-10-14 profile extends the earlier registrations to sixteen exact
transitions, including the research source-content observer and optional editorial
grader criteria. Neither helper changes the native writer digest. Actual offline
export/resume and baseline planning preserve every original checkpoint binding;
67 questions/four arms are planned without changing settings or starting calls.
Later writer fixes are not retrospectively credited to the preserved store.
`compare_tuning_contexts.py` validates completed units and aggregate equality,
matching the producer/code/settings/source/task/control roster before reporting
local deltas; compared coordinates must also share the same reader-adoption
profile, preventing a reader revision from masquerading as parameter tuning.
Precise ranks remain task-gated.
Optional source-bound exact units reuse the evidence-content auditor, preserving
source hits with missing values and refusing transfer of content-bound semantic
grades. Literal survival cannot establish positive support, memory use or answer
gain. Reports are immutable, offline and separate from qualified promotion.
`run_tuning_answers.py` bridges one baseline and at most two explicit survivors
from one read stage to the existing Luna SDK/answer runner. Default planning
loads no credentials/client; manual execution retains original final messages,
source/task/scorer metadata, durable attempts, isolated-fault degradation and
persistent-outage pauses. Coordinate-specific sessions prevent caller identifier
reuse. Complete cached bodies/source metadata are checked before reuse; derived
coordinate/arm grading inputs preserve raw cache bytes and work with the existing
independent grader. Controlled SDK checks qualify recovery/accounting, not cloud
answer quality, judge qualification or tuning promotion. Writer-bound code and
the maintainer's concurrent development replay remain unchanged.
The [observation/tuning audit](reviews/2026-10-10-v3-observation-and-tuning-audit.md)
traces stored/source exposure, complete private faults and automatic/review-gated
maintenance. `report_reader_usage.py` adds per-source sampled frequency and final
selected-text visibility, with missing exact derived/recent/slot inventories and
eligibility explicit. `FaultRecorder` qualifies a complete sanitized durable
exception observer around existing recovery, not production/final integration
or recovery of old swallowed stacks. `export_tuning_ledger.py` assigns every
sealed static candidate a disposition and binds sixteen fixed maintenance
controls;13 fields/30 coordinates are planned,25 fields await qualified panels,
134 stay held and the retired procedural cosine threshold is excluded. Automatic
source-guarded jobs remain enabled; review proposals are not silently applied.
Final granular item/eligibility/block capture and internal caught-error hooks
remain required before claiming complete stored-to-context/use accounting.
The diagnostic tuning-answer bridge now invokes the full private observer around
the actual generator call inside native recovery, binding exact frozen sessions
and durable content-hashed attempt reservations. Per-arm journals are checked
before any SDK construction, including complete-cache reruns. Controlled SDK
faults preserve original successes and full context/stack; this qualifies the
development cloud hook without implying all final writer/judge/internal catches.

## The change notes after section 14

### v3 retention/support separation — 2026-09-13

> ⚠ **Superseded by CODEX_V4 (2026-10-16):** the edge/claim/extractor machinery described in this dated section was deleted (CLEANUP ledger; code at `8079eb2`). The live codex is §4.

Graph candidate retrieval does not write support. After final evidence eviction, chat records `prompt_prepared`; explicit context retrieval records `context_returned`. Only unique edge IDs attached to rendered fact lines increment `usage_count` and `last_accessed_at`, with retention strength boosted by 0.15 up to10. Cached note-only references are not counted yet. The shared write-off switch disables these updates. Neither stage claims the answer actually used a fact.

Aging reduces conversation-edge strength to0.1 but never expires validity or demotes confidence. Quiet facts remain directly eligible based on extraction quality. Ranking adds at most a0.5 retention multiplier before the existing recency term; low-quality edges cannot use popularity to cross the direct quality gate. A different source batch can raise ordinary-edge support, while the same batch cannot reinforce itself; this is batch independence, not yet speaker/source-claim verification. Existing expired historical rows are not automatically revived. Migration `d9a1f4b72c60` adds usage/observation metadata without guessing old observations.

### v3 source-sentence Codex and NLI compression — 2026-09-14

> ⚠ **Superseded by CODEX_V4 (2026-10-16):** the edge/claim/extractor machinery described in this dated section was deleted (CLEANUP ledger; code at `8079eb2`). The live codex is §4.

New extraction processes authoritative speaker units separately with the deployed
specialist, regardless of the foreground answer model. NuExtract's template adds
an exact `source_sentence`. CodexClaim stores its source paragraph, sentence,
role, raw hash/offsets, original episodic ID, conversation, embedding and verifier
result. CodexClaimLink connects quoted evidence to graph candidates without
requiring usable graph endpoints: rejected triples can still yield searchable
source text. Completion and claims remain one transaction. Existing completion
markers are not automatically replayed.

In v3 template mode, NuExtract can return an exact attributed sentence with
nullable subject/relation/object fields. The first organic control exposed a
null object; the 2026-10-03 manual replay also exposed a null relation on turn4.
All three keys must be present, with each nonnull value a nonblank string.
With sentence claims enabled, the extractor validates that the
quote resolves uniquely to original bytes (literal first, then whitespace/case
copy comparison), records it as a source-only CodexClaim and skips graph
canonicalization/reinforcement for that row. Complete typed rows with unresolved
quotes are withheld from graph writes and retain their original chunk instead;
ambiguous chunk mapping retains the original role unit. Missing/malformed
fields and incomplete completions remain retryable failures. This keeps a useful sentence searchable without inventing graph
endpoints or treating the read as support. This is the existing attributed
sentence path, not a new graph assertion or a new model.

The local pinned adversarial DeBERTa NLI verifier checks complete paragraph ->
sentence inputs. As of8October2026, literal substring entailment alone no longer
allows claim shortening: it can lose conditions or proposal context despite a
supported score. Claim readers resolve the complete original role unit through both direct and
linked paths. Global author approval does not prove a smaller paragraph supplies
the assertion; legacy/withheld claims also keep full framing. Original-unavailable
callers retain the stored paragraph. Contradiction>=0.95 is contradicted; other/error/overlength cases are
unknown and retain source context. Maximum512 model tokens,
float32, local-cache-only weights, serialized calls and CPU offload. This is
source consistency for attributed compression, not truth, author independence,
summary verification or automatic supersession. The first multilingual candidate
failed three unsupported controls; the selected model passed the same controls
plus attribution cases. See PROVENANCE for the limited qualification.

New graph assertions have a second, relation-level source check. The writer
matches the extractor's exact quotation to a claim in the same attributed role
unit, verbalizes the proposed subject/relation/object and polarity, and scores
the complete containing paragraph against that proposition in one NLI lease per
turn. Only supported proposals reach `handle_triplet`. Each supported
claim-to-edge link stores its own model verdict and source/proposition hashes
(`CodexClaimLink.relation_verification`, migration `7e4c9d2a0b65`); one quoted
sentence can support multiple relations. An unmatched, contradicted, uncertain
or overlong proposal leaves its sentence claim searchable without creating a
new graph edge. A verifier outage rolls the extraction back for retry.

New shared-mode writes also require `assertion_support.review_assertions` using
the existing general E4B background model with native reasoning. Each case puts
its complete original authoritative role unit beside the verbalized proposition;
an isolated quote/shared-source envelope failed the real writer control and is
not used. Requests retain complete sources, split batches when capacity requires,
and reserve4096 output in32768 context with8192 estimated input/bounded byte checks.
At most12 proposals enter a batch. Actual input count and complete stop are
required. NLI support, assertion or source-qualified report status, and an
affirmative semantic verdict are all required. A question/hypothetical status
cannot become an established graph fact even when the model's boolean disagrees;
qualified proposals remain searchable original claims. No additional resident
model or lowered confidence threshold is introduced. Dedicated reasoning remains
explicitly unqualified/unknown, not a silent alternative provider.

The existing claim/link JSON stores method/source/quote/proposition/role/prompt/
policy identities, decision and usage. Withheld/unknown decisions remain on the
claim and warn; all resolved claims render their complete author-unit premise; complete original coverage
and the extraction completion key may commit without admitting the relation.
Cooperative yields propagate. Existing links are not relabeled or automatically
replayed. The current author_assertion_arguments_v3 native schema requires typed fields,
known IDs and exact batch length; strict parsing still rejects duplicates and
incomplete output. Ordinary formatting/same-meaning paraphrases do not determine
support; meaning-changing case, tense, modality, direction and polarity do.
The writer supplies the exact subject/predicate/object/polarity tuple alongside
the verbalized proposition. Mismatched/partial tuples abstain before inference;
subject-role, object-role and qualifier booleans must all agree alongside the
author's affirmative support. Versioned argument hashes and returned flags remain
in the receipts. A source saying a person applied for a team cannot authorize a
candidate making the team the applicant. Focused native42/42 controls and two
isolated actual E4B writer paths qualify this mechanism, with controlled
extraction/encoder/NLI; independent tier/extractor and answer utility remain open.

Extraction keeps the mechanically normalized positive source predicate before
vocabulary matching. When it differs from the canonical candidate, the writer
verifies both exact propositions at the same NLI/author seams. It prefers supported
canonical, otherwise independently supported raw, otherwise source-only evidence.
Each emitted proposal writes at most one relation; distinct source predicates and
quotes survive deduplication. The chosen link records proposed/source/selected
relations beside its own proposition proof. No confidence/cosine threshold changes
or double corroboration from one source batch. New seed receipts count claim-proposal outcomes separately from source
or edge counts; old traces explicitly lack these observations. The
explicit `codex_sentence_claims=False` mode retains prior unverified graph
writes with a per-batch warning. Legacy edges are not backfilled or promoted.
The graph reader still checks source existence, privacy and current offsets;
it does not re-score old links when the NLI model changes. This protects source
recall but does not establish semantic graph recall or answer improvement.

Direct lexical/native-vector claim search joins available nonprivate source rows,
checks current source offsets, and enters the existing codex fusion/reranker/token
path. It needs no matched entity. Explicit empty scopes and source exclusions
remain closed. Each result labels speaker and recorded source time.
At budget admission, a claim also carries its source row ID and exact displayed
excerpt. If an admitted episodic representation or complete-original
single-source note from that same row contains the excerpt literally, the
claim consumes no separate budget; a later complete source candidate may
reclaim those exact duplicate tokens if it fits. A supported compression,
partial excerpt without the quote, or another source cannot erase the claim.
The 20-pair development trace found 236 claim/episodic duplicates before the
first repair; answer quality has not been inferred from that count. Conversation and
turn forgetting physically remove associated claims; source edits invalidate
old excerpts. Cold sources resolve by stable episodic ID, with warm state taking
precedence. The approved v3 membership repair now applies shared cluster filters
to actual warm links and preserved cold arrays. Matching or known-empty cold
membership remains eligible; constrained NULL-unknown membership stays closed.
38 deployed native controls qualify SQL, actual archival and complete role-unit
arrival under budget pressure; six paired actual warm reads preserve outputs/
statement counts. This restores evidence reach without a new model, shortening
author context or changing trust. Graph and tag-enumeration rendering consume linked source evidence
and collect only rendered edge IDs; negative facts can answer but are not walked.
Legacy relations and permitted unscoped stored notes are labeled unverified.
Cached relationship payloads no longer bypass the filtered edge set. Source claims
with missing/private/edited evidence cannot fall back to unqualified triples.

Cold restoration preserves the archived embedding, including NULL (with warning),
without encoding a truncated summary. Missing timestamp provenance becomes
`unknown`; original recorded timestamp and probation decay remain unchanged.
Complete archive metadata parity, qualified note generation, summary support and
semantic conflict resolution remain separate repairs.

### v3 turn summary substitution — 2026-09-19

`representation_verification` stores separate summary and abstract verdicts.
Post-flight serializes complete authoritative role units as quoted source text,
then runs the pinned NLI verifier asynchronously. Shared representation selection
requires current source/candidate hashes, verifier identity and entailment score;
summary coverage remains a separate term-retention prerequisite. Abstracts cannot
borrow summary support, even when they are source substrings. The write-time
inject_raw decision and all three read adapters consume the same gate; lexical
and vector SQL carry the verification and source metadata into it.

Unknown legacy role boundaries, missing/stale verdicts, errors and >512-token
pairs retain raw evidence; no partial source verdict is passed off as full-context
support. Generated summaries stay stored as metadata. This protects substitution,
not completeness, real-world truth or long-source compression. Conversation/batch
summary provenance and recursive fold repair remain active work.
Migration `f3c8d5e02b19` is additive; no historical reevaluation is automatic.

**Observed v3 limit, r4 2026-10-07:** all986 nonempty turn summaries fail input
admission as unknown/SupportInputError, while only9/980 abstracts have supported
verdicts. All1471 originals retain raw-injection flags;1394/1395 conversation
notes and all265 batch notes use source mode. The complete-source guard protects
evidence but prevents useful turn-summary compression on this corpus. This is
not a finding that NLI evaluated986 summaries as false. The planned bounded
source/claim-unit repair must preserve attribution and completeness separately.

### v3 bounded source-linked summary verification — 2026-10-08

The existing E4B now proposes complete JSON assertions cited to original-role
windows with immutable unit hashes and character offsets. The pinned DeBERTa
tokenizer partitions all originals with overlap, targeting224 tokens per window
including attribution. Every complete assertion is verified against all its
cited windows together under the unchanged512-token pair bound and0.95 cutoff.
All assertions must pass; oversized combinations remain unknown. Window coverage
proves the source was represented in generation, not that the summary is complete.

Turn summaries, abstracts and rolling/batch notes use this contract. Proofs bind
source, candidate, method/policy, citations and per-assertion results. Readers
require current identities without model inference. Invalid optional abstracts
cannot discard a valid summary; failed notes retain complete originals. New
support-method policy does not hide unchanged original-only note compositions.
The real note clients separate instructions and original windows into system and
user roles. No new model, threshold promotion or historical reevaluation occurs.

Five actual local-model/disposable-DB controls passed through turn writers,
chat/explicit/lexical readers and both note clients, including a false approval
with perfect term retention that still kept raw evidence. These qualify the
mechanism, not corpus faithfulness, completeness or fewer-token answer gains.
Historical r4 failure rates above remain unchanged. See
[the repair provenance](PROVENANCE.md#2026-10-08--v3-bounded-summary-support).

**V3 cited-span composition,2026-10-10:** new assertion proofs use exact original
interval union within each cited source unit. Matching overlaps/adjacent spans
merge once; separate roles, units and gaps remain separate, in original order.
Every cited byte survives. Complete claims still use one NLI premise under the
same512-token/0.95 contract; genuinely oversized unions remain unknown. New
proofs bind merged intervals and `source_window_assertions_v2`. Readers retain
exact supported v1 proofs under the known unchanged model/window/threshold/
source contract; unknown or mutated proofs cannot gain approval. Original-only
note caches remain source-valid; generated note compositions still require the
current snapshot policy and may regenerate. No existing cache/store is rewritten.
The [completed development audit](reviews/2026-10-10-v3-repaired-development-audit.md)
finds25 of82 oversized assertion pairs fit after union; actual pinned NLI
supports24 and withholds1. These dependent assertions do not establish whole-
summary completeness, production substitution or answer gains. All38 existing
supported turn summaries and41 abstracts remain approved in the untouched store.


### v3 quoted claims, per-claim acceptance and pieces — 2026-10-15

Spec: [SUMMARY_CLAIMS_V3](specs/SUMMARY_CLAIMS_V3.md); `summary_assertion_method`
= `v3` (v2 selectable; v1/v2 records verify under their own policy). Applies to
turn summaries, conversation-fold notes and entity notes (batch summaries keep
free text).

- **Claim shape:** `{sources (1–2), quote, speaker, text}`, enforced as an Ollama
  JSON schema with the piece's window ids as an enum. Before verification each
  claim is checked mechanically: its quote must occur in a cited window
  (whitespace, Markdown `*`/`` ` ``/`#` and curly quote marks ignored) and its
  speaker must equal that window's role.
- **Acceptance per claim:** a claim failing a mechanical check or the unchanged
  NLI check (0.95, 512-token pair) is dropped and listed in the record's
  `dropped`; the stored text is exactly the supported claims, so the reader's
  digest check binds to it. Zero supported claims ⇒ `unknown` ⇒ raw.
- **Pieces:** windows are summarised in pieces of ≤ `summary_piece_tokens`
  (4,096), merged in order on the one row; a multi-piece source gets no abstract.
  A failed piece is skipped and logged; all failing ⇒ the caller's fallback. The
  fold splits an oversized single-turn group the same way, and an over-budget
  group falls back to source instead of retrying forever.
- **Output cap:** `clamp(1.3 × piece input tokens, job floor, 8,192)`; floors are
  the legacy caps (900).

Qualified on 31 real B/C pieces: reader-usable pieces 9 → 28, supported claims
163 → 290, contradicted 1 → 1; ~2.2× background time per summary.

### v3 procedural output and negative bucket receipts — 2026-10-08

The procedural caller now reserves an explicit512 output tokens and checks the
complete actual input against serving capacity. Old r4 post-flight truncation
contexts identify its previous160-token cap. Complete-output/citation and
source/session/activation requirements remain unchanged; incomplete patterns
cannot reinforce memory or acquire completion keys.

An exact complete `NONE` now records the existing session-bucket job key and
emits a no-pattern event. Previously unchanged negative results made repeated
calls because that path left no key. New buckets remain eligible, and malformed
or truncated negatives stay failures. No negative receipt supports a pattern.
Two actual reconstructed retained/control sessions complete and reuse receipts;
this is output/scheduling validation, not semantic habit or answer qualification.
[Provenance](PROVENANCE.md#2026-10-08--v3-procedural-completion-bounds-and-negative-receipts).

### v3 incomplete note generation retains source coverage — 2026-10-08

Conversation notes use an explicit900-token generation cap with the unchanged
250-word content target. Shared complete-request sizing still reserves the entire
output allowance. A provider-length prefix remains invalid. The source-note
builder instead records complete originals with `incomplete_generation`, finish/
usage/limit metadata and no generated support verdict. Per-turn selectable parts
retain that failure receipt. Original-only coverage may advance; no generated
prefix is approved. Source-fallback and incomplete-group counters are separate.
The batch builder shares this behavior at its existing1200-token cap.

Other finish reasons, unknown provider completion, transport/capacity errors and
yields still fail. The actual writer/index/prompt-reader control keeps a refusal
and excludes a false-approval prefix; unchanged source resume makes no new call.
A reconstructed14-turn retained-source group completed but failed semantic
support, keeping all19,967 characters. Safe fallback is not useful compression
or evidence of answer gains. [Provenance](PROVENANCE.md#2026-10-08--v3-incomplete-note-source-preservation).

### v3 NuExtract3 structured task and bounded output recovery — 2026-10-08

> ⚠ **Superseded by CODEX_V4 (2026-10-16):** the edge/claim/extractor machinery described in this dated section was deleted (CLEANUP ledger; code at `8079eb2`). The live codex is §4.

Template extraction now uses the specialist's typed string/verbatim-string
fields and separate source/instruction/template sections. The old legacy tags
were inside the installed model's default document-content task. Shared Ollama
uses native raw generation with the verified text-only structured prompt,
explicit context/output caps and thinking disabled, within the existing model
lock/ownership. Dedicated serving receives official chat-template kwargs;
ordinary background/instruct chat keeps its existing transport. No model changed.

Capacity checks count the complete actual rendered request and output reserve,
including confirmed entities. A provider-length prefix is discarded; one retry
uses smaller source-aware chunks, and every child must complete before graph
facts or the completion key can commit. Invalid JSON, fields, missing quotes
and unsupported proposals keep their strict existing gates. Finish/usage/native
timings are visible without logging source text in the new events.

Current v3 skips the mismatched generalist array in template mode. Approved
shared native transport now adds a matching facts-envelope grammar under the
existing default-true codex_constrain_shape switch; disabled retains the old
unconstrained body. Nullable tuple leaves, requested nonempty source quotes,
optional boolean polarity and empty arrays match the actual template. Invalid
templates refuse before HTTP. Dedicated template serving is unqualified for
this native grammar. Strict parsing, source retention and admission stay intact.
The [matching contract repair](specs/V3_POST_RESEED_REPAIR.md#21x-matching-extraction-json-contract--retained-failures2026-10-11)
completes11 captured requests with five unchanged healthy arrays; two applied
extraction paths complete with all35 original tables preserved. These controls
do not establish independent precision or answer benefit.

Five retained paired source turns complete through the actual writer/encoder/
NLI transaction, yielding54 exact-source claims and25 internally supported links.
These controls do not qualify corpus graph precision. Historical r4 remains
immutable. [Details and failed revision](PROVENANCE.md#2026-10-08--v3-specialist-task-and-extraction-output-repair).

### v3 recent-role and lexical document selection — 2026-10-08

Recent history now gives unused short-speaker allowance to the other role before
truncating. Turn/window caps and explicit speaker boundaries remain unchanged.
This preserves a late user refusal when the complete pair already fits the cap.
Both oversized roles retain the existing bounded split.

The lexical episodic main and fallback queries now select `is_document`.
Omitting that field had bypassed the existing document-chunk chooser, exposing
an early excerpt even when a relevant late chunk existed. An isolated replay of
the retained r4 failing source reaches final input with the required value at
766 evidence tokens under the same2048 retrieval allowance. No model or ranker
is added, no gold text enters selection, and the original r4 results are unchanged.
See [the source-selection provenance](PROVENANCE.md#2026-10-08--v3-answer-bearing-source-selection-repairs).

### v3 budget-time alternatives — 2026-09-21

Complete raw turns, supported summaries and existing long-turn chunks remain
alternatives until packing. Oversized rejected candidates consume neither the
per-turn nor foreign-conversation allowance. Both relevance packing and fallback
round-robin continue past non-fitting candidates. Only complete raw source text
carries full-source coverage; degradation clears that marker. Cold retrieval uses
the shared representation selector and no300-word cut; legacy archives lacking
verification metadata therefore use raw evidence. Archive metadata parity remains
open. Optional geometric coverage remains off by default and is not qualified by
this repair. Candidate limits still bound what the reranker can see.

**v3 exact selected-excerpt coverage, 2026-10-12:** the existing native budget
method preserves its original rank/cap/degradation/selection decisions, then
omits an excerpt whose entire text and artifact/source/edge identities are
covered by another actually selected episodic fragment from the same original
and conversation. Shared parent identity or semantic similarity alone cannot
suppress a window. Disjoint text, unknown metadata, separate sources and complete
original capability remain. Equal bodies keep an earlier covering representative.
No freed-budget backfill or new model/setting is introduced; selected costs are
recalculated. Three actual reads on a frozen writer preserve every other selected
fragment and required-content disposition, saving 407 prompt tokens in the two
128-candidate cells. This bounded context saving does not establish answer
accuracy or qualify a global shortlist/rejection setting. Immutable evidence:
[retained-source provenance](PROVENANCE.md#2026-10-12--v3-retained-source-admission-and-required-unit-readiness).

### v3 archive collision contract —2026-09-21

Decay locks selected live source rows and upserts transferred evidence into cold
storage before deleting the live copy in the same transaction. A duplicate ID
must not preserve an older cold text/privacy value at the expense of a newer
live correction. Cluster/chunk links and aggregate source-manifest parity remain unfinished.

### v3 cold representation round trip —2026-09-21

Nine nullable cold fields now preserve summary coverage and support records,
abstracts, lossless/raw choice, original session identity, intent labels, context
reliance and idempotency keys. Decay transfers them atomically; the shared reader
can reuse a still-current verified representation. Restoration retains those
values with the original raw source, roles, time and vector. Legacy missing
metadata does not gain invented verification or session identity. Original
idempotency conflicts leave cold evidence intact; restoration stays gated by the
existing write switch and probation policy. Migration c8f60224d395 adds columns
without backfill. At this checkpoint cluster/chunk links and aggregate freshness
remained open and were repaired in later sections; parent branching is dormant, not
an active continuity path. Retrieval failures log class/SQLSTATE, not exception strings
that may expose source text embedded in SQL parameters.

### v3 cold cluster visibility —2026-09-21

Cold rows retain all cluster-link IDs and their original primary cluster. Decay
snapshots then deletes warm links transactionally; restoration reattaches only
clusters that still exist. Cold lookup applies positive cluster scope, exclusions
and explicit batch allow-lists before ranking/limit. As on the warm path, a known
unlinked source may pass positive scope; a legacy NULL membership is unknown and
is withheld under cluster constraints. Unconstrained temporal retrieval remains
available. Migration d9071335e4a6 adds nullable columns without guessing legacy
membership. At this checkpoint chunks and aggregate source-manifest continuity
remained open and were repaired later; parent branching is dormant.

### v3 archived excerpt continuity —2026-09-22

`cold_chunks` preserves original retrieval chunks when a turn leaves warm storage.
Archive replacement and restore run in the parent transaction; a conflicting chunk
ID aborts restoration and leaves cold evidence intact. Cold lookup offers complete
parent text plus up to3 stored excerpts from each eligible parent, ranked by cosine
or keyword overlap with deterministic index ties. Scope is enforced on the parent
first; final packing can select a small late correction instead of losing an
oversized turn. The parent pool is still bounded and cold retrieval still requires
a temporal window. This is not independent global chunk recall. No re-embedding
or legacy chunk reconstruction occurs. Aggregate-source continuity was repaired
later; parent branching has no active writer or reader.

### v3 summary source continuity —2026-09-22

`SUMMARY_SOURCES_SQL` presents warm and cold evidence once per source ID, giving
live rows precedence over cold duplicates. Snapshot fingerprints use unchanged
source fields across tiers. Cold batch coverage is stored with ON DELETE SET NULL
and restored only for an existing summary. Own/cross-summary scope, privacy and
source credit use the same projection before ranking. Cluster membership uses
the shared inclusion/exclusion builders; unknown legacy membership remains
unknown. Rolling notes scan and rebuild from both tiers' originals. Unchanged
archival or restoration no longer forces regeneration, while edits/deletions,
privacy or policy/output changes still invalidate old caches. The batch worker
at this checkpoint generated only from eligible warm sources; the 2026-09-23
all-cold repair added known-eligible cold originals and source locks. The rolling
writer can rebuild from cold originals too.

### v3 manual cluster membership —2026-09-23

`clusters.assign_turns` writes `EpisodicClusterLink` rows, the same membership
used by automatic clustering and scoped retrieval, and retains the legacy
`cluster_id` primary pointer. Repeat requests add no duplicate links. A
selected-cluster vector lookup includes a manually linked turn and excludes a
turn linked only to another cluster; this is a mechanics result, not a retrieval
quality measurement. `parent_message_id` remains a dormant schema seam: no
v3 chat/import-ingestion writer sets it or retrieval reader follows it (state-copy
portability can round-trip externally populated links); provider import flattens branches,
and the working store has 0 linked turns of 180. No cold-parent migration is
justified until branching's writer, reader and cross-tier identity are designed.
