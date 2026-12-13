# Paper 1 — DMLR submission + arXiv v2 (the same day)

Both are built from the same `arxiv/body.tex` (patched 13 Dec 2026, commit d5046fa: revision table,
judge–human agreement, declared reinforcement policy, data availability). Requirements re-checked on
data.mlr.press/submissions.html, 13 Dec 2026: OpenReview; the official DMLR template; a Broader Impact
Statement; single-blind (author names shown); no page limit; arXiv alongside is allowed, another archival
venue is not.

## 0. Before either upload — push

The paper names two scripts as the way to recompute its new numbers
(`experiments/mature/judge_human_agreement.py`, `experiments/mature/revision_table.py`). They are committed
but the repository is under the experiment-phase push freeze, so they are not public yet. Push before
submitting (an explicit request to push authorises that one push).

## 1. DMLR (OpenReview)

Submit at: https://openreview.net/group?id=DMLR  →  "DMLR Submission"

**Title** (identical to arXiv:2609.16730 — never changes):
LSREP: A Longitudinal State-Replay Protocol for Evaluating Conversational Memory, with ICE v2 as an Audited Local-First Architecture

**Authors:** your OpenReview profile (single-blind: shown to reviewers).

**Abstract** (plain text, 376 words):
Memory-equipped assistants change their own state as they are used: they store new facts, revise old ones, let unused memories fade, and strengthen the memories they retrieve. Question answering at the end of a fixed history cannot show how such a state accumulated, aged or absorbed a revision, nor whether the mechanisms credited with an answer ever ran. We introduce LSREP, a Longitudinal State-Replay Evaluation Protocol. It replays a conversation in order, rebuilds the memory state at successive checkpoints under a declared maintenance schedule, asks the same questions again at each checkpoint, and scores them against reference answers that change when the conversation revises a fact; with every score it records the context actually supplied and which mechanisms executed. We demonstrate it on ICE v2, a local-first memory layer that sits between a chat client and a language model, with typed stores, rank fusion across several retrieval methods, and a dynamic token budget. The private, single-user instantiation contains 1,985 turns, 219 distinct questions and 1,211 question–checkpoint observations across 52 checkpoints. On three of the four histories, whose turns are of ordinary length, ICE v2 and a plain vector-search baseline show no detectable difference in mean quality (difference +0.002 on a 1–5 scale, with an interval spanning zero; this is not a test of equivalence), with ICE selecting 32% fewer fragments but using 6.6% more estimated prompt tokens. On the fourth, whose turns are long pasted documents, the baseline—which has no token limit—fails catastrophically. An execution audit limits what can be credited to ICE: procedure retrieval is broken, several mechanisms never triggered, and the graph's usefulness is not established. On the public LongMemEval benchmark, with the answer model and judge matched, ICE v2 loses decisively to the vector baseline: 50.8% versus 72.8% with only the relevant sessions supplied and 43.0% versus 69.5% with the full history; paired differences are -22.0 points (95% CI [-26.6,-17.4]) and -26.5 ([-31.3,-21.8]). ICE answers abstention questions more conservatively but fails badly on questions that combine sessions or reason about time; it supplies less context, a quality–cost trade-off rather than an efficiency advantage. Replay, execution auditing and public end-of-history testing each expose failures the other two hide, and together they document eight evaluation pitfalls that an end-of-history score alone would have fallen into.

**Keywords:** conversational memory; evaluation methodology; longitudinal evaluation; memory auditing;
retrieval-augmented generation; LongMemEval

**PDF:** `experiments/paper/submissions/dmlr/ICE_paper_dmlr.pdf` (51 pp: main text, references, appendix;
official dmlr2e template, preprint option — no invented volume or dates). Broader Impact Statement is in
the PDF.

**If the form asks about prior publication or other venues:** not published anywhere. A preprint exists
(arXiv:2609.16730). An earlier, shorter version was submitted to the non-archival Trust4RSI-Agent workshop
at AAAI-27; this version answers its reviewers' requests. Not under
review at any archival venue.

**If the form asks about a new dataset:** the paper introduces an evaluation protocol and a case study; it
releases no dataset. The private replay histories are available to the editor and reviewers on request,
confidentially, for verification (the paper's Data availability paragraph); history B is never released.
DMLR's dataset paperwork (datasheet, download URL, licence) is for submissions that introduce a dataset.

**Supplementary (optional):** none needed. The public artifact is the repository at the frozen tag
`v2-paper-eval` plus the analysis scripts named in the paper.

After submitting: note the OpenReview forum id in `docs/PUBLISHING.md`. The template's
`\openreview` placeholder is replaced with the real link only at camera-ready.

## 2. arXiv v2 (replace 2609.16730)

1. Build the upload: `bash experiments/paper/build.sh arxiv-zip` → `experiments/paper/arxiv_upload.zip`
   (ICE_paper_v2.tex, body.tex, shared_preamble.tex, ICE_references.bib, generated/).
2. arxiv.org → log in → your article 2609.16730 → **Replace**. Upload the zip. Keep title, authors and
   abstract as in the PDF (paste the abstract above if the form shows v1's).
3. **Comments field:** `v2: adds judge-human agreement on the hand-scored subset, a count of reference
   revisions with a first-ask-after-replacement table, the declared retrieval-reinforcement policy, and a
   data availability statement. 44 pages.`
4. Submit; arXiv announces v2 the next working day.
5. After v2 is announced: `bash experiments/paper/build.sh publish` (copies the PDF to
   `experiments/paper/ICE_paper_v2.pdf`, the file the README links), commit it, push.

## Checked before upload (13 Dec 2026)
- arXiv 44 pp and DMLR 51 pp build with no undefined references or citations.
- New numbers reproduce from saved data: `judge_human_agreement.py` (276 pairs; exact 36.6%, within one
  79.3%, QWK 0.44) and `revision_table.py` (controls 6/6, 21/22, 20/20).
- No corpus excerpt, name or value in the new text; the paper does not call itself "paper 1".
