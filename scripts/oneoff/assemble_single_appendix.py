"""One-off: assemble paper_single/appendix.tex from papers 2 and 3's checked appendix text (never edits them)."""
import re
from pathlib import Path
E = Path("/home/deepnar/Programs/ice/experiments")
p2 = (E / "paper2/body.tex").read_text().splitlines()
p3 = (E / "paper3/body.tex").read_text().splitlines()
a2 = (E / "paper2/appendix_ice.tex").read_text()
s3 = (E / "paper3/appendix_setup.tex").read_text()
pr3 = (E / "paper3/appendix_prompts.tex").read_text()

def span(lines, start, end):           # 1-based, inclusive start, exclusive end
    return "\n".join(lines[start - 1:end - 1])

def sec(lines, title, stop):
    i = next(n for n, l in enumerate(lines, 1) if l.startswith(r"\section{" + title))
    j = next(n for n, l in enumerate(lines, 1) if n > i and l.startswith(stop))
    return span(lines, i + 1, j)        # body only, without its \section line

P2 = {t: sec(p2, t, r"\section") for t in ("The parts on three tests, in detail", "ICE's development, in detail",
       "Where each memory loses what an answer needs, in detail", "Whole systems on LSREP", "Small budgets and costs, history by history",
       "The public benchmarks", "A local answering model", "LSREP: histories, questions, measures", "The registered tests")}
P2["ICE as built"] = sec(p2, "ICE as built", r"\section{Terms}")
P2["cost"] = sec(p2, "What the parts cost", r"\section")
P3 = {t: sec(p3, t, r"\section") for t in ("More results", "The registered run", "The protocol in full", "The checks of the instrument in detail",
       "Supported current accuracy as a range", "The pre-registration's revisions", "How the synthetic suite was written", "The eight pitfalls")}
DEV = re.search(r"\\begin\{table\}(?:(?!\\begin\{table\}).)*?\\label\{tab:dev\}.*?\\end\{table\}", "\n".join(p2), re.S).group(0)
FULL = re.search(r"\\begin\{table\}(?:(?!\\begin\{table\}).)*?\\label\{tab:full\}.*?\\end\{table\}", "\n".join(p3), re.S).group(0)
P3["terms"] = sec(p3, "Terms", "\\input{appendix_prompts")

out = [r"% Appendix of the single paper. Assembled 2026-12-20 from papers 2 and 3's appendices (their \R{} keys checked there);",
       r"% markers and cross-references mapped to this paper. Edit here, never in paper2/ or paper3/.", ""]
def S(title, label, *parts):
    out.extend([rf"\section{{{title}}}\label{{{label}}}", *parts, ""])
def SS(title, label, body):
    return rf"\subsection{{{title}}}\label{{{label}}}" + "\n" + body

trace = re.search(r"\\begin\{table\}(?:(?!\\begin\{table\}).)*?\\label\{tab:trace\}.*?\\end\{table\}", P2["ICE as built"], re.S).group(0)
ice = a2.replace("\\section{ICE v3 in detail}\\label{app:ice}", "")
S("ICE as built", "app:ice", trace, ice)
S("LSREP in full", "app:lsrep",
  SS("The protocol", "app:protocol", P3["The protocol in full"]),
  SS("How the synthetic suite was written", "app:synthbuild", P3["How the synthetic suite was written"]),
  SS("The registered run", "app:registered", P3["The registered run"]),
  SS("The tests registered about ICE", "app:registered-ice", re.sub(r"\\begin\{table\}(?:(?!\\begin\{table\}).)*?\\input\{generated/tables/dates\.tex\}.*?\\end\{table\}", "", P2["The registered tests"], flags=re.S)),
  SS("The pre-registration and its revisions", "app:revisions", P3["The pre-registration's revisions"]))   # the eight pitfalls: rows of tab:recs (2026-12-20)
S("Every history and question type", "app:histories", FULL, P3["More results"], P2["Whole systems on LSREP"])
out.extend([r"\input{deferred_tables}", ""])
S("The public benchmarks in full", "app:public", P2["The public benchmarks"])
S("The parts in full", "app:parts", P2["The parts on three tests, in detail"],
  SS("Development", "app:dev", DEV + "\n" + P2["ICE's development, in detail"]),
  SS("Where each memory loses what an answer needs", "app:audit", P2["Where each memory loses what an answer needs, in detail"]))
S("Cost", "app:cost", P2["cost"], P2["Small budgets and costs, history by history"])
S("The checks of the grading in detail", "app:grading", P3["The checks of the instrument in detail"],
  SS("Supported current accuracy as a range", "app:sca", P3["Supported current accuracy as a range"]))
# "A local answering model" (Nemotron, tab:local): dropped from the single paper, 2026-12-21
out.extend([s3, pr3, ""])
out.append(r"\clearpage")
S("Terms", "app:terms", P3["terms"])
t = "\n".join(l for l in "\n".join(out).splitlines() if not re.match(r"\\input\{appendix_", l))

# markers by timing
t = t.replace(r"\Stage{Registered}", r"\LReg").replace(r"\Stage{Added}", r"\LSpec").replace(r"\Stage{Exploratory}", r"\LExp")
# labels whose content now lives elsewhere, or that collide
REF = {"sec:plain": "sec:verdicts", "sec:measure": "sec:lsrep", "sec:audit": "sec:layers", "sec:cost": "app:cost", "sec:built": "sec:dev",
       "sec:r-speaker": "sec:speaker", "sec:r-kinds": "sec:whose", "sec:r-all": "sec:whose", "sec:r-time": "sec:far", "sec:r-window": "sec:far",
       "sec:two": "sec:verdicts", "sec:stack": "sec:moves", "sec:inst-moves": "sec:moves", "sec:labels": "sec:moves", "sec:r-dates": "sec:moves",
       "sec:instrument": "sec:trust", "sec:inst-human": "sec:trust", "sec:inst-judges": "sec:trust", "sec:inst-repeat": "sec:trust",
       "sec:inst-claims": "sec:trust", "sec:inst-questions": "sec:trust", "sec:notrun": "sec:trust", "sec:recs": "sec:build",
       "sec:results": "sec:why", "sec:r-first": "app:registered", "sec:r-hard": "sec:layers", "sec:ice": "app:ice", "app:design": "app:ice",
       "app:instrument": "app:grading", "app:results": "app:histories", "app:costs": "app:cost", "sec:introduction": "sec:intro",
       "sec:replay": "sec:lsrep", "sec:questions": "sec:lsrep", "sec:grading": "sec:lsrep", "sec:stats": "sec:lsrep", "sec:measures": "sec:lsrep", "sec:release": "sec:release"}
def fix(m):
    keys = [REF.get(k.strip(), k.strip()) for k in m.group(2).split(",")]
    return m.group(1) + "{" + ",".join(dict.fromkeys(keys)) + "}"
t = re.sub(r"(\\[cC]?ref)\{([^}]+)\}", fix, t)
# drop old section labels that now map elsewhere (keep subsection labels like sec:stores)
for old in ("app:design", "sec:ice", "sec:r-first"):
    t = t.replace(rf"\label{{{old}}}", "")
for a, b in (("; in the tests that happened once in some 4,900 reads.}", ".}"),
             ("For the question of \\cref{tab:trace}, $p$ is 4.7\\%;", "For the question of \\cref{tab:trace}, $p$ is about \\R{tr-classifier-p}\\%;")):
    assert t.count(a) == 1, a
    t = t.replace(a, b)

FIXES = [
 ("question, 256 are reranked whichever weights are used. The memory of those histories was not read again with the retrained head.",
  "question, 256 are reranked whichever weights are used. We then read the memory of those histories again with the retrained head\n"
  "(\\R{cr-without-read} asks, from ICE's saved stores, which were written with the shipped head), beside the noise head. The fetch decision\n"
  "changed on \\R{cr-without-fetch} (\\R{cr-without-fetchoff} from fetching to not, \\R{cr-without-fetchon} the other way; noise \\R{cr-noise-fetch}) and the\n"
  "selected pieces on \\R{cr-without-moved} (noise \\R{cr-noise-moved}), but the evidence that reached the prompt changed on only\n"
  "\\R{cr-without-evchanged} of \\R{cr-without-evq} questions with evidence, one the retrained head would not have fetched for: evidence found\n"
  "\\R{cr-without-found-diff} points (\\R{cr-without-found-ci}), in the first 2K tokens \\R{cr-without-first2k-diff}. The intent tags move the\n"
  "search weights and so which pieces fill the prompt, not whether the cited turns are among them. Answers were not graded again."),
 ("stopped the same day when the models were withdrawn, and not finished",
  "stopped the same day, when the models' low price ended, and not finished"),
 ("The best of each column is bold, in \\cref{tab:pubstrong,tab:pubbeam} the best of each block.",
  "The best of each column is bold; in \\cref{tab:pubstrong,tab:pubbeam}, the best of each block."),
 ("\\begin{table}[p]\\centering\\footnotesize\n\\adjustbox{max totalheight=\\dimexpr\\textheight-4\\baselineskip\\relax",
  "\\begin{table}[H]\\centering\\footnotesize\n\\adjustbox{max totalheight=\\dimexpr\\textheight-9\\baselineskip\\relax"),
 ("every system on the same ones. ACC (\\%) and mean prompt tokens, run in this study. \\ByMuse}",
  "every system on the same ones. ACC (\\%) and mean prompt tokens, run in this study; history by history: \\cref{tab:systems-history}. \\ByMuse}"),
 ("the median time ICE's background work takes for one exchange on one laptop GPU.}",
  "the median time ICE's background work takes for one exchange on one laptop GPU. Early against late in a history: \\cref{tab:token-position}.}"),
 ("A rule allowed a weak history to be replaced before any answer; it was not used. ", ""),
 ("A seventh person was dropped because their 800K tokens covered three days.",
  "Each was matched to the kind and density of one of the author's histories (two invented worlds like FICTION and WORLD, two technical builds like PLANNING, a student's mixed project like PURCHASE, a company's analysis like SOFTWARE), and homework and one-off requests were left out. Before the choice was final, every message was compared in 48-character pieces with the classifier's training rows, LoCoMo, LongMemEval, BEAM, the synthetic suite and the author's histories; only error messages and stock phrases matched. A seventh person was dropped because their 800K tokens covered three days. Two spares were named in advance to replace a history whose changes or questions proved weak; neither was needed."),
 ("Answering, every condition & Muse Spark 1.2 & \\texttt{muse-spark-1.2-contributor}, temperature 0, output cap 16{,}000 tokens\\\\\nJudge of record & Muse Spark 1.3 & \\texttt{muse-spark-1.3-contributor}, temperature 0\\\\",
  "Answering, Muse set-up (every history) & Muse Spark 1.2 & \\texttt{muse-spark-1.2-contributor}, temperature 0, output cap 16{,}000 tokens\\\\\nJudge, Muse set-up & Muse Spark 1.3 & \\texttt{muse-spark-1.3-contributor}, temperature 0\\\\\nAnswering, Qwen set-up (six people) & Qwen4 35B A3B & \\texttt{qwen/qwen4-35b-a3b} on OpenRouter, reasoning effort low, output cap 16{,}000 tokens\\\\\nJudge, Qwen set-up & GLM 5.3 Flash & \\texttt{z-ai/glm-5.3-flash} on OpenRouter, reasoning effort low, right or wrong only\\\\"),
 ("Local answering model, all 19 histories (\\cref{sec:trust}) & Qwen3.6 35B-A3B & about 4 bits, thinking off, temperature 0\\\\",
  "Local answering model, all 19 histories (\\cref{sec:trust}; answered, grading under way) & Qwen3.6 35B-A3B & about 4 bits, thinking off, temperature 0\\\\"),
 ("\\caption{\\textbf{LoCoMo, J (\\%), GPT-4o-mini answering,", "\\caption{\\LSpec \\textbf{LoCoMo, J (\\%), GPT-4o-mini answering,"),
 ("\\caption{\\textbf{LongMemEval-S, accuracy (\\%), GPT-4o-mini answering.", "\\caption{\\LSpec \\textbf{LongMemEval-S, accuracy (\\%), GPT-4o-mini answering."),
 ("\\caption{\\textbf{LoCoMo, F1 (\\%), the benchmark's official score, GPT-4o-mini answering", "\\caption{\\LSpec \\textbf{LoCoMo, F1 (\\%), the benchmark's official score, GPT-4o-mini answering"),
 ("\\caption{\\textbf{F1 (\\%) by LoCoMo's own category number.", "\\caption{\\LSpec \\textbf{F1 (\\%) by LoCoMo's own category number."),
 ("\\caption{\\textbf{The same benchmarks with stronger answering models.", "\\caption{\\LSpec \\textbf{The same benchmarks with stronger answering models."),
 ("\\caption{\\textbf{BEAM,} the benchmark's own score", "\\caption{\\LSpec \\textbf{BEAM,} the benchmark's own score"),
 ("\\caption{\\textbf{Two answering models and two judges on the same", "\\caption{\\LReg \\textbf{Two answering models and two judges on the same"),
 ("\\caption{\\textbf{People against the judge, both rounds.", "\\caption{\\LSpec \\textbf{People against the judge, both rounds (the second, on the six people, added after the first)."),
 ("The companion paper~\\citep{sonar2026ice} refers here for the protocol. As in the main text,", "As in the main text,"),
 ("Mem0, A-Mem and Graphiti on the six people & all six histories read; memories returned for every question & answers, grades\\\\\n",
  "Mem0, A-Mem and Graphiti on the six people & answered and graded in the deferred set-up (\\cref{sec:six}) & answers under FINAL's set-up\\\\\n"),
 ("A-Mem and Graphiti at the four points; Mem0 there on the synthetic suite & memories returned for every question & answers, grades (Mem0: all but S1)\\\\\n",
  "Mem0, A-Mem and Graphiti at the four points of the 13 older histories & memories returned for every question & answers, grades\\\\\nICE and vector search at 2,000 tokens at the four points of the 13 older histories & every prompt built & answers, grades\\\\\n"),
 ("& \\R{p20-complete} of \\R{p20-prompts} answers & grades (one history done: no firm difference)",
  "& \\R{p20-complete} of \\R{p20-prompts} answers & grades, under way with one judge for both models"),
 ("\\caption{\\textbf{Planned, started and not finished.} What was registered about ICE itself is in the companion paper: BEAM, and the test of its parts on S9 with the added sentence in its prompt. BLEU-1 is in \\cref{sec:moves}.}",
  "\\caption{\\textbf{Planned, started and not finished,} listed so that none drops out unseen. What was registered about ICE itself: BEAM (\\cref{app:public}) and the parts test on S9 (\\cref{sec:s9}).}"),
 ("are in the companion paper~\\citep{sonar2026answerkey}, which is their home.", "are in \\cref{sec:why}."),
 ("on the author's suite~\\citep{sonar2026ice}. This is why", "on the author's suite (\\cref{app:local}). This is why"),
 ("The head was trained on \\R{cl-rows} prompts: public chat logs (WildChat, ShareGPT, LMSYS), the\nauthor's own chats (\\R{cl-own}), and synthetic and hand-written prompts.",
  "The head was trained on \\R{cl-rows} prompts: \\R{cl-public} from public chat logs (WildChat, ShareGPT, LMSYS), \\R{cl-own} from the\nauthor's own chats, and \\R{cl-made} synthetic and hand-written ones."),
 ("Retrained without every message of the test histories, it changes the decision to fetch memory on three to five of \\R{cl-retrieve} questions.",
  "Retrained without every message of the test histories, it changes the decision to fetch memory on three to five of \\R{cl-retrieve} questions. The six people's text is not in it: none of their \\R{cl6-turns} user turns long enough to compare (the \\R{ds-six-turns} turns include short ones such as ``ok'') is among the \\R{cl6-rows} labelled rows (training, validation and test), and of their \\R{cl6-q} questions \\R{cl6-qhit}, of at most \\R{cl6-qhit-words} words, match a generic prompt from another source."),
 ("the companion system on LoCoMo", "ICE on LoCoMo"),
 ("{\\input{generated/terms.tex}}", "{\\input{terms_single.tex}}"),
 ("Vector search at a fixed 30,000 tokens; ICE and vector search at 2,000, on the added questions & every prompt built", "Vector search at a fixed 30,000 tokens & every prompt built"),
 ("the companion system's saved prompts", "ICE's saved prompts"),
 ("questions); not answered for the three}", "questions); the three not answered in FINAL's set-up}"),
 ("; the companion paper~\\citep{sonar2026ice} has these runs, and the test that switches ICE's parts off on S9.",
  ". These are the pre-registered questions; at the four points of these histories the 2K runs were built and not answered (\\cref{tab:notrun})."),
 ("category 4~\\citep{sonar2026answerkey}.", "category 4 (we matched each name to the released data)."),
 ("the six people's questions were not answered at this size.",
  "the six people's questions were not answered at this size in the Muse set-up (the Qwen set-up's 2K runs: \\cref{tab:six})."),
 ("Each row is a mean of its own, so they add up to the whole only roughly.}\\label{tab:prompt}",
  "Each row is a mean of its own, so they add up to the whole only roughly. At a 2K budget on the real conversations, facts are \\R{py-real2k-facts-memory}\\% of the memory, reach \\R{py-real2k-facts-reach}\\% of the evidence and are the only source of \\R{py-real2k-facts-only}\\%; exchanges found by meaning only \\R{py-real2k-vector-memory}\\%, \\R{py-real2k-vector-reach}\\% and \\R{py-real2k-vector-only}\\%.}\\label{tab:prompt}"),
 ("They saw only the passages closest to each claim, so some they marked as not stated may be.",
  "They saw only the passages closest to each claim, so some they marked as not stated may be. Corrected by the share of flags people found real (\\R{cs-preal}\\%), the claim check still ranks the memories on two of the six people \\LExp: an estimated \\R{cs-ice-calibrated}\\% of ICE's answers hold a real invention, against \\R{cs-amem-calibrated}\\% for A-Mem, \\R{cs-mem0-calibrated}\\% for Mem0, \\R{cs-vector-calibrated}\\% for vector search and \\R{cs-graphiti-calibrated}\\% for Graphiti."),
 ("Local answering model (\\cref{sec:moves}) & Nemotron 3.5 Lightning & the build named under \\emph{Checks of the instrument}\\\\\n", ""),
 ("category 4 (we matched each name to the released data).",
  "category 4 (we matched each name to the released data, by how many turns a question cites); Mem0's printed overall J, \\R{pr-mem0-jdata}, follows from its four categories only under A-Mem's names (\\R{pr-mem0-jhead} under its own)."),
 ("which leaves the answer ungraded, as does an answer cut at its output limit.",
  "which leaves the answer ungraded, as does an answer cut at its output limit. Over all 19 histories in the Muse set-up this left without a grade \\R{ungraded-all-ice} of ICE's answers, \\R{ungraded-all-vector} of vector search's and \\R{ungraded-all-long} of long context's; on the six people in the Qwen set-up, \\R{dq-six-ice-ungraded}, \\R{dq-six-vectorsearch-ungraded}, \\R{dq-six-amem-ungraded}, \\R{dq-six-mem0-ungraded} and \\R{dq-six-graphiti-ungraded} for ICE, vector search, A-Mem, Mem0 and Graphiti."),
 ("Ours: 20 conversations (400 questions) at 100K and 5 (100 questions) at 500K.}\\label{tab:pubbeam}",
  "Ours: 20 conversations (400 questions) at 100K and 5 (100 questions) at 500K. Our scores are about twice the paper's because of the answering model and the judge, not the memory: with the whole history in its prompt, ours scores \\R{beam500k-fullhistory} at 500K, against the paper's long-context rows below 0.3.}\\label{tab:pubbeam}"),
 ("\\section{The public benchmarks in full}\\label{app:public}",
  "\\section{The public benchmarks in full}\\label{app:public}\n\\input{others_parts}"),
]
for a, b in FIXES:
    assert t.count(a) == 1, a[:70]
    t = t.replace(a, b)
# LoCoMo J by kind for every system run (tab:locomo-cat): dropped from the single paper, 2026-12-21
t, _n = re.subn(r"\\begin\{table\}\[H\]\\centering\\footnotesize\\Fit\{\\input\{generated/tables/app_locomo_cat\.tex\}\}.*?\\end\{table\}\n", "", t, flags=re.S)
assert _n == 1, _n
t, _n = re.subn(r" How much the answering model matters showed later:.*?shares one answering model(?: of record)?\.", "", t, flags=re.S)   # the local-model sentence
assert _n == 1, _n
# tables no text pointed to, judged low-value (2026-12-21): per-person evidence, the evidence-at-four-points figure,
# right answers by evidence found, where a question stops (author's), ICE and undated vector at 2K by history
# and two that repeat other tables (mentor review, 2026-12-21): tab:full (Table 1's LSREP rows and tab:gaps), tab:others
for _lab in ("tab:efperson", "fig:evpoints", "tab:rightfound", "tab:audit-stages", "tab:rivals-history", "tab:full", "tab:others"):
    t, _n = re.subn(r"\\begin\{(table|figure)\}(?:(?!\\begin\{(?:table|figure)\}).)*?\\label\{" + re.escape(_lab) + r"\}.*?\\end\{\1\}\n?", "", t, flags=re.S)
    assert _n == 1, (_lab, _n)
for _a, _b in (("against long context, \\cref{tab:full,tab:gaps})", "against long context, \\cref{tab:who,tab:gaps})"),
               ("ACC on the questions of \\cref{tab:others}.", "ACC on the original questions of the 13 older histories (\\cref{tab:first}).")):
    assert t.count(_a) == 1, _a[:60]
    t = t.replace(_a, _b)
# the shared writer and what it costs the memory systems (mentor review, item 17c), 2026-12-21
_a = "\\section{The three memory systems, exactly as run}\\label{app:systems}\n"
assert t.count(_a) == 1
t = t.replace(_a, _a + (
    "\\paragraph{What the shared writer costs them.} We held the writer constant (Gemma~4 E4B) to compare local-first memories at one model\n"
    "size. That is not neutral: ICE stores each exchange verbatim and its facts were not shown to pay (\\cref{sec:parts}), so its results depend\n"
    "little on the writer, while Mem0's and Graphiti's memory is what the writer extracts. One of the three systems' own papers tests small\n"
    "writers: A-Mem runs LoCoMo with Llama~3.2 (1B and 3B) and Qwen2.5 (1.5B and 3B), smaller than Gemma~4 E4B, as both writer and answering\n"
    "model, and ranks first against its baselines on LoCoMo F1 in its own set-up with all four~\\citep{xu2025amem}. On our runs Mem0 wrote a\n"
    "record from every cited turn for \\Au{sixpeople}{mem0}{written}\\% of the six people's questions and Graphiti for\n"
    "\\Au{sixpeople}{graphiti}{written}\\% (\\cref{tab:audit}), but kept the key's quoted words for \\Au{sixpeople}{mem0}{kept}\\% and\n"
    "\\Au{sixpeople}{graphiti}{kept}\\%: for Mem0 the loss is in what extraction keeps, not in writing nothing. Graphiti skipped only\n"
    "\\R{msr-graphiti-skipped} exchange (below), so its unwritten turns are extraction choices rather than failures. Our LoCoMo J for Mem0\n"
    "(\\R{locomo-j-mem0}) and A-Mem (\\R{locomo-j-amem}) is above what papers that used GPT-4o-mini as the writer print, which we do not read as\n"
    "Gemma matching GPT-4o-mini, because our answering and judging set-up lifts every score (\\cref{tab:moves}). Graphiti is the one system below\n"
    "the numbers printed for it (\\R{locomo-j-graphiti}; \\cref{sec:moves}) despite that set-up; with a writer this small it may be weakened, and we\n"
    "read its ranking as a lower bound.\n\n"))
# run 19 (revisions 41-43) replaces GPT-6 Luna's subset and its table (tab:second), 2026-12-21
t, _n = re.subn(r" A second\nanswering model \(GPT-6 Luna\).*?\\label\{tab:second\}\n\\end\{table\}\n", lambda _m: "\n\n" + (
    "\\paragraph{The judge of the second answering model.} The run with a second answering model (\\cref{tab:run19}) needed one judge for\n"
    "both models, of neither's family. Small OpenAI models were tested first on the \\R{mj2-answers} answers people had graded\n"
    "(\\R{mj2-verdicts} verdicts): each had to agree with the people at most \\R{mj2-margin} points less often than the Muse set-up's judge\n"
    "(\\R{mj2-muse-agree}\\%) and, in a second round, show no tilt between ICE's answers and vector search's. GPT-4o-mini agreed on\n"
    "\\R{mj2-gpt4omini-agree}\\% and GPT-4.1-mini on \\R{mj2-gpt41mini-agree}\\%, and neither passed. In the second round GPT-5.4-mini agreed on\n"
    "\\R{mj2-gpt54mini-agree}\\%, GPT-5.6 Luna on \\R{mj2-gpt56luna-agree}\\% and GPT-5.6 Terra on \\R{mj2-gpt56terra-agree}\\% ($\\kappa$\n"
    "\\R{mj2-chosen-kappa}; \\R{mj2-chosen-minusmuse} points against the Muse set-up's judge, \\R{mj2-chosen-minusmuse-ci}); Terra's generosity\n"
    "against the people differs between ICE's and vector search's answers by \\R{mj2-chosen-tilt} points (\\R{mj2-chosen-tilt-ci}), no\n"
    "detectable tilt. Terra, the best that passed, grades the run. Three candidates were tried on one sample, so its agreement is slightly\n"
    "flattered.\n\n"), t, flags=re.S)
assert _n == 1, _n
for _a, _b in (
    ("\\paragraph{A judge from another family, and a second answering model.}", "\\paragraph{A judge from another family.}"),
    ("Second answering model (subset) & GPT-6 Luna & \\texttt{gpt-6-luna}, temperature 0\\\\\n", ""),
    ("Local answering model, all 19 histories (\\cref{sec:trust}; answered, grading under way) & Qwen3.6 35B-A3B &",
     "Second answering model, all 19 histories (\\cref{tab:run19}) & Qwen3.6 35B-A3B &"),
    ("Cross-family judge (sample) & Claude Haiku 5.5 & \\texttt{claude-haiku-5-5} (the provider fixes its temperature)\\\\\n",
     "Cross-family judge (sample) & Claude Haiku 5.5 & \\texttt{claude-haiku-5-5} (the provider fixes its temperature)\\\\\n"
     "Judge of both answering models (\\cref{tab:run19}) & GPT-5.6 Terra & \\texttt{gpt-5.6-terra}, thinking at the provider's default, verdicts only\\\\\n"),
):
    assert t.count(_a) == 1, _a[:70]
    t = t.replace(_a, _b)
t, _n = re.subn(r"ICE and vector search without dates answered by a second local model \(Qwen3\.6 35B-A3B[^&]*& [^&]*& [^\\]*\\\\",
    lambda _m: "The Muse answering model's answers on the six people under the second model's judge (\\cref{tab:run19}) & graded on the 13 older histories & the six people's grades\\\\", t)
assert _n == 1, _n
t, _n = re.subn(r"(\n40 & 16~Dec & [^\n]*\\\\\n)", lambda m: m.group(1) + (
    "41 & 16~Dec & before any of its grades: a second answering model (Qwen3.6 35B-A3B, on a laptop) on every history, it and the Muse answering model graded by one outside judge (\\cref{tab:run19})\\\\\n"
    "42 & 16~Dec & after the first judge test failed and before any grade of the run: a second round of judge candidates, with a rule against a tilt between systems (\\cref{app:grading})\\\\\n"
    "43 & 17~Dec & before any vector answer of the run was graded: no new local answers, so the second model's vector search is the one without dates, and every comparison is read also without questions about time\\\\\n"), t)
assert _n == 1, _n

JARGON = [(r'\\begin\{table\}\[t\]', r'\\begin{table}[tbp]'), (r'\\begin\{figure\}\[t\]', r'\\begin{figure}[tbp]'), ('sealed by hash until the final run', 'sealed by hash until the pre-registered run'), ('Judge of record &', 'Judge &'), ("the deferred set-up's", "the Qwen set-up's"), ("The deferred set-up's", "The Qwen set-up's"), ('in the deferred set-up', 'in the Qwen set-up'), ('under the deferred set-up', 'under the Qwen set-up'), ('the deferred set-up', 'the Qwen set-up'), ('The deferred set-up', 'The Qwen set-up'), ('deferred set-up', 'Qwen set-up'), ("FINAL's set-up", 'the Muse set-up'), ('FINAL set-up', 'Muse set-up'), ("under FINAL's \\(", "under the Muse set-up's ("), ("for FINAL's judge", "for the Muse set-up's judge"), ("FINAL's answers", "the Muse set-up's answers"), ("FINAL's histories", "the Muse set-up's histories"), ("the numbers here are FINAL's", "the numbers here are the Muse set-up's"), ('FINAL has one answering model', 'The Muse set-up has one answering model'), ("These numbers are never set beside FINAL's", "These numbers are never set beside the Muse set-up's"), ("judged in FINAL's set-up too", 'judged in the Muse set-up too'), ('the judge of record', 'the main judge'), ('judge of record', 'main judge'), ('answering model of record', 'answering model'), ("the model of record's", "the Muse answering model's"), ('the model of record', 'the Muse answering model'), ('the registered run', 'the pre-registered run'), ('The registered run', 'The pre-registered run'), ('before the final run', 'before the pre-registered run'), ('in the final run', 'in the pre-registered run'), ('of the registered run', 'of the pre-registered run')]
import re as _re
for _a,_b in JARGON:
    t = _re.sub(_a, _b, t)
LINKS = [(r"\texttt{experiments/z2/scoring.py}", r"\Repo{experiments/z2/scoring.py}{experiments/z2/scoring.py}"),
         (r"\texttt{experiments/final/}", r"\Repo{experiments/final}{experiments/final/}"),
         (r"\texttt{docs/specs/FINAL\_PREREGISTRATION.md}", r"\Repo{docs/specs/FINAL_PREREGISTRATION.md}{docs/specs/FINAL\_PREREGISTRATION.md}"),
         (r"\texttt{experiments/synth/plans.py}", r"\Repo{experiments/synth/plans.py}{experiments/synth/plans.py}"),
         (r"\texttt{phrase.py}", r"\Repo{experiments/synth/phrase.py}{phrase.py}")]
for _a, _b in LINKS:                       # the released repository's files, linked (outside review, 2026-12-20)
    assert t.count(_a) == 1, _a
    t = t.replace(_a, _b)
(E / "paper_single/appendix.tex").write_text(t + "\n")
print(len(t.splitlines()), "lines")
