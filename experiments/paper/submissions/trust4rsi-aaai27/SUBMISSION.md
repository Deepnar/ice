# Trust4RSI-Agent @ AAAI-27 — OpenReview submission sheet

Submit at: https://openreview.net/group?id=AAAI.org/2027/Workshop/Trust4RSI-Agent
Deadline: **20 Nov 2026 AoE** (= 21 Nov, ~17:30 IST). No extensions.
Notification: 2 Dec 2026. Workshop: 22–23 Feb 2027, Montréal (in-person/virtual not stated —
ask trust4rsi.agent@gmail.com).

## Fields

**Title** (must match arXiv:2609.16730 exactly):
LSREP: A Longitudinal State-Replay Protocol for Evaluating Conversational Memory, with ICE v2 as an Audited Local-First Architecture

**Paper type:** Full paper (8 pages + appendix)

**Abstract** (plain text):
Memory-equipped assistants change their own state as they are used: they store new facts, revise old ones, let unused memories fade, and strengthen the ones they retrieve. A benchmark that asks its questions once, at the end of a fixed history, cannot tell whether such a system updated a changed fact at the right time, or whether the mechanism credited with an answer ever ran. We present LSREP (Longitudinal State-Replay Evaluation Protocol), a testbed that replays a conversation in order, rebuilds the memory state at successive checkpoints, asks the same questions again at each one, and changes the expected answer when the conversation revises a fact. With every score it records the context the system actually supplied and which of its mechanisms executed. We apply LSREP to ICE v2, a local memory layer that sits between a chat client and a language model, on four long conversation histories from one person (1,985 turns; 219 questions asked 1,211 times across 52 checkpoints). On three of them ICE v2 shows no detectable difference from a plain vector-search baseline (mean difference +0.002 on a 1–5 scale). On the fourth, whose turns are long pasted documents, the baseline, which has no token limit, overflows and fails, while ICE does not. The execution audit finds several ICE mechanisms broken or never triggered, so no result can be credited to them. On the public LongMemEval benchmark, under the same answer model and judge, ICE v2 loses decisively to the baseline (43.0% versus 69.5%), mostly on questions that combine several sessions or reason about time. Each view exposes a failure the others hide, and together they show eight evaluation pitfalls that an end-of-history score would have fallen into.

**Keywords:** conversational memory; evaluation methodology; longitudinal evaluation; stateful
testbeds; memory auditing; LLM agents; retrieval-augmented generation; LongMemEval

**TL;DR** (if asked):
A testbed that replays conversations over time and audits which memory mechanisms actually ran,
shown on one system — and eight evaluation pitfalls it exposes.

**PDF:** experiments/paper/submissions/trust4rsi-aaai27/ICE_paper_trust4rsi.pdf (11 pp, anonymous)

**Authors:** your OpenReview profile (hidden from reviewers).

**If asked about other venues / preprints:** a preprint exists (arXiv:2609.16730); the paper is not
under review at any other venue. The workshop is non-archival and welcomes papers under review
elsewhere.

## Checked before upload (2026-11-18)
- No name, institution, GitHub, Hugging Face, arXiv ID or release tag in the PDF text; PDF
  metadata has no author.
- 17 references, all cited; no undefined citations or references; no overfull boxes; Type 1 fonts.
- Main text 7 pages (limit 8); references and appendix after.
