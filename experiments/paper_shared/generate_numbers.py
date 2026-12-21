"""Every number papers 2 and 3 print, from ONE source: experiments/final/results/ALL_RESULTS.json.

Writes, identically into experiments/paper2/generated/, experiments/paper3/generated/ and experiments/paper_single/generated/:
  numbers.tex   \\R{key} for every result — an unknown key stops the build (no silent blank)
  tables/*.tex  the shared tables (the same table in both papers is the same file)
and experiments/paper_shared/generated/numbers.md, the readable sheet: key, value, where it comes from.

The papers never type a result by hand: they write \\R{acc-syn-ice}. check_numbers.py fails the build on a
hand-typed result. Re-run after ALL_RESULTS changes (all_results.py); both papers move together.

    uv run --no-sync python experiments/paper_shared/generate_numbers.py

v3 numbers only (FINAL + Z4); paper 1's v2 numbers are never mixed in.
"""
import json
import re
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.paper_shared import full_lsrep, published_scores  # noqa: E402

SRC = ROOT / "experiments/final/results/ALL_RESULTS.json"
SHARED = ROOT / "experiments/paper_shared/generated"
PAPERS = (ROOT / "experiments/paper2/generated", ROOT / "experiments/paper3/generated", ROOT / "experiments/paper_single/generated")

SYS = {"ice": "full_default", "vector": "bare_vector", "long": "long_context", "recent": "recent_only",
       "mem0": "mem0", "amem": "amem", "graphiti": "graphiti"}
SHOWN = {"ice": "ICE", "vector": "Plain vector", "long": "Long context", "recent": "Recent only",
         "mem0": "Mem0", "amem": "A-Mem", "graphiti": "Graphiti"}
SUITE = {"syn": "synthetic (S1–S7, S9)", "priv": "private (A, SW, LAP, ICE2, B)"}
REPORT_SUITE = {"syn": "LSREP synthetic — carries the claims (releasable)",
                "priv": "LSREP private — real-world check, not releasable (A, SW, LAP, ICE2 held out; B tested in Z2, "
                        "its questions sealed)"}


class Numbers:
    def __init__(self):
        self.rows = []                       # (key, tex value, plain value, source)

    def put(self, key, tex, source, plain=None):
        if any(k == key for k, *_ in self.rows):
            raise ValueError(f"duplicate key {key}")
        self.rows.append((key, tex, plain if plain is not None else tex, source))

    def plain(self, key):
        return next(p for k, _, p, _ in self.rows if k == key)

    def pct(self, key, x, source, digits=1):
        if x is None:
            return self.put(key, "--", source)
        self.put(key, f"{100 * x:.{digits}f}", source)

    def diff(self, key, x, source):
        self.put(key, f"{100 * x:+.1f}".replace("-", "$-$", 1) if x < 0 else f"{100 * x:+.1f}", source,
                 plain=f"{100 * x:+.1f}")

    def interval(self, key, ci, source):
        if not ci:
            return self.put(key, "--", source)
        a, b = (f"{100 * v:+.1f}" for v in ci)
        self.put(key, f"[{a.replace('-', '$-$')}, {b.replace('-', '$-$')}]", source, plain=f"[{a}, {b}]")

    def rate_interval(self, key, ci, source):      # an interval on a rate (unsigned), e.g. [3.7, 8.6]
        if not ci:
            return self.put(key, "--", source)
        self.put(key, f"[{100 * ci[0]:.1f}, {100 * ci[1]:.1f}]", source)

    def score_diff(self, key, x, source, digits=3):  # a signed difference of 0–1 scores (BEAM)
        v = f"{x:+.{digits}f}"
        self.put(key, v.replace("-", "$-$"), source, plain=v)

    def score_interval(self, key, ci, source, digits=3):
        a, b = (f"{v:+.{digits}f}" for v in ci)
        self.put(key, f"[{a.replace('-', '$-$')}, {b.replace('-', '$-$')}]", source, plain=f"[{a}, {b}]")

    def p(self, key, p, source):
        if p is None:
            return self.put(key, "--", source)
        if p < 0.001:
            e = math.floor(math.log10(p))
            m = p / 10 ** e
            self.put(key, f"${m:.1f}\\times10^{{{e}}}$", source, plain=f"{m:.1f}e{e}")
        else:
            self.put(key, f"{p:.3f}".rstrip("0").rstrip(".") if p >= 0.01 else f"{p:.3f}", source)

    def int(self, key, n, source):
        self.put(key, f"{n:,}".replace(",", "{,}"), source, plain=f"{n:,}")

    def score(self, key, x, source, digits=3):       # 0–1 scores printed as they are (BEAM, kappa)
        self.put(key, f"{x:.{digits}f}", source)

    def test(self, key, t, source):
        """A paired test: difference, interval, p (and the pre-registered verdict when present). A test the
        pre-registration did not run (e.g. P1: fewer than 100 out-of-window pairs) keeps its pairs and verdict."""
        if "diff" not in t:
            self.int(f"{key}-n", t["pairs"], source)
            self.put(f"{key}-verdict", t.get("verdict", "not tested"), source)
            return
        self.diff(f"{key}-diff", t["diff"], source)
        self.interval(f"{key}-ci", t.get("ci95"), source)
        self.p(f"{key}-p", t.get("p_holm", t.get("p")), source + (" (Holm)" if "p_holm" in t else ""))
        self.int(f"{key}-n", t["pairs"], source)
        if "verdict" in t:
            self.put(f"{key}-verdict", t["verdict"], source)
        if t.get("detectable") is not None:
            self.pct(f"{key}-detect", t["detectable"], source + ".detectable")


def build(j):
    n = Numbers()
    rep, extra = j["part_a"]["final-report"], j["part_a"]["final-results-extra"]
    b, c, d = j["part_b"], j["part_c"], j["part_d"]
    for s, suite in SUITE.items():
        src = f"part_a.final-results-extra['{suite}']"
        conds = extra[suite]["conditions"]
        n.int(f"q-{s}", extra[suite]["questions"], src + ".questions")
        for k, cond in SYS.items():
            x = (conds.get(cond) or {}).get("summary")
            if not x:
                continue
            n.pct(f"acc-{s}-{k}", x["m1"], f"{src}.conditions.{cond}.summary.m1")
            n.pct(f"scajudged-{s}-{k}", x["m2"], f"{src}.conditions.{cond}.summary.m2")
            n.int(f"tok-{s}-{k}", x["prompt_tokens"], f"{src}.conditions.{cond}.summary.prompt_tokens")
            n.pct(f"outdated-{s}-{k}", x["outdated"], f"{src}.conditions.{cond}.summary.outdated")
        for k in ("mem0", "amem", "graphiti"):
            for m, mm in (("m1", "acc"), ("m2", "scajudged")):
                t = extra[suite]["paired"].get(f"full_default vs {k} · {m}")
                if t:
                    n.test(f"pt-{s}-{mm}-{k}", t, f"{src}.paired['full_default vs {k} · {m}']")
        prim = rep["suites"][REPORT_SUITE[s]]["primary_tests"]
        for name, t in prim.items():
            m = {"M1 all": "acc", "M2 all": "scajudged", "P1 M2 out-of-window": "p1"}[name.split(":")[0]]
            base = {"long_context": "long", "bare_vector": "vector"}[name.rsplit(" vs ", 1)[1]]
            n.test(f"pt-{s}-{m}-{base}", t, f"part_a.final-report.suites['{s}'].primary_tests['{name}']")
        for kind, x in rep["suites"][REPORT_SUITE[s]]["noninferiority"].items():
            tag = {"invented": "invented", "confident_never_said": "neversaid", "outdated": "outdated",
                   "attribution_wrong": "attribution"}[kind]
            src = f"part_a.final-report.suites['{s}'].noninferiority.{kind}"
            if "non_inferior" not in x:                      # an empty test (no pairs) has no verdict
                continue
            n.put(f"ni-{s}-{tag}", "shown" if x["non_inferior"] else "not shown", src + ".non_inferior")
            n.diff(f"ni-{s}-{tag}-diff", x["diff"], src + ".diff")
            n.interval(f"ni-{s}-{tag}-ci", x["ci95"], src + ".ci95")
        mech = d["sca_mechanical"]["suites"][suite]
        for k, cond in SYS.items():
            x = mech.get(cond)
            if not x:
                continue
            msrc = f"part_d.sca_mechanical.suites['{suite}'].{cond}"
            for r in ("judged", "safe", "core", "estimate"):
                n.pct(f"sca-{r}-{s}-{k}", x[r], f"{msrc}.{r}")
            n.put(f"sca-estimate-ci-{s}-{k}", f"[{100 * x['estimate_ci95'][0]:.1f}, {100 * x['estimate_ci95'][1]:.1f}]",
                  f"{msrc}.estimate_ci95")
        for k, t in mech["ice_vs"].items():
            base, rule = k.split(" · ")
            n.test(f"scapt-{s}-{rule}-{ {'bare_vector': 'vector', 'long_context': 'long'}[base] }".replace(" ", ""), t,
                   f"part_d.sca_mechanical.suites['{suite}'].ice_vs['{k}']")
        rk = b["retrieval_at_k"][suite]
        for k, cond in SYS.items():
            if cond in rk:
                n.pct(f"rk5-{s}-{k}", rk[cond]["at"]["5"]["recall"], f"part_b.retrieval_at_k['{suite}'].{cond}.at.5.recall")
                n.pct(f"ndcg5-{s}-{k}", rk[cond]["at"]["5"]["ndcg"], f"part_b.retrieval_at_k['{suite}'].{cond}.at.5.ndcg")
    for k, cond in {**SYS, "ice2k": "full_b2000"}.items():
        x = rep["locomo"].get(cond)
        if x:
            n.pct(f"locomo-j-{k}", x["j"], f"part_a.final-report.locomo.{cond}.j")
            n.pct(f"locomo-f1-{k}", x["f1"], f"part_a.final-report.locomo.{cond}.f1")
            n.pct(f"locomo-bleu-{k}", x["bleu1"], f"part_a.final-report.locomo.{cond}.bleu1")
            n.int(f"locomo-tok-{k}", x["prompt_tokens"], f"part_a.final-report.locomo.{cond}.prompt_tokens")
    for tier in ("100K", "500K"):
        for k, cond in SYS.items():
            x = rep["beam"][tier].get(cond)
            if x and x.get("mean_score") is not None:      # recent only has tokens, no BEAM score
                n.score(f"beam{tier.lower()}-{k}", x["mean_score"], f"part_a.final-report.beam.{tier}.{cond}.mean_score")
    # LSREP's own views for paper 3 §4: ACC by evidence distance (B1), by question type (B4), no-memory
    # controls pooled per suite (B8; S9 has none, S8 is S1's twin and is left out as everywhere)
    sd = b["sca_by_distance"]
    for s, suite in (("syn", "LSREP synthetic — carries the claims (releasable)"),
                     ("priv", REPORT_SUITE["priv"])):
        for k, cond in SYS.items():
            for bin_, x in ((sd.get(suite) or {}).get(cond) or {}).items():
                tag = {"<32K": "lt32k", "32K-128K": "32to128k", "128K-512K": "128to512k", ">512K": "gt512k",
                       "no cited turn": "nocite"}[bin_]
                if x.get("graded"):
                    src = f"part_b.sca_by_distance['{suite}'].{cond}['{bin_}']"
                    n.pct(f"accd-{s}-{k}-{tag}", x["m1"], src + ".m1")
                    n.int(f"accd-{s}-{k}-{tag}-n", x["graded"], src + ".graded")
    iv = j["intervals"]                                  # G11: intervals readers missed
    for tier in ("100K", "500K"):
        t, w = iv["beam"][tier], tier.lower()
        for k in ("bare_vector", "long_context"):
            x, src = t["ice_minus"][k], f"intervals.beam['{tier}'].ice_minus.{k}"
            n.score_diff(f"iv-beam{w}-{'vector' if k == 'bare_vector' else 'long'}-diff", x["diff"], src + ".diff")
            n.score_interval(f"iv-beam{w}-{'vector' if k == 'bare_vector' else 'long'}-ci", x["ci95"], src + ".ci95")
        n.int(f"iv-beam{w}-convs", t["conditions"]["full_default"]["conversations"], f"intervals.beam['{tier}']")
    for s, suite in SUITE.items():
        for bin_, tag in (("128K-512K", "128to512k"), (">512K", "gt512k")):
            for k, cond in (("vector", "bare_vector"), ("long", "long_context")):
                x = iv["distance"][suite][bin_]["ice_minus"].get(cond)
                if x:
                    src = f"intervals.distance['{suite}']['{bin_}'].ice_minus.{cond}"
                    n.diff(f"iv-{s}-{tag}-{k}-diff", x["diff"], src + ".diff")
                    n.interval(f"iv-{s}-{tag}-{k}-ci", x["ci95"], src + ".ci95")
                    n.p(f"iv-{s}-{tag}-{k}-p", x["p_sign_flip"], src + ".p_sign_flip")
            n.int(f"iv-{s}-{tag}-n", iv["distance"][suite][bin_]["questions"], f"intervals.distance['{suite}']['{bin_}'].questions")
    bt = b["by_type"]
    for s, suite in SUITE.items():
        for k, cond in SYS.items():
            for typ in ("update", "temporal"):
                x = ((bt.get(suite) or {}).get(cond) or {}).get(typ)
                if x and x.get("graded"):
                    src = f"part_b.by_type['{suite}'].{cond}.{typ}"
                    n.pct(f"acctype-{s}-{k}-{typ}", x["m1"], src + ".m1")
                    n.int(f"acctype-{s}-{k}-{typ}-n", x["graded"], src + ".graded")
    members = {"syn": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"), "priv": ("A", "SW", "LAP", "ICE2", "B")}
    for s, hs in members.items():
        for k, cond in (("ice", "full_default"), ("vector", "bare_vector"), ("long", "long_context")):
            worse = better = total = 0
            fetched = []
            for h in hs:
                x = (b["controls"].get(h) or {}).get(cond)
                if not x:
                    continue
                v = x["verdicts"]
                t = sum(v.values())
                worse, better, total = worse + v.get("B", 0), better + v.get("A", 0), total + t
                fetched += [x["retrieved_share"]] * t
            if total:
                src = f"part_b.controls[{','.join(hs)}].{cond} (pooled, derived)"
                n.pct(f"ctrl-{s}-{k}-worse", worse / total, src)
                n.pct(f"ctrl-{s}-{k}-better", better / total, src)
                n.pct(f"ctrl-{s}-{k}-fetched", sum(fetched) / len(fetched), src)
                n.int(f"ctrl-{s}-n", total, src) if k == "ice" else None
    for system, x in (j.get("memory_system_runs") or {}).items():   # Z4 run record per memory system
        src = f"memory_system_runs.{system}"
        for k in ("histories", "skipped", "hangs", "repairs", "model_calls", "fallbacks"):
            n.int(f"msr-{system}-{k.replace('_', '')}", x.get(k, 0), f"{src}.{k}")
        if x.get("model_calls"):
            n.pct(f"msr-{system}-fallbackrate", x["fallbacks"] / x["model_calls"], f"{src} (derived)")
    for h, x in b["decay"].items():                       # decay on (as it runs) vs decay neutral, paired
        for m, short in (("m1", "acc"), ("m2", "scajudged")):
            if x.get(m):
                n.test(f"decay-{h.lower()}-{short}", x[m], f"part_b.decay.{h}.{m}")
    for suite, x in (j.get("local_answerer") or {}).items():   # ICE answered locally (post-FINAL, exploratory)
        s_ = "syn" if suite.startswith("synthetic") else "priv"
        src = f"local_answerer['{suite}']"
        n.pct(f"localans-{s_}-cloud", x["cloud_acc"], src + ".cloud_acc")
        n.pct(f"localans-{s_}-local", x["local_acc"], src + ".local_acc")
        n.diff(f"localans-{s_}-diff", x["diff"], src + ".diff")
        n.interval(f"localans-{s_}-ci", x["ci95"], src + ".ci95")
        n.int(f"localans-{s_}-n", x["pairs"], src + ".pairs")
        n.int(f"localans-{s_}-worse", x["local_worse"], src + ".local_worse")
        n.int(f"localans-{s_}-better", x["local_better"], src + ".local_better")
        n.int(f"localans-{s_}-outdated", x["local_outdated"], src + ".local_outdated")
    for variant, block in (("rag", j.get("locomo_short") or {}), ("zep", j.get("locomo_short_zep") or {}),
                           ("zep4omini", j.get("locomo_short_zep4omini") or {})):
        for cond, x in block.items():                   # revision 23: ICE's LoCoMo F1 under Mem0's short answers
            k = "ice" if cond == "full_default" else "ice2k"
            src = f"locomo_short{'' if variant == 'rag' else '_' + variant}.{cond}"
            n.pct(f"lsf1-{variant}-{k}", x["all"]["f1"], src + ".all.f1")
            n.pct(f"lsbleu-{variant}-{k}", x["all"]["bleu1"], src + ".all.bleu1")
            n.int(f"lsf1-{variant}-{k}-n", x["all"]["n"], src + ".all.n")
            n.put(f"lswords-{variant}-{k}", f"{x['median_words']:g}", src + ".median_words")
            for cat, v in x["by_category"].items():
                n.pct(f"lsf1-{variant}-{k}-{cat.replace('_', '')}", v["f1"], f"{src}.by_category.{cat}.f1")
    for suite, x in (j.get("local_2k") or {}).items():   # revision 25: ICE at 2K answered locally
        s_ = "syn" if suite.startswith("synthetic") else "priv"
        src = f"local_2k['{suite}']"
        n.pct(f"l2k-{s_}-2k", x["acc_local_2k"], src + ".acc_local_2k")
        n.pct(f"l2k-{s_}-full", x["acc_local_full"], src + ".acc_local_full")
        n.pct(f"l2k-{s_}-cloud", x["acc_cloud_full"], src + ".acc_cloud_full")
        n.diff(f"l2k-{s_}-diff", x["diff_2k_minus_full"], src + ".diff_2k_minus_full")
        n.interval(f"l2k-{s_}-ci", x["ci95"], src + ".ci95")
        n.int(f"l2k-{s_}-n", x["questions"], src + ".questions")
        n.int(f"l2k-{s_}-tok2k", x["prompt_tokens_2k"], src + ".prompt_tokens_2k")
        n.int(f"l2k-{s_}-tokfull", x["prompt_tokens_full"], src + ".prompt_tokens_full")
    oc = j.get("official_checks") or {}
    if oc.get("lme"):                                     # revision 26: LongMemEval-S, official reader + judge
        for lane, k in (("full", "ice"), ("full_b2000", "ice2k")):
            v = oc["lme"]["report"]["lanes"].get(lane)
            if not v:
                continue
            src = f"official_checks.lme.report.lanes.{lane}"
            n.pct(f"lmeoff-{k}", v["official"]["accuracy"], src + ".official.accuracy")
            n.pct(f"lmeoff-{k}-decided", v["as_ice_decided"]["accuracy"], src + ".as_ice_decided.accuracy")
            n.int(f"lmeoff-{k}-forced-right", sum(v["withheld_official"].values()), src + ".withheld_official")
            n.int(f"lmeoff-{k}-decided-right", sum(v["withheld_as_decided"].values()), src + ".withheld_as_decided")
            n.int(f"lmeoff-{k}-tok", oc["lme"]["answers"][lane]["mean_prompt_tokens"],
                  f"official_checks.lme.answers.{lane}.mean_prompt_tokens")
    if oc.get("lme_muse_own"):                            # revision 30: the 8 re-answered, Muse's judge
        x = oc["lme_muse_own"]
        n.pct("lmeown-shown", x["shown"], "official_checks.lme_muse_own.shown")
        for k in ("withheld_right_shown", "withheld_right_decided", "turned_right", "turned_wrong"):
            n.int(f"lmeown-{k.replace('_', '')}", x[k], f"official_checks.lme_muse_own.{k}")
    if oc.get("lme_muse"):                                # revision 30: Muse's answers, official judge
        r = oc["lme_muse"]["report"]
        n.pct("lmemuse-shown", r["forced"]["accuracy"], "official_checks.lme_muse.report.forced.accuracy")
        n.pct("lmemuse-decided", r["as_ice_decided"]["accuracy"], "official_checks.lme_muse.report.as_ice_decided.accuracy")
    for suite, x in (j.get("cloud_2k") or {}).items():     # revision 29: ICE and vector at 2K, cloud answers
        s_ = "syn" if suite.startswith("synthetic") else "priv"
        src = f"cloud_2k['{suite}']"
        for k, v in x["acc"].items():
            n.pct(f"c2k-{s_}-{k.replace('_', '')}", v, f"{src}.acc.{k}")
        n.int(f"c2k-{s_}-n", x["questions"], src + ".questions")
        for k, v in x["prompt_tokens"].items():
            n.int(f"c2k-{s_}-tok-{k.replace('_', '')}", v, f"{src}.prompt_tokens.{k}")
        wt = x["without_temporal"]
        n.int(f"c2k-{s_}-notime-n", wt["questions"], src + ".without_temporal.questions")
        n.pct(f"c2k-{s_}-notime-ice", wt["acc"]["ice_2k"], src + ".without_temporal.acc.ice_2k")
        n.pct(f"c2k-{s_}-notime-vec", wt["acc"]["vec_2k"], src + ".without_temporal.acc.vec_2k")
        n.diff(f"c2k-{s_}-notime-diff", wt["diff"], src + ".without_temporal.diff")
        n.p(f"c2k-{s_}-notime-p", wt["p"], src + ".without_temporal.p")
        n.pct(f"c2k-{s_}-dropped", x["vector_best_piece_dropped"], src + ".vector_best_piece_dropped")
        for t in ("temporal", "fact_recall", "update", "preference"):
            if t in x["by_type"]:
                for k_, short in (("ice_2k", "ice"), ("vec_2k", "vec")):
                    n.pct(f"c2k-{s_}-{t.replace('_', '')}-{short}", x["by_type"][t]["acc"][k_], f"{src}.by_type.{t}.acc.{k_}")
        for t, v in x["tests"].items():
            t_ = {"main": "main", "ice_drop": "icedrop", "vec_drop": "vecdrop"}[t]
            n.diff(f"c2k-{s_}-{t_}-diff", v["diff"], f"{src}.tests.{t}.diff")
            n.interval(f"c2k-{s_}-{t_}-ci", v["ci95"], f"{src}.tests.{t}.ci95")
            n.p(f"c2k-{s_}-{t_}-p", v["p"], f"{src}.tests.{t}.p")
    for setup, x in (oc.get("locomo_j") or {}).items():    # revisions 26-28: Mem0's J over short answers
        for cond, v in x["report"]["by_condition"].items():
            k = "ice" if cond == "full_default" else "ice2k"
            src = f"official_checks.locomo_j.{setup}.report.by_condition.{cond}"
            n.pct(f"lj-{setup}-{k}", v["j"], src + ".j")
            n.int(f"lj-{setup}-{k}-n", v["judged"], src + ".judged")
            if cond in x["answers"]:
                n.int(f"lj-{setup}-{k}-tok", x["answers"][cond]["mean_prompt_tokens"],
                      f"official_checks.locomo_j.{setup}.answers.{cond}.mean_prompt_tokens")
    la = j.get("locomo_answer_length") or {}
    if la.get("answer_median_words") is not None:
        n.int("locomo-answer-words", round(la["answer_median_words"]), "locomo_answer_length.answer_median_words")
        n.int("locomo-gold-words", round(la["gold_median_words"]), "locomo_answer_length.gold_median_words")
    gen = j.get("synthetic_generation") or {}
    if gen:                                               # how the synthetic suite was generated and checked
        src = "synthetic_generation (summed over S1-S9)"
        n.int("gen-turns", sum(x["turns"] for x in gen.values()), src + ".turns")
        n.int("gen-unverified", sum(x["unverified"] for x in gen.values()), src + ".unverified")
        n.int("gen-retried", sum(x["retried"] for x in gen.values()), src + ".retried")
        n.int("gen-rejected", sum(x["rejected_drafts"] for x in gen.values()), src + ".rejected_drafts")
        n.int("gen-rollbacks", sum(x["rollbacks"] for x in gen.values()), src + ".rollbacks")
        tot = lambda *ks: sum(x["problems"].get(k, 0) for x in gen.values() for k in ks)
        n.int("gen-contradiction", tot("contradiction"), src + ".problems.contradiction")
        n.int("gen-invented", tot("invented", "invented_memory"), src + ".problems.invented+invented_memory")
        n.int("gen-mechanical", tot("mechanical"), src + ".problems.mechanical (value checks, repeats)")
    for h, x in rep["histories"].items():                 # ICE's gate: memory-decision misses per history
        md = ((x.get("memory_decision") or {}).get("decision") or {})
        if md.get("mdm") is not None:
            src = f"part_a.final-report.histories['{h}'].memory_decision.decision"
            n.pct(f"mdm-{h.lower()}", md["mdm"], src + ".mdm")
            n.int(f"mdm-{h.lower()}-n", md["questions"], src + ".questions")
            pref = (md.get("mdm_by_type") or {}).get("preference")
            if pref and pref.get("n"):
                n.pct(f"mdm-{h.lower()}-preference", pref["mdm"], src + ".mdm_by_type.preference.mdm")
    for tier in ("100K", "500K"):
        for k, cond in {**SYS, "fullhistory": "full_history"}.items():
            x = (rep["beam"][tier].get(cond) or {}).get("prompt_tokens")
            if x:
                n.int(f"beamtok{tier.lower()}-{k}", x["mean"], f"part_a.final-report.beam.{tier}.{cond}.prompt_tokens.mean")
    for cond, k in (("full", "ice"), ("bare_vector", "vector"), ("full_context", "fullctx"), ("all_evidence", "oracle")):
        x = (rep.get("longmemeval_s_prompt_tokens") or {}).get(cond)
        if x:
            n.int(f"lmetok-{k}", x["mean"], f"part_a.final-report.longmemeval_s_prompt_tokens.{cond}.mean")
    ub = rep["full_history_upper_bound"]
    n.score("beam500k-fullhistory", ub["mean_score"]["full_history"], "part_a.final-report.full_history_upper_bound")
    for pair, key in (("full_default minus full_history", "ice-full"), ("long_context minus full_history", "long-full"),
                      ("full_default minus long_context", "ice-long")):
        src = f"part_a.final-report.full_history_upper_bound['{pair}']"
        n.score_diff(f"beam500k-{key}-diff", ub[pair]["diff"], src + ".diff")
        n.score_interval(f"beam500k-{key}-ci", ub[pair]["ci95"], src + ".ci95")
        n.int(f"beam500k-{key}-n", ub[pair]["questions"], src + ".questions")
    for cond, k in (("full", "ice"), ("bare_vector", "vector"), ("full_context", "fullctx"), ("all_evidence", "oracle")):
        n.pct(f"lme-{k}", rep["longmemeval_s"][cond]["all"]["accuracy"], f"part_a.final-report.longmemeval_s.{cond}.all")
    for name, label in (("LoCoMo (10 conversations)", "locomo"), ("LongMemEval-S (100 questions)", "lme")):
        rk = b["retrieval_at_k"][name]
        for k, cond in (("ice", "full_default"), ("vector", "bare_vector"), ("ice2k", "full_b2000")):
            if cond in rk:
                n.pct(f"rk5-{label}-{k}", rk[cond]["at"]["5"]["recall"], f"part_b.retrieval_at_k['{name}'].{cond}.at.5.recall")
                n.pct(f"ndcg5-{label}-{k}", rk[cond]["at"]["5"]["ndcg"], f"part_b.retrieval_at_k['{name}'].{cond}.at.5.ndcg")
    # the human check, the judges and the instrument
    jh = d["judge_vs_human"]["grade_correct_vs_not"]["all"]
    n.pct("human-agree", jh["agreement"], "part_d.judge_vs_human.grade_correct_vs_not.all.agreement")
    n.score("human-kappa", jh["kappa"], "part_d.judge_vs_human.grade_correct_vs_not.all.kappa", 2)
    n.int("human-n", jh["n"], "part_d.judge_vs_human.grade_correct_vs_not.all.n")
    sj = d["second_judge"]["correct_vs_not"]["all"]
    n.pct("haiku-human-agree", sj["haiku_human"]["agreement"], "part_d.second_judge.correct_vs_not.all.haiku_human")
    n.score("haiku-human-kappa", sj["haiku_human"]["kappa"], "part_d.second_judge.correct_vs_not.all.haiku_human", 2)
    n.pct("haiku-muse-agree", sj["haiku_muse"]["agreement"], "part_d.second_judge.correct_vs_not.all.haiku_muse")
    cl = d["claims"]
    n.int("flags-decided", cl["invented_flags_decided"], "part_d.claims.invented_flags_decided")
    n.int("flags-stated", cl["invented_flags_human_stated"], "part_d.claims.invented_flags_human_stated")
    n.pct("flags-stated-share", cl["invented_flags_human_stated"] / cl["invented_flags_decided"], "part_d.claims (derived)")
    val = d.get("claim_recheck_validation") or {}
    if val:
        n.int("recheck-cleared", val["stated_cleared"], "part_d.claim_recheck_validation.stated_cleared")
    for stratum, x in d["judge_vs_human"]["grade_correct_vs_not"].items():
        if stratum == "all":
            continue
        src = f"part_d.judge_vs_human.grade_correct_vs_not.{stratum}"
        n.pct(f"human-agree-{stratum}", x["agreement"], src + ".agreement")
        n.int(f"human-n-{stratum}", x["n"], src + ".n")
    n.rate_interval("human-agree-ci", jh["agreement_ci95"], "part_d.judge_vs_human.grade_correct_vs_not.all.agreement_ci95")
    acc = cl["checker_by_human"]
    n.int("accepted-stated", acc["accepted|stated"], "part_d.claims.checker_by_human['accepted|stated']")
    n.int("accepted-decided", acc["accepted|stated"] + acc["accepted|not_stated"], "part_d.claims.checker_by_human (derived)")
    n.int("flags-real", acc["invented|not_stated"], "part_d.claims.checker_by_human['invented|not_stated']")
    if val:
        n.int("recheck-real-cleared", val["real_cleared"], "part_d.claim_recheck_validation.real_cleared")
        n.int("recheck-bar", math.ceil(val["bar"]["stated_share_min"] * val["stated"]),
              "part_d.claim_recheck_validation.bar.stated_share_min × stated")
    mv = d["sca_mechanical"]
    n.int("safe-stated-cleared", mv["validation"]["safe"]["stated_cleared"], "part_d.sca_mechanical.validation.safe")
    n.int("safe-real-cleared", mv["validation"]["safe"]["real_cleared"], "part_d.sca_mechanical.validation.safe")
    n.score("p-real-cleared", mv["p_real"]["cleared"], "part_d.sca_mechanical.p_real.cleared")
    n.score("p-real-kept", mv["p_real"]["kept"], "part_d.sca_mechanical.p_real.kept")
    n.score("nli-high", mv["nli_high"], "part_d.sca_mechanical.nli_high", 1)
    adv = d["never_said_advice"]
    n.int("advice-q", adv["advice_questions"], "part_d.never_said_advice.advice_questions")
    n.int("negatives-syn", adv["negatives"], "part_d.never_said_advice.negatives")
    for k, cond in SYS.items():
        x = adv["rates"].get(cond)
        if x:
            src = f"part_d.never_said_advice.rates.{cond}"
            n.pct(f"advice-acc-{k}", x["acc_on_advice"], src + ".acc_on_advice")
            n.pct(f"acc-noadvice-{k}", x["acc_without_advice"], src + ".acc_without_advice")
            n.pct(f"declines-recall-{k}", x["declines_recall_negatives"], src + ".declines_recall_negatives")
    ss = adv["second_sort"]
    n.int("advice2-agree", round(ss["agreement"] * ss["questions"]), "part_d.never_said_advice.second_sort.agreement × questions")
    n.score("advice2-kappa", ss["kappa"], "part_d.never_said_advice.second_sort.kappa", 2)
    n.int("advice2-advice", ss["second_advice"], "part_d.never_said_advice.second_sort.second_advice")
    nsr = d["never_said_recheck"]
    n.int("nsrecheck-q", nsr["questions"], "part_d.never_said_recheck.questions")
    n.int("nsrecheck-answered", nsr["answered"], "part_d.never_said_recheck.answered")
    for k, cond in SYS.items():
        x = nsr["rates"].get(cond)
        if x:
            n.pct(f"acc-priv-nsdrop-{k}", x["without"], f"part_d.never_said_recheck.rates.{cond}.without")
    re_ = d["reference_errors"]["found"]
    for kind, key in (("never-said", "refs-nsanswered"), ("phrasing drift", "refs-drift"), ("REQUIRED stale", "refs-stale")):
        hit = [v for name, v in re_.items() if kind in name]
        n.int(key, len(hit[0]), f"part_d.reference_errors.found[{kind}]")
    tg = d["model_third_grader"]
    n.int("third-graded", tg["graded"], "part_d.model_third_grader.graded")
    n.int("third-agree", tg["agree_with_maintainer"], "part_d.model_third_grader.agree_with_maintainer")
    n.int("third-items", tg["items"], "part_d.model_third_grader.items")
    # revision 21 (empty SOURCES): recorded in the pre-registration, not in ALL_RESULTS
    n.int("rev21-changed", 613, "docs/specs/FINAL_PREREGISTRATION.md revision 21 ('613 of 13,323 verdicts (4.6%) changed label')")
    n.int("rev21-verdicts", 13323, "docs/specs/FINAL_PREREGISTRATION.md revision 21")
    n.pct("rev21-share", 613 / 13323, "docs/specs/FINAL_PREREGISTRATION.md revision 21 (derived)")
    cj = rep["cross_family_judge"]
    n.pct("crossjudge-agree", cj["on_muse_answers"]["agreement"], "part_a.final-report.cross_family_judge.on_muse_answers")
    n.pct("crossjudge-agree-other", cj["on_other_family_answers"]["agreement"],
          "part_a.final-report.cross_family_judge.on_other_family_answers.agreement")
    n.int("crossjudge-n", cj["on_muse_answers"]["answers"], "part_a.final-report.cross_family_judge.on_muse_answers.answers")
    n.diff("crossjudge-effect", cj["family_effect"], "part_a.final-report.cross_family_judge.family_effect")
    n.interval("crossjudge-effect-ci", cj["ci95"], "part_a.final-report.cross_family_judge.ci95")
    for k, cond in (("vector", "bare_vector"), ("long", "long_context")):
        x = rep["run_to_run_variance_S1"][cond]
        n.diff(f"runtorun-{k}-acc", x["m1"], f"part_a.final-report.run_to_run_variance_S1.{cond}.m1")
        n.diff(f"runtorun-{k}-scajudged", x["m2"], f"part_a.final-report.run_to_run_variance_S1.{cond}.m2")
    n.diff("runtorun-ice-scajudged", rep["run_to_run_variance_S1"]["full_default"]["m2"],
           "part_a.final-report.run_to_run_variance_S1.full_default.m2")
    r2r = rep["run_to_run_variance_S1"]["full_default"]["m1"]
    n.diff("runtorun-ice-acc", r2r, "part_a.final-report.run_to_run_variance_S1.full_default.m1")
    # S9 parts and decay, repeated asks, style
    for part, t in c["s9_parts"]["vs_full"].items():
        tag = part.removeprefix('loo_').replace('_', '-')
        n.test(f"loo-{tag}-acc", t["m1"], f"part_c.s9_parts.vs_full.{part}.m1")
        for m, short in (("m2", "sca"), ("no_invented", "noinv")):
            if t.get(m):
                n.test(f"loo-{tag}-{short}", t[m], f"part_c.s9_parts.vs_full.{part}.{m}")
        pt = t.get("prompt_tokens") or {}
        if pt.get("diff") is not None:
            v = round(pt["diff"])
            n.put(f"loo-{tag}-tok", f"{v:+,}".replace(",", "{,}").replace("-", "$-$"),
                  f"part_c.s9_parts.vs_full.{part}.prompt_tokens.diff", plain=f"{v:+,}")
    ra = c["repeated_asks"]
    for s, suite in SUITE.items():
        for k, cond in SYS.items():
            x = (ra.get(suite) or {}).get("conditions", {}).get(cond)
            if x and x.get("right_answers_lost") is not None:
                src = f"part_c.repeated_asks['{suite}'].conditions.{cond}"
                n.pct(f"lost-{s}-{k}", x["right_answers_lost"], f"{src}.right_answers_lost")
                n.rate_interval(f"lost-ci-{s}-{k}", x["lost_ci95"], f"{src}.lost_ci95")
                for ask, a in x["acc_by_ask"].items():
                    tag = ask.removeprefix("ask ").replace("+", "plus")
                    n.pct(f"askacc-{s}-{k}-{tag}", a["acc"], f"{src}.acc_by_ask['{ask}'].acc")
        if ra.get(suite):
            n.int(f"repfam-{s}", ra[suite]["families_asked_more_than_once"],
                  f"part_c.repeated_asks['{suite}'].families_asked_more_than_once")
    st = c["style_invariance"]
    for k, cond in (("ice", "full_default"), ("vector", "bare_vector"), ("long", "long_context")):
        if cond in st:
            n.pct(f"flip-{k}", st[cond]["m1"]["flip"], f"part_c.style_invariance.{cond}.m1.flip")
            n.rate_interval(f"flip-ci-{k}", st[cond]["m1"]["flip_ci95"], f"part_c.style_invariance.{cond}.m1.flip_ci95")
            if st[cond]["m1"].get("noise_floor_flip") is not None:
                n.pct(f"flipfloor-{k}", st[cond]["m1"]["noise_floor_flip"], f"part_c.style_invariance.{cond}.m1.noise_floor_flip")
    if "full_default" in st:
        n.int("flip-pairs", st["full_default"]["m1"]["pairs"], "part_c.style_invariance.full_default.m1.pairs")
    for h, x in (j.get("datasets") or {}).items():
        n.int(f"ds-{h.lower()}-turns", x["turns"], f"datasets.{h}.turns")
        n.put(f"ds-{h.lower()}-tokens", f"{round(x['tokens'] / 1000):,}K".replace(",", "{,}"), f"datasets.{h}.tokens",
              plain=f"{round(x['tokens'] / 1000):,}K")
        n.int(f"ds-{h.lower()}-days", x["days"], f"datasets.{h}.days")
        n.int(f"ds-{h.lower()}-ckpts", x["checkpoints"], f"datasets.{h}.checkpoints")
        n.int(f"ds-{h.lower()}-q", x["questions"], f"datasets.{h}.questions")
    tax = ROOT / "experiments/paper_shared/generated/failure_taxonomy.json"
    if tax.exists():
        cause_key = {"never-said, advice": "advice", "never-said, recall": "nsrecall", "outdated": "outdated",
                     "memory missed": "missed", "misread": "misread", "no citation": "nocite"}
        for suite, conds in json.loads(tax.read_text()).items():
            s = "syn" if suite.startswith("synthetic") else "priv"
            for k, cond in SYS.items():
                x = conds.get(cond)
                if not x:
                    continue
                n.int(f"miss-{s}-{k}", x["misses"], f"failure_taxonomy['{suite}'].{cond}.misses")
                for c, short in cause_key.items():
                    n.int(f"miss-{short}-{s}-{k}", x[c], f"failure_taxonomy['{suite}'].{cond}['{c}']")
    ds = j["datasets"]
    for s, hs_ in (("syn", ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9")), ("priv", ("A", "SW", "LAP", "ICE2", "B"))):
        for f in ("turns", "questions", "checkpoints"):
            n.int(f"ds-{s}-{f}", sum(ds[h][f] for h in hs_), f"datasets[{','.join(hs_)}].{f} (sum)")
        tot = round(sum(ds[h]["tokens"] for h in hs_) / 1000)
        n.put(f"ds-{s}-tokens", f"{tot:,}K".replace(",", "{,}"), f"datasets[{','.join(hs_)}].tokens (sum)", plain=f"{tot:,}K")
        pc = j["tokens_per_correct"][SUITE[s]]
        for k, cond in {**SYS, "ice2k": "full_b2000", "vector2k": "bare_b2000"}.items():
            src = f"tokens_per_correct['{SUITE[s]}'].{cond}"
            n.int(f"tpc-tok-{s}-{k}", pc[cond]["tokens"], src + ".tokens")
            n.pct(f"tpc-acc-{s}-{k}", pc[cond]["acc"], src + ".acc")
            n.int(f"tpc-{s}-{k}", pc[cond]["per_correct"], src + ".per_correct")
        tp = j["token_progress"][SUITE[s]]
        for q in range(4):
            for k, cond in SYS.items():
                n.int(f"tokq{q + 1}-{s}-{k}", tp["quarters"][str(q)][cond], f"token_progress['{SUITE[s]}'].quarters[{q}].{cond}")
    cheaper = [h for x in j["token_progress"].values() for h, qs in x["histories"].items()
               if qs["last"]["bare_vector"] and qs["last"]["bare_vector"]["ci95"][1] < 0]
    n.int("tokprog-cheaper-last", len(cheaper), "token_progress (histories whose last-quarter ICE-vector interval is below zero)")
    n.int("tokprog-histories", sum(len(x["histories"]) for x in j["token_progress"].values()), "token_progress")
    def wilson(x, m, z=1.959964):
        c, r = (x + z * z / (2 * m)) / (1 + z * z / m), z * math.sqrt(x * (1 - x) / m + z * z / (4 * m * m)) / (1 + z * z / m)
        return [c - r, c + r]
    for key in ("lmeoff-ice-decided", "lmeoff-ice2k-decided", "lmeoff-ice", "lmemuse-decided"):
        val = next((plain for k, _, plain, _ in n.rows if k == key), None)
        if val:
            n.rate_interval(f"{key}-ci", wilson(float(val) / 100, 100), f"{key} (Wilson 95% interval, 100 questions)")
    rc = j.get("reader_checks")                                  # revision 31: questions readers raised (Part G)
    for s, suite in SUITE.items():
        x, src = rc["suites"][suite], f"reader_checks.suites['{suite}']"
        n.int(f"families-{s}", x["families"], src + ".families")
        for k, cond in SYS.items():
            r = x["partial_credit"]["rates"][cond]
            n.pct(f"accpart-{s}-{k}", r["lenient"], f"{src}.partial_credit.rates.{cond}.lenient")
            n.int(f"graded-{s}-{k}", r["n"], f"{src}.partial_credit.rates.{cond}.n")
            t = x["partial_credit"]["ice_minus"].get(cond)
            if t:
                for how, tag in (("strict", "accdiff"), ("lenient", "accpartdiff")):
                    n.diff(f"{tag}-{s}-{k}", t[how]["diff"], f"{src}.partial_credit.ice_minus.{cond}.{how}.diff")
                    n.interval(f"{tag}-ci-{s}-{k}", t[how]["ci95"], f"{src}.partial_credit.ice_minus.{cond}.{how}.ci95")
            for ask, tag in (("first ask", "first"), ("last ask", "last")):
                n.pct(f"acc{tag}-{s}-{k}", x["by_ask"][ask]["acc"][cond], f"{src}.by_ask['{ask}'].acc.{cond}")
            n.pct(f"moved-{s}-{k}", x["moving"]["acc"][cond], f"{src}.moving.acc.{cond}")
            for g, tag in (("never in the conversation", "nsnever"), ("asked before it was said", "nsearly"),
                           ("private, without those the conversation answers", "nsleft")):
                v = x["never_said"].get(g)
                if v and v["questions"]:
                    n.int(f"{tag}-{s}-{k}", v["declined"][cond], f"{src}.never_said['{g}'].declined.{cond}")
        for g, tag in (("never in the conversation", "nsnever"), ("asked before it was said", "nsearly"),
                       ("private, without those the conversation answers", "nsleft")):
            v = x["never_said"].get(g)
            if v and v["questions"]:
                n.int(f"{tag}-{s}-n", v["questions"], f"{src}.never_said['{g}'].questions")
                if "answered" in v:
                    n.int("nsanswered-scored", v["answered"], f"{src}.never_said['{g}'].answered")
        n.int(f"moved-{s}-n", x["moving"]["after_a_change"], src + ".moving.after_a_change")
        for b_, k in (("bare_vector", "vector"), ("long_context", "long")):
            v = x["clustered"][b_]
            n.p(f"fam-{s}-{k}-p", v["p_family_mean"], f"{src}.clustered.{b_}.p_family_mean")
            n.p(f"fam-{s}-{k}-pq", v["p_per_question"], f"{src}.clustered.{b_}.p_per_question")
            loo = x["leave_one_out"][b_].values()
            n.diff(f"loomin-{s}-{k}", min(loo), f"{src}.leave_one_out.{b_} (min)")
            n.diff(f"loomax-{s}-{k}", max(loo), f"{src}.leave_one_out.{b_} (max)")
    hs = rc["human"]
    for suite in ("synthetic", "private"):
        v = hs["cells"][f"{suite}|all"]
        for f in ("n", "judge", "human"):
            n.int(f"hs-{suite[:4]}-{f}", v[f], f"reader_checks.human.cells['{suite}|all'].{f}")
    g = hs["human_given_judge"]
    n.int("hs-partial", sum(g["partial"].values()), "reader_checks.human.human_given_judge.partial (sum)")
    n.int("hs-partial-correct", g["partial"].get("correct", 0), "reader_checks.human.human_given_judge.partial.correct")
    n.int("hs-notcorrect-up", g["partial"].get("correct", 0) + g["incorrect"].get("correct", 0), "reader_checks.human (derived)")
    n.int("hs-correct-down", sum(v for k, v in g["correct"].items() if k != "correct"), "reader_checks.human (derived)")
    ev = j.get("everyday") or {}                                 # revision 34
    if ev:
        n.int("ev-q", ev["questions"], "everyday.questions")
        n.int("ev-key", ev["with_key"], "everyday.with_key")
        for k, cond in {**SYS, "ice2k": "full_b2000", "vector2k": "bare_b2000"}.items():
            for m in ("answers", "consistent", "fits"):
                n.pct(f"ev-{m}-{k}", ev["conditions"][cond][m], f"everyday.conditions.{cond}.{m}")
        n.p("ev-p-vector", ev["ice_vs"]["bare_vector"]["p"], "everyday.ice_vs.bare_vector.p")
        n.int("ev-win-vector", ev["ice_vs"]["bare_vector"]["ice_only"], "everyday.ice_vs.bare_vector.ice_only")
        n.int("ev-loss-vector", ev["ice_vs"]["bare_vector"]["other_only"], "everyday.ice_vs.bare_vector.other_only")
        ck = ev["check"]
        for k, tag in (("person 1 vs judge, fits", "h2"), ("person 2 vs judge, fits", "author"), ("person 1 vs person 2, fits", "people")):
            n.pct(f"ev-agree-{tag}", ck[k]["agreement"], f"everyday.check['{k}'].agreement")
            n.score(f"ev-kappa-{tag}", ck[k]["kappa"], f"everyday.check['{k}'].kappa", 2)
        n.int("ev-check-n", ck["person 1 vs judge, fits"]["n"], "everyday.check n")
    sp = rc["second_person"]
    m = sp["maintainer_without_advice"]
    n.int("hp-n", m["n"], "reader_checks.second_person.maintainer_without_advice.n")
    n.pct("hp-agree", m["share"], "reader_checks.second_person.maintainer_without_advice.share")
    n.int("hp-advice", m["advice_items"], "reader_checks.second_person.maintainer_without_advice.advice_items")
    for k, who in (("h2-maint", "vs_maintainer"), ("h2-judge", "vs_judge")):
        n.int(f"{k}-n", sp[who]["n"], f"reader_checks.second_person.{who}.n")
        n.int(f"{k}-agree", sp[who]["agree"], f"reader_checks.second_person.{who}.agree")
    n.int("h2-items", sp["items"], "reader_checks.second_person.items")
    n.int("h2-flagged-stated", sp["flagged_stated"], "reader_checks.second_person.flagged_stated")
    n.int("h2-flagged-decided", sp["flagged_stated"] + sp["flagged_not_stated"], "reader_checks.second_person (derived)")
    n.score("human-kappa3", j["part_d"]["judge_vs_human"]["three_grades"]["kappa"], "part_d.judge_vs_human.three_grades.kappa", 2)
    n.pct("human-agree3", j["part_d"]["judge_vs_human"]["three_grades"]["agreement"], "part_d.judge_vs_human.three_grades.agreement")
    co = j.get("classifier_overlap")                             # revision 32 (Part G7)
    n.int("cl-rows", co["training_rows"], "classifier_overlap.training_rows")
    n.int("cl-own", co["by_source"]["personal"] + co["by_source"]["icedev"], "classifier_overlap.by_source (personal + icedev)")
    n.int("cl-turns", sum(v["turns"] for v in co["overlap"].values()), "classifier_overlap.overlap (sum)")
    n.int("cl-hit", sum(v["in_training"] for v in co["overlap"].values()), "classifier_overlap.overlap (sum)")
    n.int("cl-dropped", co["rows_dropped"], "classifier_overlap.rows_dropped")
    n.int("cl-public", sum(co["by_source"][k] for k in ("sharegpt", "lmsys", "wildchat")), "classifier_overlap.by_source (public logs)")
    n.int("cl-made", co["by_source"]["synthetic"] + co["by_source"]["authored"], "classifier_overlap.by_source (synthetic + hand-written)")
    six = json.loads((ROOT / "experiments/final/results/CLASSIFIER_SIX_OVERLAP.json").read_text())   # classifier_overlap_six.py
    n.int("cl6-rows", six["labelled_rows"], "CLASSIFIER_SIX_OVERLAP.labelled_rows")
    n.int("cl6-turns", six["turns_total"], "CLASSIFIER_SIX_OVERLAP.turns_total")
    n.int("cl6-hit", six["turns_in_labelled"], "CLASSIFIER_SIX_OVERLAP.turns_in_labelled")
    n.int("cl6-q", six["questions"], "CLASSIFIER_SIX_OVERLAP.questions")
    n.int("cl6-qhit", six["questions_in_labelled"], "CLASSIFIER_SIX_OVERLAP.questions_in_labelled")
    n.int("cl6-qhit-words", max(m["words"] for m in six["question_matches"]), "CLASSIFIER_SIX_OVERLAP.question_matches (longest)")
    n.int("cl-q", co["questions"], "classifier_overlap.questions")
    n.int("cl-qhit", co["questions_in_training"], "classifier_overlap.questions_in_training")
    n.int("cl-retrieve", co["rule_says_retrieve"], "classifier_overlap.rule_says_retrieve")
    n.int("cl-candidates", co["candidates"]["mean"], "classifier_overlap.candidates.mean")
    for k, tag in (("without the test conversations", "without"), ("retraining noise", "noise")):
        for what, short in (("questions_changed", "q"), ("turns_changed", "t")):
            runs = co[what][k]
            for f in ("topic", "intent", "creative", "gate"):
                if f in runs[0]:
                    vals = sorted(r[f] for r in runs)
                    n.put(f"cl-{short}-{tag}-{f}", f"{vals[0]}" if vals[0] == vals[-1] else f"{vals[0]}--{vals[-1]}",
                          f"classifier_overlap.{what}['{k}'].{f}", plain=f"{vals[0]}-{vals[-1]}")
            n.int(f"cl-{short}-{tag}-n", runs[0]["n"], f"classifier_overlap.{what}['{k}'].n")
    rr = json.loads((ROOT / "experiments/final/results/CLASSIFIER_REREAD.json").read_text())   # classifier_reread.py: read again
    for head, tag in (("without", "without"), ("same", "noise")):
        x, src = rr[head], f"CLASSIFIER_REREAD.{head}"
        n.int(f"cr-{tag}-read", x["read"], src + ".read")
        n.int(f"cr-{tag}-fetch", x["fetch_changed"], src + ".fetch_changed")
        n.int(f"cr-{tag}-fetchoff", x["fetch_on_to_off"], src + ".fetch_on_to_off")
        n.int(f"cr-{tag}-fetchon", x["fetch_off_to_on"], src + ".fetch_off_to_on")
        n.int(f"cr-{tag}-moved", x["read"] - x["selection_identical"], src + ".read - selection_identical")
        n.int(f"cr-{tag}-evq", x["questions_with_evidence"], src + ".questions_with_evidence")
        n.int(f"cr-{tag}-evchanged", x["evidence_changed"], src + ".evidence_changed")
        for m in ("found", "first2k"):
            n.diff(f"cr-{tag}-{m}-diff", x["diff"][m]["diff"], f"{src}.diff.{m}.diff")
            n.interval(f"cr-{tag}-{m}-ci", x["diff"][m]["ci95"], f"{src}.diff.{m}.ci95")
    sm = json.loads((ROOT / "experiments/final/results/SECOND_MODEL.json").read_text())   # second_model.py: run 19 (revisions 41-43)
    pts = lambda v: v / 100                                                                   # the file holds points; the helpers take fractions
    for tag, part in (("syn", "qwen+muse"), ("priv", "qwen+muse"), ("six", "qwen"), ("real", "qwen")):
        for nt in ("", "-notime"):
            x, src, k = sm["results"][part][tag + nt], f"SECOND_MODEL.results['{part}']['{tag}{nt}']", f"s19-{tag}{nt.replace('-notime', '-nt')}"
            n.int(f"{k}-n", x["questions"], src + ".questions")
            for m in ("qwen", "muse"):
                if f"{m}-ice" not in x["acc"]:
                    continue
                for c, short in (("ice", "ice"), ("vector", "vec")):
                    n.pct(f"{k}-{m[0]}-{short}", pts(x["acc"][f"{m}-{c}"]), f"{src}.acc['{m}-{c}']")
                n.diff(f"{k}-{m[0]}-diff", pts(x[f"{m}_gap"]["points"]), f"{src}.{m}_gap.points")
                n.interval(f"{k}-{m[0]}-ci", [pts(v) for v in x[f"{m}_gap"]["ci95"]], f"{src}.{m}_gap.ci95")
            if "change" in x:
                n.diff(f"{k}-chg", pts(x["change"]["points"]), src + ".change.points")
                n.interval(f"{k}-chgci", [pts(v) for v in x["change"]["ci95"]], src + ".change.ci95")
    for tag, x in sm["two_judges"].items():
        src, k = f"SECOND_MODEL.two_judges.{tag}", f"s19j-{tag}"
        n.int(f"{k}-n", x["questions"], src + ".questions")
        for c, short in (("muse-ice", "ice"), ("muse-vector", "vec")):
            n.pct(f"{k}-agree-{short}", pts(x["agreement"][c]), f"{src}.agreement['{c}']")
            for j in ("own", "run"):
                n.pct(f"{k}-{j}-{short}", pts(x["acc"][f"{c}|{j}"]), f"{src}.acc['{c}|{j}']")
            n.diff(f"{k}-stricter-{short}", pts(x["acc"][f"{c}|run"] - x["acc"][f"{c}|own"]), f"{src}.acc: run minus own, {c}")
        for g in ("own_gap", "run_gap", "change"):
            n.diff(f"{k}-{g.replace('_gap', '')}-diff", pts(x[g]["points"]), f"{src}.{g}.points")
            n.interval(f"{k}-{g.replace('_gap', '')}-ci", [pts(v) for v in x[g]["ci95"]], f"{src}.{g}.ci95")
    mj = json.loads((ROOT / "experiments/final/results/MINI_JUDGE.json").read_text())       # mini_judge.py: revisions 41-42's judge test
    n.int("mj2-answers", mj["muse"]["all"]["answers"], "MINI_JUDGE.muse.all.answers")
    n.int("mj2-verdicts", mj["muse"]["all"]["verdicts"], "MINI_JUDGE.muse.all.verdicts")
    n.pct("mj2-muse-agree", mj["muse"]["all"]["agreement"], "MINI_JUDGE.muse.all.agreement")
    n.put("mj2-margin", f"{mj['margin_points']:.0f}", "MINI_JUDGE.margin_points")
    for r, rd in mj["rounds"].items():
        for j, x in rd["judges"].items():
            key = j.replace("-json", "")
            n.pct(f"mj2-{key}-agree", x["all"]["agreement"], f"MINI_JUDGE.rounds['{r}'].judges['{j}'].all.agreement")
    t = mj["rounds"]["2"]["judges"][mj["chosen"]]
    n.diff("mj2-chosen-minusmuse", t["all"]["minus_muse"], f"MINI_JUDGE: {mj['chosen']}.all.minus_muse")
    n.interval("mj2-chosen-minusmuse-ci", t["all"]["minus_muse_ci95"], f"MINI_JUDGE: {mj['chosen']}.all.minus_muse_ci95")
    n.diff("mj2-chosen-tilt", pts(t["tilt"]["ice_minus_vector"]), f"MINI_JUDGE: {mj['chosen']}.tilt.ice_minus_vector")
    n.interval("mj2-chosen-tilt-ci", [pts(v) for v in t["tilt"]["ci95"]], f"MINI_JUDGE: {mj['chosen']}.tilt.ci95")
    n.score("mj2-chosen-kappa", t["all"]["kappa"], f"MINI_JUDGE: {mj['chosen']}.all.kappa", digits=2)
    for h, x in b["costs"].items():
        w = (x.get("write_cost") or {}).get("median_seconds_per_turn")
        if w is not None:
            n.put(f"write-{h.lower()}", f"{w:.0f}", f"part_b.costs.{h}.write_cost.median_seconds_per_turn")
    return n


def tables(n):
    """The shared tables, each built only from \\R keys (so the table and the text cannot disagree)."""
    have = {k for k, *_ in n.rows}
    R = lambda k: f"\\R{{{k}}}" if k in have else "--"
    out = {}
    run19 = []                                                       # run 19: the single paper's second answering model (SECOND_MODEL)
    for tag, name in (("syn", "Synthetic (8)"), ("priv", "The author's (5)"), ("six", "Six people (6)"), ("real", "All 11 real")):
        for nt, label in (("", name), ("-nt", r"\quad without questions about time")):
            k = f"s19-{tag}{nt}"
            muse = (f"{R(k + '-m-ice')} & {R(k + '-m-vec')} & {R(k + '-m-diff')} {R(k + '-m-ci')} & {R(k + '-chg')} {R(k + '-chgci')}"
                    if f"{k}-m-ice" in have else r"\multicolumn{4}{c}{\emph{being graded}}")
            run19.append(f"{label} & {R(k + '-n')} & {R(k + '-q-ice')} & {R(k + '-q-vec')} & {R(k + '-q-diff')} {R(k + '-q-ci')} & {muse} \\\\")
    out["run19_single"] = "\n".join([
        r"\begin{tabular}{@{}lrrrlrrll@{}}", r"\toprule",
        r" & & \multicolumn{3}{c}{Qwen3.6 answering} & \multicolumn{3}{c}{Muse Spark 1.2 answering} & \\",
        r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
        r"Histories & Questions & ICE & Vector & ICE $-$ vector & ICE & Vector & ICE $-$ vector & Change \\", r"\midrule",
        *run19, r"\bottomrule", r"\end{tabular}"])
    rows = []
    for k in SYS:
        rows.append(f"{SHOWN[k]} & {R(f'acc-syn-{k}')} & {R(f'accpart-syn-{k}')} & {R(f'tok-syn-{k}')} & "
                    f"{R(f'acc-priv-{k}')} & {R(f'accpart-priv-{k}')} & {R(f'tok-priv-{k}')} \\\\")
    out["lsrep_main"] = "\n".join([
        r"\begin{tabular}{lrrrrrr}", r"\toprule",
        r" & \multicolumn{3}{c}{Synthetic (S1--S7, S9)} & \multicolumn{3}{c}{Private} \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        r"System & ACC & + partial & Prompt tokens & ACC & + partial & Prompt tokens \\", r"\midrule",
        *rows, r"\bottomrule", r"\end{tabular}"])
    rows = []
    for k in ("ice", "ice2k", "vector", "long", "mem0", "amem", "graphiti"):
        name = "ICE, 2K budget" if k == "ice2k" else SHOWN[k]
        rows.append(f"{name} & {R(f'locomo-j-{k}')} & {R(f'locomo-f1-{k}')} & {R(f'locomo-bleu-{k}')} & {R(f'locomo-tok-{k}')} \\\\")
    for s, title in (("syn", "Synthetic"), ("priv", "Private")):
        frows = [f"{SHOWN[k]} & {R(f'miss-{s}-{k}')} & {R(f'miss-advice-{s}-{k}')} & {R(f'miss-nsrecall-{s}-{k}')} & "
                f"{R(f'miss-outdated-{s}-{k}')} & {R(f'miss-missed-{s}-{k}')} & {R(f'miss-misread-{s}-{k}')} \\\\"
                for k in SYS]
        out[f"failure_taxonomy_{s}"] = "\n".join([
            r"\begin{tabular}{lrrrrrr}", r"\toprule",
            r"System & Misses & Never-said (advice) & Never-said (recall) & Outdated & Memory missed & Misread \\",
            r"\midrule", *frows, r"\bottomrule", r"\end{tabular}"])
    srows = [f"{SHOWN[k]} & {R(f'locomo-j-{k}')} & {R(f'acc-syn-{k}')} & {R(f'acc-priv-{k}')} & "
             f"{R(f'lost-syn-{k}')} {R(f'lost-ci-syn-{k}')} & {R(f'lost-priv-{k}')} {R(f'lost-ci-priv-{k}')} \\\\"
             for k in SYS if k != "recent"]
    out["two_benchmarks"] = "\n".join([
        r"\begin{tabular}{lrrrll}", r"\toprule",
        r" & LoCoMo & \multicolumn{2}{c}{LSREP ACC} & \multicolumn{2}{c}{LSREP: right answers lost on a later ask} \\",
        r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
        r"System & J & Synthetic & Private & Synthetic & Private \\", r"\midrule",
        *srows, r"\bottomrule", r"\end{tabular}"])
    out["locomo"] = "\n".join([r"\begin{tabular}{lrrrr}", r"\toprule", r"System & J & F1 & BLEU-1 & Prompt tokens \\", r"\midrule",
                               *rows, r"\bottomrule", r"\end{tabular}"])
    return out


COND_ORDER = ("full_default", "bare_vector", "long_context", "recent_only", "amem", "mem0", "graphiti")
COND_NAME = {"full_default": "ICE", "bare_vector": "Plain vector", "long_context": "Long context",
             "recent_only": "Recent only", "amem": "A-Mem", "mem0": "Mem0", "graphiti": "Graphiti",
             "full": "ICE", "full_b2000": "ICE, 2K budget", "full_context": "Full context",
             "all_evidence": "Oracle (evidence only)"}


# Mem0's paper, Table 1 (arXiv 2504.19413v1, HTML), F1 per category as printed — answered by GPT-4o-mini.
# Read 2026-12-02 (experiments/paper_shared/CITATIONS_VERIFIED.md). Its column labels; the paper does not
# say which LoCoMo category number each label is. No overall F1 is published.
MEM0_TABLE1_F1 = {"Mem0": (38.72, 28.64, 47.65, 48.93), "Mem0 (graph)": (38.09, 24.32, 49.27, 51.55),
                  "Zep": (35.74, 19.37, 49.56, 42.00), "LangMem": (35.51, 26.04, 40.91, 30.75),
                  "OpenAI memory": (34.30, 20.09, 39.31, 14.04), "A-Mem (re-run)": (20.76, 9.22, 33.34, 35.40)}
# 2026 LoCoMo results under GPT-4o-mini answering, F1 as printed in each paper (verified 2026-12-02 from the
# arXiv HTML tables): (overall, single-hop, multi-hop, temporal, open-domain). Their answer prompts are not
# printed; their category labels are their own.
LOCOMO_2026_4OMINI = {
    r"Zero-Mem & \citet{xiao2026zeromem}": ("59.15", "66.65", "41.61", "61.97", "35.52"),
    r"Membox & \citet{tao2026membox}": ("55.28", "61.18", "41.19", "59.63", "30.36"),
    r"Mem++ & \citet{yehia2026mempp}": ("53.1", "59.7", "39.0", "56.9", "24.2"),
}


SHARED_TEXT = ("terms.tex", "measures.tex")
HISTORY_NAMES = {"A": "FICTION", "SW": "SOFTWARE", "LAP": "PURCHASE", "ICE2": "PLANNING", "B": "WORLD"}
LEGACY_NAMES = ("app_decision", "app_cloud_2k", "app_costs", "app_token_position", "token_efficiency", "fig_tokens", "cloud_2k",
                "failure_taxonomy_syn", "failure_taxonomy_priv")


def named(body):
    """The papers' names in the tables of the registered run: a history by its name, "private" as "the author's"."""
    body = re.sub(r"^(A|SW|LAP|ICE2|B)(?= &)", lambda m: HISTORY_NAMES[m[1]], body, flags=re.M)
    return (body.replace("(private)", "(the author's)").replace("Private suite", "The author's").replace("{Private}", "{The author's}")
            .replace("Synthetic suite", "Synthetic"))


def locomo_category_table(n):
    """F1 by LoCoMo's category number, GPT-4o-mini answering. Mem0's Table 1 names three of the four wrongly (its overall J
    follows from the categories only under A-Mem's names; experiments/final/score_moves.py MEANT, TRAPS #178), so its columns
    are read here as single-hop -> 1, temporal -> 2, multi-hop -> 3, open-domain -> 4."""
    R = lambda k: f"\\R{{{k}}}"
    cols = ("multihop", "temporal", "opendomain", "singlehop")
    ours = [f"\\OursRow ICE{label} & this study & " + " & ".join(R(f"lsf1-zep4omini-{k}-{c}") for c in cols) + r" \\"
            for k, label in (("ice2k", ", 2K"), ("ice", ", its own budget"))]
    rows = [f"{name} & " + " & ".join((v[2], v[3], v[4], v[1])) + r" \\" for name, v in LOCOMO_2026_4OMINI.items()]
    for name, (single, multi, openq, temporal) in MEM0_TABLE1_F1.items():
        rows.append(f"{name} & \\citet{{chhikara2025mem0}} & " + " & ".join(f"{v:.2f}" for v in (single, temporal, multi, openq)) + r" \\")
    return "\n".join([r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule",
                      r" & & 1: several turns & 2: time & 3: inference & 4: one turn \\",
                      r"System & Printed in & (multi-hop) & (temporal) & (open-domain) & (single-hop) \\", r"\midrule",
                      *ours, r"\addlinespace", *rows, r"\bottomrule", r"\end{tabular}"])


SCA_RULE = {"judged": r"\shortstack[r]{every flag\\counts}", "details": r"\shortstack[r]{names, numbers\\found}",
            "pairs": r"\shortstack[r]{word pairs\\found}", "nli": r"\shortstack[r]{entailed}",
            "safe": r"\shortstack[r]{names, numbers\\or entailed}", "core": r"\shortstack[r]{no flag\\counts (ACC)}",
            "estimate": r"\shortstack[r]{\textbf{estimate}}"}


def beam_table(j):
    """Both BEAM tiers by ability, the better of a tier bold."""
    ba = j["part_b"]["beam_by_ability"]
    conds = [k for k in ("full_default", "bare_vector", "long_context") if k in ba["100K"]]
    rows = []
    for a in sorted({a for t in ("100K", "500K") for v in ba[t].values() for a in v}, key=lambda a: (a == "all", a)):
        cells = []
        for t in ("100K", "500K"):
            vals = [(lambda v: None if not v or v.get("mean") is None else f"{v['mean']:.3f}")(ba[t][k].get(a)) for k in conds]
            best = max((float(v) for v in vals if v), default=None)
            for k, v in zip(conds, vals):
                c = "--" if v is None else rf"\Best{{{v}}}" if float(v) == best else v
                cells.append((r"\OursCell " if k == "full_default" else "") + c)
        rows.append(f"{a.replace('_', ' ')} & " + " & ".join(cells) + r" \\")
    return "\n".join([r"\begin{tabular}{lrrrrrr}", r"\toprule",
                      r" & \multicolumn{3}{c}{100K tokens} & \multicolumn{3}{c}{500K tokens} \\", r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
                      r"Ability & ICE & Plain vector & Long context & ICE & Plain vector & Long context \\", r"\midrule",
                      *rows, r"\bottomrule", r"\end{tabular}"])


def appendix_tables(j):
    """Paper 2's appendix: every results table, built straight from ALL_RESULTS.json (the one source),
    never typed. Percentages to one decimal, BEAM's 0-1 scores to three; n in parentheses."""
    pc = lambda x: "--" if x is None else f"{100 * x:.1f}"
    num = lambda v: f"{v:,}".replace(",", "{,}")
    label = lambda s: s.replace("_", " ").replace("-", " ")
    b, c, d = j["part_b"], j["part_c"], j["part_d"]
    out = {}

    def grid(rows, cols, cell, first="", colnames=None):
        head = " & ".join([first] + [colnames(x) if colnames else x for x in cols]) + r" \\"
        body = [" & ".join([COND_NAME.get(r, r).replace("_", " ")] + [cell(r, x) for x in cols]) + r" \\"
                for r in rows]
        return "\n".join([r"\begin{tabular}{l" + "r" * len(cols) + "}", r"\toprule", head, r"\midrule",
                          *body, r"\bottomrule", r"\end{tabular}"])

    acc = c["acc_per_history"]
    hs = list(acc)
    out["app_acc_history"] = grid(hs, COND_ORDER,
                                  lambda h, k: pc((acc[h].get(k) or {}).get("acc")),
                                  "History", lambda k: COND_NAME[k])
    mech = d["sca_mechanical"]["suites"]
    rules = ("judged", "details", "pairs", "nli", "safe", "core", "estimate")
    for s, suite in SUITE.items():
        out[f"app_sca_band_{s}"] = grid(
            [k for k in COND_ORDER if k in mech[suite]], rules,
            lambda k, r: pc(mech[suite][k][r]), "System", lambda r: SCA_RULE[r])
    bt = b["by_type"]
    for s, suite in SUITE.items():
        types = sorted({t for k in COND_ORDER for t in (bt[suite].get(k) or {})})
        out[f"app_by_type_{s}"] = grid(
            [label(t) for t in types], [k for k in COND_ORDER if k in bt[suite]],
            lambda t, k: pc(((bt[suite][k] or {}).get(next(x for x in types if label(x) == t)) or {}).get("m1")),
            "Question type", lambda k: COND_NAME[k])
    sd = b["sca_by_distance"]
    bins = ("<32K", "32K-128K", "128K-512K", ">512K", "no cited turn")
    for s, suite in (("syn", "LSREP synthetic — carries the claims (releasable)"), ("priv", REPORT_SUITE["priv"])):
        conds = [k for k in COND_ORDER if k in sd[suite]]
        out[f"app_distance_{s}"] = grid(
            conds, bins, lambda k, x: (lambda v: "--" if not v or not v.get("graded")
                                       else f"{pc(v['m1'])} ({v['graded']})")(sd[suite][k].get(x)),
            "System", lambda x: x.replace("<", r"$<$").replace(">", r"$>$"))
    lt = b["longmemeval_by_type"]
    ltypes = sorted({t for v in lt.values() for t in v}, key=lambda t: (t == "all", t))
    out["app_lme_type"] = grid([label(t) for t in ltypes], [k for k in ("full", "bare_vector", "full_context", "all_evidence") if k in lt],
                               lambda t, k: (lambda v: "--" if not v else f"{pc(v['accuracy'])} ({v['n']})")(
                                   lt[k].get(next(x for x in ltypes if label(x) == t))),
                               "Question type", lambda k: COND_NAME[k])
    lc = b["locomo_by_category"]
    lcats = ("single_hop", "multi_hop", "temporal", "open_domain", "all")
    loco_rows = [k for k in ("full_default", "full_b2000", "bare_vector", "long_context", "mem0", "amem", "graphiti") if k in lc]
    loco_cell = lambda k, t: (lambda v: "--" if not v else pc(v["j"]))(lc[k].get(t))
    out["app_locomo_cat"] = grid(loco_rows, lcats, loco_cell, "System", label)          # paper 2's (frozen)
    out["app_locomo_cat_single"] = grid(loco_rows, lcats, loco_cell, "System",          # the single paper's: LoCoMo's own numbers
                                        lambda t: {"single_hop": "4: single hop", "multi_hop": "1: multi hop", "temporal": "2: temporal",
                                                   "open_domain": "3: open domain"}.get(t, label(t)))
    out["app_beam"] = beam_table(j)
    co = b["costs"]
    out["app_costs"] = grid(list(co), ("full_default", "bare_vector", "long_context", "recent_only", "write"),
                            lambda h, k: (num(co[h]["write_cost"]["median_seconds_per_turn"]) if k == "write"
                                          and (co[h].get("write_cost") or {}).get("median_seconds_per_turn") is not None
                                          else "--" if k == "write"
                                          else (lambda v: "--" if not v else num(v["prompt_tokens"]))(co[h]["costs"].get(k))),
                            "History", lambda k: "ICE write s/turn" if k == "write" else COND_NAME[k])
    rep = j["part_a"]["final-report"]["histories"]
    ctl = b["controls"]
    rows = []
    for h in rep:
        md = ((rep[h].get("memory_decision") or {}).get("decision") or {})
        ci = (ctl.get(h) or {}).get("full_default") or {}
        v = ci.get("verdicts") or {}
        t = sum(v.values())
        rows.append(f"{h} & {pc(md.get('mdm'))} ({md.get('questions', '--')}) & "
                    + (f"{pc(ci.get('retrieved_share'))} & {pc(v.get('B', 0) / t)} & {pc(v.get('A', 0) / t)} ({t})" if t else "-- & -- & --")
                    + r" \\")
    out["app_decision"] = "\n".join([r"\begin{tabular}{lrrrr}", r"\toprule",
                                     r"History & Misses (questions) & Controls fetched & Worse & Better (controls) \\",
                                     r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])
    dec = b["decay"]
    rows = []
    for h, x in dec.items():
        for m, name in (("m1", "ACC"), ("m2", "SCA judged")):
            if x.get(m):
                t = x[m]
                sg = lambda v: f"{100 * v:+.1f}".replace("-", "$-$")
                rows.append(f"{h} & {name} & {sg(t['diff'])} & [{sg(t['ci95'][0])}, {sg(t['ci95'][1])}] & {t['pairs']} \\\\")
    out["app_decay"] = "\n".join([r"\begin{tabular}{llrlr}", r"\toprule",
                                  r"History & Measure & Decay on $-$ neutral & 95\% interval & Pairs \\", r"\midrule",
                                  *rows, r"\bottomrule", r"\end{tabular}"])
    return out


HISTORY_DESC = {"S1": "changing decisions: values updated, corrected and reversed", "S2": "who said what: suggestions vs decisions, rejected options",
    "S3": "pasted material: long documents, logs and code", "S4": "long retention: facts planted once, asked hundreds of turns later",
    "S5": "time: calendar gaps, relative dates, durations, order", "S6": "standing preferences and instructions, some changed",
    "S7": "topic hopping: four interleaved projects, same-shaped facts", "S8": "S1's plan, written formally",
    "S9": "the parts test: every component group has facts that need it", "A": "creative writing: narrative continuity, character evolution",
    "SW": "a software project", "LAP": "a purchase decision", "ICE2": "technical planning: long pasted specifications and code",
    "B": "long-form world-building: entity evolution over a long horizon"}


def histories_table(j):
    """Every history's size, exact tokens, days on the replay clock, checkpoints and questions — with a total per suite."""
    row = lambda h: f"{h} & {HISTORY_DESC[h]} & \\R{{ds-{h.lower()}-turns}} & \\R{{ds-{h.lower()}-tokens}} & \\R{{ds-{h.lower()}-days}} & " \
                    f"\\R{{ds-{h.lower()}-ckpts}} & \\R{{ds-{h.lower()}-q}} \\\\"
    total = lambda s, name: f"\\multicolumn{{2}}{{@{{}}l}}{{\\emph{{{name}}}}} & \\R{{ds-{s}-turns}} & \\R{{ds-{s}-tokens}} &  & \\R{{ds-{s}-checkpoints}} & \\R{{ds-{s}-questions}} \\\\"
    return "\n".join([r"\begin{tabular}{@{}llrrrrr@{}}", r"\toprule", r"History & Built to test & Turns & Tokens & Days & Checkpoints & Questions \\", r"\midrule",
                      *[row(h) for h in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")], total("syn", "Synthetic suite (without S8)"), r"\midrule",
                      *[row(h) for h in ("A", "SW", "LAP", "ICE2", "B")], total("priv", "Private suite"), r"\bottomrule", r"\end{tabular}"])


def token_efficiency_table(n):
    """Prompt tokens (the provider's count) and what one correct answer cost, per system and suite."""
    R = lambda k: f"\\R{{{k}}}"
    rows = [(r"\OursRow " if k.startswith("ice") else "") + f"{name} & {R(f'tpc-tok-syn-{k}')} & {R(f'tpc-syn-{k}')} & {R(f'tpc-tok-priv-{k}')} & {R(f'tpc-priv-{k}')} \\\\" for k, name in (
        ("ice2k", "ICE, 2K budget"), ("ice", "ICE"), ("vector2k", "Plain vector, 2K budget"), ("vector", "Plain vector"), ("long", "Long context"),
        ("mem0", "Mem0"), ("amem", "A-Mem"), ("graphiti", "Graphiti"), ("recent", "Recent only"))]
    return "\n".join([r"\begin{tabular}{lrrrr}", r"\toprule", r" & \multicolumn{2}{c}{Synthetic} & \multicolumn{2}{c}{Private} \\",
                      r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}", r"System & Prompt tokens & per correct & Prompt tokens & per correct \\", r"\midrule",
                      *rows, r"\bottomrule", r"\end{tabular}"])


def token_position_table(j):
    """First and last quarter of every history: ICE minus plain vector search and minus long context, paired, in tokens."""
    pos = lambda v: f"{v:+,}".replace("-", "$-$").replace(",", "{,}")
    iv = lambda c: "--" if not c["ci95"] else f"[{pos(c['ci95'][0])}, {pos(c['ci95'][1])}]"
    rows = []
    for suite, x in j["token_progress"].items():
        if rows:
            rows.append(r"\midrule")
        for h, qs in x["histories"].items():
            for name in ("first", "last"):
                c = qs[name]
                if not c["bare_vector"]:
                    continue
                v, l = c["bare_vector"], c["long_context"]
                rows.append(f"{h if name == 'first' or not qs['first']['bare_vector'] else ''} & {name} & {v['pairs']} & {pos(v['diff'])} & {iv(v)} & {100 * v['cheaper']:.0f}\\% & "
                            f"{pos(l['diff'])} & {100 * l['cheaper']:.0f}\\% \\\\")
    return "\n".join([r"\begin{tabular}{@{}llrrlrrr@{}}", r"\toprule",
                      r" & & & \multicolumn{3}{c}{ICE minus plain vector} & \multicolumn{2}{c}{ICE minus long context} \\",
                      r"\cmidrule(lr){4-6}\cmidrule(lr){7-8}",
                      r"History & Quarter & Pairs & Tokens & 95\% interval & ICE cheaper & Tokens & ICE cheaper \\", r"\midrule",
                      *rows, r"\bottomrule", r"\end{tabular}"])


def token_figure(j):
    """Mean prompt tokens by quarter of the history, log scale: what grows with the conversation and what does not."""
    style = {"long_context": ("red!70!black, dashed, mark=triangle*", "Long context (256K)"), "bare_vector": ("orange!80!black, mark=square*", "Plain vector"),
             "full_default": ("blue!60!black, mark=*", "ICE"), "amem": ("teal!60!black, dotted, mark=diamond*", "A-Mem"),
             "mem0": ("gray!80!black, dotted, mark=o", "Mem0")}
    out = [r"\begin{tikzpicture}\begin{groupplot}[group style={group size=2 by 1, horizontal sep=1.1cm}, width=0.5\linewidth, height=4.6cm, ymode=log, "
           r"ymin=3000, ymax=400000, xtick={1,2,3,4}, xticklabels={Q1,Q2,Q3,Q4}, tick label style={font=\scriptsize}, title style={font=\small}, "
           r"ylabel style={font=\scriptsize}, grid=major, grid style={gray!20}, legend style={font=\scriptsize, at={(-0.12,-0.2)}, anchor=north, draw=none, legend columns=5, column sep=4pt}]"]
    for i, (suite, x) in enumerate(j["token_progress"].items()):
        out.append(r"\nextgroupplot[title={" + ("Synthetic suite" if suite.startswith("synthetic") else "Private suite") + "}"
                   + (r", ylabel={Prompt tokens (log)}" if i == 0 else "") + "]")
        for c, (st, label) in style.items():
            out.append(rf"\addplot[{st}, thick] coordinates {{" + " ".join(f"({q + 1},{x['quarters'][str(q)][c]})" for q in range(4)) + "};"
                       + (rf"\addlegendentry{{{label}}}" if i == 1 else ""))
    return "\n".join(out + [r"\end{groupplot}\end{tikzpicture}"])


def everyday_table(n):
    """The everyday questions: what share of saved replies answer, stay consistent, and fit (revision 34)."""
    R = lambda k: f"\\R{{{k}}}"
    rows = [(r"\OursRow " if k.startswith("ice") else "") + f"{name} & {R(f'ev-answers-{k}')} & {R(f'ev-consistent-{k}')} & {R(f'ev-fits-{k}')} \\\\" for k, name in (
        ("vector", "Plain vector"), ("long", "Long context"), ("recent", "Recent only"), ("amem", "A-Mem"), ("ice", "ICE"), ("ice2k", "ICE, 2K budget"),
        ("mem0", "Mem0"), ("graphiti", "Graphiti"), ("vector2k", "Plain vector, 2K budget"))]
    return "\n".join([r"\begin{tabular}{lrrr}", r"\toprule", r"System & Answers & Consistent & Fits \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])


def cloud_2k_history_table(j):
    """Every history and question type at 2K (revision 29), ICE and plain vector beside their full budgets."""
    c = j.get("cloud_2k") or {}
    if not c:
        return None
    pc = lambda v: f"{100 * v:.1f}"
    rows = []
    for suite, x in c.items():
        for block, show in (("by_history", lambda k: k), ("by_type", lambda k: str(k).replace("_", " "))):
            rows.append(r"\midrule" if rows else "")
            for key, v in sorted(x[block].items(), key=lambda kv: (-kv[1]["questions"], str(kv[0]))) if block == "by_type" else x[block].items():
                if v["questions"] < 10:
                    continue
                cells = [pc(v["acc"][s]) for s in ("ice_2k", "vec_2k", "ice_full", "vec_full", "recent")]
                for a, b in ((0, 1), (2, 3)):                  # bold the better of each pair (both when level)
                    hi = max(float(cells[a]), float(cells[b]))
                    for i in (a, b):
                        if float(cells[i]) == hi:
                            cells[i] = rf"\Best{{{cells[i]}}}"
                label = show(key) + ("" if block == "by_history" else " (synthetic)" if suite.startswith("syn") else " (private)")
                rows.append(f"{label} & {v['questions']} & " + " & ".join(cells) + r" \\")
    return "\n".join([r"\begin{tabular}{lrrrrrr}", r"\toprule",
                      r" & & \multicolumn{2}{c}{2K memory} & \multicolumn{2}{c}{Full budget} & \\",
                      r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}",
                      r" & Questions & ICE & Vector & ICE & Vector & Recent only \\", r"\midrule",
                      *[r for r in rows if r], r"\bottomrule", r"\end{tabular}"])


def distance_figure(j):
    """Accuracy by how far back the evidence is, private suite (pgfplots; every point from ALL_RESULTS)."""
    d = next(v for k, v in j["part_b"]["sca_by_distance"].items() if "private" in k)
    bins = ("<32K", "32K-128K", "128K-512K", ">512K")
    series = (("full_default", "ICE", "mark=*, blue!60!black"), ("bare_vector", "Plain vector", "mark=square*, orange!80!black"),
              ("long_context", "Long context (256K)", "mark=triangle*, red!70!black, dashed"))
    n_of = [d["full_default"][b]["graded"] for b in bins]
    ticks = ",".join("{" + b.replace("<", r"$<$").replace(">", r"$>$").replace("-", "--") + rf"\\(n={k})" + "}" for b, k in zip(bins, n_of))
    out = [r"\begin{tikzpicture}", r"\begin{axis}[width=0.78\linewidth, height=5.2cm, ymin=0, ymax=105, ylabel={ACC (\%)}, xtick={0,1,2,3},"
           rf" xticklabels={{{ticks}}}, xticklabel style={{align=center, font=\scriptsize}}, ylabel style={{font=\scriptsize}},"
           r" yticklabel style={font=\scriptsize}, legend style={font=\scriptsize, at={(0.02,0.03)}, anchor=south west}, grid=major, grid style={gray!15}]"]
    for key, name, style in series:
        pts = " ".join(f"({i},{100 * d[key][b]['m1']:.1f})" for i, b in enumerate(bins))
        out += [rf"\addplot[thick, {style}] coordinates {{{pts}}};", rf"\addlegendentry{{{name}}}"]
    return "\n".join(out + [r"\end{axis}", r"\end{tikzpicture}"])


def cloud_2k_table(n):
    """ICE and plain vector search at the same 2,000-token memory budget (revision 29), above both at their full budget."""
    have = {k for k, *_ in n.rows}
    if "c2k-syn-ice2k" not in have:
        return None
    plain = {k: p for k, _, p, _ in n.rows}
    best = lambda s: max(("ice2k", "vec2k"), key=lambda k: float(plain[f"c2k-{s}-{k}"]))
    acc = lambda s, k: rf"\Best{{\R{{c2k-{s}-{k}}}}}" if best(s) == k else rf"\R{{c2k-{s}-{k}}}"
    R = lambda k: f"\\R{{{k}}}" if k in have else "--"
    return "\n".join([
        r"\begin{tabular}{lrrrr}", r"\toprule",
        r" & \multicolumn{2}{c}{Synthetic} & \multicolumn{2}{c}{Private} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
        r"System & ACC & Prompt tokens & ACC & Prompt tokens \\", r"\midrule",
        rf"Recent turns only & {R('c2k-syn-recent')} & {R('tok-syn-recent')} & {R('c2k-priv-recent')} & {R('tok-priv-recent')} \\",
        r"\midrule",
        rf"\OursRow ICE, 2K memory & {acc('syn', 'ice2k')} & {R('c2k-syn-tok-ice2k')} & {acc('priv', 'ice2k')} & {R('c2k-priv-tok-ice2k')} \\",
        rf"Plain vector, 2K memory & {acc('syn', 'vec2k')} & {R('c2k-syn-tok-vec2k')} & {acc('priv', 'vec2k')} & {R('c2k-priv-tok-vec2k')} \\",
        r"\midrule",
        rf"\OursRow ICE, full budget & {R('c2k-syn-icefull')} & {R('tok-syn-ice')} & {R('c2k-priv-icefull')} & {R('tok-priv-ice')} \\",
        rf"Plain vector, full budget & {R('c2k-syn-vecfull')} & {R('tok-syn-vector')} & {R('c2k-priv-vecfull')} & {R('tok-priv-vector')} \\",
        r"\bottomrule", r"\end{tabular}"])


# ── table marks (maintainer 2026-12-02) ───────────────────────────────────────────────────────────────────
# \Best{..}: the best value of a column (of a row, where systems are the columns), whoever holds it, ties
# together, compared at the precision printed. \OursRow / \OursCell: ICE's row or column — each paper's main
# file defines them. Not marked: prompt tokens and reference rows (an oracle).
# name: (axis, {column index: "max"|"min"}, rows that are references, {header text: header text with an arrow})
MARKS = {
    "lsrep_main": ("col", {1: "max", 2: "max", 4: "max", 5: "max"}, (), {}),
    "two_benchmarks": ("col", {1: "max", 2: "max", 3: "max", 4: "min", 5: "min"}, (),
                       {"LSREP: right answers lost on a later ask": r"LSREP: right answers lost on a later ask $\downarrow$"}),
    "locomo": ("col", {1: "max"}, (), {}),
    "failure_taxonomy_syn": ("col", {1: "min"}, (), {"& Misses &": r"& Misses $\downarrow$ &"}),
    "failure_taxonomy_priv": ("col", {1: "min"}, (), {"& Misses &": r"& Misses $\downarrow$ &"}),
    "app_sca_band_syn": ("col", "max", (), {}), "app_sca_band_priv": ("col", "max", (), {}),
    "app_by_type_syn": ("row", "max", (), {}), "app_by_type_priv": ("row", "max", (), {}),
    "app_distance_syn": ("col", "max", (), {}), "app_distance_priv": ("col", "max", (), {}),
    "app_lme_type": ("row", "max", ("Oracle (evidence only)",), {}),
    "app_locomo_cat": ("col", "max", (), {}),
    "app_locomo_cat_single": ("col", "max", (), {}),
    "app_acc_history": ("row", "max", (), {}), 
    "app_costs": ("row", None, (), {}),
}


def _cell_value(cell, plain):
    """The number a reader compares in a cell: its first \\R key's value, or its first printed number."""
    m = re.search(r"\\R\{([^}]*)\}", cell)
    text = plain.get(m.group(1), "") if m else cell
    m = re.search(r"-?\d+(?:\.\d+)?", text.replace("{,}", "").replace(",", ""))
    return float(m.group(0)) if m and not text.strip().startswith("--") else None


def _bold(cell):
    m = re.search(r"\\R\{[^}]*\}|\d[\d{},]*(?:\.\d+)?", cell)
    return cell[:m.start()] + r"\Best{" + m.group(0) + "}" + cell[m.end():]


# The best value bold in the tables built by full_lsrep.py and published_scores.py, other papers' scores included
# (maintainer, 2026-12-16). "col": {column: "max"|"min"}, the best of each block of rows; a block ends at a line that matches
# the pattern (None: one block). "row": groups of columns, the best of each row's group. "same": rows compare only when the
# cells named are equal (prompt, answering model, judge), and a ceiling is never marked.
HEADING = r"^\\multicolumn"
BEST_OF = {
    "pub_locomo_j": ("col", {c: "max" for c in range(1, 11)}, None), "pub_lme": ("col", {c: "max" for c in range(1, 9)}, None),
    "pub_locomo_f1": ("col", {2: "max"}, None), "pub_locomo_cat": ("col", {c: "max" for c in range(2, 6)}, None),
    "pub_stronger": ("col", {4: "max"}, HEADING), "pub_beam": ("col", {c: "max" for c in range(2, 6)}, HEADING),
    "ice_bench": ("col", {c: "max" for c in range(1, 7)}, None), "ice_others": ("col", {c: "max" for c in range(1, 10)}, None), "ice_little": ("col", {c: "max" for c in range(1, 7)}, None),
    "second_models": ("row", ((2, 3, 4),), None), "public_runs": ("same", (1, 2, 3), (5, 6)),
    "published": ("col", {3: "max", 4: "max", 6: "max"}, None), "two_benchmarks": ("col", {1: "max", 2: "max", 3: "max", 4: "max", 5: "min", 6: "min"}, None),
    "right_when_found": ("col", {2: "max", 4: "max"}, HEADING), "everyday": ("col", {1: "max", 2: "max", 3: "max"}, None),
    "after_change": ("col", {1: "max", 2: "min", 4: "max", 5: "min", 7: "max", 8: "min"}, None),
    "after_change_shared": ("col", {1: "max", 2: "min", 4: "max", 5: "min"}, None),
    "dates": ("row", ((1, 2),), None), "dates_decide": ("row", ((1, 2, 3),), None), "found_kept": ("col", {1: "max", 2: "max", 4: "max"}, HEADING), "ice_parts": ("col", {1: "max", 3: "max", 4: "max"}, None),
    "speaker": ("row", ((2, 3, 4), (6, 7)), None), "so_far": ("row", ((2, 3, 4), (6, 7)), None), "reply_length": ("row", ((2, 3), (5, 6)), None),
}
NO_WINNER = ("Only the evidence", "Highest we found", r"\quad the system", r"\quad printed in")


def bold_best(name, body, plain):
    kind, spec, extra = BEST_OF[name]
    lines = body.split("\n")
    start = lines.index(r"\midrule") + 1
    rows, block, at = {}, {}, 0
    for i in range(start, len(lines)):
        if re.match(extra if kind == "col" and extra else HEADING, lines[i]) and (extra or kind == "same"):
            at += 1
        if " & " in lines[i] and lines[i].endswith(r"\\") and r"\multicolumn" not in lines[i]:
            rows[i], block[i] = lines[i][:-2].rstrip().split(" & "), at
    value = lambda i, c: None if rows[i][0].strip() in NO_WINNER or c >= len(rows[i]) or " to " in rows[i][c] else _cell_value(rows[i][c], plain)

    def mark(cells, how):
        vals = {cell: v for cell in cells if (v := value(*cell)) is not None}
        if len(vals) > 1 and len(set(vals.values())) > 1:
            best = (max if how == "max" else min)(vals.values())
            for (i, c), v in vals.items():
                if v == best:
                    rows[i][c] = _bold(rows[i][c])
    if kind == "col":
        for b in sorted(set(block.values())):
            for c, how in spec.items():
                mark([(i, c) for i in rows if block[i] == b], how)
    elif kind == "row":
        for i in rows:
            for group in spec:
                mark([(i, c) for c in group], "max")
    else:
        for key in {(block[i], *(rows[i][c] for c in spec)) for i in rows}:
            here = [i for i in rows if (block[i], *(rows[i][c] for c in spec)) == key]
            if len({re.sub(r"^\\OursRow ", "", rows[i][0]).split(",")[0] for i in here}) > 1:          # more than one system
                for c in extra:
                    mark([(i, c) for i in here], "max")
    for i, r in rows.items():
        lines[i] = " & ".join(r) + r" \\"
    return "\n".join(lines)


def mark_table(name, body, plain):
    axis, spec, refs, heads = MARKS[name]
    for old, rep in heads.items():
        if body.count(old) != 1:
            raise ValueError(f"{name}: header {old!r} not found once")
        body = body.replace(old, rep)
    lines = body.split("\n")
    start = lines.index(r"\midrule") + 1
    idx = [i for i in range(start, len(lines)) if " & " in lines[i] and lines[i].endswith(r"\\")]
    rows = {i: lines[i][:-2].strip().split(" & ") for i in idx}
    ours = lambda label: re.match(r"ICE($|[ ,])", label.strip()) is not None
    head = lines[start - 2][:-2].strip().split(" & ") if axis == "row" else None
    if axis == "col":
        width = len(next(iter(rows.values())))
        want = {c: spec for c in range(1, width)} if isinstance(spec, str) else (spec or {})
        for c, how in want.items():
            vals = {i: _cell_value(r[c], plain) for i, r in rows.items() if r[0].strip() not in refs}
            vals = {i: v for i, v in vals.items() if v is not None}
            if len(vals) > 1:
                best = (max if how == "max" else min)(vals.values())
                for i, v in vals.items():
                    if v == best:
                        rows[i][c] = _bold(rows[i][c])
    else:
        systems = [c for c in range(1, len(head)) if "write" not in head[c] and head[c].strip() not in refs]
        mine = [c for c in systems if ours(head[c])]
        for i, r in rows.items():
            vals = {c: _cell_value(r[c], plain) for c in systems}
            vals = {c: v for c, v in vals.items() if v is not None}
            if spec and len(vals) > 1:
                best = (max if spec == "max" else min)(vals.values())
                for c, v in vals.items():
                    if v == best:
                        r[c] = _bold(r[c])
            for c in mine:
                r[c] = r"\OursCell " + r[c]
    for i in idx:
        mark = r"\OursRow " if axis == "col" and ours(rows[i][0]) else ""
        ref = r"\midrule" + "\n" if rows[i][0].strip() in refs else ""
        lines[i] = ref + mark + " & ".join(rows[i]) + r" \\"
    return "\n".join(lines)


def main():
    j = json.loads(SRC.read_text())
    n = build(j)
    full_lsrep.numbers(n, j)
    published_scores.numbers(n, full_lsrep.load)
    published_scores.development(n, full_lsrep.load)
    published_scores.results_keys(n, full_lsrep.load)
    published_scores.spreads(n)
    published_scores.checks(n, full_lsrep.load)
    tex = ["% Generated by experiments/paper_shared/generate_numbers.py from experiments/final/results/ALL_RESULTS.json",
           f"% ALL_RESULTS generated {j['generated']} at commit {j['commit']} (v3). Do not edit.",
           r"\makeatletter",
           r"\providecommand{\R}[1]{\ifcsname res@#1\endcsname\csname res@#1\endcsname\else"
           r"\PackageError{numbers}{Unknown result key `#1'}{Run generate_numbers.py or fix the key.}\fi}",
           r"\makeatother"]
    tex += [rf"\expandafter\def\csname res@{k}\endcsname{{{v}}}" for k, v, _, _ in n.rows]
    # \RA{key}: a signed result without its sign, for sentences whose verb carries the direction ("falls 8.6 points")
    tex += [r"\providecommand{\RA}[1]{\ifcsname abs@#1\endcsname\csname abs@#1\endcsname\else"
            r"\PackageError{numbers}{No unsigned key `#1'}{Only signed differences have one.}\fi}"]
    tex += [rf"\expandafter\def\csname abs@{k}\endcsname{{{pl[1:]}}}" for k, _, pl, _ in n.rows
            if re.fullmatch(r"[+-][\d.,]+", pl)]
    md = ["# Papers 2 and 3 — every number (generated; do not edit)", "",
          f"From `experiments/final/results/ALL_RESULTS.json` (generated {j['generated']}, commit `{j['commit']}`, v3). "
          "In the papers: `\\R{key}`.", "", "| key | value | source |", "|---|---|---|"]
    md += [f"| `{k}` | {p} | {s} |" for k, _, p, s in n.rows]
    SHARED.mkdir(parents=True, exist_ok=True)
    (SHARED / "numbers.md").write_text("\n".join(md) + "\n")
    tabs = {**tables(n), **appendix_tables(j), "pub_locomo_cat": locomo_category_table(n), "fig_distance": distance_figure(j),
            "histories": histories_table(j), "token_efficiency": token_efficiency_table(n), "everyday": everyday_table(n), "app_token_position": token_position_table(j), "fig_tokens": token_figure(j)}
    if cloud_2k_table(n):
        tabs["cloud_2k"], tabs["app_cloud_2k"] = cloud_2k_table(n), cloud_2k_history_table(j)
    full = {**full_lsrep.tables(n), **published_scores.tables(n)}                                # marked where built
    plain = {k: pl for k, _, pl, _ in n.rows}
    unknown = set(tabs) - set(MARKS) - {"app_decision", "app_decay", "pub_locomo_cat", "cloud_2k", "app_cloud_2k", "app_beam", "fig_distance", "histories", "app_token_position", "fig_tokens", "token_efficiency", "everyday", "run19_single"}   # ICE only, or marked where built
    if unknown:
        raise ValueError(f"tables without a marking rule: {sorted(unknown)}")
    tabs = {k: mark_table(k, b, plain) if k in MARKS else b for k, b in tabs.items()}
    tabs.update(full)
    for k in BEST_OF:
        tabs[k] = bold_best(k, tabs[k], plain)
    for k in LEGACY_NAMES:
        tabs[k] = named(tabs[k])
    for dest in PAPERS:
        if dest.exists():
            shutil.rmtree(dest)
        (dest / "tables").mkdir(parents=True)
        for name in SHARED_TEXT:                                       # one source for both papers, and the anonymous copies take it along
            shutil.copy(ROOT / "experiments/paper_shared" / name, dest / name)
        (dest / "numbers.tex").write_text("\n".join(tex) + "\n")
        for name, body in tabs.items():
            if name.endswith("_single") and dest.parent.name != "paper_single":
                continue                                              # the single paper's own versions; papers 2 and 3 stay as they were
            (dest / "tables" / f"{name}.tex").write_text(f"% Generated by generate_numbers.py; do not edit.\n{body}\n")
    print(f"{len(n.rows)} numbers, {len(tabs)} tables → {', '.join(str(p.relative_to(ROOT)) for p in PAPERS)}; "
          f"sheet {SHARED.relative_to(ROOT) / 'numbers.md'}")


if __name__ == "__main__":
    sys.exit(main())
