"""Paper 2: other papers' scores on LoCoMo, LongMemEval-S and BEAM beside this study's, and the tables about ICE itself.

Published scores are typed here once, as each source prints them (what was read, where and when: CITATIONS_VERIFIED.md). This study's are \\R{} keys.
A grid's columns are the papers that ran the systems, so one system's row shows what different papers print for it (some copy an earlier paper's value). Called by generate_numbers.py.
"""
import re
from decimal import ROUND_HALF_UP, Decimal

from experiments.paper_shared.full_lsrep import grid

# Who ran it: (short name, citation, judge as the paper states it). Every score is under GPT-4o-mini as the answering model.
J_PAPERS = [("Mem0", "chhikara2025mem0"), ("ENGRAM", "patel2025engram"), ("Mem++", "yehia2026mempp"), ("Lychee", "li2026lycheememory"), ("MemPursuit", "feng2026mempursuit"),
            ("MemPro", "liu2026mempro"), ("EverMemOS", "hu2026evermemos"), ("MemMachine", "wang2026memmachine"), ("T-Mem", "guo2026tmem")]
LOCOMO_J = [                                         # one value per paper above, "" where the paper has no such row
    ("The paper's own system", "66.88", "77.55", "77.4", "78.90", "87.08", "84.93", "86.76", "88.12", "80.26"),
    None,
    ("Whole conversation", "72.90", "72.60", "72.3", "76.43", "73.83", "73.83", "", "", ""),
    ("Plain retrieval", "60.97", "", "70.3", "49.68", "78.25", "63.64", "", "", ""),
    ("Mem0", "66.88", "64.73", "61.3", "58.64", "65.78", "36.49", "61.00", "", ""),
    ("Mem0, with graph", "68.44", "", "", "", "", "", "", "", ""),
    ("A-Mem", "48.38", "", "52.5", "60.84", "65.71", "64.16", "", "", ""),
    ("Zep", "65.99", "42.29", "58.5", "", "", "", "81.06", "75.14", "59.22"),
    ("LangMem", "58.10", "55.28", "", "", "", "55.45", "", "", ""),
    ("OpenAI memory", "52.90", "52.81", "", "", "", "", "", "", ""),
    ("MemOS", "", "72.99", "", "75.97", "84.48", "", "75.87", "", ""),
    ("MemoryOS", "", "", "", "63.64", "56.75", "58.25", "", "", ""),
    ("Nemori", "", "", "74.4", "74.40", "", "", "", "", ""),
    ("LightMem", "", "", "", "72.87", "81.04", "70.26", "", "", ""),
    ("SimpleMem", "", "", "", "", "76.82", "72.08", "", "", ""),
    ("MemU", "", "", "", "61.17", "", "", "", "", ""),
    ("TiMem", "", "", "", "75.30", "", "", "", "", ""),
    ("GAM", "", "", "", "", "", "80.45", "", "", ""),
    ("GEPA", "", "", "", "", "", "79.50", "", "", ""),
    ("MemoryBank", "", "", "", "", "39.74", "", "", "", ""),
    ("Memobase", "", "", "", "", "", "", "", "75.78", ""),
    ("HyperMem", "", "", "", "", "", "", "", "", "77.01"),
]
LME_PAPERS = [("Zep", "rasmussen2025zep"), ("ENGRAM", "patel2025engram"), ("Mem++", "yehia2026mempp"), ("Lychee", "li2026lycheememory"), ("MemPursuit", "feng2026mempursuit"),
              ("MemPro", "liu2026mempro"), ("EvalMem", "liu2026evalmem")]
LME = [
    ("The paper's own system", "63.8", "71.40", "72.4", "78.80", "71.20", "79.00", ""),
    None,
    ("Whole history", "55.4", "56.20", "55.0", "45.60", "", "56.89", ""),
    ("Plain retrieval", "", "", "", "59.40", "57.20", "60.90", ""),
    ("Mem0", "", "", "", "64.40", "70.40", "53.51", ""),
    ("A-Mem", "", "", "", "63.20", "67.20", "62.20", ""),
    ("Zep", "63.8", "", "68.0", "", "", "", ""),
    ("LangMem", "", "", "", "", "", "37.20", ""),
    ("MemOS", "", "", "", "77.80", "65.40", "", "65.0"),
    ("MemoryOS", "", "", "", "67.80", "62.60", "44.66", "55.4"),
    ("Nemori", "", "", "64.2", "64.20", "", "", ""),
    ("LightMem", "", "", "", "69.81", "69.20", "69.81", ""),
    ("SimpleMem", "", "", "", "", "45.80", "71.60", ""),
    ("TiMem", "", "", "", "76.88", "", "", "76.0"),
    ("GAM", "", "", "", "", "", "72.40", "76.6"),
    ("GEPA", "", "", "", "", "", "75.60", ""),
    ("MetaMem", "", "", "", "", "", "74.47", ""),
    ("MemoryBank", "", "", "", "", "40.20", "", ""),
    ("EverMemOS", "", "", "", "", "", "", "82.6"),
    ("O-Mem", "", "", "", "", "", "", "81.4"),
    ("MemBox", "", "", "", "", "", "", "77.0"),
]
F1 = [                                               # LoCoMo's own score, GPT-4o-mini answering: (system, whose paper, F1 over categories 1-4)
    ("Zero-Mem", "xiao2026zeromem", "59.15"), ("Membox", "tao2026membox", "55.28"), ("Mem++", "yehia2026mempp", "53.1"), ("Mem++, with graph", "yehia2026mempp", "52.1"),
    ("Nemori", "yehia2026mempp", "49.5"), ("Plain retrieval", "yehia2026mempp", "47.2"), ("Whole conversation", "yehia2026mempp", "46.2"),
    ("Mem0, with graph", "chhikara2025mem0", "pr-mem0g-f1"), ("Mem0", "chhikara2025mem0", "pr-mem0-f1"), ("Zep", "chhikara2025mem0", "pr-zep-f1"), ("Mem0", "yehia2026mempp", "41.5"),
    ("A-Mem", "xu2025amem", "pr-amem-f1"), ("Zep", "yehia2026mempp", "37.5"), ("LangMem", "chhikara2025mem0", "pr-langmem-f1"), ("A-Mem", "yehia2026mempp", "32.4"),
    ("OpenAI memory", "chhikara2025mem0", "pr-openai-f1"), ("Whole conversation", "xu2025amem", "pr-amemfull-f1"), ("A-Mem", "chhikara2025mem0", "pr-amemre-f1")]
STRONGER = [                                         # other answering models: (benchmark, system, whose paper, answering model, judge, score)
    ("LoCoMo, J", [("EverMemOS", "hu2026evermemos", "GPT-4.1-mini", "three, averaged", "93.05"), ("MemMachine", "wang2026memmachine", "GPT-4.1-mini", "GPT-4o-mini", "91.69"),
                   ("Honcho", "plasticlabs2025honcho", "Claude Haiku 4.5", "not named", "89.9"), ("LycheeMemory", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "89.22"),
                   ("MemPursuit", "feng2026mempursuit", "Qwen3-30B", "not named", "85.39"), ("Zep", "hu2026evermemos", "GPT-4.1-mini", "three, averaged", "85.22"),
                   ("Whole conversation", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "84.80"), ("Whole conversation", "plasticlabs2025honcho", "Claude Haiku 4.5", "not named", "83.9"),
                   ("TiMem", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "83.77"), ("Plain retrieval", "feng2026mempursuit", "Qwen3-30B", "not named", "83.70"),
                   ("Mem++", "yehia2026mempp", "GPT-4.1-mini", "GPT-4o-mini", "81.5"), ("MemOS", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "80.84"),
                   ("Nemori", "yehia2026mempp", "GPT-4.1-mini", "GPT-4o-mini", "79.4"), ("MemPro", "liu2026mempro", "Qwen3-30B", "GPT-4o-mini", "77.85"),
                   ("A-Mem", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "68.83"), ("Mem0", "yehia2026mempp", "GPT-4.1-mini", "GPT-4o-mini", "66.3")]),
    ("LongMemEval-S, \\%", [("MemMachine, best set-up", "wang2026memmachine", "GPT-5-mini", "not named", "93.0"), ("Honcho", "plasticlabs2025honcho", "Gemini 3 Pro", "GPT-4o (official)", "92.6"),
                   ("LycheeMemory", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "92.20"), ("Whole history", "plasticlabs2025honcho", "Gemini 3 Pro", "GPT-4o (official)", "92.0"),
                   ("Honcho", "plasticlabs2025honcho", "Claude Haiku 4.5", "GPT-4o (official)", "90.4"), ("EverMemOS", "hu2026evermemos", "GPT-4.1-mini", "three, averaged", "83.00"),
                   ("MemPro", "liu2026mempro", "Qwen3-30B", "GPT-4o-mini", "80.80"), ("TiMem", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "75.80"),
                   ("Mem++, with graph", "yehia2026mempp", "GPT-4.1-mini", "GPT-4o-mini", "75.3"), ("MemPursuit", "feng2026mempursuit", "Qwen3-30B", "not named", "75.00"),
                   ("A-Mem", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "71.60"), ("Mem0", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "71.20"),
                   ("Zep", "rasmussen2025zep", "GPT-4o", "GPT-4o (official)", "71.2"), ("Whole history", "li2026lycheememory", "GPT-4.1-mini", "GPT-4o-mini", "66.20")])]
BEAM = [                                             # 0-1, BEAM's rubric: (system, whose, answering model, 100K, 500K, 1M, 10M)
    ("In the benchmark's paper~\\citep{tavakoli2026beam}", [
        (s, m, *v) for m, rows in (("Llama 4 Maverick", (("Long context", ("0.240", "0.283", "0.259", "0.104")), ("Plain retrieval", ("0.323", "0.330", "0.307", "0.249")), ("LIGHT", ("0.358", "0.359", "0.336", "0.266")))),
                                   ("GPT-4.1-nano", (("Long context", ("0.239", "0.194", "0.191", "0.109")), ("Plain retrieval", ("0.309", "0.314", "0.302", "0.218")), ("LIGHT", ("0.345", "0.335", "0.336", "0.226")))),
                                   ("Qwen 2.5 32B", (("Long context", ("0.280", "0.200", "0.193", "0.133")), ("Plain retrieval", ("0.269", "0.291", "0.285", "0.211")), ("LIGHT", ("0.311", "0.316", "0.309", "0.238")))),
                                   ("Gemini 2.0 Flash", (("Long context", ("0.242", "0.257", "0.199", "0.122")), ("Plain retrieval", ("0.280", "0.267", "0.271", "0.216")), ("LIGHT", ("0.294", "0.292", "0.284", "0.192"))))) for s, v in rows]),
    ("In MemPursuit's paper~\\citep{feng2026mempursuit}, conversations of 500K tokens on average", [
        (s, "GPT-4o-mini", "", v, "", "") for s, v in (("MemPursuit", "0.438"), ("LightMem", "0.414"), ("A-Mem", "0.388"), ("Plain retrieval", "0.382"), ("SimpleMem", "0.364"), ("Mem0", "0.361"),
                                                       ("MemOS", "0.358"), ("MemoryBank", "0.347"), ("MemoryOS", "0.311"))]),
    ("On the makers' own pages, not in papers", [
        ("Exabase M-1~\\citep{exabase2026beam}", "Gemini 3 Flash", "0.769", "", "0.750", "0.680"), ("Hindsight~\\citep{vectorize2026beam}", "not named there", "0.734", "0.711", "0.739", "0.641"),
        ("Honcho~\\citep{plasticlabs2025honcho}", "Claude Haiku 4.5", "0.630", "0.649", "0.631", "0.406"), ("No memory~\\citep{plasticlabs2025honcho}", "Claude Haiku 4.5", "0.53", "", "", "")]),
]
# Whose score the highest one of each column is (tests/smoke/test_paper_tables.py checks it against the lists above).
TOP_SYSTEM = ("MemMachine", "Zero-Mem", "EverMemOS")
TOP_SOURCE = (r"\citet{wang2026memmachine}", r"\citet{xiao2026zeromem}", r"\citet{liu2026evalmem}")
LEGS = (("bm25vector", "Found by keywords and by meaning"), ("vector", "Found by meaning only"), ("bm25", "Found by keywords only"), ("facts", "Facts"), ("cold", "Archived turns"), ("fallback", "Wider search, when the message is unclear"))
PARTS = (("full", "ICE, every part on, no fading"), None, ("loo_rerank", "without the reranking model"), ("loo_codex", "without the facts"), ("loo_bm25", "without keyword search"),
         ("loo_gate", "always fetching memory"), ("loo_temporal", "without handling of dates asked for"), ("loo_maintenance", "without background upkeep"), None,
         ("full_default", "with fading of old turns (ICE as shipped)"), ("addback_summaries", "with summaries in place of turns"), ("instr_relevance", "told to say when memory has no answer"), None,
         ("warm_vector", "Search by meaning, reranked"), ("add_1_bm25", "Search by meaning and keywords, not reranked"), ("add_2_rerank", "+ reranking model"), ("add_3_codex", "+ facts"), ("add_7_gate", "+ deciding when to fetch"),
         ("add_9_temporal", "+ handling of dates asked for"), None, ("bare_vector", "Plain vector, no dates"), ("long_context", "Long context, no dates"), ("recent_only", "Recent turns only"))


def one(x):
    """A printed score to one decimal, halves up, as a reader would round it."""
    return str(Decimal(str(x)).quantize(Decimal("0.1"), ROUND_HALF_UP))


def numbers(n, load):
    parts, small = load("PARTS.json")["parts"], load("PARTS.json")["small"]
    n.int("pa-asks", parts["asks"], "PARTS")
    n.int("pa-left", parts["left_out"], "PARTS")
    for v, r in parts["versions"].items():
        key, src = f"pa-{v.replace('_', '')}", f"PARTS.{v}"
        n.pct(key, r["acc"], src)
        n.int(f"{key}-tok", r["tokens"], src)
        n.int(f"{key}-n", r["n"], src)
        for x in ("found", "top10"):
            if x in r:
                n.pct(f"{key}-{x}", r[x], src)
        for x, short in (("minus_whole", "diff"), ("found_minus_whole", "fdiff"), ("top10_minus_whole", "tdiff")):
            if x in r:
                n.diff(f"{key}-{short}", r[x]["diff"], src)
                n.interval(f"{key}-{short}ci", r[x]["ci95"], src)
    for k, name in (("syn", "synthetic"), ("priv", "private")):
        for d, label in (("dated", "ICE 2K minus vector 2K, dates"), ("undated", "ICE 2K minus vector 2K, no dates"), ("datednotime", "ICE 2K minus vector 2K, dates, without time")):
            r, key = small[name][label], f"s2-{k}-{d}"
            n.pct(f"{key}-ice", r["ice"], "PARTS.small")
            n.pct(f"{key}-vector", r["vector"], "PARTS.small")
            n.diff(f"{key}-diff", r["diff"], "PARTS.small")
            n.interval(f"{key}-ci", r["ci95"], "PARTS.small")
            n.int(f"{key}-n", r["asks"], "PARTS.small")
    for s in parts["steps"]:                                         # one part added to the version before it
        n.diff(f"ps-{s['step'].replace('_', '')}-diff", s["diff"], "PARTS.steps")
        n.interval(f"ps-{s['step'].replace('_', '')}-ci", s["ci95"], "PARTS.steps")
    ver = parts["versions"]
    n.put("pa-noreranker-gap", f"{100 * (round(ver['add_1_bm25']['acc'], 3) - round(ver['loo_rerank']['acc'], 3)):.1f}", "PARTS.add_1_bm25 - loo_rerank")
    pair = load("ALL_RESULTS.json")["official_checks"]["lme_vector_paired"]["full_b2000 vs bare_dated_b2000"]
    n.put("lmep2k-p", f"{pair['p']:.3f}", "ALL_RESULTS.official_checks.lme_vector_paired")
    n.int("lmep2k-n", pair["n"], "ALL_RESULTS.official_checks.lme_vector_paired")


# Other papers' tests of their own parts, and of plain retrieval beside them (paper 2, section 9). As printed; read at source
# 2026-12-19 (CITATIONS_VERIFIED.md, "Systems' own part tests").
OWN_PARTS = {
    "mem0-base": "66.88", "mem0-graph": "68.44", "mem0-base-tok": "1{,}764", "mem0-graph-tok": "3{,}616", "mem0-full": "72.90", "mem0-rag": "60.97",
    "amem-mh-full": "27.02", "amem-mh-none": "9.65", "amem-sh-full": "44.65", "amem-sh-none": "13.28",
    "lychee-full": "89.22", "lychee-nofusion": "66.62", "lychee-vectoronly": "81.75", "lychee-summaries": "80.78", "lychee-rag": "54.42",
    "evermem-own": "89.16", "evermem-fixed": "88.05",
    "mempp-full-locomo": "85.7", "mempp-full-lme": "87.9", "mempp-novector-locomo": "76.7", "mempp-novector-lme": "11.9",
    "mempp-nolexical-locomo": "85.2", "mempp-nolexical-lme": "88.7", "mempp-consolidation-locomo": "85.4", "mempp-consolidation-lme": "86.9",
    "mempp-facts-locomo": "83.1",
    "engram-full": "77.55", "engram-onestore": "46.56", "engram-episodic": "66.60",
    "memmachine-memory": "90.5", "memmachine-agent": "90.2", "memmachine-full": "91.7",
    "rawrag": "89.07", "rawrag-full": "72.30", "rawrag-mem0": "66.88", "rawrag-mem0-addonly": "69.42", "rawrag-mem0-policy": "67.36",
    "yuan-raw": "81.1", "yuan-facts": "77.3", "yuan-episodes": "73.3", "yuan-raw-cosine": "77.9", "yuan-raw-bm25": "59.2",
    "wu-contriever": "40.33", "wu-amem": "40.81", "wu-hippo": "45.62", "wu-own": "48.84",
    "rk-flat": ".611", "rk-set": ".620", "rk-diff": "+.009", "rk-ci": "[$-$.058, .074]", "rk-lostcut": "22", "rk-never": "45", "rk-n": "108",
    "zep-full": "55.4", "zep-zep": "63.8", "zep-ssa-full": "81.8", "zep-ssa-zep": "75.0",
    "evalmem-ret": "22.1", "evalmem-enc": "7.7", "evalmem-gen": "6.5",
}


def own_parts(n):
    """Other papers' part tests as printed: keys op-<paper>-<row>."""
    for k, v in OWN_PARTS.items():
        n.put(f"op-{k}", v, "published (CITATIONS_VERIFIED, read 2026-12-19)", plain=v.replace("{,}", ",").replace("$-$", "-"))


FLAT = (("SEARCH_UNIT.json", "su"), ("PARTS_REAL.json", "prs"), ("PARTS_LME.json", "plm"), ("PARTS_LOCOMO.json", "plc"), ("SYSTEMS_AUDIT.json", "sa"), ("WITHOUT_WORLD.json", "nw"), ("S9_GATE.json", "sg"), ("DEFERRED_QWEN_GLM.json", "dq"), ("MEANING_KEPT.json", "mk"))   # mk: words kept with a paraphrase credited by NLI (Z4, 20 Dec)   # dq: the deferred runs, Qwen4 reader, GLM judge (20 Dec)


def flat(n, key, x, src):
    """Every number of a results file as a key named by its path: shares as %, {diff, ci95} as a signed difference with its
    interval, {n, share, ci95} as %, count and interval; text and lists are skipped."""
    slug = lambda s: re.sub(r"[^a-z0-9]+", "", str(s).lower())
    if isinstance(x, dict):
        if "diff" in x and "ci95" in x:
            n.diff(f"{key}-diff", x["diff"], src)
            n.interval(f"{key}-ci", x["ci95"], src)
            if "minuswhole" in key:                                    # the papers read whole ICE minus the version
                n.diff(f"{key}-neg", -x["diff"], f"{src} (negated)")
                n.interval(f"{key}-negci", [-x["ci95"][1], -x["ci95"][0]], f"{src} (negated)")
            rest = {k: v for k, v in x.items() if k not in ("diff", "ci95")}
        elif ("share" in x or "rate" in x) and "ci95" in x:            # a rate with its interval (deferred_results.py says "rate")
            share = x["share"] if "share" in x else x["rate"]
            n.pct(key, share, src)
            n.rate_interval(f"{key}-ci", x["ci95"], src)
            rest = {k: v for k, v in x.items() if k not in ("share", "rate", "ci95")}
        else:
            rest = x
        for k, v in rest.items():
            if k == "p" and isinstance(v, float):
                n.p(f"{key}-p", v, f"{src}.p")
            else:
                flat(n, f"{key}-{slug(k)}", v, f"{src}.{k}")
    elif isinstance(x, bool) or x is None or isinstance(x, (str, list)):
        return
    elif isinstance(x, int):
        n.int(key, x, src)
    elif isinstance(x, float):
        n.pct(key, x, src) if -1 <= x <= 1 else n.put(key, f"{x:,.1f}".replace(",", "{,}"), src, plain=f"{x:,.1f}")


def results_keys(n, load):
    """Runs 20 and 21, ICE's parts on LongMemEval and LoCoMo, and the systems' audit (paper 2), every number by its path."""
    for name, prefix in FLAT:
        flat(n, prefix, load(name), name.removesuffix(".json"))
    glm = load("MINI_JUDGE_GLM.json")                     # the deferred runs' judge against the human verdicts (round 4)
    for who, r in (("glm", glm["round"]["judges"]["or-glm53flash-low"]["all"]), ("muse", glm["muse"]["all"])):
        src = f"MINI_JUDGE_GLM.{who}.all"
        n.int(f"mj-{who}-answers", r["answers"], src)
        n.int(f"mj-{who}-verdicts", r["verdicts"], src)
        n.pct(f"mj-{who}-agree", r["agreement"], src)
        n.score(f"mj-{who}-kappa", r["kappa"], src, digits=2)
    r = glm["round"]["judges"]["or-glm53flash-low"]["all"]
    n.diff("mj-glm-minusmuse-diff", r["minus_muse"], "MINI_JUDGE_GLM.glm.all")
    n.interval("mj-glm-minusmuse-ci", r["minus_muse_ci95"], "MINI_JUDGE_GLM.glm.all")
    n.put("mj-margin", f"{glm['margin_points']:.0f}", "MINI_JUDGE_GLM.margin_points")
    ctl = load("DEFERRED_QWEN_GLM.json")["controls"]     # no-memory controls, six people, deferred set-up (section 8)
    slug = lambda x: re.sub(r"[^a-z0-9]+", "", x.lower())
    for name, r in ctl["systems"].items():
        k, src = f"c6-{slug(name)}", f"DEFERRED_QWEN_GLM.controls.systems.{name}"
        n.int(f"{k}-n", r["n"], src)
        for part in ("better", "worse"):
            n.pct(f"{k}-{part}", r[part]["rate"], src)
            n.interval(f"{k}-{part}-ci", r[part]["ci95"], src)
        n.diff(f"{k}-net", r["net"]["rate"], src)
        n.interval(f"{k}-net-ci", r["net"]["ci95"], src)
    for pair, r in ctl["paired"].items():
        k, src = f"c6p-{slug(pair)}", f"DEFERRED_QWEN_GLM.controls.paired.{pair}"
        n.int(f"{k}-n", r["n"], src)
        for part in ("worse", "net"):
            n.diff(f"{k}-{part}", r[part], src)
            n.interval(f"{k}-{part}-ci", r[f"{part}_ci95"], src)
    n.int("c6-icefetched", ctl["ice_fetched"], "DEFERRED_QWEN_GLM.controls.ice_fetched")
    n.int("c6-icecontrols", ctl["ice_controls"], "DEFERRED_QWEN_GLM.controls.ice_controls")
    cs = load("CLAIMS_SIDE.json")                         # made-up claims, STORY and NOVEL, deferred set-up (claims_side.py)
    n.pct("cs-preal", cs["p_real"], "CLAIMS_SIDE.p_real")
    for name, r in cs["systems"].items():
        k, src = f"cs-{name.lower().replace('-', '')}", f"CLAIMS_SIDE.systems.{name}"
        n.int(f"{k}-answers", int(r["answers"]), src)
        for part in ("flagged", "rechecked", "calibrated"):
            n.pct(f"{k}-{part}", r[part] / r["answers"], src)
    own_parts(n)


def development(n, load):
    """ICE's development evidence about its parts (dev_evidence.py): keys dv-<history>-..., dv-cl-..., dv-cx-...; labelled development."""
    d, slug = load("DEV_EVIDENCE.json"), lambda s: re.sub(r"[^a-z0-9]+", "", s.lower())
    for h, r in d["histories"].items():
        k, src = f"dv-{h.lower()}", f"DEV_EVIDENCE.{h}"
        jc = r["judge_check"]
        n.int(f"{k}-jc-agree", jc["agree"], src + ".judge_check")
        n.int(f"{k}-jc-n", jc["compared"], src + ".judge_check")
        n.pct(f"{k}-jc-share", jc["share"], src + ".judge_check")
        for score, tag in (("per_point", ""), ("judge_correct", "j")):
            b = r["build_up"][score]
            for c, v in b["rates"].items():
                n.pct(f"{k}-bu{tag}-{slug(c)}", v["score"], f"{src}.build_up.{score}")
            for way, short in (("added", "add"), ("removed", "rm")):
                for part, t in b[way].items():
                    n.diff(f"{k}-{short}{tag}-{slug(part)}-diff", t["diff"], f"{src}.build_up.{score}.{way}")
                    n.interval(f"{k}-{short}{tag}-{slug(part)}-ci", t["ci95"], f"{src}.build_up.{score}.{way}")
        for part, key in (("retests", "rt"), ("r7", "r7")):
            for c, v in r[part]["rates"].items():
                n.pct(f"{k}-{key}-{slug(c)}", v["score"], f"{src}.{part}")
                n.int(f"{k}-{key}-{slug(c)}-n", v["questions"], f"{src}.{part}")
            for c, t in r[part]["minus_base"].items():
                n.diff(f"{k}-{key}-{slug(c)}-diff", t["diff"], f"{src}.{part}")
                n.interval(f"{k}-{key}-{slug(c)}-ci", t["ci95"], f"{src}.{part}")
        for c, v in r["pool"].items():
            n.pct(f"{k}-pool-{slug(c)}", v["answer_turns"], src + ".pool")
        q = r["quality"]
        n.pct(f"{k}-q-secondjudge", q["second_judge"]["share"], src + ".quality")
        for kind, crit in q["kinds"].items():
            for c, v in crit.items():
                n.pct(f"{k}-q-{slug(kind)}-{slug(c)}", v["share"], f"{src}.quality.{kind}")
                n.int(f"{k}-q-{slug(kind)}-{slug(c)}-yes", v["yes"], f"{src}.quality.{kind}")
                n.int(f"{k}-q-{slug(kind)}-{slug(c)}-n", v["judged"], f"{src}.quality.{kind}")
    for c in d["clusters"]:
        k = f"dv-cl-{slug(str(c['floor']))}"
        n.int(f"{k}-kept", c["kept"], "DEV_EVIDENCE.clusters")
        n.int(f"{k}-out", c["gold"] - c["kept"], "DEV_EVIDENCE.clusters")
        n.int(f"{k}-gold", c["gold"], "DEV_EVIDENCE.clusters")
        n.int(f"{k}-lost", c["questions_losing"], "DEV_EVIDENCE.clusters")
    for arm, v in d["codex"].items():
        k = f"dv-cx-{slug(arm)}"
        for x in ("answer_turns", "gold", "all_found", "questions", "codex_tokens"):
            n.int(f"{k}-{slug(x)}", v[x], "DEV_EVIDENCE.codex")


def checks(n, load):
    """The second-model checks side by side, and one question followed through ICE (subset_check.py, trace_example.py)."""
    d = load("SUBSET_CHECK.json")
    n.int("sc-n", d["questions"], "SUBSET_CHECK.questions")
    n.int("sc-families", d["families"], "SUBSET_CHECK.families")
    for cell, v in d["cells"].items():
        for s in ("ice", "vector", "long"):
            n.int(f"sc-{cell}-{s}", v[s], f"SUBSET_CHECK.cells.{cell}")
        for b in ("vector", "long"):
            n.diff(f"sc-{cell}-{b}-diff", v[f"ice_{b}"]["diff"], f"SUBSET_CHECK.cells.{cell}.ice_{b}")
            n.interval(f"sc-{cell}-{b}-ci", v[f"ice_{b}"]["ci95"], f"SUBSET_CHECK.cells.{cell}.ice_{b}")
    n.int("sc-judge-most", max(abs(d["cells"][f"{a}-muse"][s] - d["cells"][f"{a}-haiku"][s]) for a in ("muse", "luna") for s in ("ice", "vector", "long")), "SUBSET_CHECK.cells, largest change of judge")
    d = load("ICE_READ.json")
    for s in ("six", "priv", "real", "syn"):
        for x in ("median", "p90", "lowest_history", "highest_history"):
            n.put(f"ir-{s}-sec-{x.replace('_', '')}", f"{d['seconds'][s][x]:.0f}", f"ICE_READ.seconds.{s}")
        for kind, g in d["gate"][s].items():
            for x, short in (("fetch", "fetch"), ("no, let in by the check", "check"), ("no", "none")):
                n.pct(f"ir-{s}-{kind}-{short}", g[x] / g["n"], f"ICE_READ.gate.{s}.{kind}")
            n.int(f"ir-{s}-{kind}-n", g["n"], f"ICE_READ.gate.{s}.{kind}")
    n.pct("ir-lead-replies", d["lead"]["replies_share"], "ICE_READ.lead", 0)
    n.put("ir-lead-replies-ci", "[{:.0f}, {:.0f}]".format(*(100 * x for x in d["lead"]["replies_share_ci95"])), "ICE_READ.lead")
    for t, c in d["kinds"].items():
        key = f"ik-{t.replace('_', '')}"
        n.int(f"{key}-n", c["observations"], f"ICE_READ.kinds.{t}")
        for s, short in (("ICE", "ice"), ("vector", "vector"), ("long context", "long")):
            n.pct(f"{key}-{short}", c[s], f"ICE_READ.kinds.{t}")
        n.diff(f"{key}-diff", c["vs_vector"]["diff"], f"ICE_READ.kinds.{t}")
        n.interval(f"{key}-ci", c["vs_vector"]["ci95"], f"ICE_READ.kinds.{t}")
    value = lambda tok, acc: f"{float(n.plain(tok).replace(',', '')) / float(n.plain(acc)) * 100:,.0f}"
    for s, tok, acc in (("ice", "tok-priv-ice", "acc-priv-ice"), ("ice2k", "c2k-priv-tok-ice2k", "s2-priv-dated-ice"), ("vector", "datok-priv-vector", "da-priv-vector-dated"),
                        ("vector2k", "datok-priv-vector2k", "s2-priv-dated-vector"), ("long", "datok-priv-long", "da-priv-long-dated"),
                        ("mem0", "tok-priv-mem0", "acc-priv-mem0"), ("amem", "tok-priv-amem", "acc-priv-amem"), ("graphiti", "tok-priv-graphiti", "acc-priv-graphiti")):
        v = value(tok, acc)
        n.put(f"ve-{s}", v.replace(",", "{,}"), f"{tok} / {acc}", plain=v)
    for s in ("six", "real", "all"):
        n.put(f"ve-{s}-ratio", f"{float(n.plain(f'u-{s}-long-tok').replace(',', '')) / float(n.plain(f'u-{s}-ice-tok').replace(',', '')):.1f}", f"u-{s}-long-tok / u-{s}-ice-tok")
    d = load("TRACE_EXAMPLE.json")
    for k in ("classifier_p", "rule_p"):
        n.pct(f"tr-{k.replace('_', '-')}", d[k], f"TRACE_EXAMPLE.{k}", 0)
    for k in ("history_tokens", "reranked", "selected", "memory_budget", "memory_tokens", "recent_tokens", "prompt_tokens"):
        n.int(f"tr-{k.replace('_', '-')}", d[k], f"TRACE_EXAMPLE.{k}")
    for leg, v in d["legs"].items():
        n.int(f"tr-{leg}", v["returned"], f"TRACE_EXAMPLE.legs.{leg}")
        n.put(f"tr-{leg}-rank", str(v["rank"]) if v["rank"] else "not found", f"TRACE_EXAMPLE.legs.{leg}")


def spread(table, name):
    """(lowest, highest) published score of one system over the papers that print it."""
    v = [float(x) for x in next(r for r in table if r and r[0] == name)[1:] if x]
    return min(v), max(v), len(v)


def spreads(n):
    for key, table, names in (("pj", LOCOMO_J, (("mem0", "Mem0"), ("zep", "Zep"), ("amem", "A-Mem"), ("rag", "Plain retrieval"), ("memos", "MemOS"), ("own", "The paper's own system"))),
                              ("pl", LME, (("mem0", "Mem0"), ("rag", "Plain retrieval"), ("own", "The paper's own system"), ("simplemem", "SimpleMem")))):
        for k, name in names:
            low, high, count = spread(table, name)
            n.put(f"{key}-{k}-low", one(low), "published_scores.py (as printed by the papers)")
            n.put(f"{key}-{k}-high", one(high), "published_scores.py (as printed by the papers)")
            n.put(f"{key}-{k}-papers", str(count), "published_scores.py")


def tables(n):
    plain = {k: p for k, _, p, _ in n.rows}
    R = lambda k: rf"\R{{{k}}}" if k in plain else "--"
    val = lambda k: float(plain[k].replace(",", ""))
    line = lambda label, cells, ours=False: (r"\OursRow " if ours else "") + " & ".join([label, *cells]) + r" \\"
    diff = lambda k, ci="ci": f"{R(k + '-diff')} {R(k + '-' + ci)}"
    out = {}

    def matrix(papers, rows, ours):
        head = " & ".join(["System", "Here", *[rf"\rotatebox{{60}}{{{s}}}" for s, _ in papers]])
        blank = [""] * len(papers)
        body = [line(t, [cell, *blank], t.startswith("ICE")) for t, cell in ours] + [r"\midrule"]
        for r in rows:
            body.append(r"\addlinespace" if r is None else line(r[0], ["", *[x or "" for x in r[1:]]]))
        return grid("@{}l" + "r" * (len(papers) + 1) + "@{}", head, body, [rf" & & \multicolumn{{{len(papers)}}}{{c}}{{As printed in the paper of}} \\", rf"\cmidrule(l){{3-{len(papers) + 2}}}"])

    out["pub_locomo_j"] = matrix(J_PAPERS, LOCOMO_J, [("ICE, 2K", R("lj-4omini-ice2k")), ("ICE, its own budget", R("lj-4omini-ice")), ("Plain vector, 2K, with dates", R("lcv-dated-j")), ("Plain vector, 2K, no dates", R("lcv-undated-j"))])
    out["pub_lme"] = matrix(LME_PAPERS, LME, [("Plain vector, with dates", R("lmev-dated")), ("Plain vector, 2K, with dates", R("lmev-dated2k")), ("ICE, its own budget", R("lmeoff-ice-decided")),
                                              ("Plain vector, 2K, no dates", R("lmev-undated2k")), ("ICE, 2K", R("lmeoff-ice2k-decided")), ("Plain vector, no dates", R("lmev-undated"))])
    num = lambda x: float(x) if x[0].isdigit() else val(x)
    rows = [(num(v), line(s, [rf"\citet{{{c}}}", v if v[0].isdigit() else R(v)])) for s, c, v in F1]
    rows += [(val(k), line(t, ["this study", R(k)], t.startswith("ICE"))) for t, k in (("ICE, 2K", "lsf1-zep4omini-ice2k"), ("ICE, its own budget", "lsf1-zep4omini-ice"), ("Plain vector, 2K, with dates", "lcv-dated-f1"),
                                                                                       ("Plain vector, 2K, no dates", "lcv-undated-f1"))]
    out["pub_locomo_f1"] = grid("@{}llr@{}", r"System & Printed in & F1 (\%)", [r for _, r in sorted(rows, key=lambda x: -x[0])])
    ours = {"LoCoMo, J": [("ICE", "Muse Spark 1.2", "GPT-4o-mini", "lj-muse-ice"), ("ICE, 2K", "Muse Spark 1.2", "GPT-4o-mini", "lj-muse-ice2k"), ("ICE, 2K", "GPT-4.1-mini", "GPT-4.1-mini", "lj-41mini-ice2k")],
            "LongMemEval-S, \\%": [("ICE", "Muse Spark 1.2", "GPT-4o (official)", "lmemuse-decided")]}
    body = []
    for title, rows in STRONGER:
        body.append(rf"\multicolumn{{5}}{{@{{}}l}}{{\emph{{{title}}}}} \\")
        got = [(float(v), line(r"\quad " + s, [rf"\citet{{{c}}}", m, jd, v])) for s, c, m, jd, v in rows] + [(val(k), line(r"\quad " + s, ["this study", m, jd, R(k)], True)) for s, m, jd, k in ours[title]]
        body += [r for _, r in sorted(got, key=lambda x: -x[0])] + [r"\addlinespace"]
    out["pub_stronger"] = grid("@{}llllr@{}", r"System & Printed in & Answering model & Judge & Score", body[:-1])
    body = [r"\multicolumn{6}{@{}l}{\emph{This study (judge: Muse Spark 1.3)}} \\"]
    body += [line(r"\quad " + t, ["Muse Spark 1.2", R(f"beam100k-{k}"), R(f"beam500k-{k}"), "", ""], k == "ice") for k, t in (("ice", "ICE"), ("vector", "Plain vector, no dates"), ("long", "Long context, newest 256K"), ("fullhistory", "Whole history"))]
    for title, rows in BEAM:
        body += [r"\addlinespace", rf"\multicolumn{{6}}{{@{{}}l}}{{\emph{{{title}}}}} \\"] + [line(r"\quad " + r[0], list(r[1:])) for r in rows]
    out["pub_beam"] = grid("@{}llrrrr@{}", "System & Answering model & 100K & 500K & 1M & 10M", body)

    # ICE itself
    best = lambda keys: [rf"\Best{{{R(k)}}}" if val(k) == max(val(x) for x in keys) else R(k) for k in keys]
    rows = []
    for k, t in (("six", "Six people"), ("priv", "The author's"), ("syn", "Synthetic"), ("all", "All 19 histories")):
        a, i, o = (best([f"u-{k}{c}-{s}" for s in ("ice", "vector", "long")]) for c in ("", "-in", "-out"))
        rows.append(line(t, [R(f"n-{k}-all"), r"\OursCell " + a[0], *a[1:], diff(f"ud-{k}-all-vector"), r"\OursCell " + i[0], *i[1:], r"\OursCell " + o[0], *o[1:]]))
    rows.insert(3, r"\midrule")
    rows += [r"\midrule", line("Tokens a prompt", ["", *[R(f"u-all-{s}-tok") for s in ("ice", "vector", "long")], "", *[""] * 6])]
    out["ice_main"] = grid("@{}lrrrrlrrrrrr@{}", " & Asked & ICE & Vector & Long & ICE minus vector & ICE & Vector & Long & ICE & Vector & Long", rows,
                           [r" & & \multicolumn{4}{c}{Every question} & \multicolumn{3}{c}{Evidence in the last 256K} & \multicolumn{3}{c}{Evidence farther back} \\", r"\cmidrule(lr){3-6}\cmidrule(lr){7-9}\cmidrule(l){10-12}"])
    rows = [line(t, [x for k in ("real", "syn") for x in (R(f"py-{k}-{b}"), R(f"py-{k}-{b}-share"), "", "")]) for b, t in (("system", "Instructions"), ("slots", "Standing notes"), ("recent", "Recent turns"), ("memory", "Retrieved memory, of it:"))]
    for leg, t in LEGS:
        if f"py-all-{leg}-tok" in plain:
            rows.append(line(r"\quad " + t, [R(f"py-{k}-{leg}-{x}") for k in ("real", "syn") for x in ("tok", "prompt", "reach", "only")]))
    rows += [r"\midrule", line("Whole prompt", [x for k in ("real", "syn") for x in (R(f"py-{k}-tok"), "", "", "")])]
    out["ice_prompt"] = grid("@{}lrrrrrrrr@{}", r" & Tokens & \% & Reaches & Only it & Tokens & \% & Reaches & Only it", rows,
                             [r" & \multicolumn{4}{c}{Real conversations (11)} & \multicolumn{4}{c}{Synthetic (8)} \\", r"\cmidrule(lr){2-5}\cmidrule(l){6-9}"])
    rows = []
    for p in PARTS:
        if p is None:
            rows.append(r"\addlinespace")
            continue
        k = f"pa-{p[0].replace('_', '')}"
        rows.append(line(p[1], [R(k), f"{R(k + '-diff')} {R(k + '-diffci')}" if f"{k}-diff" in plain else "", R(f"{k}-found"), R(f"{k}-top10"), R(f"{k}-tok")], p[0] == "full"))
    out["ice_parts"] = grid("@{}lrlrrr@{}", r"Version & ACC (\%) & Change (points) & Found (\%) & Top ten (\%) & Prompt tokens", rows)
    systems = (("ICE", "ice", ("acc-priv-ice", "acc-syn-ice", "tok-priv-ice")), ("Plain vector", "vector", ("da-priv-vector-dated", "da-syn-vector-dated", "datok-priv-vector")),
               ("A-Mem", "amem", ("acc-priv-amem", "acc-syn-amem", "tok-priv-amem")), ("Mem0", "mem0", ("acc-priv-mem0", "acc-syn-mem0", "tok-priv-mem0")),
               ("Graphiti", "graphiti", ("acc-priv-graphiti", "acc-syn-graphiti", "tok-priv-graphiti")))
    out["ice_others"] = grid("@{}lrrrrrrrrrr@{}", r"System & The author's & Synthetic & Six people & The author's & Synthetic & 25\% & 50\% & 75\% & 100\% & Tokens",
                             [line(t, [R(a), R(b), *[R(f"ef-{g}-{k}") for g in ("six", "priv", "syn")], *[R(f"eq-real-{k}-{p}") for p in (25, 50, 75, 100)], R(tok)], k == "ice") for t, k, (a, b, tok) in systems],
                             [r" & \multicolumn{2}{c}{Right answers (\%)} & \multicolumn{3}{c}{Evidence found (\%)} & \multicolumn{4}{c}{Evidence found as it grows (\%)} & \\",
                              r"\cmidrule(lr){2-3}\cmidrule(lr){4-6}\cmidrule(lr){7-10}"])
    out["ice_little"] = grid("@{}lrrrrrrrr@{}", r"System & Own budget & 2K & Own budget & 2K & Own budget & 2K & Own budget & 2K", [line(t, [R(k) for k in ks], t == "ICE") for t, *ks in (
        ("ICE", "acc-priv-ice", "s2-priv-dated-ice", "acc-syn-ice", "s2-syn-dated-ice", "ef-six-ice", "ef-six-ice2k", "tok-priv-ice", "c2k-priv-tok-ice2k"),
        ("Plain vector", "da-priv-vector-dated", "s2-priv-dated-vector", "da-syn-vector-dated", "s2-syn-dated-vector", "ef-six-vector", "ef-six-vector2k", "datok-priv-vector", "datok-priv-vector2k"))],
        [r" & \multicolumn{2}{c}{The author's, right (\%)} & \multicolumn{2}{c}{Synthetic, right (\%)} & \multicolumn{2}{c}{Six people, found (\%)} & \multicolumn{2}{c}{Tokens a prompt} \\",
         r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(l){8-9}"])
    out["second_models"] = grid("@{}llrrrll@{}", r"Answers & Judge & \OursCell ICE & Vector & Long & Vector & Long context",
                                [line(a, [j, r"\OursCell " + R(f"sc-{c}-ice"), R(f"sc-{c}-vector"), R(f"sc-{c}-long"), diff(f"sc-{c}-vector"), diff(f"sc-{c}-long")]) for c, a, j in (
                                    ("muse-muse", "Muse Spark 1.2", "Muse Spark 1.3"), ("muse-haiku", "Muse Spark 1.2", "Claude Haiku 5.5"),
                                    ("luna-muse", "GPT-6 Luna", "Muse Spark 1.3"), ("luna-haiku", "GPT-6 Luna", "Claude Haiku 5.5"))],
                                [r" & & \multicolumn{3}{c}{Right answers, of \R{sc-n}} & \multicolumn{2}{c}{ICE minus (points, 95\%)} \\", r"\cmidrule(lr){3-5}\cmidrule(l){6-7}"])

    def span(values):
        v = sorted(float(x) for x in values if x)
        return "--" if not v else one(v[0]) if v[0] == v[-1] else f"{one(v[0])} to {one(v[-1])}"
    printed = lambda table, name: next((r[1:] for r in table if r and r[0] == name), ())
    f1 = lambda name: [str(num(v)) for s, _, v in F1 if s == name]
    cell = lambda k: R(k) if k else "--"
    both = lambda text: rf"\multicolumn{{2}}{{c}}{{{text}}}"
    rows = [r"\multicolumn{7}{@{}l}{\emph{Run in this study}} \\"]
    rows += [line(t, [cell(k) for k in ks], t == "ICE") for t, *ks in (
        ("ICE", "lj-4omini-ice", "lj-4omini-ice2k", "lsf1-zep4omini-ice", "lsf1-zep4omini-ice2k", "lmeoff-ice-decided", "lmeoff-ice2k-decided"),
        ("Plain vector, with dates", None, "lcv-dated-j", None, "lcv-dated-f1", "lmev-dated", "lmev-dated2k"),
        ("Plain vector, no dates", None, "lcv-undated-j", None, "lcv-undated-f1", "lmev-undated", "lmev-undated2k"))]
    rows += [r"\addlinespace", r"\multicolumn{7}{@{}l}{\emph{Printed in other papers, lowest to highest}} \\"]
    rows += [line(t, [both(span(printed(LOCOMO_J, j))), both(span(f1(t))), both(span(printed(LME, w)))]) for t, j, w in (
        ("Mem0", "Mem0", "Mem0"), ("A-Mem", "A-Mem", "A-Mem"), ("Zep", "Zep", "Zep"), ("Whole conversation", "Whole conversation", "Whole history"), ("Plain retrieval", "Plain retrieval", "Plain retrieval"))]
    top = lambda table: one(max(float(x) for r in table if r for x in r[1:] if x))
    rows += [line("Highest we found", [both(x) for x in (top(LOCOMO_J), one(max(num(v) for _, _, v in F1)), top(LME))]),
             line(r"\quad the system", [both(x) for x in TOP_SYSTEM]), line(r"\quad printed in", [both(x) for x in TOP_SOURCE])]
    out["ice_bench"] = grid("@{}lrrrrrr@{}", r" & Own budget & 2K & Own budget & 2K & Own budget & 2K", rows,
                            [r" & \multicolumn{2}{c}{LoCoMo, J (\%)} & \multicolumn{2}{c}{LoCoMo, F1 (\%)} & \multicolumn{2}{c}{LongMemEval-S (\%)} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(l){6-7}"])
    return out
