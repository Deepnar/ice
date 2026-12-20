# Every result the study produced (for the reviewer; no numbers)

Each line: the result, what it measures, and the conclusion it supports. "Set-up" names who answered and judged: the Muse set-up
(Muse Spark 1.2 answers, Muse Spark 1.3 judges, every history) or the Qwen set-up (Qwen4 35B A3B answers, GLM 5.3 Flash judges, the
six people). "Histories": 8 synthetic, 5 of the author's, 6 public WildChat users.

## Whole memories, compared

1. **Accuracy per suite, every memory** (Muse set-up): % correct for ICE, plain vector search, long context, Mem0, A-Mem, Graphiti on the
   synthetic and the author's histories. ICE first on the author's; vector search level or ahead on the synthetic.
2. **Accuracy per history, every memory** (Muse set-up): the same, one history at a time. The order holds on most histories, with exceptions.
3. **The six people, five memories** (Qwen set-up): every memory on every question. ICE ahead of every memory for every person.
4. **The same six-people questions under both set-ups**: ICE minus vector search under each. Same verdict; the ranking does not depend on
   who answers and judges.
5. **The same 2,000-token budget for every memory** (Qwen set-up, six people; Muse set-up, the other histories): ICE's lead grows at equal
   size on real chats; level on synthetic; vector search still ahead on LongMemEval.
6. **The no-memory floor** (Qwen set-up): recent turns only. Every memory clears it, Graphiti barely.
7. **The four points of a history** (25/50/75/100%; both set-ups): accuracy as the history grows. Long context falls steeply; the
   searching memories fall slowly; ICE ahead of vector search at every point on the six people.
8. **Inside and beyond the 256K window**: accuracy where long context could see the evidence and where it could not.
9. **Right, then wrong when asked again**: the share of right answers that turn wrong at a later point with the key unchanged, and why.
10. **The first answer after a fact changed**: current value, old value, or neither, per memory.
11. **Never-said questions**: does the memory say it does not know. All three tested say so about half the time.
12. **Threads and counting questions**: questions over many turns or asking to count. No memory is good at them.
13. **Prompts that need no memory** (synthetic and author's, Muse set-up; six people, Qwen set-up): does memory make a reply that needs
   none worse. On the synthetic suite ICE does the most harm; on real people the harm is smaller and Graphiti does most of it.
14. **Requests made in passing** ("everyday questions"): memory used on ordinary requests that a remembered preference should shape.
15. **Style invariance** (S1 against S8, the same history written two ways): the scores do not depend on how the user writes.
16. **Decay on and off**: the fading part, paired per history. No measurable effect.
17. **The registered accuracy tests**: ICE won two of four; with dated baselines, one of those two is gone.

## The public benchmarks

18. **LoCoMo, LongMemEval-S and BEAM in their own scoring**: ICE against vector search (with and without dates) and long context, with
   the readers and judges those benchmarks' papers use. Vector search level or ahead on LongMemEval and BEAM; ICE ahead on LoCoMo at 2K.
19. **Per category of each benchmark**: where within each benchmark the gap sits.
20. **The same benchmarks with stronger answering models**: the score follows the answering model.
21. **LoCoMo under Mem0's short-answer protocol and prompts**: ICE beside the numbers Mem0's paper prints.
22. **Why LoCoMo F1 and BLEU-1 are near zero** for long answers: answer length, not memory.
23. **Why LoCoMo hardly notices the memory budget**: its keys are a few words from one or two short messages.
24. **Published scores beside ours**: what each memory system's own paper reports, and the spread of one system's score across papers.
25. **Whose words LongMemEval asks about**, counted from its own evidence marks.

## Taking ICE apart

26. **ICE built up from one search, answered at 2K** (Qwen set-up, six people): the reranker carries the lead; nothing past two searches
   and a reranker is firm in answers.
27. **The build-up as evidence found** (no model; six people, LoCoMo, LongMemEval): the small version finds nearly what ICE finds;
   ICE ahead on real chats by a little, level on LoCoMo, behind on LongMemEval.
28. **The registered parts test on S9** (Muse set-up): only removing the reranker lowered accuracy; most of that was a lost rescue step,
   and with it restored the reranker is worth nothing on S9.
29. **The S9 parts test on every measure and on tokens**.
30. **One search over different pieces** (messages, windows, whole exchanges; reranked or not): whole exchanges plus a reranker close
   most of the gap to ICE in what is found.
31. **Evidence found at small budgets** (500 to 4,000 tokens): the rest of ICE pays only when room is very short.
32. **What fills ICE's prompt and which part brought the evidence**: facts are a larger share at small budgets.
33. **ICE's fetch decision**: how often it says no, what the reranker check lets back, and the cases where it misfires.
34. **How ICE read**: time before an answer, and where its lead comes from (mostly questions about the assistant's words).
35. **ICE answered by a local quantised model**, at full and at 2K budget: the answering model moves the score a great deal.
36. **Development**: ICE's parts added one at a time on two development histories; no part beyond keyword search and the reranker
   earned its place, and the two histories disagreed.
37. **What ICE's writing parts stored**, judged against their source turns: facts faithful; summaries often incomplete.
38. **The author's histories without WORLD** (the one read during development): ICE's lead does not shrink.

## Why the verdict moves

39. **Whose words a question asks about**: user's words, the two are level; assistant's words, ICE far ahead.
40. **How much of each test asks about replies**, and the real-against-synthetic gap reweighted by that mix: most of the gap is the mix.
41. **Accuracy by how far back the evidence is**.
42. **By how much conversation had been read when asked**.
43. **Found, kept, read**: was the evidence in the prompt; was the needed text kept; was it used. Extracted-statement memories lose the words.
44. **The systems' audit**: written, returned, words kept, right; on LSREP and LoCoMo.
45. **Meaning kept**: the audit with paraphrase credited.
46. **Was the needed text in the prompt of a wrong answer**: often yes for ICE; a score calls that forgetting.
47. **Outdated answers with both values in the prompt** (the palimpsest), against the base rate.
48. **One part of the test changed, the memory held fixed**: dates, the answer prompt, the answering model, the metric, the judge.
49. **Dates for the baseline**, LongMemEval and LoCoMo, with and without: most of vector search's LongMemEval lead.
50. **Evidence found on every suite, every system, per person** (no model).
51. **Retrieval at k** (recall, precision, NDCG of ranked pieces).
52. **What LSREP's questions are made of**: lengths, items per key, turns cited.

## Can the numbers be trusted

53. **People against the judge** (two people, blind): high agreement overall and on the six people, low on the author's histories,
   where the judge is stricter.
54. **The second grader** against the first and against the judge.
55. **A cross-family judge** (Claude Haiku 5.5) on samples: no sign the judge favours its own family.
56. **A second answering model** (GPT-6 Luna) on a subset: same order.
57. **Choosing the Qwen set-up's judge** against the human verdicts, with a margin fixed before the test.
58. **Small models as judges** (GPT-4o-mini, GPT-4.1-mini): failed the human test.
59. **The claim check** (invented details): most of its flags were not inventions; the stricter score is reported only as a range;
   corrected, it still ranks the memories on two of the six people.
60. **Faults in the questions**: never-said questions that ask for help; never-said questions answered after all; synthetic keys that
   moved on from a past month's value. Leaving any out changes no comparison.
61. **Wrong references found by the human pass**.
62. **Ungraded answers per condition**: none above the registered flag.
63. **The classifier's training data against the test histories**: the author's turns are in it, the six people's are not; retrained
   without them, the fetch decision barely changes and the intent tags change more than retraining noise.
64. **Intervals over people rather than questions**, and leaving one person out.

## Cost

65. **Prompt tokens, writing time and answer time** for every memory, and how prompt size grows with the conversation.

## Not finished

66. **A second local answering model on all 19 histories**: answered, grading under way.
67. **Mem0, A-Mem and Graphiti, and ICE and vector search at 2K, at the four points of the 13 older histories**: prompts built, not
   answered.
68. **Vector search at a fixed 30,000 tokens**: prompts built, not answered.
69. **One withdrawn run** (run by mistake, kept, not a result).
