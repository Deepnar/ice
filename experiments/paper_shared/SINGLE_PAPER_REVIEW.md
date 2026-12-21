# The single paper's cold reviews (written 20 Dec 2026; every review question asked so far, gathered in one place)

Sources merged here, nothing dropped: WRITING_RULES R12 items 1-11 and its second round 12-16; WRITING_PLAN step 9 (reviews 1, 2, 3 and their
added questions); PAPERS_PENDING P54 point 3, P55 (blur and overlap), P56 point 6, P65 (calibration review); and the maintainer's
requirements of 20 Dec (flow, ICE and LSREP both showcased, appendix pointers, standing on its own with a clear link to paper 1, small
extra runs, the gist). Questions written for TWO papers are
asked here of the two halves of one paper.

**What the reviewer gets:** only the compiled PDF, the **results list** (the title of every result section in ALL_RESULTS Parts A-I, what it
measures and the one-line conclusion it supports; no numbers, no private text), and the prompt below. A fresh model with no repository,
notes or chat history. Every item it lists is fixed or answered in the text before a person reads the paper. Every item of 13 is checked
against the results files before a sentence is strengthened.

**Before the review, we check ourselves** (the reviewer cannot know the list): every section of ALL_RESULTS has its home from the outline
(main text, appendix, or left out with the maintainer's yes), and every one of the 50 tables and figures in P54 point 2 is placed.

---

## Review M: the mentor review (maintainer, 21 Dec) — THE NEXT ONE TO RUN

**When:** only after run 19 (the second answering model, its table at `%RUN19` replacing the GPT-6 Luna/Haiku table) and the classifier
re-read are in the paper. **Tone:** a mentor helping the authors make the paper better, NOT the strict skeptic of review A. **What it gets:**
the ANONYMOUS PDF (`experiments/paper_single/anon/Rashomon_anonymous.pdf`, rebuilt with `anon.py single` after the last `build.sh single`),
the results list (build it first: every section title of ALL_RESULTS Parts A–I, what it measures, the one-line conclusion; no numbers, no
private text) and the prompt below. A fresh model, no repository, notes or chat. Review A's questions are carried over below in this
tone, so review A is not run separately unless the maintainer asks.

> You are an experienced machine-learning researcher reading this paper as the authors' mentor, before they post it on arXiv and submit
> it to TMLR (whose guideline is 12 pages of main text before the references; the appendix is read at the reviewers' discretion). Your
> aim is to help them make it the best version of itself. Be honest and specific about what does not work, but this is not a gatekeeping
> review: with every problem, say what you would do instead, and say what works, so that it is kept. Where you compare with accepted
> work, set the paper beside what accepted papers in this area actually did (memory systems such as Mem0, A-Mem and Zep; benchmarks such
> as LoCoMo, LongMemEval and BEAM; audits of judges and prompts), not beside an ideal study. Read the whole paper before judging any part
> of it. Beside the PDF is a list of every result the project produced (titles and conclusions, no numbers). The questions below are where
> to start, not where to stop.
>
> **What changed in the last revision.** The main text was cut from about 25 pages to 12. The longer passages, tables and figures went,
> unchanged, to Appendix A ("Further analyses, by section of the main text"), in the main text's order; each was replaced in the main text by a short summary
> with a pointer. Moved: the example of a fact outside the window (figure), ICE's storage, reading and writing in detail with the table of
> parts, LSREP's histories, questions, measures, set-ups and statistics in detail, six memories on LoCoMo and LSREP (table), the same
> budget for every memory, accuracy at four points (figure), how far back the evidence is (figure), whose conversation, where each memory
> loses what an answer needs (table), whether the text was in the prompt of a wrong answer (table), facts that change, what most tests do
> not ask, what moves a score when the memory does not (table) and published numbers (table), the parts as evidence found on three tests
> (table), the registered parts test on S9 (table), what is stored and how it is searched (table), development, other papers' parts, the
> home field, the checks of the numbers, a part that misfires (figure) and what a memory test should do (table). Kept in the main text:
> the architecture figure, the replay figure, and the tables of every test, the six people, whose words, found-kept-read and the
> build-up. The rest of the appendix (B–M) is ICE as built, LSREP in full, every history, the second set-up, the public benchmarks, the
> parts, cost, the grading checks, the models, the memory systems as run, the prompts and the terms.
>
> **Where it stands.** The main text currently runs two lines onto page 13; the authors want your cuts rather than their own, so that
> the same cuts serve the 12-page version and a later 8-page one (item 17d). The last addition is a second answering model on every
> history with one outside judge (in Appendix A beside the judges, and one sentence in Section 9); one cell group of it, the Muse
> set-up's answers on the six public histories, is still being graded and is marked so.
>
> **The experiments are finished.** The chance that anything more is run for this paper is very small: the budget and the models used
> are no longer available on the same terms. So judge the paper as it stands, and put your advice in what the authors can still change:
> the writing, the framing, the order, what sits in the main text and what in the appendix, how each limitation is stated, and new counts
> or breakdowns taken from data already saved. Where you would want a new run, say so once, and then say what the paper should state
> instead, given that the run will not happen (a limitation at its true size, a softer claim, a pointer to existing evidence).
>
> **1. The main text, read alone**
> 1. Is the main text razor sharp and to the point? Point to padding, repetition, sentences that could say the same in half the words,
>    and sections that do not earn their space. Point also to the passages that are already as tight as they should be.
> 2. Read only the main text, as if the appendix did not exist. Can you follow the argument from the question to the answer? Where do you
>    lose the thread, meet a term or a number you cannot place, or have to take a pointer on trust? Is the main argument whole after the
>    cut, or did something it rests on leave with the moved material? Would a reader who stops at page 12 come away with the right message?
> 3. Of what moved to Appendix A, what should come back into the main text, and what would you take out to keep it at 12 pages? Of what
>    stayed, what could go? Any table or figure that should move either way, and why.
> 4. For each pointer to the appendix: does the main text state the result itself, so that a reader who never follows the pointer still
>    knows what was found? Which appendix results have no pointer at all?
>
> **2. The appendix**
> 5. Appendix A keeps the main text's longer passages as they were, while B, C and I describe ICE, LSREP and the checks in full. Where do
>    they repeat each other? Say what you would merge into what (or that it is fine as it is), and whether A should stay one block in the
>    main text's order or be spread into the sections B–M where its topics live. Rank merges by pages saved against what the reader loses;
>    nothing a conclusion rests on may be lost.
> 6. What in the appendix is not worth its space (a table no reader would miss, a repeat), and what would a reader of a paper like this
>    expect to find there that is missing?
>
> **3. Reading it**
> 7. Every undefined term, abrupt transition or unexplained number; every paragraph you had to re-read; every claim that a table or figure
>    contradicts, or that is stated more strongly than its number supports; every number that looks off (too good, too precise, no
>    denominator).
> 8. Every place a reader would ask "what was the n?", "how often did that happen?" or "what is the breakdown?", where the saved data
>    could answer without new experiments.
> 9. Anything unclear about what was actually done (data, systems, set-up, grading) that would make a reader distrust a result.
>
> **4. What the paper says**
> 9b. **The main finding, as you read it.** Before anything else in this part: as a reader, what is the ONE main contribution, the
>     finding this paper adds that others did not have, and the one you find hardest to argue with? Is it showcased properly: stated early,
>     plainly, with its evidence in the main text, and carried through to the end? Or is it mixed in among other results so that a reader
>     could miss it or come away with a different main point? What would make it stand out, without overstating it?
> 10. In two sentences, what is the paper's message? Do the title ("Rashomon Recall"), the abstract, the introduction and the conclusion
>     all carry it? Which two results would you lead with, and are they the ones the abstract leads with?
> 11. What does it say about memory SYSTEMS, and what about the TESTS of them, one sentence each? Are both clear, does either swallow the
>     other, and is anything told in the wrong half?
> 12. Is ICE described well enough to rebuild? Is LSREP presented as an idea, a design and an evaluation in its own right? Does the paper
>     establish how much complexity a memory needs, or only say so, and does it claim more than one system's parts can show?
> 13. What is undersold: a large, real difference the text does not state, states in passing, or leaves in the appendix (including ones
>     against the authors' own system)? Give the table, the numbers and the sentence you would write.
> 14. For each result you would call strong, what would have to be wrong for it to disappear?
> 15. Does the paper stand on its own while making clear what it builds on from the earlier study that introduced LSREP? Does the
>     related work make one argument, or is it a list? Does the paper go from small to big, each section answering the question the one
>     before raised?
>
> **5. Making it better**
> 16. The three weaknesses a TMLR reviewer would most likely raise, and for each the change that would answer it without a new run.
> 17. Small additions that would strengthen it from data already saved: a recount, a new split, a breakdown. For each: what to count,
>     what it would show, which claim it strengthens or could overturn. New runs are very unlikely (see above); name one only if a central
>     claim cannot stand without it, and say what the paper should state if it is never run. Say if nothing is needed.
> 17b. **The limitations, one by one.** Read every limitation the paper states (the Limitations section, and every caveat in the
>     text, captions and appendix). For each: how much does it actually weaken which conclusion? Is the reason behind the choice stated
>     (why it was done that way, what it was meant to test), or does it read as an unexplained weakness? Is there evidence already in the
>     paper, or a check the authors could make from their saved data, that bounds it or shows how far it reaches? Ask the authors the
>     questions you would need answered to judge it, from any direction, so that they can check each against their records and
>     state the limitation at its true size. Example: the six public histories were chosen after the first results were seen; does the
>     paper say why they were added, how they were chosen, and what was fixed before any memory read them? Do not ask them to hide or
>     soften a limitation that is real; ask what would let a reader weigh it correctly.
> 17c. **A paragraph the authors are weighing (it is NOT in the PDF).** Should it go in, and where (the description of the other
>     memories in Section 3, Limitations, the appendix on the three memory systems as run, or nowhere)? Would you cut, soften or
>     strengthen any of it? Does it answer the doubt it is aimed at (that the memory systems were weakened by a small writer)?
>
>     "We held the writer model constant (Gemma 4 E4B) to compare local-first stacks under the same model size. One of the three
>     systems' own papers evaluates small local writers: A-Mem reports LoCoMo results using Ollama-served Llama 3.2 (1B, 3B) and
>     Qwen2.5 (1.5B, 3B) as both writer and answerer, smaller than Gemma 4 E4B, and remains ranked first against its baselines with all
>     four. On our runs, the main gap for Mem0 and Graphiti is not failure to write anything (Mem0 wrote a record from every cited turn
>     for 94.1% of the six people's questions, Graphiti for 63.3%; the table of where each memory loses an answer) but lossy extraction
>     that discards the quoted words (0.8% and 0.2% kept). We do not treat our higher LoCoMo J for Mem0 (73.8) and A-Mem (69.2),
>     against the papers that used GPT-4o-mini (the published LoCoMo J table), as proof that Gemma matches GPT-4o-mini, since our
>     answering and judging set-up lifts scores substantially (the table of one change to the test); Graphiti's J (55.7) likewise
>     mixes writer, prompt, answering model and judge."
>
> 17d. **A shorter version.** The main text is kept at 12 pages for TMLR. If the paper later goes to a conference or a non-archival
>     workshop with an 8-page limit, what would you move from the main text to the appendix, and in what order, so that the central
>     argument survives at 8 pages? Name what must stay no matter what, and for each item moved, the one sentence that should remain in
>     its place.
> 18. What is strongest about this paper, that the authors should keep and lean on?
> 19. Anything else you would change if this were your paper.
>
> Close with the three changes that would improve the paper most, in order.

---

## Review A: the single paper alone

> You are a strict, skeptical reviewer at [venue] seeing this work for the first time, and also the authors' mentor: be as hard on it as a
> reviewer, but your aim is a better paper, not only a list of faults. With every criticism, say what you would do instead. The numbered
> questions below are where to start, not where to stop: the aim is the best version of this paper, so raise anything that would improve it
> even if no question asks for it. Read this PDF and the results list beside it (the title of every result table the project produced, what
> it measures and the conclusion it supports; no numbers).
>
> **Calibrate before you criticise: strict, at the level of what gets accepted.** Review this as it would be reviewed at the venues it
> is aimed at: TMLR, JMLR, NeurIPS (main track and Datasets and Benchmarks), ICML, ICLR, ACL/EMNLP, and their good workshops. Be as strict
> as those venues are, and no stricter than they were with the papers they accepted in this area. Before calling a sample small, a set-up
> unusual or a choice a flaw, state what the accepted papers this one cites actually used: memory systems (Mem0, A-Mem, Zep/Graphiti and
> the like), memory benchmarks (LoCoMo, LongMemEval, BEAM, MemoryAgentBench), and evaluation and audit papers (on judges, prompts, keys
> and what a score depends on). Give their numbers of conversations, people, questions, models and judges, and set this paper beside
> them. Choices the paper states as deliberate design (for example, every memory system writing with the same small local model) are
> judged as choices: say what each costs and whether the paper says so, not merely that it exists. Separate what is wrong from what is
> a stated limit. Where this paper is as strong as or stronger than accepted work but does not read that way, say so, and give the
> change of framing that would make it read that way. Read the paper whole before judging any part of it.
>
> List:
>
> **Reading it**
> 1. every undefined term, abrupt transition, or unexplained number;
> 2. every paragraph you had to re-read to understand;
> 3. every contradiction between a claim and a table or figure;
> 4. every place a reader would ask "what was the exact n?", "how often did that sub-case happen?" or "what is the breakdown?" — a count
>    or split the saved data could answer without new experiments;
> 5. every number that looks off — too good, too precise, out of line with the rest, or with no denominator — and every claim stated more
>    strongly than its number supports;
> 6. whether the paper's direction holds up: is the central question clear and worth asking, do the conclusions follow from the results,
>    and would you frame the contribution differently;
> 7. anything confusing about what was actually done — data, systems, setup, grading — that would make you distrust a result;
> 8. the top 3 reasons you would reject this paper, and for each what would turn it into a reason to accept;
>
> **What is in it, and where**
> 9. from the results list: which results are missing from the paper and should be in it, where, and why, and which in the paper you would
>    take out;
> 10. which parts should be expanded (a result in one line that deserves a paragraph, a table or a figure) and which shrunk or cut, and why;
> 11. which tables and figures should move from the appendix to the main text, and which from the main text to the appendix, and why;
> 11b. **the paper is too long** (about 20 pages of main text and close to 80 with the appendix). Weigh every table, figure and section,
>     the appendix too: which are needed, which are big for what they show, and which repeat another. List what to remove, merge or shrink,
>     ranked by pages saved against what the reader loses, so that it becomes somewhat shorter, not drastically: no result the conclusions
>     rest on is lost. For each: the item, its size, why it can go, and where (if anywhere) its one-line result should remain;
> 11c. **how the histories were chosen.** The appendix (B, "The six people" and the synthetic suite's construction) says how the six
>     public histories were selected and built and how the synthetic ones were planned. Is that enough for a reader to trust that the
>     six were not picked to favour any memory? Should more of it be in the main text, and which sentences? Would a reviewer at the venues
>     above ask for anything about the selection that is not there?
> 12. **What is undersold?** Go through every table and figure, the appendices too, and list each large, real difference the text does not
>     say, says only in passing, or leaves in an appendix. For each: the table, the two numbers, the interval or n, whether it is firm, why
>     it matters, and the sentence you would write. Include differences that go against the authors' own system. A result goes here only if
>     its numbers carry it;
> 13. which two results would you lead with, and are they the ones the abstract leads with?
> 14. for every result you call strong, what would have to be wrong for it to disappear?
>
> **Its two halves: a memory, and the test of a memory**
> 15. in one sentence each: what does the paper say about memory SYSTEMS, and what does it say about the TESTS of them? Are both clear,
>     and does either swallow the other?
> 16. is the memory (ICE) described well enough to rebuild it: what is stored, how a message becomes a prompt, how a reply becomes a fact,
>     what each part does? Which part would you not know how to build?
> 17. is the test (LSREP) presented as an idea, a design and an evaluation in its own right: what it is, how its histories, questions and
>     answer keys are made, what it measures that other tests do not, and why its measures can be trusted? What is missing?
> 18. does the paper establish something about how much complexity a memory needs, or only say so? Does it claim more than one system's
>     parts can show? Is development evidence used fairly?
> 19. which sections, tables or paragraphs sit in the wrong half (a finding about a test told as a finding about a memory, or the reverse)?
>     The two easy slips: the systems' audit on LoCoMo (about the systems, never "LoCoMo measures X"), and dates (a part that helps a memory,
>     against a score that moves when the set-up has no dates).
>
> **Flow**
> 20. does the paper go from small to big, each section answering the question the one before it raised? Where does it jump, double back,
>     or meet the same test twice in different places? Where are numbers jumbled together so that a reader cannot tell which set-up,
>     history or system they belong to?
> 21. for each pointer to the appendix: is there a one- or two-line summary in the main text that says what the reader will find and the
>     result? Which appendix results have no pointer at all?
> 22. does the paper stand on its own (a reader who never saw the earlier study that introduced LSREP can follow every part of it), while
>     making clear what it builds on from that study and what is new here? Does Related Work make one argument about memory systems and how
>     they are evaluated, or is it a list?
> 23. **the gist:** in two sentences, what is this paper's message? Do the title ("Rashomon Recall"), the abstract, the introduction and the
>     conclusion all carry that same message? Where does the text drift from it, or bury it under detail?
> 24. **small extra runs:** which additions would strengthen the paper and cost little: a recount or new split of the saved data (minutes),
>     or a small new run of about an hour or a few dollars at most. For each: what to run, on which data, what it would show, and which claim
>     it would strengthen or could overturn. List no large new studies; say if none is needed;
> 25. anything else, in any form: what you would change if this were your paper.
>
> Do not praise.

---

## Review B: the three-way comparison (after review A is answered; the maintainer says when)

The newest paper 2, the newest paper 3, and the single paper, each anonymous ("Version 1", "Version 2", "Version 3"; nothing said about
which is newer or that two were merged into one). Run twice with the order swapped, since a reader can favour the first one.

> Three documents report the same experiments. Version [X] is one paper; versions [Y] and [Z] split the same work in two.
> 1. Which would you rather accept, the one paper or the pair, and why?
> 2. What is each one's main claim in one sentence, and do its results support it?
> 3. What does one show that another lost or buried? What should the one paper take from the pair?
> 4. Where does the one paper still carry a framing that belongs to only one of the pair (sentences, section names, tables or arguments),
>    and where did it lose something either of the pair did well?
> 5. For the pair: state each paper's question in one sentence; are they clearly two questions? About how much of each repeats the other,
>    and would an editor call it one paper cut in two? Can each be understood alone? Do they contradict each other anywhere?
> 6. For the one paper: would an editor call it two papers glued together? Which sentences make it unclear what it is about?
> 7. Every table, figure and number in all three: which should move, in any direction (between main text and appendix, out of the one paper,
>    or into it from the pair), and why.
> 8. Do shared numbers agree across all three?
> Do not praise.

**Calibration (P65):** the same Review A prompt on a published, accepted memory paper, to see what such verdicts are worth before acting on
ours.

**Novelty is not asked of the reviewer** (it cannot judge it from the PDF): it is checked from the sources while writing related work
(EvalMem, 2611.10170, MemOps, 2603.02473, 2604.11628, 2610.30755), one line each on what they did that we did not and the reverse.
