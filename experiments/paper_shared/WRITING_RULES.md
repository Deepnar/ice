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

## What the Trust4RSI-Agent @ AAAI-27 reviewers asked (6 / 6, area chair 5 "borderline accept"; not accepted, 2026-12-10)
14. Counts behind every claim: how many questions revised, and what each system answered on the first
    ask after a revision (the new value, the old one, or something else).
15. How far the judge agrees with human scores.
16. More than one person's histories; other memory systems; a token-capped baseline.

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
  **Every part and path of a memory too (maintainer, 2026-12-19):** clusters, keyword and meaning search,
  the reranker and its candidate pool, fusion, facts, the graph, turn summaries, notes, procedures, the fetch
  decision, decay, maintenance and the like each get one plain sentence saying what it does, with a small
  example, where they first appear and again in the terms table; a reader who has never built a memory must
  be able to follow every row of a parts table.
- **R7 (11) A motivating example on page 1** — the S4 poet example (synthetic, quotable).
- **R8 (12) Report, don't argue** — short declarative sentences; numbers carry the claims.
- **R9 (13) Scope stated in the Introduction as a design fact** — one person's private histories
  plus a released synthetic suite; the systems run; one answering model of record.
- **R10 (editors) Focused and to length**: each paper one identity (paper 2: the system and its tested
  claim; paper 3: the evaluation method and what it reveals); paper 3 ~9 pp main, paper 2 ≤ 12 pp main;
  everything else to the appendix.
- **R11 (maintainer)** Titles never mention pre-registration; the pre-registration is reported as
  rigour in the method section, not featured.
- **R12 (9, 13, 14, 15) A cold reader before anyone else** — before arXiv v1, a fresh model with no
  repository, notes or chat history gets only the compiled PDF, the results list (maintainer, 19 Dec: every result table's title, what it measures and its conclusion, no numbers, so a result left out of the paper can be spotted) and this prompt. Every item it lists is
  fixed or answered in the text before a person reads the paper:

  > You are a strict, skeptical reviewer at [venue] seeing this work for the first time, and also the authors'
  > mentor: be as hard on it as a reviewer, but your aim is a better paper, not only a list of faults. With
  > every criticism, say what you would do instead. The numbered questions below are where to start, not
  > where to stop: the aim is the best version of this paper, so raise anything that would improve it even
  > if no question asks for it. Read this PDF and the results list beside it (the title
  > of every result table the project produced, what it measures and the conclusion it supports; no numbers).
  > List:
  > 1. every undefined term, abrupt transition, or unexplained number;
  > 2. every paragraph you had to re-read to understand;
  > 3. every contradiction between a claim and a table or figure;
  > 4. every place a reader would ask "what was the exact n?", "how often did that sub-case happen?" or
  >    "what is the breakdown?" — a count or split the saved data could answer without new experiments;
  > 5. every number that looks off — too good, too precise, out of line with the rest, or with no
  >    denominator — and every claim stated more strongly than its number supports;
  > 6. whether the paper's direction holds up: is the central question clear and worth asking, do the
  >    conclusions follow from the results, and would you frame the contribution differently;
  > 7. anything confusing about what was actually done — data, systems, setup, grading — that would make
  >    you distrust a result;
  > 8. the top 3 reasons you would reject this paper, and for each what would turn it into a reason to accept;
  > 9. from the results list: which results are missing from the paper and should be in it, where, and why,
  >    and which in the paper you would take out.
  > 10. which parts should be expanded (a result in one line that deserves a paragraph, a table or a figure)
  >     and which shrunk or cut, and why;
  > 11. anything else, in any form: what you would change if this were your paper.

  **Second round (maintainer, 2026-12-16): one fresh model, both papers together, after both are rewritten.** It gets only the two compiled
  PDFs, the results list and the prompt above, asked of each paper, plus:

  > You have two papers from one project. Paper A asks how much complexity a conversational memory needs, taking one system (ICE) apart;
  > paper B asks what a memory score measures.
  > 12. What belongs in the other paper, what is said in both without need, and what is missing from each? Do shared numbers agree?
  > 13. **What is undersold?** Go through every table and figure, the appendices too, and list each large, real difference the text does not
  >     say, says only in passing, or leaves in an appendix. For each: the table, the two numbers, the interval or n, whether it is firm, why it
  >     matters, and the sentence you would write. Include differences that go against the authors' own system.
  > 14. Which two results in each paper would you lead with, and are they the ones the abstract leads with?
  > 15. For every result you call strong, what would have to be wrong for it to disappear?
  > 16. Every table, figure and number in both papers, and every entry of the results list: which should move, in any direction (from one
  >     paper to the other, from one paper's appendix to the other's main text or the reverse, between main text and appendix, out of one
  >     paper into the other, or out of both), and why.
  > Do not praise. A result goes under 13 only if its numbers carry it.

  Every item of 13 is checked against the results files before a sentence is strengthened.

  The same questions, in plain words, are what researchers are asked for after v1 — framing and
  direction, numbers that look off, what is confusing, missing breakdowns — never "proofreading".
- **R13 (maintainer, 2026-12-15) A full rewrite, not an update.** When the results behind a paper change, refreshing the number
  fields and adding tables is not enough: a field can fill in correctly inside a sentence that is no longer true. Every sentence,
  table, caption, citation and appendix of both papers is checked against the current results and marked keep, rewrite or cut;
  the abstract, introduction, results, limitations and conclusion are written fresh. A paper is done when every section is marked.
- **R14 (maintainer, 2026-12-16) Say when each result was planned, and show which system is ICE.** Every results table, figure and caption carries one of three
  labels: *registered* (fixed before any answer), *added* (decided later, before its own answers), *exploratory* (worked out from answers already there). Only the
  first is called pre-registered. ICE's row or column is grey in every table of both papers.
- **R15 (maintainer, 2026-12-16) Visit each test once.** A reader who meets a benchmark's score in one section and another score of the same benchmark two sections
  later is lost, even when both are right. Each test has one section and one table; where it has two numbers (two budgets, two answering models) they stand side by
  side with the reason. Each section answers the question the one before it raised.

## The single paper (maintainer, 2026-12-20): these win over anything above that differs
- **R16 Title: "Rashomon Recall: What Makes a Memory System Win, Architecture or Benchmark?"** (confirmed 20 Dec). The introduction says once,
  briefly, why: Rashomon (Kurosawa's film: witnesses give conflicting accounts of one event; here one memory gets conflicting verdicts from
  different tests) and Recall (both remembering and the retrieval measure: the memory and the test of it). Never the phrase "Rashomon effect"
  (in ML it is Breiman's many-equally-good-models sense; check that source before citing it).
- **R17 Professional terms (corrects R6's reading).** Reviewers are ML and AI researchers: the field's standard terms are used as they are,
  without explanation (recall@k, precision, NDCG, 95% CI, bootstrap, McNemar's test, Cohen's kappa, ablation, RAG, dense retrieval, BM25,
  reranker, RRF, LLM-as-judge). Plain language means clear sentences, not avoiding the field's vocabulary. OUR OWN terms (found / kept /
  read, the four points, the fetch decision, the codex, standing notes, LSREP's measures, and the like) are used too, each defined where it
  first appears and again in the terms table.
- **R18 Three labels, shown quietly (replaces R14's words; R14's grey ICE rows stay).** *Pre-registered* (fixed before any answer),
  *pre-specified* (decided later, before its own data were seen; was "added"), *exploratory* (worked out from answers already in hand).
  Label by TIMING, never by who ran it or how long; take each label from its PROVENANCE entry and show the maintainer the list before it
  goes in. Shown as one small marker per table with a one-line legend, plus one paragraph in the method section; never in the running text.
  Never "post-registration" (reads as registered after the results: HARKing).
- **R19 Short captions.** One line: what the table shows, and its marker. The set-up (reader, judge) is said once per section, not under
  every table; token counts and other detail go in a column or the appendix.
- **R20 What the paper must showcase** (WRITING_PLAN "THE SINGLE PAPER"): ICE as an architecture (enough to rebuild it); LSREP as an idea,
  a design and an evaluation; most results in the main text, the rest in the appendix with a one- or two-line pointer each; paper 1
  (arXiv 2609.16730) cited and built on; related work as one argument; small to big, numbers never jumbled. The whole pre-registration and
  its revisions go in the appendix. Reviews: SINGLE_PAPER_REVIEW.md.
