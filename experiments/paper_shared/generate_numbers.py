"""Every number papers 2 and 3 print, from ONE source: experiments/final/results/ALL_RESULTS.json.

Writes, identically into experiments/paper2/generated/ and experiments/paper3/generated/:
  numbers.tex   \\R{key} for every result — an unknown key stops the build (no silent blank)
  tables/*.tex  the shared tables (the same table in both papers is the same file)
and experiments/paper_shared/generated/numbers.md, the readable sheet: key, value, where it comes from.

The papers never type a result by hand: they write \\R{acc-syn-ice}. check_numbers.py fails the build on a
hand-typed result. Re-run after ALL_RESULTS changes (all_results.py); both papers move together.

    uv run --no-sync python experiments/paper_shared/generate_numbers.py

v3 numbers only (FINAL + Z4); paper 1's v2 numbers are never mixed in.
"""
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "experiments/final/results/ALL_RESULTS.json"
SHARED = ROOT / "experiments/paper_shared/generated"
PAPERS = (ROOT / "experiments/paper2/generated", ROOT / "experiments/paper3/generated")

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
            n.int(f"locomo-tok-{k}", x["prompt_tokens"], f"part_a.final-report.locomo.{cond}.prompt_tokens")
    for tier in ("100K", "500K"):
        for k, cond in SYS.items():
            x = rep["beam"][tier].get(cond)
            if x:
                n.score(f"beam{tier.lower()}-{k}", x["mean_score"], f"part_a.final-report.beam.{tier}.{cond}.mean_score")
    ub = rep["full_history_upper_bound"]
    n.score("beam500k-fullhistory", ub["mean_score"]["full_history"], "part_a.final-report.full_history_upper_bound")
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
    cj = rep["cross_family_judge"]
    n.pct("crossjudge-agree", cj["on_muse_answers"]["agreement"], "part_a.final-report.cross_family_judge.on_muse_answers")
    r2r = rep["run_to_run_variance_S1"]["full_default"]["m1"]
    n.diff("runtorun-ice-acc", r2r, "part_a.final-report.run_to_run_variance_S1.full_default.m1")
    # S9 parts and decay, repeated asks, style
    for part, t in c["s9_parts"]["vs_full"].items():
        n.test(f"loo-{part.removeprefix('loo_').replace('_', '-')}-acc", t["m1"], f"part_c.s9_parts.vs_full.{part}.m1")
    ra = c["repeated_asks"]
    for s, suite in SUITE.items():
        for k, cond in SYS.items():
            x = (ra.get(suite) or {}).get("conditions", {}).get(cond)
            if x and x.get("right_answers_lost") is not None:
                n.pct(f"lost-{s}-{k}", x["right_answers_lost"], f"part_c.repeated_asks['{suite}'].{cond}.right_answers_lost")
    st = c["style_invariance"]
    for k, cond in (("ice", "full_default"), ("vector", "bare_vector"), ("long", "long_context")):
        if cond in st:
            n.pct(f"flip-{k}", st[cond]["m1"]["flip"], f"part_c.style_invariance.{cond}.m1.flip")
            if st[cond]["m1"].get("noise_floor_flip") is not None:
                n.pct(f"flipfloor-{k}", st[cond]["m1"]["noise_floor_flip"], f"part_c.style_invariance.{cond}.m1.noise_floor_flip")
    for h, x in (j.get("datasets") or {}).items():
        n.int(f"ds-{h.lower()}-turns", x["turns"], f"datasets.{h}.turns")
        n.put(f"ds-{h.lower()}-tokens", f"{round(x['tokens_est'] / 1000):,}K".replace(",", "{,}"), f"datasets.{h}.tokens_est",
              plain=f"{round(x['tokens_est'] / 1000):,}K")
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
    return n


def tables(n):
    """The shared tables, each built only from \\R keys (so the table and the text cannot disagree)."""
    have = {k for k, *_ in n.rows}
    R = lambda k: f"\\R{{{k}}}" if k in have else "--"
    out = {}
    rows = []
    for k in SYS:
        rows.append(f"{SHOWN[k]} & {R(f'acc-syn-{k}')} & {R(f'sca-estimate-syn-{k}')} & {R(f'tok-syn-{k}')} & "
                    f"{R(f'acc-priv-{k}')} & {R(f'sca-estimate-priv-{k}')} & {R(f'tok-priv-{k}')} \\\\")
    out["lsrep_main"] = "\n".join([
        r"\begin{tabular}{lrrrrrr}", r"\toprule",
        r" & \multicolumn{3}{c}{Synthetic (S1--S7, S9)} & \multicolumn{3}{c}{Private} \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        r"System & ACC & SCA (est.) & Prompt tokens & ACC & SCA (est.) & Prompt tokens \\", r"\midrule",
        *rows, r"\bottomrule", r"\end{tabular}"])
    rows = []
    for k in ("ice", "ice2k", "vector", "long", "mem0", "amem", "graphiti"):
        name = "ICE, 2K budget" if k == "ice2k" else SHOWN[k]
        rows.append(f"{name} & {R(f'locomo-j-{k}')} & {R(f'locomo-tok-{k}')} \\\\")
    for s, title in (("syn", "Synthetic"), ("priv", "Private")):
        frows = [f"{SHOWN[k]} & {R(f'miss-{s}-{k}')} & {R(f'miss-advice-{s}-{k}')} & {R(f'miss-nsrecall-{s}-{k}')} & "
                f"{R(f'miss-outdated-{s}-{k}')} & {R(f'miss-missed-{s}-{k}')} & {R(f'miss-misread-{s}-{k}')} \\\\"
                for k in SYS]
        out[f"failure_taxonomy_{s}"] = "\n".join([
            r"\begin{tabular}{lrrrrrr}", r"\toprule",
            r"System & Misses & Never-said (advice) & Never-said (recall) & Outdated & Memory missed & Misread \\",
            r"\midrule", *frows, r"\bottomrule", r"\end{tabular}"])
    out["locomo"] = "\n".join([r"\begin{tabular}{lrr}", r"\toprule", r"System & J & Prompt tokens \\", r"\midrule",
                               *rows, r"\bottomrule", r"\end{tabular}"])
    return out


def main():
    j = json.loads(SRC.read_text())
    n = build(j)
    tex = ["% Generated by experiments/paper_shared/generate_numbers.py from experiments/final/results/ALL_RESULTS.json",
           f"% ALL_RESULTS generated {j['generated']} at commit {j['commit']} (v3). Do not edit.",
           r"\makeatletter",
           r"\providecommand{\R}[1]{\ifcsname res@#1\endcsname\csname res@#1\endcsname\else"
           r"\PackageError{numbers}{Unknown result key `#1'}{Run generate_numbers.py or fix the key.}\fi}",
           r"\makeatother"]
    tex += [rf"\expandafter\def\csname res@{k}\endcsname{{{v}}}" for k, v, _, _ in n.rows]
    md = ["# Papers 2 and 3 — every number (generated; do not edit)", "",
          f"From `experiments/final/results/ALL_RESULTS.json` (generated {j['generated']}, commit `{j['commit']}`, v3). "
          "In the papers: `\\R{key}`.", "", "| key | value | source |", "|---|---|---|"]
    md += [f"| `{k}` | {p} | {s} |" for k, _, p, s in n.rows]
    SHARED.mkdir(parents=True, exist_ok=True)
    (SHARED / "numbers.md").write_text("\n".join(md) + "\n")
    tabs = tables(n)
    for dest in PAPERS:
        if dest.exists():
            shutil.rmtree(dest)
        (dest / "tables").mkdir(parents=True)
        (dest / "numbers.tex").write_text("\n".join(tex) + "\n")
        for name, body in tabs.items():
            (dest / "tables" / f"{name}.tex").write_text(f"% Generated by generate_numbers.py; do not edit.\n{body}\n")
    print(f"{len(n.rows)} numbers, {len(tabs)} tables → {', '.join(str(p.relative_to(ROOT)) for p in PAPERS)}; "
          f"sheet {SHARED.relative_to(ROOT) / 'numbers.md'}")


if __name__ == "__main__":
    sys.exit(main())
