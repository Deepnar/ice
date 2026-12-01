# Writing rules for papers 2 and 3 — from what paper 1's reviewers actually said

Every section of papers 2 and 3 is checked against this list before it is called done. The sources are
the real reviews, not guesses: ACM TIST (manuscript TIST-2026-08-0869, Associate Editor, recommendation:
reject, 2026-08-28 — comments as received by email) and the NORA @ AACL 2026 reviews (6 / 3 / 2; recorded
in experiments/paper/notes/CLARITY_REWRITE.md §1). Plus the editors' pattern: four editorial rejections,
zero full reviews — "a long, single-author, evaluation-plus-system paper keeps stopping at the editor's
gate" (docs/PUBLISHING.md).

## What ACM TIST's Associate Editor wrote (paraphrased point by point)
1. Many claims without evidence; existing studies on conversational systems not discussed.
2. A disconnected Related Work: its subsections do not form a coherent discussion of the topic.
3. The system architecture described a middleware implementation without technical details.
4. Four self-constructed datasets with no details for readers to make sense of them; no discussion of
   the private datasets' details.
5. Experiments did not report results on those datasets in commonly used metrics.
6. A misleading abstract claim ("assistants forget everything between sessions") — modern assistants
   such as ChatGPT keep memory across sessions.
7. The Introduction had no citations and no discussion of conversational-system work (e.g. at ACL).
8. Organisation and presentation hard to follow.

## What NORA's reviewers wrote
9. Undefined internal vocabulary (written in the author's and tools' words, not a newcomer's).
10. The system used before it was introduced.
11. No motivating example up front.
12. Sentences that argue instead of report.
13. Scope found by the reader instead of stated by the author.

## The rules (each traced to a point above)
- **R1 (1, 6) Every claim carries its evidence** — a number via \R{}, or a citation verified at its
  source (CITATIONS_VERIFIED.md). No claim about the field without a citation; no claim about other
  systems that their own papers contradict. Never "assistants forget everything": modern assistants
  have memory features — say what is actually missing (measured, inspectable, long-horizon memory).
- **R2 (2, 7) Introduction and Related Work are cited and coherent.** The Introduction cites the work
  it builds on in its first paragraphs. Related Work is ONE argument about the paper's topic —
  long-term conversational memory and how it is evaluated — organised by the question it answers,
  not a list of topics; it covers the ACL/EMNLP line (multi-session chat, long-term conversation
  datasets, memory-augmented dialogue) as well as the memory-system and benchmark papers.
- **R3 (3) The system is described technically** (paper 2): data model, write path, read path,
  decision rule, parameters, with a figure — enough to reimplement; details beyond the main text in
  an appendix and the companion architecture site.
- **R4 (4) Every dataset is described so a reader can make sense of it**: what it is, size, how it
  was built, what it tests, how questions and answer keys come from it, an example (synthetic only);
  private histories get domain, size, structure and question counts — never their text.
- **R5 (5) Commonly used metrics first**: accuracy (ACC) as the field reports it, the public
  benchmarks in their own scoring (LoCoMo J/F1/BLEU-1, LongMemEval accuracy, BEAM), retrieval
  recall@k/NDCG — then LSREP's own measures, each defined in plain words.
- **R6 (8, 9, 10) Plain words**: every term defined at first use; no code names in the text
  (`full_default`, `bare_vector` … only in an appendix mapping table); the system introduced in one
  plain paragraph before any result mentions it.
- **R7 (11) A motivating example on page 1** — the S4 poet example (synthetic, quotable).
- **R8 (12) Report, don't argue** — short declarative sentences; numbers carry the claims.
- **R9 (13) Scope stated in the Introduction as a design fact** — one person's private histories
  plus a released synthetic suite; the systems run; one answering model of record.
- **R10 (editors) Focused and to length**: each paper one identity (paper 2: the system and its tested
  claim; paper 3: the evaluation method and what it reveals); paper 3 ~9 pp main, paper 2 ≤ 12 pp main;
  everything else to the appendix.
- **R11 (maintainer)** Titles never mention pre-registration; the pre-registration is reported as
  rigour in the method section, not featured.
