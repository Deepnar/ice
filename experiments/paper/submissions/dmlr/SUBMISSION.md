# Paper 1 — DMLR submission + arXiv v2 (the same day)

Both are built from the same `arxiv/body.tex` (13 Dec 2026: revision table, judge–human agreement, declared
reinforcement policy, data availability). DMLR rules re-checked on data.mlr.press, 13 Dec 2026: OpenReview, the
official template, a Broader Impact Statement, single-blind, no page limit; arXiv alongside is allowed.

The two scripts the paper names (`experiments/mature/judge_human_agreement.py`, `experiments/mature/revision_table.py`)
are public since 13 Dec (pushed alone, commit c5be479; everything else stays under the push freeze).

## 1. DMLR — the OpenReview form, top to bottom

**SUBMITTED 13 Dec 2026 — DMLR paper #351**, https://openreview.net/forum?id=Jz5w0lxjzd

Submit at https://openreview.net/group?id=DMLR → "DMLR Submission". Every box below is in the form's order.

**Title \***
```text
LSREP: A Longitudinal State-Replay Protocol for Evaluating Conversational Memory, with ICE v2 as an Audited Local-First Architecture
```

**Abstract \*** (the PDF's abstract, plain text, 2510 characters)
```text
Memory-equipped assistants change their own state as they are used: they store new facts, revise old ones, let unused memories fade, and strengthen the memories they retrieve. Question answering at the end of a fixed history cannot show how such a state accumulated, aged or absorbed a revision, nor whether the mechanisms credited with an answer ever ran. We introduce LSREP, a Longitudinal State-Replay Evaluation Protocol. It replays a conversation in order, rebuilds the memory state at successive checkpoints under a declared maintenance schedule, asks the same questions again at each checkpoint, and scores them against reference answers that change when the conversation revises a fact; with every score it records the context actually supplied and which mechanisms executed. We demonstrate it on ICE v2, a local-first memory layer that sits between a chat client and a language model, with typed stores, rank fusion across several retrieval methods, and a dynamic token budget. The private, single-user instantiation contains 1,985 turns, 219 distinct questions and 1,211 question–checkpoint observations across 52 checkpoints. On three of the four histories, whose turns are of ordinary length, ICE v2 and a plain vector-search baseline show no detectable difference in mean quality (difference +0.002 on a 1–5 scale, with an interval spanning zero; this is not a test of equivalence), with ICE selecting 32% fewer fragments but using 6.6% more estimated prompt tokens. On the fourth, whose turns are long pasted documents, the baseline—which has no token limit—fails catastrophically. An execution audit limits what can be credited to ICE: procedure retrieval is broken, several mechanisms never triggered, and the graph's usefulness is not established. On the public LongMemEval benchmark, with the answer model and judge matched, ICE v2 loses decisively to the vector baseline: 50.8% versus 72.8% with only the relevant sessions supplied and 43.0% versus 69.5% with the full history; paired differences are -22.0 points (95% CI [-26.6,-17.4]) and -26.5 ([-31.3,-21.8]). ICE answers abstention questions more conservatively but fails badly on questions that combine sessions or reason about time; it supplies less context, a quality–cost trade-off rather than an efficiency advantage. Replay, execution auditing and public end-of-history testing each expose failures the other two hide, and together they document eight evaluation pitfalls that an end-of-history score alone would have fallen into.
```

**Authors \*** — already filled: your profile. Nothing to add.

**PDF \*** — Choose PDF:
```text
experiments/paper/submissions/dmlr/ICE_paper_dmlr.pdf
```
(51 pages: main text, references, appendix, Broader Impact Statement; the official dmlr2e template.)

**Keywords**
```text
conversational memory, evaluation methodology, longitudinal evaluation, memory auditing, retrieval-augmented generation, LongMemEval
```

**Supplementary Material** — leave EMPTY. (It is public for everyone and must be anonymised; the code is already
public in the repository the paper cites, and the private histories go to reviewers only on request.)

**Previous DMLR Submission Url** — leave EMPTY (never submitted to DMLR before).

**Changes Since Last Submission** — leave EMPTY.

**Previous Publication Url** — leave EMPTY. (The arXiv preprint is not a publication, and the earlier Trust4RSI-Agent
workshop submission was non-archival and not accepted.)

**Changes Since Previous Publication** — leave EMPTY.

**Competing Interests \*** — N/A, assuming no employment, funding, stipend or donated compute connected to this
work in the last 36 months. If there is any, write it here instead.
```text
N/A
```

**Human Subjects Reporting \***
```text
N/A. No experiments with human participants were run. The evaluation data are the author's own conversation histories with AI assistants, used by the author; the hand-scored subset was scored by the author. No other person's data or participation is involved, so no IRB approval was sought.
```

**License \*** (CC BY-SA 4.0), **Readers**, **Signatures** — fixed by the form; leave as they are. → **Submit**.

After submitting: put the OpenReview forum link in `docs/PUBLISHING.md`. The template's `\openreview` placeholder
gets the real link only at camera-ready.

## 2. arXiv v2 — replace 2609.16730

**SUBMITTED 13 Dec 2026 (replacement submit/8520992); announced Tue 15 Dec 2026, 01:00 GMT.** Step 7 is what is left.

1. Build the upload (already built 13 Dec; rebuild if anything changed):

```bash
bash experiments/paper/build.sh arxiv-zip
```

   → `experiments/paper/arxiv_upload.zip` (checked: compiles from scratch to 44 pages, no undefined references,
   without bibtex). The zip writes the `\GenDir` / `\PaperBib` paths out literally and carries the `.bbl`: arXiv's
   scanner cannot expand those macros and otherwise proposes deleting `generated/` and the bibliography.
2. arxiv.org → your user page → "Articles You Own" → row 2609.16730 → the **Replace** icon (first icon under Actions).
3. Upload: remove the old files the form carries over, upload `arxiv_upload.zip`, process. Open the generated PDF and
   check it is the 44-page version with the section "How Much Revision the References Exercised".
4. Metadata: **title, authors and abstract stay exactly as they are.** v1's abstract is still accurate (the same
   numbers), and the PDF's longer abstract (2,520 characters) would not fit arXiv's 1,920-character limit.
5. **Comments** — replace v1's with:

```text
v2: 44 pages. Adds judge-human agreement on the hand-scored subset, a count of reference revisions with a first-ask-after-replacement table, the declared retrieval-reinforcement policy, and a data availability statement. Code and evaluation artifacts: https://github.com/Deepnar/ice. The exact system snapshot used for the reported results is preserved in the "v2-paper-eval" tagged release.
```

6. Licence cannot change on a replacement; leave it. Preview → Submit. v2 is announced the next working day.
7. After v2 is announced (this needs a push, so ask then):

```bash
bash experiments/paper/build.sh publish
```

   copies the PDF to `experiments/paper/ICE_paper_v2.pdf`, the file the README links.

## Checked before upload (13 Dec 2026)
- arXiv 44 pp (zip compiled from scratch) and DMLR 51 pp: no undefined references or citations.
- New numbers reproduce from saved data with the two public scripts (276 pairs: exact 36.6%, within one 79.3%,
  QWK 0.44; revision controls 6/6, 21/22, 20/20).
- No corpus excerpt, name or value in the new text; the paper does not call itself "paper 1".
