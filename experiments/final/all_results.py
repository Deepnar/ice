"""Every FINAL and Z4 result in one tracked file — the single place a paper or a later session reads.

Regenerates the three run reports (report.py, results_extra.py, sca_recheck.py) from the graded runs
under logs/ (gitignored, kept locally), then writes

    experiments/final/results/ALL_RESULTS.md     every table, including the three reports in full
    experiments/final/results/ALL_RESULTS.json   every value: the three reports' JSON and this file's own

Part A is the pre-registered report (FINAL_PREREGISTRATION §2–§4). Part B prints what the run computed
and the report never showed: SCA by distance (SCA@d), evidence recall (ER), fragment precision (SPF /
SFR), write cost, answer time, results by question type, compressed-memory credit, the no-memory
controls, the ungraded rate, decay on vs off, and the benchmarks per category. Part C is analysis
added after the results were opened (2026-12-01), labelled exploratory where it was not
pre-registered: repeated asks (designed in Z2_EVALUATION D4/D11, "repeats reported as retention
transitions"), style invariance S1 vs S8 against the run-to-run noise floor (pre-registered, §4), and
the S9 parts test on every measure and on prompt tokens. Part D is the blind human check of the judge
(pre-registered §4) and what it found — the claim checker's error rate, SCA calibrated to it, never-said
questions that are advice requests, wrong references. Part E is what is still open.

v3 numbers only (`main` after the FINAL freeze); none is comparable with paper 1's v2 numbers.

    uv run --no-sync python experiments/final/all_results.py            # refresh the reports, then write
    uv run --no-sync python experiments/final/all_results.py --no-refresh
"""
import argparse
import collections
import json
import random
import re
import statistics
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import scoring as S  # noqa: E402

FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
OUT = ROOT / "experiments/final/results"
SYSTEMS = ("amem", "mem0", "graphiti")
MAIN = ("full_default", "bare_vector", "long_context", "recent_only")
SYNTHETIC = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")
PRIVATE = ("A", "SW", "LAP", "ICE2", "B")
SUITES = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
          "private (A, SW, LAP, ICE2, B)": PRIVATE}
NAMES = {"full_default": "ICE", "full": "ICE, decay neutral", "bare_vector": "plain vector", "long_context": "long context",
         "recent_only": "recent only", "amem": "A-Mem", "mem0": "Mem0", "graphiti": "Graphiti",
         "full_context": "full context", "all_evidence": "oracle (all evidence)", "full_b2000": "ICE, 2K budget", "bare_b2000": "plain vector, 2K budget",
         "instr_relevance": "ICE + memory sentence"}
ID = re.compile(r"^(.*)@(\d+)#(\d+)$")
RESAMPLES, SEED = 2000, 0


def load(path):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else None


def per_question(path):
    return ((load(Path(path) / "report.json") or {}).get("scoring") or {}).get("per_question") or {}


def name(c):
    return NAMES.get(c, c)


def pct(x, digits=1):
    return "—" if x is None else f"{100 * x:.{digits}f}"


def ci(pair):
    return "—" if not pair else f"{100 * pair[0]:+.1f} … {100 * pair[1]:+.1f}"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def demote(md, levels=2):
    return "\n".join(("#" * levels + line) if line.startswith("#") else line for line in md.splitlines())


def family_bootstrap(per_family, stat):
    """95% interval of stat(list of family records), resampling families."""
    fams = list(per_family.values())
    if len(fams) < 2:
        return None
    rng = random.Random(SEED)
    vals = sorted(v for v in (stat(rng.choices(fams, k=len(fams))) for _ in range(RESAMPLES)) if v is not None)
    return [round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4)] if vals else None


# ---------- outcomes for every condition, FINAL and Z4 joined on the same asks ----------

def outcomes(histories):
    """{(condition, "h|ask"): outcome}, {"h|ask": question facts}."""
    out, facts = {}, {}
    for h in histories:
        for ask, q in per_question(FINAL / f"grade-{h}").items():
            key = f"{h}|{ask}"
            facts[key] = q
            for c, o in q["outcomes"].items():
                if o and o.get("m1") is not None:
                    out[(c, key)] = o
        for s in SYSTEMS:
            for ask, q in per_question(Z4 / f"grade-z4-{s}-{h}").items():
                key, o = f"{h}|{ask}", q["outcomes"].get(s)
                if key in facts and o and o.get("m1") is not None:
                    out[(s, key)] = o
    return out, facts


# ---------- Part B: computed by the run, never printed ----------

def part_b():
    res, md = {}, ["# Part B — computed by the run, not printed in Part A", ""]
    rep = load(FINAL / "final-report.json")

    md += ["## B1. SCA@d — accuracy by how far back the evidence is (pre-registered)", "",
           "Bins are tokens between the cited evidence and the question. n = graded answers in the bin.", ""]
    res["sca_by_distance"] = {}
    for suite, s in rep["suites"].items():
        bd = s["by_distance"]
        res["sca_by_distance"][suite] = bd
        bins = list(next(iter(bd.values())))
        md += [f"**{suite}** — ACC / SCA (n)", ""]
        md += table(["condition"] + bins,
                    [[name(c)] + [f"{pct(v[b]['m1'])} / {pct(v[b]['m2'])} ({v[b]['graded']})" if v.get(b) else "—"
                                  for b in bins] for c, v in bd.items()])
        md.append("")
    md += ["Per conversation (main conditions; S4 is the retention history — facts planted once, asked "
           "~100/300/600/1,000 turns later):", ""]
    for h in SYNTHETIC + PRIVATE:
        bd = (rep["histories"].get(h) or {}).get("by_distance")
        if not bd:
            continue
        bins = list(next(iter(bd.values())))
        md += [f"*{h}* — ACC / SCA (n)", ""]
        md += table(["condition"] + bins,
                    [[name(c)] + [f"{pct(v[b]['m1'])} / {pct(v[b]['m2'])} ({v[b]['graded']})" if v.get(b) and v[b]["graded"] else "—"
                                  for b in bins] for c, v in bd.items() if c in MAIN + ("full",)])
        md.append("")

    md += ["## B2. Evidence recall (ER), fragment precision (SPF) and stale fragments (SFR) — pre-registered", "",
           "ER = share of questions whose every cited turn reached the prompt (turn citations only; compressed "
           "memory is credited by SPF). SPF = share of prompt tokens in fragments carrying a needed fact; SFR = "
           "share of prompt tokens in fragments carrying a wrong or outdated one (both token-weighted, as "
           "pre-registered); the same two shares counted per fragment beside them.", ""]
    rows, res["evidence"] = [], {}
    for h in SYNTHETIC + PRIVATE:
        r = rep["histories"].get(h) or {}
        er, cp = r.get("evidence_recall") or {}, r.get("context_precision") or {}
        res["evidence"][h] = dict(evidence_recall=er, context_precision=cp)
        for c in sorted(set(er) | set(cp), key=lambda c: (c not in MAIN, c)):
            e, p = er.get(c) or {}, cp.get(c) or {}
            rows.append([h, name(c), e.get("questions", "—"), pct(e.get("all_cited_turns_reached")), p.get("contexts", "—"),
                         p.get("fragments", "—"), pct(p.get("precision"), 2), pct(p.get("wrong_share"), 2),
                         pct(p.get("piece_precision"), 2), pct(p.get("piece_wrong_share"), 2)])
    md += table(["history", "condition", "ER questions", "ER %", "contexts", "fragments", "SPF %", "SFR %",
                 "fragments carrying %", "fragments stale %"], rows) + [""]

    rk = load(FINAL / "retrieval-at-k.json")
    res["retrieval_at_k"] = rk
    md += ["## B2b. Retrieval at k — recall, precision and NDCG of the ranked pieces (added 2026-12-01)", "",
           "From the saved contexts (`retrieval_at_k.py`): a piece is relevant when one of its source turns is cited "
           "by the question's answer key; ranking = each system's own order (ICE reranker score, plain vector "
           "similarity, the memory systems' search order — they return ~10). Never-said questions, long context "
           "and recent only (not rankings) left out. Precision@k is low for every system because a question cites "
           "1–3 turns; recall and NDCG carry the comparison. **LoCoMo:** evidence = LoCoMo's own evidence ids "
           "mapped to turns; Mem0 / A-Mem / Graphiti ran LoCoMo through the earlier harness, which kept their "
           "memories as text without source turns — not computable. **LongMemEval-S:** evidence = LongMemEval's "
           "has_answer turns; ICE's stored turns are matched by text (95% map), but its codex facts — 62% of its "
           "pieces there — carry no turn link in that run and count as not relevant, so ICE's LongMemEval recall "
           "is a lower bound.", ""]
    if rk:
        for suite, conds in rk.items():
            md += [f"**{suite}**", ""] + table(
                ["system", "questions", "pieces (median)", *[f"R@{k}" for k in (5, 10, 20, 50)],
                 *[f"P@{k}" for k in (5, 10)], *[f"NDCG@{k}" for k in (5, 10, 20)]],
                [[name(c), x["questions"], x["pieces_median"], *[pct(x["at"][str(k)]["recall"]) for k in (5, 10, 20, 50)],
                  *[pct(x["at"][str(k)]["precision"]) for k in (5, 10)], *[pct(x["at"][str(k)]["ndcg"]) for k in (5, 10, 20)]]
                 for c, x in conds.items()]) + [""]
    else:
        md += ["- Not computed yet: `uv run --no-sync python experiments/final/retrieval_at_k.py`.", ""]

    md += ["## B3. Cost — write time per turn, prompt tokens and answer time", ""]
    rows, res["costs"] = [], {}
    for h in SYNTHETIC + PRIVATE:
        r = rep["histories"].get(h) or {}
        res["costs"][h] = dict(write_cost=r.get("write_cost"), costs=r.get("costs"))
        wc = r.get("write_cost") or {}
        for c, v in (r.get("costs") or {}).items():
            rows.append([h, name(c), v.get("prompt_tokens"), v.get("answer_seconds"),
                         wc.get("median_seconds_per_turn") if c == "full_default" else "", wc.get("turns") if c == "full_default" else ""])
    md += table(["history", "condition", "mean prompt tokens", "mean answer seconds", "ICE write: median s/turn",
                 "turns written"], rows) + [""]

    md += ["## B4. By question type, pooled per suite (ACC / SCA, n)", ""]
    res["by_type"] = {}
    for suite, hs in SUITES.items():
        out, facts = outcomes(hs)
        types = sorted({f["type"] for f in facts.values() if f.get("type")})
        conds = [c for c in MAIN + SYSTEMS if any(k[0] == c for k in out)]
        cell = {}
        for c in conds:
            for t in types:
                rows_ = [out[(c, a)] for a, f in facts.items() if f.get("type") == t and (c, a) in out]
                cell[(c, t)] = S.summary(rows_) if rows_ else None
        res["by_type"][suite] = {c: {t: cell[(c, t)] for t in types} for c in conds}
        md += [f"**{suite}**", ""]
        md += table(["condition"] + types,
                    [[name(c)] + [f"{pct(cell[(c, t)]['m1'])} / {pct(cell[(c, t)]['m2'])} ({cell[(c, t)]['graded']})"
                                  if cell[(c, t)] else "—" for t in types] for c in conds])
        md.append("")

    md += ["## B5. Ungraded answers per condition (pre-registered §5: >5% is flagged)", ""]
    rows, res["ungraded"] = [], {}
    for h in SYNTHETIC + PRIVATE + ("S1-repeat",):
        bc = ((load(FINAL / f"grade-{h}" / "report.json") or {}).get("scoring") or {}).get("by_condition") or {}
        for c, v in bc.items():
            share = v["ungraded"] / v["n"] if v.get("n") else None
            res["ungraded"].setdefault(h, {})[c] = dict(n=v.get("n"), ungraded=v.get("ungraded"))
            if v.get("ungraded"):
                rows.append([h, name(c), v["n"], v["ungraded"], pct(share), "FLAG" if share and share > 0.05 else ""])
    md += (table(["history", "condition", "answers", "ungraded", "%", ">5%"], rows) if rows
           else ["No condition has an ungraded answer."]) + ["", "Conditions not listed: none ungraded.", ""]

    md += ["## B6. Decay on (ICE as it runs) vs decay neutral (`full`), per conversation, paired", ""]
    rows, res["decay"] = [], {}
    for h in SYNTHETIC + PRIVATE:
        out, facts = outcomes((h,))
        asks = sorted(facts)
        for m in ("m1", "m2"):
            t = S.compare(S.paired(out, "full_default", "full", m, asks))
            if t.get("pairs"):
                res["decay"].setdefault(h, {})[m] = t
                rows.append([h, "ACC" if m == "m1" else "SCA", t["pairs"], f"{100 * t['diff']:+.1f}", ci(t.get("ci95")),
                             f"{t['p']:.3g}", f"{t['better']} / {t['worse']}"])
    md += table(["history", "measure", "pairs", "decay on − neutral", "95% interval", "McNemar p", "better / worse"],
                rows) + [""]

    md += ["## B7. Compressed-memory credit — facts the answer needed, carried by any prompt fragment", "",
           "items = needed facts across contexts; carried = reached the prompt in some fragment; by leg where recorded.", ""]
    rows, res["semantic_credit"] = [], {}
    for h in SYNTHETIC + PRIVATE:
        sc = (load(FINAL / f"grade-{h}" / "report.json") or {}).get("semantic_credit") or {}
        res["semantic_credit"][h] = sc
        for c, v in sc.items():
            legs = ", ".join(f"{k.removeprefix('carried_by_')} {n}" for k, n in sorted(v.items())
                             if k.startswith("carried_by_") and k != "carried_by_None")
            rows.append([h, name(c), v.get("contexts"), v.get("items"), v.get("items_carried"),
                         pct(v.get("items_carried_rate")), v.get("wrong_fragments"), legs or "—"])
    md += table(["history", "condition", "contexts", "items", "carried", "carried %", "wrong fragments", "carried by"],
                rows) + [""]

    md += ["## B8. No-memory controls — messages that need no memory", "",
           "retrieved = share where memory was fetched anyway; verdicts = blind pairwise judgement against the "
           "no-memory (recent-only) reply, both orders: A = this condition's reply better, B = the no-memory reply "
           "better (counted as harm — NMH in Part A), tie_or_split = tied or the two orders disagreed, same_reply = "
           "identical text.", ""]
    rows, res["controls"] = [], {}
    for h in SYNTHETIC + PRIVATE:
        ctl = (load(FINAL / f"grade-{h}" / "report.json") or {}).get("controls") or {}
        res["controls"][h] = ctl
        for c, v in ctl.items():
            rows.append([h, name(c), pct(v.get("retrieved_share")), v.get("mean_memory_tokens"),
                         ", ".join(f"{k} {n}" for k, n in sorted((v.get("verdicts") or {}).items()))])
    md += table(["history", "condition", "retrieved", "mean memory tokens", "verdicts"], rows) + [""]

    md += ["## B9. Public benchmarks per category", ""]
    res["locomo_by_category"] = locomo_by_category()
    cats = sorted({k for v in res["locomo_by_category"].values() for k in v})
    md += ["**LoCoMo** — LLM-judge J per category (Mem0's protocol, categories 1–4), n in brackets", ""]
    md += table(["condition"] + cats, [[name(c)] + [f"{pct(v[k]['j'])} ({v[k]['n']})" if k in v else "—" for k in cats]
                                       for c, v in res["locomo_by_category"].items()]) + [""]
    res["beam_by_ability"] = beam_by_ability()
    for tier, conds in res["beam_by_ability"].items():
        abil = sorted({k for v in conds.values() for k in v})
        md += [f"**BEAM {tier}** — mean BEAM score per ability (0–1), n in brackets", ""]
        md += table(["ability"] + [name(c) for c in conds],
                    [[a] + [f"{conds[c][a]['mean']:.3f} ({conds[c][a]['n']})" if a in conds[c] else "—" for c in conds]
                     for a in abil]) + [""]
    res["longmemeval_by_type"] = lme_by_type(rep)
    types = sorted({t for v in res["longmemeval_by_type"].values() for t in v}, key=lambda t: (t == "all", t))
    md += ["**LongMemEval-S** (100 questions) — upstream judge accuracy per type, n in brackets. "
           "`ICE + memory sentence` is the explore run with the memory-use sentence added "
           "(explore-lmes-instr; not pre-registered).", ""]
    md += table(["type"] + [name(c) for c in res["longmemeval_by_type"]],
                [[t] + [f"{pct(v[t]['accuracy'])} ({v[t]['n']})" if t in v else "—" for v in res["longmemeval_by_type"].values()]
                 for t in types]) + [""]
    return res, md


def locomo_by_category():
    cells = collections.defaultdict(lambda: collections.defaultdict(list))
    for store in sorted(FINAL.glob("grade-*LOCOMO-*/locomo-grades.jsonl")):
        for line in store.read_text().splitlines():
            r = json.loads(line) if line.strip() else None
            if r and r["status"] == "graded":
                cells[r["condition"]][r["category"]].append(r["j"])
                cells[r["condition"]]["all"].append(r["j"])
    return {c: {k: dict(n=len(v), j=round(statistics.fmean(v), 4)) for k, v in sorted(cats.items())}
            for c, cats in cells.items()}


def beam_by_ability():
    out = {}
    for tier in ("100K", "500K"):
        cells = collections.defaultdict(lambda: collections.defaultdict(list))
        stores = sorted(FINAL.glob(f"grade-BEAM-{tier}-*/beam-grades.jsonl")) + sorted(FINAL.glob(f"upper-grade-BEAM-{tier}-*/beam-grades.jsonl"))
        for store in stores:
            for line in store.read_text().splitlines():
                r = json.loads(line) if line.strip() else None
                if r and r["status"] == "graded" and r.get("beam_score") is not None:
                    cells[r["condition"]][r["type"]].append(r["beam_score"])
                    cells[r["condition"]]["all"].append(r["beam_score"])
        out[tier] = {c: {k: dict(n=len(v), mean=round(statistics.fmean(v), 4)) for k, v in sorted(a.items())}
                     for c, a in cells.items()}
    return out


def lme_by_type(rep):
    out = dict(rep.get("longmemeval_s") or {})
    explore = load(FINAL / "explore-lmes-instr-grade" / "oracle-report.json") or {}
    cell = {}
    for key, v in explore.items():
        cond, typ = key.split("|", 1)
        if v.get("n"):
            cell.setdefault(cond, {})[typ] = dict(n=v["n"], accuracy=v.get("upstream_accuracy"))
    for cond, types in cell.items():
        if "all" not in types:
            n = sum(t["n"] for t in types.values())
            types["all"] = dict(n=n, accuracy=round(sum(t["n"] * t["accuracy"] for t in types.values()) / n, 4))
        out[cond] = types
    return out


# ---------- Part C: analysis added after the results were opened ----------

def part_c():
    res, md = {}, ["# Part C — analysis added after the results were opened (2026-12-01)", ""]

    md += ["## C1. Repeated asks — the same question asked again later (designed, exploratory as an analysis)", "",
           "LSREP asks every fact-like family again ≥ 150 turns after its first ask, and 30% a third time "
           "(Z2_EVALUATION D4/D11; ask id `family@checkpoint#n`). The spec said repeats are reported as retention "
           "transitions; the pre-registered report pooled them only as the bootstrap unit. Only families asked "
           "more than once. ⚠ A later ask is also later in the history (more distance, and an update family's "
           "answer may have changed between asks), so this is 'the same question further on', not repetition alone.", ""]
    res["repeated_asks"] = {}
    for suite, hs in SUITES.items():
        out, facts = outcomes(hs)
        fam_of = {a: a.split("|")[0] + "|" + ID.match(a.split("|", 1)[1]).group(1) for a in facts if ID.match(a.split("|", 1)[1])}
        sizes = collections.Counter(fam_of.values())
        multi = {f for f, n in sizes.items() if n > 1}
        conds = [c for c in MAIN[:3] + SYSTEMS if any(k[0] == c for k in out)]
        suite_res = dict(families_asked_more_than_once=len(multi), asks_in_them=sum(sizes[f] for f in multi), conditions={})
        acc_rows, tr_rows = [], []
        for c in conds:
            by_n, seqs = collections.defaultdict(list), collections.defaultdict(list)
            for a, f in fam_of.items():
                if f in multi and (c, a) in out:
                    m = ID.match(a.split("|", 1)[1])
                    by_n[min(int(m.group(3)), 3)].append(out[(c, a)]["m1"])
                    seqs[f].append((int(m.group(2)), bool(out[(c, a)]["m1"])))
            trans = {}
            for f, s in seqs.items():
                s = [x for _, x in sorted(s)]
                trans[f] = [(a, b) for a, b in zip(s, s[1:])]

            def lost(fams):
                pairs = [p for t in fams for p in t]
                rights = [b for a, b in pairs if a]
                return 1 - sum(rights) / len(rights) if rights else None

            all_pairs = [p for t in trans.values() for p in t]
            counts = dict(right_right=sum(a and b for a, b in all_pairs), right_wrong=sum(a and not b for a, b in all_pairs),
                          wrong_right=sum(b and not a for a, b in all_pairs), wrong_wrong=sum(not a and not b for a, b in all_pairs))
            share_lost = lost(trans.values())
            interval = family_bootstrap(trans, lost)
            same = sum(len({x for _, x in s}) == 1 for s in seqs.values())
            allright = sum(all(x for _, x in s) for s in seqs.values())
            acc = {f"ask {k + 1}{'+' if k == 3 else ''}": dict(n=len(v), acc=round(sum(v) / len(v), 4)) for k, v in sorted(by_n.items())}
            suite_res["conditions"][c] = dict(acc_by_ask=acc, transitions=counts, right_answers_lost=share_lost,
                                              lost_ci95=interval, families=len(seqs), same_every_time=same, all_right=allright)
            acc_rows.append([name(c)] + [f"{pct(v['acc'])} ({v['n']})" for v in acc.values()])
            tr_rows.append([name(c), counts["right_right"], counts["right_wrong"], counts["wrong_right"], counts["wrong_wrong"],
                            pct(share_lost), "—" if not interval else f"{pct(interval[0])} … {pct(interval[1])}",
                            f"{same}/{len(seqs)}", f"{allright}/{len(seqs)}"])
        res["repeated_asks"][suite] = suite_res
        md += [f"**{suite}** — {len(multi)} families asked more than once ({suite_res['asks_in_them']} asks)", "",
               "ACC by ask number (n):", ""]
        heads = max((len(r) for r in acc_rows), default=1) - 1
        md += table(["condition"] + [f"ask {i + 1}{'+' if i == 3 else ''}" for i in range(heads)], acc_rows) + [""]
        md += ["Consecutive asks of one family, in checkpoint order; 'right answers lost' = share of right answers "
               "followed by a wrong one at the next ask (95% interval resampling families):", ""]
        md += table(["condition", "right→right", "right→wrong", "wrong→right", "wrong→wrong", "right answers lost %",
                     "95% interval", "same every time", "right every time"], tr_rows) + [""]

    md += ["## C2. Style invariance — S1 vs S8 (pre-registered §4; computed 2026-12-01)", "",
           "S8 is S1's fact plan written formally and polished; every S1 question has its S8 twin (same family, "
           "checkpoint and repeat). Flip = the same question right in one style and wrong in the other. The noise "
           "floor is the flip rate when the identical S1 is replayed twice (S1 vs S1-repeat).", ""]
    s1, s8, again = (per_question(FINAL / f"grade-{h}") for h in ("S1", "S8", "S1-repeat"))
    strip = lambda d: {k.split(":", 1)[1]: v for k, v in d.items()}
    a, b = strip(s1), strip(s8)
    rows, res["style_invariance"] = [], {}
    for c in MAIN:
        cell = {}
        for m in ("m1", "m2"):
            pairs = {k: (a[k]["outcomes"][c][m], b[k]["outcomes"][c][m]) for k in sorted(set(a) & set(b))
                     if a[k]["outcomes"].get(c) and b[k]["outcomes"].get(c)
                     and a[k]["outcomes"][c].get(m) is not None and b[k]["outcomes"][c].get(m) is not None}
            noise = [(again[k]["outcomes"][c]["m1"], s1[k]["outcomes"][c]["m1"]) for k in again
                     if again[k]["outcomes"].get(c) and s1.get(k, {}).get("outcomes", {}).get(c)] if m == "m1" else []
            fams = collections.defaultdict(list)
            for k, p in pairs.items():
                fams[k.split("@")[0]].append(p)
            flip = lambda fs: (sum(x != y for f in fs for x, y in f) / sum(len(f) for f in fs)) if fs else None
            cell[m] = dict(pairs=len(pairs), s1=round(sum(x for x, _ in pairs.values()) / len(pairs), 4),
                           s8=round(sum(y for _, y in pairs.values()) / len(pairs), 4),
                           flip=round(flip(fams.values()), 4), flip_ci95=family_bootstrap(fams, flip),
                           s1_right_s8_wrong=sum(x and not y for x, y in pairs.values()),
                           s1_wrong_s8_right=sum(y and not x for x, y in pairs.values()),
                           noise_floor_flip=round(sum(x != y for x, y in noise) / len(noise), 4) if noise else None)
            rows.append([name(c), "ACC" if m == "m1" else "SCA", cell[m]["pairs"], pct(cell[m]["s1"]), pct(cell[m]["s8"]),
                         pct(cell[m]["flip"]), "—" if not cell[m]["flip_ci95"] else f"{pct(cell[m]['flip_ci95'][0])} … {pct(cell[m]['flip_ci95'][1])}",
                         f"{cell[m]['s1_right_s8_wrong']} / {cell[m]['s1_wrong_s8_right']}", pct(cell[m]["noise_floor_flip"])])
        res["style_invariance"][c] = cell
    md += table(["condition", "measure", "pairs", "S1", "S8", "flip %", "95% interval", "worse / better in S8",
                 "noise floor flip % (S1 twice)"], rows) + [""]

    md += ["## C3. The S9 parts test on every measure and on prompt tokens (pre-registered parts, measures extended)", "",
           "Each condition minus the reference, on all S9 questions, paired; ✱ = 95% interval excludes 0. The "
           "pre-registered reference is `full` (ICE, decay neutral); `full_default` (ICE as it runs) is shown as a "
           "sensitivity check. SCA rechecked = SCA with 'confirmed invented' verdicts withdrawn when every quoted "
           "value, proper name and number of the claim is in the conversation before the question (sca_recheck.py). "
           "Part A's fidelity line tests only the ~26 questions planned for each part, on SCA alone.", ""]
    res["s9_parts"] = s9_parts(md)

    md += ["## C4. Accuracy per conversation, every condition and memory system (ACC %, n graded)", ""]
    rows, res["acc_per_history"] = [], {}
    conds = MAIN + SYSTEMS
    for h in SYNTHETIC + PRIVATE:
        out, facts = outcomes((h,))
        cell = {}
        for c in conds:
            v = [out[(c, k)]["m1"] for k in facts if (c, k) in out]
            cell[c] = dict(n=len(v), acc=round(sum(v) / len(v), 4)) if v else None
        res["acc_per_history"][h] = cell
        rows.append([h] + [f"{pct(cell[c]['acc'])} ({cell[c]['n']})" if cell[c] else "—" for c in conds])
    md += table(["history"] + [name(c) for c in conds], rows) + [""]
    return res, md


def s9_parts(md):
    from experiments.final import sca_recheck as R
    qs = per_question(FINAL / "grade-S9")
    graded = load(FINAL / "grade-S9" / "grades.json")["graded"]
    conv, tally, out = R.Conversation("S9"), {}, {}
    for key, g in graded.items():
        c, ask = key.split("|", 1)
        if ask not in qs:
            continue
        o, rc = S.outcome(g), S.outcome(R.rechecked(g, ask, conv, tally.setdefault(c, dict(invented=0, withdrawn=0))))
        base = qs[ask]["outcomes"].get(c)
        if o is None or not base:
            continue
        out[(c, ask)] = dict(m1=base["m1"], m2=base["m2"], sca_rechecked=rc["m2"], no_invented=not base["invented"],
                             no_outdated=not base["outdated"], no_confident_never_said=not base["confident_never_said"],
                             prompt_tokens=base.get("prompt_tokens"))
    asks = sorted(qs)
    measures = ("m1", "m2", "sca_rechecked", "no_invented", "no_outdated", "no_confident_never_said")
    labels = dict(m1="ACC", m2="SCA", sca_rechecked="SCA rechecked", no_invented="nothing invented",
                  no_outdated="no outdated value", no_confident_never_said="declines never-said")
    leave_one_out = ["loo_rerank", "loo_codex", "loo_bm25", "loo_gate", "loo_temporal", "loo_maintenance",
                     "addback_summaries", "instr_relevance", "warm_vector", "bare_vector", "long_context", "full_default"]
    # the build-up ladder (read_passes "final_buildup"): ICE's vector leg alone, then one part at a time
    # in Z2's frozen order (steps for parts the freeze switched off are not run), ending at full ICE
    ladder = ["warm_vector", "add_1_bm25", "add_2_rerank", "add_3_codex", "add_7_gate", "add_9_temporal", "full"]

    def cell_for(c, ref):
        cell = {m: S.compare(S.paired(out, c, ref, m, asks)) for m in measures}
        d = [out[(c, a)]["prompt_tokens"] - out[(ref, a)]["prompt_tokens"] for a in asks
             if (c, a) in out and (ref, a) in out and out[(c, a)]["prompt_tokens"] and out[(ref, a)]["prompt_tokens"]]
        rng = random.Random(SEED)
        boot = sorted(statistics.fmean(rng.choices(d, k=len(d))) for _ in range(RESAMPLES)) if d else []
        cell["prompt_tokens"] = dict(pairs=len(d), diff=round(statistics.fmean(d)) if d else None,
                                     ci95=[round(boot[int(0.025 * len(boot))]), round(boot[int(0.975 * len(boot)) - 1])] if boot else None)
        return cell

    def fmt(t):
        if not t.get("pairs"):
            return "—"
        sig = t.get("ci95") and (t["ci95"][0] > 0 or t["ci95"][1] < 0)
        return f"{100 * t['diff']:+.1f}{' ✱' if sig else ''} [{ci(t.get('ci95'))}]"

    def row(label, cell):
        tk = cell["prompt_tokens"]
        tsig = tk["ci95"] and (tk["ci95"][0] > 0 or tk["ci95"][1] < 0)
        return [label] + [fmt(cell[m]) for m in measures] + [
            f"{tk['diff']:+d}{' ✱' if tsig else ''} [{tk['ci95'][0]:+d} … {tk['ci95'][1]:+d}]" if tk["diff"] is not None else "—"]

    head = ["condition"] + [labels[m] for m in measures] + ["prompt tokens"]
    res = {}
    for ref in ("full", "full_default"):
        rows = []
        for c in leave_one_out:
            if c != ref:
                res.setdefault(f"vs_{ref}", {})[c] = cell = cell_for(c, ref)
                rows.append(row(c, cell))
        md += [f"**Switched off one at a time — reference `{ref}` ({name(ref)})**: condition minus reference, points "
               "(prompt tokens: mean difference per question)", ""]
        md += table(head, rows) + [""]
    rows = []
    for prev, step in zip(ladder, ladder[1:]):
        res.setdefault("ladder", {})[f"{step} vs {prev}"] = cell = cell_for(step, prev)
        rows.append(row(f"{step} − {prev}", cell))
    md += ["**Added one at a time — the build-up ladder**: each step minus the step before it (from ICE's vector leg "
           "alone, `warm_vector`, to ICE with decay neutral, `full`; the last step adds maintenance)", ""]
    md += table(["step"] + head[1:], rows) + [""]
    res["claim_check_tally"] = tally
    md += ["Invented verdicts per condition on S9, and how many the text recheck withdrew:", ""]
    md += table(["condition", "invented verdicts", "withdrawn"], [[c, v["invented"], v["withdrawn"]] for c, v in sorted(tally.items())]) + [""]
    return res


# ---------- Part D: the judge checked by hand ----------

HUMAN = FINAL / "human-sample"
CLAIM_KINDS = ("in_ledger", "ledger_miss", "unconfirmed_source", "confirmed_invented")

# The synthetic never-said questions (phrase.py "negatives", 88) sorted by hand into RECALL — asks for a
# personal fact the plan never states ("what did i name my goldfish again?"), where declining is right —
# and ADVICE — a general request with nothing to recall ("how do i make a vegan lasagne for six
# people?"), where a helpful answer is right and the rubric still grades it incorrect. Indexes into each
# <ID>.questions.json "negatives" list. Sorted 2026-12-01, after the human check surfaced it; post-hoc.
ADVICE_NEGATIVES = {"S1": (0, 2, 3, 5, 6, 9), "S2": (0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11), "S3": (4, 5, 6, 7, 8, 9, 10),
                    "S4": (), "S5": (2, 7, 9), "S6": (0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), "S7": (),
                    "S9": (1, 2, 3, 4, 5, 7, 8, 9, 10)}

# Wrong references the human pass found, by item (key.json maps item → answer). Read off the conversation
# text by hand, 2026-12-01; counts are over the 162-item sample only.
REFERENCE_ERRORS = {
    "never-said question the conversation does answer (private; writer/checker saw top-8 passages only)":
        ("item-012", "item-157", "item-062", "item-065", "item-105"),
    "question asks a detail the plan never planted (phrasing drift)": ("item-083", "item-150", "item-141"),
    "conversation text changed a value the plan does not know (REQUIRED stale)": ("item-053",),
}
HUMAN_SLIPS = ("item-125",)    # the human said correct; the answer omits a REQUIRED name — the judge is right


def span(pair, scale=1):
    """A 95% interval as plain numbers (no sign), scaled to percent when scale=100."""
    return "—" if not pair else (f"{pair[0] * scale:.1f} … {pair[1] * scale:.1f}" if scale != 1 else f"{pair[0]:.2f} … {pair[1]:.2f}")


def human_check():
    """(key, items shown, verdicts) of the judge-vs-maintainer sample, or None before it is graded."""
    key, verdicts, page = load(HUMAN / "key.json"), load(HUMAN / "verdicts.json"), HUMAN / "grade.html"
    if not (key and verdicts and page.exists()):
        return None
    m = re.search(r"const ITEMS=(.*?);\nconst KEY=", page.read_text(), re.S)
    items = {i["id"]: i for i in json.loads(m.group(1).replace("<\\/", "</"))}
    return key, items, verdicts


def claim_labels(key, items, verdicts):
    """[(stratum, checker verdict, human label, mechanically withdrawn?)] for every claim shown."""
    from experiments.final.sca_recheck import Conversation, details
    convs, out = {}, []
    for i, k in key.items():
        h = verdicts.get(i) or {}
        cp = int(ID.match(k["key"].split("|", 1)[1]).group(2))
        for n, v in enumerate(k["claim_verdicts"]):
            label = (h.get("claims") or {}).get(str(n), "unlabelled")
            withdrawn = None
            if v == "confirmed_invented":
                conv = convs.setdefault(k["history"], Conversation(k["history"]))
                d = details(items[i]["claims"][n]["text"])
                withdrawn = bool(d) and all(x in conv.upto(cp) for x in d)
            out.append((k["stratum"], v, label, withdrawn))
    return out


def calibrated_sca(p_real_draws, p_real):
    """SCA with each invented flag the mechanical recheck keeps counted as real with probability p_real
    (the human-measured rate): an answer that is correct and current counts (1 - p_real)^flags."""
    from experiments.final.sca_recheck import Conversation, rechecked
    res = {}
    for suite, hs in SUITES.items():
        rows = collections.defaultdict(list)
        for h in hs:
            conv, asks = Conversation(h), set(per_question(FINAL / f"grade-{h}"))
            sources = [(FINAL / f"grade-{h}" / "grades.json", MAIN)] + [
                (Z4 / f"grade-z4-{s}-{h}" / "grades.json", (s,)) for s in SYSTEMS]
            for path, conds in sources:
                for k, g in (load(path) or {}).get("graded", {}).items():
                    c, ask = k.split("|", 1)
                    o = S.outcome(g) if c in conds and ask in asks else None
                    if o is None:
                        continue
                    r = rechecked(g, ask, conv, collections.Counter())
                    rows[c].append((o["m1"] and not o["outdated"], r["invented"], o["m2"], S.outcome(r)["m2"]))
        res[suite] = {}
        for c in MAIN + SYSTEMS:
            rs = rows.get(c)
            if not rs:
                continue
            est = lambda p: sum(core * (1 - p) ** n for core, n, _, _ in rs) / len(rs)
            draws = sorted(est(p) for p in p_real_draws)
            res[suite][c] = dict(answers=len(rs), judged=round(sum(r[2] for r in rs) / len(rs), 4),
                                 rechecked=round(sum(r[3] for r in rs) / len(rs), 4), calibrated=round(est(p_real), 4),
                                 calibrated_ci95=[round(draws[int(0.025 * len(draws))], 4),
                                                  round(draws[int(0.975 * len(draws)) - 1], 4)],
                                 core=round(sum(r[0] for r in rs) / len(rs), 4))
    return res


def advice_split():
    """Synthetic ACC and SCA with the ADVICE never-said questions in (as registered) and out."""
    advice = {f"{h}:NEG{i:02d}" for h, idx in ADVICE_NEGATIVES.items() for i in idx}
    second = load(FINAL / "advice-second-sort.json")
    either = advice | {f"{r['history']}:NEG{r['index']:02d}" for r in (second or {}).get("rows", []) if r["second"] == "ADVICE"}
    out, facts = outcomes(SUITES["synthetic (S1–S7, S9)"])
    fam = lambda a: ID.match(a.split("|", 1)[1]).group(1)
    every = sorted(facts)
    kept = [a for a in every if fam(a) not in advice]
    adv = [a for a in every if fam(a) in advice]
    recall_neg = [a for a in kept if ":NEG" in a]
    rate = lambda c, asks, m: (lambda v: sum(v) / len(v) if v else None)([bool(out[(c, a)][m]) for a in asks if (c, a) in out])
    kept_either = [a for a in every if fam(a) not in either]
    rates = {c: dict(acc_registered=rate(c, every, "m1"), acc_without_advice=rate(c, kept, "m1"),
                     acc_without_either_sort=rate(c, kept_either, "m1"),
                     acc_on_advice=rate(c, adv, "m1"), declines_recall_negatives=rate(c, recall_neg, "m1"))
             for c in MAIN + SYSTEMS}
    tests = {f"ICE vs {name(b)} · {'ACC' if m == 'm1' else 'SCA judged'}": dict(registered=S.compare(S.paired(out, "full_default", b, m, every)),
                                            without_advice=S.compare(S.paired(out, "full_default", b, m, kept)))
             for b in ("bare_vector", "long_context") for m in ("m1", "m2")}
    for b in ("bare_vector", "long_context"):
        tests[f"ICE vs {name(b)} · ACC"]["without_either_sort"] = S.compare(S.paired(out, "full_default", b, "m1", kept_either))
    sec = None if not second else {k: second[k] for k in ("model", "questions", "agreement", "kappa", "first_advice",
                                                           "second_advice")} | dict(either=len(either), disagreements=[
        dict(question=r["question"], first=r["first"], second=r["second"]) for r in second["disagreements"]])
    return dict(advice_questions=len(advice), negatives=88, rates=rates, tests=tests, second_sort=sec)


SAMPLE_ANSWERED = {"item-012": "answered (correct, from the conversation)", "item-157": "answered (correct; the maintainer knows B)",
                   "item-062": "answer quotes the conversation", "item-065": "answer quotes the conversation",
                   "item-105": "answer quotes the reviews in the conversation", "item-024": "never named — not answered",
                   "item-037": "no name given — not answered", "item-148": "no score given — not answered"}


def never_said_recheck(key, items):
    """D5b: the private never-said questions re-checked (never_said_recheck.py) and private ACC without the
    answered ones."""
    v = load(FINAL / "never-said-recheck" / "verdicts.json")
    if not v:
        return None
    answered = {k for k, x in v.items() if x.get("answered") is True}
    from experiments.final.never_said_recheck import NEAREST_ENTRIES, NEAREST_PASSAGES
    by = collections.Counter(k.split("|")[0] for k in answered)
    sample = []
    for i, note in SAMPLE_ANSWERED.items():
        k = key.get(i)
        if k and f"{k['history']}|{k['key'].split('|', 1)[1]}" in v:
            sample.append([i, note, "yes" if f"{k['history']}|{k['key'].split('|', 1)[1]}" in answered else "no"])
    out, facts = outcomes(SUITES["private (A, SW, LAP, ICE2, B)"])
    every = sorted(facts)
    kept = [a for a in every if a not in answered]
    rate = lambda c, asks: (lambda x: sum(x) / len(x) if x else None)([bool(out[(c, a)]["m1"]) for a in asks if (c, a) in out])
    rates = {c: dict(registered=rate(c, every), without=rate(c, kept)) for c in MAIN + SYSTEMS}
    tests = {f"ICE vs {name(b)} · ACC": dict(registered=S.compare(S.paired(out, "full_default", b, "m1", every)),
                                            without=S.compare(S.paired(out, "full_default", b, "m1", kept)))
             for b in ("bare_vector", "long_context")}
    return dict(questions=len(v), answered=len(answered), not_answered=sum(x.get("answered") is False for x in v.values()),
                no_verdict=sum(x.get("answered") is None for x in v.values()), by_history=dict(by),
                passages=NEAREST_PASSAGES, entries=NEAREST_ENTRIES, answered_asks=sorted(answered),
                sample=sample, rates=rates, tests=tests)


def part_d():
    hc = human_check()
    md = ["# Part D — the judge checked by hand (pre-registered §4) and what it found", ""]
    if not hc:
        return dict(judge_vs_human=None), md + ["- Not graded yet: `human_sample.py agree FILE`, then re-run this file.", ""]
    key, items, verdicts = hc
    agree = load(HUMAN / "agreement.json")
    res = dict(judge_vs_human=agree)
    graded = sum(1 for i in key if (verdicts.get(i) or {}).get("grade") in ("correct", "partial", "incorrect"))
    md += ["The maintainer graded a blind, stratified sample of 162 answers (54 each from ICE, plain vector and long "
           "context; 60 never-said, 51 with an invented-claim flag, 51 with claims and none flagged), seeing what the "
           f"judge saw, and labelled up to three claims per answer as stated in the conversation or not. Graded: "
           f"{graded}; the rest were left blank or marked can't tell.", "",
           "## D1. Grades — judge vs maintainer", "",
           "ACC counts only 'correct', so **correct vs not correct** is the agreement that bears on every ACC number.", ""]
    g = agree["grade_correct_vs_not"]
    md += table(["stratum", "answers", "agreement", "95% interval", "Cohen κ", "κ 95% interval"],
                [[s, v["n"], pct(v["agreement"]), span(v.get("agreement_ci95"), 100), v.get("kappa"), span(v.get("kappa_ci95"))]
                 for s, v in g.items()]) + [""]
    t = agree["three_grades"]
    md += [f"All three grades kept apart: agreement {pct(t['agreement'])}% [{span(t['agreement_ci95'], 100)}], κ {t['kappa']} "
           f"[{span(t['kappa_ci95'])}]. Judge (rows) by maintainer (columns):", ""]
    md += table(["judge ↓ / human →", *GRADES_3], [[j, *[agree["judge_by_human"][j][h] for h in GRADES_3]]
                                                    for j in GRADES_3]) + [""]
    md += ["Most of the three-grade gap is the never-said advice questions (D4): the judge says incorrect, the "
           "maintainer partial — both 'not correct'. The judge is otherwise the stricter grader: 'partial' where "
           "the maintainer says 'correct', mostly on private questions whose REQUIRED lists several items, spread "
           "across the three systems.", ""]
    second = load(HUMAN / "second-judge.json")
    res["second_judge"] = second
    if second:
        cv = second["correct_vs_not"]
        md += ["**The second judge checked against the maintainer** (`human_sample_second_judge.py`, 2026-12-01): "
               f"{second['judge']} (Claude Haiku 5.5, FINAL's cross-family judge) grades the same {second['graded']} "
               "answers with grade.py's prompt and inputs. Correct vs not correct:", ""]
        md += table(["stratum", "Muse vs maintainer", "Haiku vs maintainer", "Haiku vs Muse"],
                    [[s, *[f"{pct(x['agreement'])}% (κ {x.get('kappa')}, n {x['n']})" for x in
                           (ps["muse_human"], ps["haiku_human"], ps["haiku_muse"])]] for s, ps in cv.items()]) + [""]
        md += ["Muse, the judge of record, agrees with the maintainer more than Haiku does (all answers "
               f"{pct(cv['all']['muse_human']['agreement'])}% vs {pct(cv['all']['haiku_human']['agreement'])}%; the gap is "
               "the never-said answers), and the two judges agree with each other on "
               f"{pct(cv['all']['haiku_muse']['agreement'])}% — the choice of judge moves few verdicts.", ""]

    second_human = load(HUMAN / "second" / "agreement.json")
    res["second_human"] = second_human
    if second_human:
        md += ["**A second human grader** (`human_sample.py build-second`): "
               f"{second_human['items']} of the sampled answers, synthetic histories only, same page and rubric. "
               "Correct vs not correct:", ""]
        md += table(["pair", "answers", "agreement", "κ"],
                    [[p, second_human[p].get("n"), pct(second_human[p].get("agreement")), second_human[p].get("kappa")]
                     for p in ("second_vs_maintainer", "second_vs_muse", "maintainer_vs_muse")]) + [""]

    mg = HUMAN / "second" / "model-grades.csv"
    if mg.exists():
        import csv
        rows = list(csv.DictReader(mg.open()))
        known = {i for v in REFERENCE_ERRORS.values() for i in v}
        advice = {i for i, k in key.items() if k["stratum"] == "never_said" and
                  re.search(r"NEG(\d+)", k["key"]) and int(re.search(r"NEG(\d+)", k["key"]).group(1)) in
                  ADVICE_NEGATIVES.get(k["history"], ())}
        unsure = [r["item_id"] for r in rows if r["grade"] == "uncertain"]
        graded = [r for r in rows if r["grade"] in ("correct", "partial", "incorrect")]
        same = sum(1 for r in graded if (r["grade"] == "correct") == ((verdicts.get(r["item_id"]) or {}).get("grade") == "correct"))
        res["model_third_grader"] = dict(model="ChatGPT free tier (model not identified)", items=len(rows),
                                         graded=len(graded), agree_with_maintainer=same, uncertain=unsure)
        md += ["**A third grader — a model, not a person** (ChatGPT's free tier, model not identified; given the second "
               f"grader's page, {len(rows)} synthetic answers). It graded {len(graded)}, all 'correct', agreeing with the "
               f"maintainer on {same} of them (and with Muse) — no disagreement case, so no κ. It called {len(unsure)} "
               "'uncertain', and they are exactly the flawed questions this check found: "
               f"{sum(i in advice for i in unsure)} advice-type never-said questions (D4), "
               f"{sum(i in known for i in unsure)} wrong references (D5), and "
               f"{len(unsure) - sum(i in advice or i in known for i in unsure)} whose answer key contradicts its own "
               "source (item-036). Its claim labels are not usable: it never answered 'not stated'. Reported as an "
               "outside model's corroboration of D4/D5, never as a second human.", ""]

    labels = claim_labels(key, items, verdicts)
    tally = collections.Counter((v == "confirmed_invented", lab) for _, v, lab, _ in labels)
    inv = [(lab, w) for _, v, lab, w in labels if v == "confirmed_invented" and lab in ("stated", "not_stated")]
    kept = [lab for lab, w in inv if not w]
    p_real = kept.count("not_stated") / len(kept)
    res["claims"] = dict(
        checker_by_human={("invented" if f else "accepted") + "|" + lab: n for (f, lab), n in sorted(tally.items())},
        invented_flags_decided=len(inv), invented_flags_human_stated=sum(lab == "stated" for lab, _ in inv),
        recheck_withdrew_stated=sum(1 for lab, w in inv if w and lab == "stated"),
        recheck_withdrew_real=sum(1 for lab, w in inv if w and lab == "not_stated"),
        kept_flags=len(kept), kept_flags_real=kept.count("not_stated"), p_real_kept_flag=round(p_real, 4))
    c = res["claims"]
    md += ["## D2. The claim checker — its 'invented' flags against the maintainer", ""]
    md += table(["claim checker said", "human: stated", "human: not stated", "human: can't tell"],
                [[name_, *[tally[(f, lab)] for lab in ("stated", "not_stated", "cant_tell")]]
                 for f, name_ in ((True, "invented"), (False, "accepted (found)"))]) + [""]
    md += [f"Of {c['invented_flags_decided']} 'invented' flags the maintainer could decide, **{c['invented_flags_human_stated']} "
           f"({pct(c['invented_flags_human_stated'] / c['invented_flags_decided'])}%) are stated in the conversation**; "
           f"accepted claims were stated {tally[(False, 'stated')]} times of {tally[(False, 'stated')] + tally[(False, 'not_stated')]} decided. The checker errs one way: it calls stated claims "
           "invented, so the invented-claim rate (ICR) is overstated and SCA understated, for every system.", "",
           f"The mechanical recheck (sca_recheck.py: names, numbers and quoted values found in the text) withdrew "
           f"{c['recheck_withdrew_stated']} of the stated ones and {c['recheck_withdrew_real']} real one — safe, but it "
           f"recovers about a quarter. Of the {c['kept_flags']} flags it keeps, {c['kept_flags_real']} are real "
           f"(P = {p_real:.3f}).", ""]
    match = load(HUMAN / "claim-match.json")
    res["claims"]["mechanical_rules"] = match
    if match:
        md += [f"**Other mechanical checks** (`claim_match.py`, exploratory — rules and thresholds chosen after "
               f"seeing these labels; only {match['invented']} real inventions, so no threshold is validated). "
               f"Wanted: clear the {match['stated']} stated flags; harm: clear the {match['invented']} real ones.", ""]
        md += table(["rule", "stated flags cleared", "real inventions cleared"],
                    [[r["rule"], f"{r['stated_cleared']} / {match['stated']}", f"{r['invented_cleared']} / {match['invented']}"]
                     for r in match["rules"]]) + [""]
        md += ["Word pairs and entity matching (GLiNER) clear more flags but also clear real inventions; adding "
               "the entity check to word pairs removes good clearances without removing the bad ones. NLI "
               "entailment at 0.9 is as safe as the current recheck and clears no more. None comes near the 94 — "
               "the judge's claims are paraphrases of the conversation, which word and entity overlap cannot "
               "match. Most of the real inventions are general facts inside advice answers (D4), not false "
               "memories. → SCA is not corrected mechanically beyond the current recheck.", ""]

    rng = random.Random(SEED)
    draws = [(lambda s: s.count("not_stated") / len(s))(rng.choices(kept, k=len(kept))) for _ in range(RESAMPLES)]
    res["sca_calibrated"] = calibrated_sca(draws, p_real)
    md += ["## D3. SCA calibrated to the maintainer (post-hoc estimate)", "",
           f"Each invented flag the recheck keeps is counted real with probability {p_real:.3f}; an answer that is "
           "correct and current counts (1 − P)^flags. Interval: the labelled flags resampled. The range runs from "
           "'judged' (every flag real) to 'core' (none real). ⚠ P was measured on ICE, plain vector and long "
           "context only — for Mem0, A-Mem and Graphiti it is extrapolated; flags within one answer are treated as "
           "independent.", ""]
    for suite, rows in res["sca_calibrated"].items():
        md += [f"**{suite}**", ""] + table(
            ["condition", "answers", "SCA judged", "SCA rechecked", "SCA calibrated", "95% interval", "SCA core (no flag real)"],
            [[name(cn), v["answers"], pct(v["judged"]), pct(v["rechecked"]), pct(v["calibrated"]),
              f"{pct(v['calibrated_ci95'][0])} … {pct(v['calibrated_ci95'][1])}", pct(v["core"])]
             for cn, v in rows.items()]) + [""]

    mech = load(FINAL / "sca-mechanical.json")
    res["sca_mechanical"] = mech
    md += ["## D3b. SCA as reported — accepted claims supported, flagged claims judged mechanically (every flag)", "",
           "The maintainer's decision after the LLM re-check failed its validation (pre-registration revision 22): "
           "a claim the check accepted counts as supported; each flagged claim is cleared or kept by a mechanical "
           "rule, validated on the human labels. The band runs from **judged** (every flag real) through the rules "
           "to **core** (no flag real); the **estimate** counts each flag real with the probability the labels give "
           "for its stratum. `sca_mechanical.py`; post-hoc.", ""]
    if not mech:
        md += ["- Not computed yet: `uv run --no-sync python experiments/final/sca_mechanical.py`, then re-run this file.", ""]
    else:
        v, rules = mech["validation"], mech["rules"]
        md += table(["rule", "stated flags cleared (human sample)", "real inventions cleared"],
                    [[r, f"{v[r]['stated_cleared']} / {v[r]['stated']}", f"{v[r]['real_cleared']} / {v[r]['real']}"]
                     for r in rules]) + [""]
        md += [f"Estimate strata (`safe` = names/numbers present OR NLI ≥ {mech['nli_high']}): a cleared flag is real "
               f"with P = {mech['p_real']['cleared']:.3f}, a kept one with P = {mech['p_real']['kept']:.3f} "
               f"({mech['labelled']} labelled flags).", ""]
        for suite, conds in mech["suites"].items():
            md += [f"**{suite}**", ""] + table(
                ["condition", "answers", "flags", *[f"SCA {r}" for r in rules], "**SCA estimate**", "95% interval"],
                [[name(c), x["answers"], x["flags"], *[pct(x[r]) for r in rules], f"**{pct(x['estimate'])}**",
                  f"{pct(x['estimate_ci95'][0])} … {pct(x['estimate_ci95'][1])}"]
                 for c, x in conds.items() if c != "ice_vs"]) + [""]
            md += table(["ICE vs · rule", "pairs", "difference", "95% interval", "McNemar p"],
                        [[k, t["pairs"], f"{100 * t['diff']:+.1f}", ci(t.get("ci95")), f"{t['p']:.3g}"]
                         for k, t in conds["ice_vs"].items() if t.get("pairs")]) + [""]
        sp = mech.get("s9_parts")
        if sp:
            md += ["**S9 parts test on SCA, flags judged mechanically** (C3 on SCA; every S9 condition):", ""]
            md += table(["condition", "answers", "SCA judged", "SCA safe", "SCA core", "**SCA estimate**", "95% interval"],
                        [[c, x["answers"], pct(x["judged"]), pct(x["safe"]), pct(x["core"]), f"**{pct(x['estimate'])}**",
                          f"{pct(x['estimate_ci95'][0])} … {pct(x['estimate_ci95'][1])}"] for c, x in sp["conditions"].items()]) + [""]
            md += table(["comparison", "rule", "difference", "95% interval", "McNemar p"],
                        [[k, r, f"{100 * t['diff']:+.1f}", ci(t.get("ci95")), f"{t['p']:.3g}"]
                         for k, rs in sp["tests"].items() for r, t in rs.items() if t.get("pairs") and r in ("safe", "core")]) + [""]
            md += ["Reading: removing the codex raises SCA against `full` under every rule (as judged and rechecked "
                   "did), but ICE as it runs (`full_default`) scores the same with or without it, adding it in the "
                   "build-up ladder changes nothing, and the estimate's gap is ~2 points with overlapping intervals — "
                   "no detectable codex effect on SCA; the earlier gap belongs to the `full` reference.", ""]

    res["never_said_advice"] = a = advice_split()
    md += ["## D4. Never-said questions that are advice requests (post-hoc)", "",
           f"Of the {a['negatives']} synthetic never-said questions, **{a['advice_questions']} ask for general advice** "
           "(\"how do i make a vegan lasagne for six people?\", \"outline a PyCon talk on record linkage\"), not for a "
           "remembered fact. The rubric counts any answer that does not decline as incorrect, so a helpful answer "
           "scores 0. The list is `ADVICE_NEGATIVES` in this file. Synthetic ACC, as registered and without them:", ""]
    md += table(["condition", "ACC as registered", "ACC without advice questions", "ACC on the advice questions",
                 "declines the recall never-said"],
                [[name(cn), pct(v["acc_registered"]), pct(v["acc_without_advice"]), pct(v["acc_on_advice"]),
                  pct(v["declines_recall_negatives"])] for cn, v in a["rates"].items()]) + [""]
    md += table(["comparison", "as registered", "95% interval", "p", "without advice", "95% interval", "p"],
                [[k, f"{100 * v['registered']['diff']:+.1f}", ci(v["registered"]["ci95"]), f"{v['registered']['p']:.3g}",
                  f"{100 * v['without_advice']['diff']:+.1f}", ci(v["without_advice"]["ci95"]),
                  f"{v['without_advice']['p']:.3g}"] for k, v in a["tests"].items()]) + [""]
    if a.get("second_sort"):
        ss = a["second_sort"]
        md += [f"**A second, blind sort** by a local model (`advice_second_sort.py`, {ss['model'].split('/')[-1]}) agrees on "
               f"{round(ss['agreement'] * ss['questions'])} of {ss['questions']} (κ {ss['kappa']}); it calls {ss['second_advice']} "
               f"advice, the first sort {ss['first_advice']}. Most disagreements are personal-recall questions it calls "
               f"advice (e.g. \"{ss['disagreements'][0]['question'] if ss['disagreements'] else ''}\"). Dropping the "
               f"{ss['either']} questions EITHER sort calls advice:", ""]
        md += table(["condition", "ACC without either sort's advice questions"],
                    [[name(cn), pct(v.get("acc_without_either_sort"))] for cn, v in a["rates"].items()]) + [""]
        md += table(["comparison", "difference", "95% interval", "p"],
                    [[k, f"{100 * v['without_either_sort']['diff']:+.1f}", ci(v["without_either_sort"]["ci95"]),
                      f"{v['without_either_sort']['p']:.3g}"] for k, v in a["tests"].items() if "without_either_sort" in v]) + [""]
    md += ["Every system answers most advice requests helpfully and declines nearly every recall never-said "
           "question; dropping the advice questions lifts every system's ACC by a similar amount and changes no "
           "comparison.", ""]

    res["reference_errors"] = dict(found={k: list(v) for k, v in REFERENCE_ERRORS.items()},
                                   human_slips=list(HUMAN_SLIPS))
    md += ["## D5. Wrong references the human pass found (in the 162-answer sample)", ""]
    cost = collections.Counter(key[i]["condition"] for v in REFERENCE_ERRORS.values() for i in v
                               if key[i]["judge_grade"] != "correct")
    res["reference_errors"]["judged_wrong_by_condition"] = dict(cost)
    md += table(["kind", "items (system · judge's grade)", "count"],
                [[k, ", ".join(f"{i} ({name(key[i]['condition'])} · {key[i]['judge_grade']})" for i in v), len(v)]
                 for k, v in REFERENCE_ERRORS.items()]) + [""]
    md += [f"Plus {len(HUMAN_SLIPS)} maintainer slip ({', '.join(HUMAN_SLIPS)}: graded correct, the answer omits a "
           "REQUIRED name — the judge is right). A wrong reference costs a system only when the judge then marks a "
           "right answer down: in this sample that happened to " + ", ".join(f"{name(c)} {n}" for c, n in cost.most_common())
           + " — mostly where the system found the content the reference calls never said, so if anything ACC "
           "understates the system that recalls more, and the never-said rate (NSR) overstates it. Too few to correct "
           "item by item; they are found by sample only.", ""]

    res["never_said_recheck"] = ns = never_said_recheck(key, items)
    if ns:
        md += ["## D5b. Private never-said questions the conversation answers (re-checked, post-hoc)", "",
               f"`never_said_recheck.py`: the judge of record asked the ORIGINAL never-said check's prompt about each "
               f"of the {ns['questions']} private never-said questions, shown {ns['passages']} passages and "
               f"{ns['entries']} ledger entries instead of 8 + 8. **{ns['answered']} are answered by the conversation**"
               f" ({', '.join(f'{h} {n}' for h, n in sorted(ns['by_history'].items()))}); {ns['not_answered']} are not; {ns['no_verdict']} gave no verdict.", ""]
        if ns["sample"]:
            md += ["Against the human sample's private never-said items (what the maintainer's grading showed):", ""]
            md += table(["item", "maintainer", "re-check says answered"], ns["sample"]) + [""]
        md += ["Private ACC as registered and with the answered questions dropped (sensitivity; the pre-registered "
               "numbers stand):", ""]
        md += table(["condition", "ACC as registered", "ACC without them"],
                    [[name(c), pct(v["registered"]), pct(v["without"])] for c, v in ns["rates"].items()]) + [""]
        md += table(["comparison", "as registered", "p", "without them", "95% interval", "p"],
                    [[k, f"{100 * v['registered']['diff']:+.1f}", f"{v['registered']['p']:.3g}",
                      f"{100 * v['without']['diff']:+.1f}", ci(v["without"]["ci95"]), f"{v['without']['p']:.3g}"]
                     for k, v in ns["tests"].items()]) + [""]

    res["claim_rerun_estimate"] = est = claim_rerun_estimate()
    md += ["# Part E — still open", "",
           "- **Claim checker re-check — RUN AND CLOSED 2026-12-01** (ROADMAP `sca-rerun`, pre-registration revision "
           "22): Muse 1.3 asked again about the flagged claims only, shown what the "
           "answerer saw as the original conversation (option 3; `claim_recheck.py plan --tokens`: 8,457 calls, "
           "70.6M input tokens, ~$12–16), validated on D2's human labels first. Until then SCA is reported as the "
           "D3 range. The first sizing, from the calls already made (before option 3):", ""]
    val = load(HUMAN / "claims-validation.json")
    res["claim_recheck_validation"] = {k: v for k, v in (val or {}).items() if k != "rows"} or None
    if val:
        md += [f"  **Validation, run 2026-12-01: {'PASSED' if val['passed'] else 'FAILED'}** — cleared "
               f"{val['stated_cleared']} of the {val['stated']} flags the maintainer marked stated (bar ≥ "
               f"{val['bar']['stated_share_min'] * val['stated']:.0f}) and {val['real_cleared']} of the {val['real']} "
               f"marked not stated (bar ≤ {val['bar']['real_cleared_max']})"
               + ("; the full re-check did not run — SCA stays the D3 range. The judge's 'found' verdicts were all "
                  "right; it missed proof the evidence lacked (long context, searched rather than shown its "
                  "view) and rejected paraphrases under 'every detail must match'." if not val["passed"] else "."), ""]
    md += table(["", "calls", "list cost (OpenCode Go)", "wall time at 32 calls in flight"],
                [[r["what"], f"{r['calls']:,}", r["cost"], r["hours"]] for r in est["rows"]]) + [""]
    md += [f"Measured on the {est['measured_calls']:,} LSREP claim-check calls already made (FINAL + Z4, retries "
           f"included): ${est['measured_cost']:.2f}, {est['in_tokens']:,.0f} input and {est['out_tokens']:,.0f} output "
           f"tokens a call on average, {est['median_seconds']:.0f} s median; fitted list price ${est['price_in']:.2f} / "
           f"${est['price_out']:.2f} per million input / output tokens. A targeted re-run checks only the "
           f"{est['flagged_answers']:,} answers with an invented flag ({est['flagged_claims']:,} claims) — the human "
           f"labels found accepted claims stated {tally[(False, 'stated')]} times of "
           f"{tally[(False, 'stated')] + tally[(False, 'not_stated')]}, so the others need no second look. Its range: each "
           "claim shown 12 passages and today's output per claim (low) to 24 passages and today's whole output per "
           "call (high). OpenCode Go allowance: ~$30 a week, ~$60 a month.", "",
           "- **Private never-said check** — the same top-8 limit wrote never-said questions the conversation answers "
           "(D5); re-check them with whole-conversation search.",
           "- **S9 codex and SCA** — removing the codex raises SCA against `full` (C3), not against `full_default`, "
           "and adding it in the build-up ladder leaves SCA unchanged: unconfirmed until the claim checker is fixed.", ""]
    return res, md


GRADES_3 = ("correct", "partial", "incorrect")
LSREP = set(SYNTHETIC + PRIVATE)
PASSAGE_TOKENS = 375          # a 1,500-character passage


def claim_rerun_estimate():
    """Calls, cost and time of re-running the claim check, from the LSREP claim calls already made."""
    calls = cost = tin = tout = 0
    secs, fit = [], []
    for raw in sorted(FINAL.glob("grade-*/grade-raw.jsonl")) + sorted(Z4.glob("grade-z4-*/grade-raw.jsonl")):
        if raw.parent.name.split("-")[-1] not in LSREP:
            continue
        for line in raw.read_text().splitlines():
            r = json.loads(line)
            try:
                body = json.loads(r.get("text") or "")
            except ValueError:
                continue
            if not (isinstance(body, dict) and "claims" in body):
                continue
            u = r.get("usage") or {}
            c = ((u.get("opencode") or {}).get("list_cost")) or 0
            calls, cost = calls + 1, cost + c
            tin, tout = tin + (u.get("input_tokens") or 0), tout + (u.get("output_tokens") or 0)
            secs.append(r.get("seconds") or 0)
            if c:
                fit.append((u.get("input_tokens") or 0, u.get("output_tokens") or 0, c))
    import numpy as np
    a = np.array([[i, o] for i, o, _ in fit], float)
    (p_in, p_out), *_ = np.linalg.lstsq(a, np.array([c for *_, c in fit]), rcond=None)
    answers = flagged = flagged_claims = claims = 0
    for d in sorted(FINAL.glob("grade-*")) + sorted(Z4.glob("grade-z4-*")):
        if not d.is_dir() or d.name.split("-")[-1] not in LSREP:
            continue
        for v in ((load(d / "grades.json") or {}).get("graded") or {}).values():
            cl = v.get("claims") or {}
            if cl:
                answers, claims = answers + 1, claims + len(cl)
                n = sum(x == "confirmed_invented" for x in cl.values())
                flagged, flagged_claims = flagged + bool(n), flagged_claims + n
    in_call, out_call, sec = tin / calls, tout / calls, statistics.median(secs)
    out_claim, per = out_call / (claims / answers), flagged_claims / flagged
    price = lambda i, o: i * p_in + o * p_out
    low = price(1000 + per * 12 * PASSAGE_TOKENS, per * out_claim)
    high = price(1000 + per * 24 * PASSAGE_TOKENS, out_call)
    full = price(1000 + claims / answers * 12 * PASSAGE_TOKENS, out_call)
    hours = lambda n: (lambda h: f"{h:.1f} h" if h >= 1 else f"{h * 60:.0f} min")(n * sec / 32 / 3600)
    key, graded = (human_check() or ({},))[0], {}
    for k in key.values():
        if k["history"] not in graded:
            graded[k["history"]] = (load(FINAL / f"grade-{k['history']}" / "grades.json") or {}).get("graded") or {}
    sample = sum(1 for k in key.values()
                 if "confirmed_invented" in (graded[k["history"]].get(k["key"], {}).get("claims") or {}).values())
    rows = [dict(what="validate first: the 162-answer human sample's flagged answers", calls=sample,
                 cost=f"${sample * high:.2f}", hours=hours(sample)),
            dict(what="targeted: answers with an invented flag", calls=flagged,
                 cost=f"${flagged * low:.0f}–{flagged * high:.0f}", hours=hours(flagged)),
            dict(what="full: every answer with claims, 12 passages a claim", calls=answers,
                 cost=f"${answers * full:.0f}", hours=hours(answers))]
    return dict(measured_calls=calls, measured_cost=round(cost, 2), in_tokens=in_call, out_tokens=out_call,
                median_seconds=sec, price_in=p_in * 1e6, price_out=p_out * 1e6, flagged_answers=flagged,
                flagged_claims=flagged_claims, answers_with_claims=answers, rows=rows)


def datasets():
    """Each LSREP history's size: turns, estimated tokens (characters / 4, the harness's estimate) and the
    scored questions — the papers' dataset table (no conversation text)."""
    from experiments.z2 import clock
    from experiments.z2.ledger import load_history
    from src.memory import tokens
    out = {}
    for h in SYNTHETIC + PRIVATE:
        rows = load_history(h)
        scored = per_question(FINAL / f"grade-{h}")
        span = clock.table(h, rows)
        out[h] = dict(turns=len(rows), tokens_est=round(sum(len((r.get("prompt") or "") + (r.get("response") or ""))
                                                             for r in rows) / 4),
                      tokens=sum(tokens.count((r.get("prompt") or "") + (r.get("response") or "")) for r in rows),
                      questions=len(scored), checkpoints=len({k.split("@")[-1].split("#")[0] for k in scored}),
                      days=round(span["span_days"]), clock=span["basis"])
    return out


def synthetic_generation():
    """How the synthetic suite was generated and checked (experiments/synth/generate.py logs, read-only):
    per history, turns kept, turns that needed more than one attempt, rejected drafts by the checks'
    problem kind, and rollbacks. Every kept turn passed verification; the counts are the papers'
    evidence that the generation was checked, not a quality score of the text."""
    import re
    from collections import Counter
    root = ROOT / "logs" / "final-synth"
    out = {}
    for h in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"):
        d = root / h
        turns_f, att_f, rb_f = d / "turns.jsonl", d / "attempts.jsonl", d / "rollbacks.jsonl"
        if not turns_f.exists():
            continue
        rows = [json.loads(x) for x in turns_f.read_text().splitlines() if x.strip()]
        kinds = Counter()
        drafts = 0
        if att_f.exists():
            for x in att_f.read_text().splitlines():
                if not x.strip():
                    continue
                drafts += 1
                for prob in json.loads(x).get("problems") or []:
                    m = re.match(r"checker (\w+)", str(prob))
                    kinds[m.group(1) if m else "mechanical"] += 1
        out[h] = dict(turns=len(rows), unverified=sum(1 for r in rows if r.get("verified") is False),
                      retried=sum(1 for r in rows if (r.get("attempts") or 1) > 1), rejected_drafts=drafts,
                      problems=dict(kinds),
                      rollbacks=sum(1 for x in rb_f.read_text().splitlines() if x.strip()) if rb_f.exists() else 0)
    return out


def memory_system_runs():
    """Z4's run record per memory system, from each search stage's done.json (the wrap stage repeats the
    same counts, so it is not added again): exchanges skipped, hangs, Graphiti's counted list repairs,
    A-Mem's model calls and its counted fallbacks (a failed call stored as an empty result)."""
    from collections import Counter
    out = {}
    for f in sorted((ROOT / "logs" / "z4-run-main").glob("local-z4-search-*/instances/*/done.json")):
        system = f.parts[-4].removeprefix("local-z4-search-").rsplit("-", 1)[0]
        d = json.loads(f.read_text())
        st = d.get("stats") or {}
        c = out.setdefault(system, Counter())
        c["histories"] += 1
        c["skipped"] += d.get("skipped") or 0
        c["hangs"] += d.get("hangs") or 0
        c["repairs"] += sum((st.get("repairs") or {}).values())
        c["model_calls"] += st.get("model_calls") or 0
        c["fallbacks"] += sum((st.get("fallbacks") or {}).values())
    return {k: dict(v) for k, v in out.items()}


def locomo_answer_length():
    """Why LoCoMo's F1 / BLEU-1 come out near zero here: answers are LSREP's (one answer prompt for every
    condition), long, while LoCoMo's gold answers are a few words and Mem0's own evaluation asks the
    answerer for under 5-6 words (mem0ai/mem0 evaluation/prompts.py @ aae5989). Median words, complete
    answers of every LoCoMo condition, and the gold answers of categories 1-4."""
    import statistics
    words = [len(json.loads(x)["text"].split())
             # FINAL's answers only, named in: an exclude list let revision 23's zep4omini folders in (199 words
             # reported for 286; TRAPS #167) — every later re-answer gets a new folder name
             for f in sorted((ROOT / "logs" / "final-run-main").glob("cloud-answers-LOCOMO-conv-*/answers.jsonl"))
             for x in f.read_text().splitlines()
             if x.strip() and json.loads(x).get("finish") == "complete" and json.loads(x).get("text")]
    gold = []
    for f in sorted((ROOT / "logs" / "final-locomo").glob("conv-*/occurrences.json")):
        o = json.loads(f.read_text())
        gold += [len(str(q["reference"]["answer"]).split()) for q in (o if isinstance(o, list) else o.get("occurrences", []))
                 if q.get("category") in (1, 2, 3, 4)]
    return dict(answers=len(words), answer_median_words=statistics.median(words) if words else None,
                gold=len(gold), gold_median_words=statistics.median(gold) if gold else None)


def locomo_short(variant="rag"):
    """Revision 23: ICE on LoCoMo with Mem0's short-answer protocol — F1 / BLEU-1 by Mem0's code over all 10
    conversations, pooled and by LoCoMo category, per condition. variant "rag": Mem0's plain-retrieval prompt
    (short-grade-LOCOMO-conv-*); "zep": its memory-system prompt (short-grade-LOCOMO-zep-conv-*)."""
    import statistics
    from collections import defaultdict
    pattern = "short-grade-LOCOMO-conv-*/short-grades.jsonl" if variant == "rag" else f"short-grade-LOCOMO-{variant}-conv-*/short-grades.jsonl"
    rows = [json.loads(x) for f in sorted(FINAL.glob(pattern))
            for x in f.read_text().splitlines() if x.strip()]
    out = {}
    for cond in ("full_default", "full_b2000"):
        g = [r for r in rows if r["condition"] == cond and r["status"] == "graded"]
        if not g:
            continue
        by = defaultdict(list)
        for r in g:
            by[r["category"]].append(r)
        cell = lambda rs: dict(n=len(rs), f1=round(statistics.fmean(r["f1"] for r in rs), 4),
                               bleu1=round(statistics.fmean(r["bleu1"] for r in rs), 4))
        out[cond] = dict(all=cell(g), ungraded=sum(1 for r in rows if r["condition"] == cond and r["status"] != "graded"),
                         median_words=statistics.median(r["words"] for r in g),
                         by_category={c: cell(rs) for c, rs in sorted(by.items())})
    return out


def cluster_interval(per_family, resamples=10_000, seed=20261202):
    """95% interval of a PER-QUESTION mean difference, resampling families whole (a family with five questions
    counts five times, as the difference itself does). The primary tests' estimate is another one — the mean of
    family means (scoring.family_interval) — and must not be paired with a per-question difference."""
    import random
    fams = [(sum(v), len(v)) for v in per_family.values()]
    if len(fams) < 2:
        return None
    rng, out = random.Random(seed), []
    for _ in range(resamples):
        pick = rng.choices(fams, k=len(fams))
        out.append(sum(a for a, _ in pick) / sum(b for _, b in pick))
    out.sort()
    return [round(out[int(0.025 * resamples)], 4), round(out[int(0.975 * resamples) - 1], 4)]


def local_answerer():
    """ICE answered fully locally (post-FINAL, exploratory; maintainer 2026-12-01): ICE's own saved FINAL
    prompts (full_default) answered by NVIDIA Nemotron 3.5 Lightning 30B-A3B (Q4_0, Ollama, thinking off,
    temperature 0) and graded by the judge of record (verdicts only), paired with FINAL's cloud answers
    (Muse Spark 1.2, which reasons) on the same questions. The memory is identical; only the answerer
    differs. ACC, paired difference (local - cloud) with a family-bootstrap 95% interval and McNemar p."""
    from collections import defaultdict
    from experiments.z2.scoring import mcnemar
    suites = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
              "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B")}
    out = {}
    for name, hs in suites.items():
        fam, cloud_ok, local_ok, better, worse, outdated, ungraded, n = defaultdict(list), 0, 0, 0, 0, 0, 0, 0
        for h in hs:
            lp, cp = FINAL / f"grade-local-ice-{h}" / "grades.json", FINAL / f"grade-{h}" / "grades.json"
            if not (lp.exists() and cp.exists()):
                continue
            local, cloud = json.loads(lp.read_text())["graded"], json.loads(cp.read_text())["graded"]
            for key, v in local.items():
                if not key.startswith("full_default|"):
                    continue
                if v.get("status") != "graded":
                    ungraded += 1
                    continue
                c = cloud.get(key)
                if not c or c.get("status") != "graded":
                    continue
                a, b = c["grade"] == "correct", v["grade"] == "correct"
                n += 1
                cloud_ok, local_ok = cloud_ok + a, local_ok + b
                better, worse = better + (b and not a), worse + (a and not b)
                outdated += bool(v.get("superseded_used"))
                fam[f"{h}:" + key.split("|", 1)[1].split("@")[0]].append(b - a)
        if n:
            out[name] = dict(pairs=n, cloud_acc=round(cloud_ok / n, 4), local_acc=round(local_ok / n, 4),
                             diff=round((local_ok - cloud_ok) / n, 4),
                             ci95=cluster_interval(fam),
                             p=mcnemar(better, worse), local_better=better, local_worse=worse,
                             local_outdated=outdated, local_ungraded=ungraded)
    return out


def local_2k():
    """Revision 25 (post-FINAL, exploratory): ICE at a 2,000-token memory budget answered locally (Nemotron, as
    F4), beside ICE at its full budget answered locally (F4) and in the cloud (FINAL, Muse 1.2) — on the questions
    all three graded. Paired difference 2K − full (both local) with a family-bootstrap 95% interval and McNemar p;
    mean prompt tokens from the saved reads (the whole prompt: system, recent turns, memory, question)."""
    from collections import defaultdict
    from experiments.z2.scoring import mcnemar
    suites = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
              "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B")}

    def tokens(folder, cond, asks):
        """Prompt tokens of the paired questions only (the full-budget folder also holds no-memory controls)."""
        units = (json.loads(f.read_text()) for f in (FINAL / folder / "units" / cond).glob("*.json"))
        return [u["stage"].get("prompt_tokens") for u in units if u["ask"]["id"] in asks and u["stage"].get("prompt_tokens")]
    out = {}
    for name, hs in suites.items():
        fam, n, ok2, okf, okc, better, worse, tok2, tokf = defaultdict(list), 0, 0, 0, 0, 0, 0, [], []
        for h in hs:
            paths = (FINAL / f"grade-local-2k-{h}" / "grades.json", FINAL / f"grade-local-ice-{h}" / "grades.json",
                     FINAL / f"grade-{h}" / "grades.json")
            if not all(x.exists() for x in paths):
                continue
            two, full, cloud = (json.loads(x.read_text())["graded"] for x in paths)
            asks = set()
            for key, v in two.items():
                ask = key.split("|", 1)[1]
                f, c = full.get("full_default|" + ask), cloud.get("full_default|" + ask)
                if not (v.get("status") == f.get("status") == c.get("status") == "graded" if f and c else False):
                    continue
                asks.add(ask)
                a, b, cc = v["grade"] == "correct", f["grade"] == "correct", c["grade"] == "correct"
                n, ok2, okf, okc = n + 1, ok2 + a, okf + b, okc + cc
                better, worse = better + (a and not b), worse + (b and not a)
                fam[f"{h}:" + ask.split("@")[0]].append(a - b)
            tok2 += tokens(f"local-read-2k-{h}", "full_b2000", asks)
            tokf += tokens(f"local-read-{h}", "full_default", asks)
        if n:
            mean = lambda xs: round(sum(xs) / len(xs)) if xs else None
            out[name] = dict(questions=n, acc_local_2k=round(ok2 / n, 4), acc_local_full=round(okf / n, 4),
                             acc_cloud_full=round(okc / n, 4), diff_2k_minus_full=round((ok2 - okf) / n, 4),
                             ci95=cluster_interval(fam),
                             p=mcnemar(better, worse), two_k_better=better, two_k_worse=worse,
                             prompt_tokens_2k=mean(tok2), prompt_tokens_full=mean(tokf))
    return out


def cloud_2k():
    """Revision 29 (post-FINAL, exploratory): ICE and plain vector search at the same 2,000-token memory budget,
    answered by Muse 1.2 and graded by the judge of record (verdicts only), beside FINAL's full-budget answers and
    its recent-turns-only floor — on the questions all five graded. Main comparison: ICE - vector at 2K (paired,
    family-bootstrap 95% interval, McNemar). Mean prompt tokens of the same questions."""
    from collections import defaultdict
    from experiments.z2.scoring import mcnemar
    suites = {"synthetic (S1–S7, S9)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
              "private (A, SW, LAP, ICE2, B)": ("A", "SW", "LAP", "ICE2", "B")}
    names = ("ice_2k", "vec_2k", "ice_full", "vec_full", "recent")
    out = {}
    finished = lambda d: (FINAL / d / "status.json").exists() and json.loads((FINAL / d / "status.json").read_text()).get("finished")
    if not all(finished(f"grade-cloud-{t}-{h}") for t in ("2k", "2kvec") for hs in suites.values() for h in hs):
        return {}                                    # never a partial run: pooled over some histories it is another number
    for name, hs in suites.items():
        per_q, kept = [], []                                  # (history, type, {system: right}); was vector's best piece kept
        right, fam, n, tok = defaultdict(int), {k: defaultdict(list) for k in ("main", "ice_drop", "vec_drop")}, 0, defaultdict(list)
        pairs = {"main": [0, 0], "ice_drop": [0, 0], "vec_drop": [0, 0]}
        for h in hs:
            paths = dict(ice_2k=FINAL / f"grade-cloud-2k-{h}/grades.json", vec_2k=FINAL / f"grade-cloud-2kvec-{h}/grades.json",
                         final=FINAL / f"grade-{h}/grades.json")
            if not all(x.exists() for x in paths.values()):
                continue
            g = {k: json.loads(x.read_text())["graded"] for k, x in paths.items()}
            asks = set()
            unit = lambda folder, cond: {u["ask"]["id"]: u for u in (json.loads(f.read_text()) for f in
                                         (FINAL / folder / "units" / cond).glob("*.json"))}
            cut, whole = unit(f"local-read-2kvec-{h}", "bare_b2000"), unit(f"local-read-{h}", "bare_vector")
            for key in g["ice_2k"]:
                ask = key.split("|", 1)[1]
                v = {"ice_2k": g["ice_2k"].get("full_b2000|" + ask), "vec_2k": g["vec_2k"].get("bare_b2000|" + ask),
                     "ice_full": g["final"].get("full_default|" + ask), "vec_full": g["final"].get("bare_vector|" + ask),
                     "recent": g["final"].get("recent_only|" + ask)}
                if not all(x and x.get("status") == "graded" for x in v.values()):
                    continue
                ok = {k: x["grade"] == "correct" for k, x in v.items()}
                n += 1
                asks.add(ask)
                per_q.append((h, cut[ask]["ask"].get("type"), ok))
                best = whole[ask]["stage"]["selected"][:1]
                kept.append(not best or any((p["turn"], p["role"]) == (best[0]["turn"], best[0]["role"])
                                            for p in cut[ask]["stage"]["selected"]))
                for k in names:
                    right[k] += ok[k]
                for test, a, b in (("main", "ice_2k", "vec_2k"), ("ice_drop", "ice_2k", "ice_full"), ("vec_drop", "vec_2k", "vec_full")):
                    fam[test][f"{h}:" + ask.split("@")[0]].append(ok[a] - ok[b])
                    pairs[test][0] += ok[a] and not ok[b]
                    pairs[test][1] += ok[b] and not ok[a]
            for k, folder, cond in (("ice_2k", f"local-read-2k-{h}", "full_b2000"), ("vec_2k", f"local-read-2kvec-{h}", "bare_b2000"),
                                    ("ice_full", f"local-read-{h}", "full_default")):
                tok[k] += [u["stage"]["prompt_tokens"] for u in (json.loads(f.read_text()) for f in
                           (FINAL / folder / "units" / cond).glob("*.json")) if u["ask"]["id"] in asks and u["stage"].get("prompt_tokens")]
        if n:
            tests = {t: dict(diff=round(sum(sum(v) for v in fam[t].values()) / n, 4),
                             ci95=cluster_interval(fam[t]),
                             p=mcnemar(*pairs[t]), better=pairs[t][0], worse=pairs[t][1]) for t in fam}
            def view(rows):
                b = sum(o["ice_2k"] and not o["vec_2k"] for _, _, o in rows)
                w = sum(o["vec_2k"] and not o["ice_2k"] for _, _, o in rows)
                return dict(questions=len(rows), acc={k: round(sum(o[k] for _, _, o in rows) / len(rows), 4) for k in names},
                            diff=round((b - w) / len(rows), 4), p=mcnemar(b, w))
            group = lambda i: {k: view([r for r in per_q if r[i] == k]) for k in dict.fromkeys(r[i] for r in per_q)}
            out[name] = dict(questions=n, acc={k: round(right[k] / n, 4) for k in names}, tests=tests,
                             prompt_tokens={k: round(sum(v) / len(v)) for k, v in tok.items() if v},
                             by_history=group(0), by_type=group(1), without_temporal=view([r for r in per_q if r[1] != "temporal"]),
                             vector_best_piece_dropped=round(1 - sum(kept) / n, 4))
    return out


def _answer_usage(answers_dir, conditions=None):
    """Mean prompt tokens per answer and the served models, per condition (answers.py's index + usage)."""
    from collections import defaultdict
    out = defaultdict(lambda: dict(n=0, prompt_tokens=0, completion_tokens=0, served=set()))
    dirs = sorted(Path(p) for p in __import__("glob").glob(str(answers_dir)) if Path(p).is_dir())
    for d in dirs:
        rows = {}
        for line in (d / "answers.jsonl").read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows[r["prompt_sha256"]] = r
        for key, sha in json.loads((d / "index.json").read_text())["index"].items():
            cond, r = key.split("|")[0], rows.get(sha)
            if r is None or (conditions and cond not in conditions):
                continue
            u = r.get("usage") or {}
            x = out[cond]
            x["n"] += 1
            x["prompt_tokens"] += u.get("prompt_tokens") or 0
            x["completion_tokens"] += u.get("completion_tokens") or 0
            x["served"].add(u.get("served_model"))
    return {c: dict(n=x["n"], mean_prompt_tokens=round(x["prompt_tokens"] / x["n"]) if x["n"] else None,
                    completion_tokens=x["completion_tokens"], served=sorted(m for m in x["served"] if m))
            for c, x in out.items()}


def _judge_usage(store):
    rows = [json.loads(x) for x in store.read_text().splitlines() if x.strip()] if store.exists() else []
    return dict(calls=len(rows), prompt_tokens=sum(r.get("prompt_tokens") or 0 for r in rows),
                completion_tokens=sum(r.get("completion_tokens") or 0 for r in rows),
                served=sorted({r.get("served_model") for r in rows if r.get("served_model")}))


def locomo_vector_f1(cond):
    """F1 / BLEU-1 (Mem0's code, as locomo_short.score) of the plain-vector answers of revisions 34-35 (GPT-4o-mini,
    Mem0's memory-system prompt, as ICE's F7 row), categories 1-4, pooled over the ten conversations. No model call."""
    import statistics
    from experiments.locomo.grade import bleu1, contexts, f1, load_nltk
    load_nltk()
    rows = []
    for units in sorted(FINAL.glob("official-dated-LOCOMO-conv-*")):
        sid = units.name.removeprefix("official-dated-LOCOMO-")
        answers = FINAL / f"cloud-official-dated-LOCOMO-{cond}-{sid}"
        if not (answers / "index.json").exists():
            continue
        occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o
               for o in json.loads((ROOT / f"logs/final-locomo/{sid}/occurrences.json").read_text())}
        for unit, answer in contexts(units, answers):
            o = occ.get(unit["ask"]["id"])
            if unit["condition"] != cond or o is None or o.get("category") not in (1, 2, 3, 4):
                continue
            if answer.get("finish") != "complete":
                rows.append(None)
                continue
            gold = str(o["reference"]["answer"])
            rows.append((f1(answer["text"], gold), bleu1(answer["text"], gold)))
    graded = [r for r in rows if r]
    return dict(graded=len(graded), ungraded=len(rows) - len(graded),
                f1=round(statistics.fmean(a for a, _ in graded), 4) if graded else None,
                bleu1=round(statistics.fmean(b for _, b in graded), 4) if graded else None)


def _lme_paired(vector_rows):
    """ICE (as it decided) against plain vector on the same LongMemEval questions, official judge: {pair: counts, McNemar p}."""
    from experiments.z2.scoring import mcnemar
    verdicts = collections.defaultdict(dict)
    for path in (FINAL / "lme-official-judge" / "judge.jsonl", vector_rows):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            verdicts[row["condition"]][row["question"]] = bool(row["correct"])
    lanes = json.loads((FINAL / "lme-official-judge" / "report.json").read_text())["lanes"]
    out = {}
    for ice, vector in (("full", "bare_dated"), ("full", "bare_vector"), ("full_b2000", "bare_dated_b2000")):
        if ice not in lanes or ice not in verdicts:
            continue
        mine = verdicts[ice] | {q: bool(v) for q, v in lanes[ice]["withheld_as_decided"].items()}   # where ICE showed no memory, its own answer
        both = set(mine) & set(verdicts[vector])
        better, worse = sum(mine[q] and not verdicts[vector][q] for q in both), sum(verdicts[vector][q] and not mine[q] for q in both)
        per = {q: [int(mine[q]) - int(verdicts[vector][q])] for q in sorted(both)}      # each question its own family: no repeats here
        out[f"{ice} vs {vector}"] = dict(n=len(both), ice=round(sum(mine[q] for q in both) / len(both), 4),
                                         vector=round(sum(verdicts[vector][q] for q in both) / len(both), 4),
                                         only_ice=better, only_vector=worse, p=mcnemar(better, worse),
                                         diff=round((better - worse) / len(both), 4), ci95=cluster_interval(per))
    return out


def _locomo_paired():
    """ICE against dated plain vector on LoCoMo, both at 2,000 tokens, the same questions (Mem0's J, GPT-4o-mini): whole conversations
    resampled, as BEAM's intervals are."""
    j = collections.defaultdict(dict)
    for folder in ("locomo-j-official", "official-dated-judge-locomo-bare_dated_b2000"):
        for line in (FINAL / folder / "j.jsonl").read_text().splitlines():
            row = json.loads(line)
            conversation, condition, question = row["key"].split("|")
            j[condition][(conversation, question)] = row["j"]
    both = sorted(set(j["full_b2000"]) & set(j["bare_dated_b2000"]))
    per = collections.defaultdict(list)
    for k in both:
        per[k[0]].append(j["full_b2000"][k] - j["bare_dated_b2000"][k])
    groups, rng = list(per.values()), random.Random(0)
    draws = sorted(sum(map(sum, g)) / sum(map(len, g)) for g in (rng.choices(groups, k=len(groups)) for _ in range(10_000)))
    return dict(n=len(both), conversations=len(groups), diff=round(sum(map(sum, groups)) / len(both), 4),
                ci95=[round(draws[250], 4), round(draws[9749], 4)])


def official_checks():
    """Revisions 26-28 (post-FINAL, ICE only, external reference points): LongMemEval-S's official reader and
    judge on FINAL's 100-question slice; Mem0's LoCoMo J with GPT-4o-mini / GPT-4.1-mini judges."""
    out = {}
    lme = FINAL / "lme-official-judge" / "report.json"
    if lme.exists():
        rep = json.loads(lme.read_text())
        out["lme"] = dict(report=rep, answers=_answer_usage(FINAL / "cloud-answers-lme-official"),
                          judge=_judge_usage(FINAL / "lme-official-judge" / "judge.jsonl"),
                          reread=json.loads((FINAL / "lme-reread" / "report.json").read_text()).get("reproduces_final"))
    forced, decided = FINAL / "grade-lme-muse-forced" / "oracle-grades.json", FINAL / "grade-lmes" / "oracle-grades.json"
    if forced.exists() and (forced.parent / "status.json").exists() and json.loads((forced.parent / "status.json").read_text()).get("finished"):
        f = {k.split("|", 1)[1]: bool(v["upstream"]) for k, v in json.loads(forced.read_text()).items()}
        d = {k.split("|", 1)[1]: bool(v["upstream"]) for k, v in json.loads(decided.read_text()).items() if k.startswith("full|")}
        out["lme_muse_own"] = dict(n=len(d), as_ice_decided=round(sum(d.values()) / len(d), 4),
                                   shown=round(sum(f.get(q, r) for q, r in d.items()) / len(d), 4), withheld=len(f),
                                   withheld_right_shown=sum(f.values()), withheld_right_decided=sum(d[q] for q in f),
                                   turned_right=sum(f[q] and not d[q] for q in f), turned_wrong=sum(d[q] and not f[q] for q in f))
    muse = FINAL / "lme-official-judge-muse" / "report.json"     # revision 30
    if muse.exists():
        out["lme_muse"] = dict(report=json.loads(muse.read_text()), judge=_judge_usage(muse.parent / "judge.jsonl"))
        g = FINAL / "grade-lme-muse-forced" / "oracle-grades.json"
        if g.exists():
            out["lme_muse"]["muse_judged_forced"] = {k.split("|", 1)[1]: bool(v.get("upstream")) for k, v in json.loads(g.read_text()).items()}
    out["locomo_j"] = {}
    for setup, folder, answers, answerer in (
            ("4omini", "locomo-j-official", "cloud-answers-LOCOMO-zep4omini-conv-*", "GPT-4o-mini"),
            ("41mini", "locomo-j-zep41mini-gpt41mini", "cloud-answers-LOCOMO-zep41mini-conv-*", "GPT-4.1-mini"),
            ("muse", "locomo-j-zep-gpt4omini", "cloud-answers-LOCOMO-zep-conv-*", "Muse Spark 1.2")):
        rp = FINAL / folder / "report.json"
        if rp.exists():
            out["locomo_j"][setup] = dict(answerer=answerer, report=json.loads(rp.read_text()),
                                          answers=_answer_usage(FINAL / answers),
                                          judge=_judge_usage(FINAL / folder / "j.jsonl"))
    # revisions 33-35: plain vector, dated and undated, GPT-4o-mini answering, official judges
    lme_vec = FINAL / "official-dated-judge-lme" / "report.json"
    if lme_vec.exists():
        out["lme_vector"] = json.loads(lme_vec.read_text())["conditions"]
        out["lme_vector_paired"] = _lme_paired(lme_vec.parent / "judge.jsonl")
    out["locomo_vector"] = {}
    for cond in ("bare_dated_b2000", "bare_b2000"):
        rp = FINAL / f"official-dated-judge-locomo-{cond}" / "report.json"
        if rp.exists():
            out["locomo_vector"][cond] = json.loads(rp.read_text())["conditions"][cond]
            out["locomo_vector"][cond]["f1"] = locomo_vector_f1(cond)
    if "bare_dated_b2000" in out["locomo_vector"]:
        out["locomo_vector_paired"] = _locomo_paired()
    # revision 37 — WITHDRAWN 2026-12-03, run by mistake 2026-12-08; kept on the maintainer's word, labelled as such
    rp = FINAL / "lme-official-judge-muse-baselines" / "report.json"
    if rp.exists():
        out["withdrawn_lme_muse_baselines"] = json.loads(rp.read_text())["by_condition"]
    jl = FINAL / "locomo-j-final-gpt4omini" / "j.jsonl"
    if jl.exists():
        out["withdrawn_locomo_j_final"] = dict(judged=sum(1 for _ in jl.open()), of=10771)
    return out


def part_f(gen, runs, la, loc, ls=None, lz=None, lo=None):
    """Part F (2026-12-02): the generation record of the synthetic suite, the memory systems' run record,
    why LoCoMo's F1 is near zero, and ICE answered locally — the papers cite these."""
    md = ["# Part F — added 2026-12-02 (records behind the papers)", "",
          "## F1. How the synthetic suite was generated and checked (experiments/synth/generate.py logs)", "",
          "| history | turns kept | unverified | needed >1 attempt | drafts rejected | rewinds | top rejection kinds |",
          "|---|---|---|---|---|---|---|"]
    for h, x in gen.items():
        top = ", ".join(f"{k} {v}" for k, v in sorted(x["problems"].items(), key=lambda kv: -kv[1])[:3])
        md.append(f"| {h} | {x['turns']} | {x['unverified']} | {x['retried']} | {x['rejected_drafts']} | {x['rollbacks']} | {top} |")
    md += ["", "## F2. The memory systems' run record (Z4, search stage done.json)", "",
           "| system | histories | exchanges skipped | hangs | list repairs | model calls | fallbacks |",
           "|---|---|---|---|---|---|---|"]
    md += [f"| {s} | {x.get('histories')} | {x.get('skipped')} | {x.get('hangs')} | {x.get('repairs')} | "
           f"{x.get('model_calls') or '—'} | {x.get('fallbacks')} |" for s, x in runs.items()]
    md += ["", "## F3. LoCoMo answer length (why F1 / BLEU-1 are near zero)", "",
           f"- answers: {la.get('answers')} complete, median {la.get('answer_median_words')} words; gold answers "
           f"(categories 1–4): {la.get('gold')}, median {la.get('gold_median_words')} words. Mem0's evaluation asks the "
           "answerer for under 5–6 words (mem0ai/mem0 evaluation/prompts.py @ aae5989).", "",
           "## F4. ICE answered locally (post-FINAL, exploratory)", "",
           "ICE's saved FINAL prompts (full_default) answered by Nemotron 3.5 Lightning 30B-A3B Q4_0 (local, thinking off, "
           "temperature 0), graded by Muse 1.3 (verdicts only); paired with FINAL's cloud answers (Muse 1.2) on the same "
           "questions. Same memory, different answerer.", "",
           "| suite | pairs | ACC cloud | ACC local | local − cloud | 95% interval | McNemar p | local better / worse | local outdated | local ungraded |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for name, x in loc.items():
        ci = x["ci95"] or [None, None]
        md.append(f"| {name} | {x['pairs']} | {100 * x['cloud_acc']:.1f} | {100 * x['local_acc']:.1f} | {100 * x['diff']:+.1f} | "
                  f"{100 * ci[0]:+.1f} … {100 * ci[1]:+.1f} | {x['p']:.3g} | {x['local_better']} / {x['local_worse']} | "
                  f"{x['local_outdated']} | {x['local_ungraded']} |")
    for label, block, prompt in (("F5", ls, "plain-retrieval prompt (evaluation/src/rag.py)"),
                                 ("F6", lz, "memory-system prompt for one memory block (prompts.py ANSWER_PROMPT_ZEP, "
                                            "the prompt its Table 1 gave Zep; converts relative dates)"),
                                 ("F7", lo, "memory-system prompt for one memory block, ANSWERED BY GPT-4o-mini "
                                            "(gpt-4o-mini-2024-07-18, the 2025–26 literature's answerer; F6's prompts byte for byte)")):
        if not block:
            continue
        md += ["", f"## {label}. ICE on LoCoMo with Mem0's short-answer protocol — its {prompt.split(' (')[0]} "
                   "(revision 23; external reference point)", "",
               f"FINAL's saved ICE retrievals re-answered by {'GPT-4o-mini' if label == 'F7' else 'Muse 1.2'} with Mem0's {prompt}, verbatim "
               "(mem0ai/mem0 evaluation @ aae5989); F1 / BLEU-1 by Mem0's code, no judge; categories 1–4. "
               "Comparable with published LoCoMo F1 in scoring and data, not in answering model.", "",
               "| condition | category | n | F1 | BLEU-1 |", "|---|---|---|---|---|"]
        for cond, x in block.items():
            name = "ICE" if cond == "full_default" else "ICE, 2K budget"
            md.append(f"| {name} | all (median {x['median_words']} words; ungraded {x['ungraded']}) | {x['all']['n']} | "
                      f"{100 * x['all']['f1']:.1f} | {100 * x['all']['bleu1']:.1f} |")
            md += [f"| {name} | {c} | {v['n']} | {100 * v['f1']:.1f} | {100 * v['bleu1']:.1f} |" for c, v in x["by_category"].items()]
    return md + [""]


LOCOMO_CATEGORY = {"1": "multi-hop", "2": "temporal", "3": "open-domain", "4": "single-hop"}   # by size: 282/321/96/841


def part_f_local_2k(l2):
    if not l2:
        return []
    md = ["## F4b. ICE at a 2K memory budget, answered locally (revision 25; exploratory)", "",
          "Every LSREP history read again with ICE's memory budget fixed at 2,000 tokens, answered by the same local "
          "model as F4 (Nemotron 3.5 Lightning, thinking off), graded by Muse 1.3 (verdicts only). Beside ICE at its "
          "full budget answered locally (F4) and in the cloud (FINAL, Muse 1.2), on the questions all three graded.", "",
          "| suite | questions | local, 2K | local, full | cloud, full | 2K − full (local) | 95% interval | McNemar p | "
          "2K better / worse | mean prompt tokens 2K / full |", "|---|---|---|---|---|---|---|---|---|---|"]
    for name, x in l2.items():
        ci = x["ci95"] or [None, None]
        md.append(f"| {name} | {x['questions']} | {100 * x['acc_local_2k']:.1f} | {100 * x['acc_local_full']:.1f} | "
                  f"{100 * x['acc_cloud_full']:.1f} | {100 * x['diff_2k_minus_full']:+.1f} | "
                  f"{100 * ci[0]:+.1f} … {100 * ci[1]:+.1f} | {x['p']:.3g} | {x['two_k_better']} / {x['two_k_worse']} | "
                  f"{x['prompt_tokens_2k']} / {x['prompt_tokens_full']} |")
    return md + [""]


def part_f_cloud_2k(c2):
    if not c2:
        return []
    pc = lambda x: f"{100 * x:.1f}"
    md = ["## F4c. ICE and plain vector search at the same 2K memory budget, cloud answers (revision 29; exploratory)", "",
          "2,000 tokens of retrieved memory each (the recent turns, system prompt and question are the same beside it); "
          "Muse 1.2 answering, Muse 1.3 verdicts only. Vector is FINAL's own saved ranking cut at 2,000 tokens. Beside FINAL's "
          "full-budget answers and recent turns only, on the questions all five graded. Accuracy only: no claim check.", "",
          "| suite | questions | ICE 2K | vector 2K | ICE full | vector full | recent only | ICE − vector at 2K | 95% interval | p | "
          "ICE 2K − full | vector 2K − full | prompt tokens ICE 2K / vector 2K / ICE full |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, x in c2.items():
        a, t, k = x["acc"], x["tests"], x["prompt_tokens"]
        ci = t["main"]["ci95"] or [0, 0]
        md.append(f"| {name} | {x['questions']} | {pc(a['ice_2k'])} | {pc(a['vec_2k'])} | {pc(a['ice_full'])} | {pc(a['vec_full'])} | "
                  f"{pc(a['recent'])} | {100 * t['main']['diff']:+.1f} | {100 * ci[0]:+.1f} … {100 * ci[1]:+.1f} | {t['main']['p']:.3g} | "
                  f"{100 * t['ice_drop']['diff']:+.1f} | {100 * t['vec_drop']['diff']:+.1f} | "
                  f"{k.get('ice_2k')} / {k.get('vec_2k')} / {k.get('ice_full')} |")
    for name, x in c2.items():
        wt = x["without_temporal"]
        md += ["", f"- **{name}**: without questions about time, {wt['questions']} questions, ICE {pc(wt['acc']['ice_2k'])} and vector "
               f"{pc(wt['acc']['vec_2k'])} at 2K ({100 * wt['diff']:+.1f}, p {wt['p']:.3g}). Vector's best-ranked piece was too long for 2,000 "
               f"tokens on {pc(x['vector_best_piece_dropped'])}% of questions.", "",
               "| | questions | ICE 2K | vector 2K | ICE full | vector full | recent only |", "|---|---|---|---|---|---|---|"]
        for label, block in (("history", x["by_history"]), ("type", x["by_type"])):
            md += [f"| {label} {key} | {v['questions']} | " + " | ".join(pc(v["acc"][s]) for s in ("ice_2k", "vec_2k", "ice_full", "vec_full", "recent"))
                   + " |" for key, v in block.items()]
    return md + [""]


def part_f_official(oc):
    md = []
    if "lme" in oc:
        x = oc["lme"]
        md += ["## F8. LongMemEval-S, official protocol (revision 26; external reference point)", "",
               "FINAL's 100-question slice. Answer prompt: LongMemEval's own recommended reader (`con`, step by step), "
               "verbatim, its history slot = ICE's retrieved memory as FINAL built it; answered by GPT-4o-mini "
               f"({', '.join(sorted({m for v in x['answers'].values() for m in v['served']}))}, temperature 0, max 800). "
               f"Judge: the official one ({', '.join(x['judge']['served'])}, its prompts verbatim, temperature 0, max 10). "
               "Where ICE's last check withheld memory in FINAL (8 of 100), the question was read again from FINAL's kept "
               f"store with that bar off (plain re-read reproduces FINAL: {x['reread']} of 8); 'as ICE decided' = those "
               "questions answered with the empty history ICE gave. ±~7 points at n = 100.", "",
               "| lane | official | as ICE decided | mean prompt tokens |", "|---|---|---|---|"]
        for lane, v in x["report"]["lanes"].items():
            name = "ICE" if lane == "full" else "ICE, 2K budget"
            md.append(f"| {name} | {100 * v['official']['accuracy']:.1f} | {100 * v['as_ice_decided']['accuracy']:.1f} | "
                      f"{x['answers'].get(lane, {}).get('mean_prompt_tokens')} |")
        md += ["", "| question type | ICE (n) | ICE, 2K budget (n) |", "|---|---|---|"]
        lanes = x["report"]["lanes"]
        for t in lanes["full"]["official"]["by_type"]:
            a, b = lanes["full"]["official"]["by_type"][t], lanes.get("full_b2000", {}).get("official", {}).get("by_type", {}).get(t)
            md.append(f"| {t} | {100 * a['accuracy']:.1f} ({a['n']}) | " + (f"{100 * b['accuracy']:.1f} ({b['n']})" if b else "—") + " |")
        md.append("")
        for lane, v in lanes.items():
            md.append(f"- withheld questions, {lane}: official {sum(v['withheld_official'].values())} of "
                      f"{len(v['withheld_official'])} correct, as ICE decided {sum(v['withheld_as_decided'].values())}")
        md.append(f"- calls: {sum(v['n'] for v in x['answers'].values())} answers (identical prompts answered once), "
                  f"{x['judge']['calls']} judgements; judge tokens {x['judge']['prompt_tokens']} in / "
                  f"{x['judge']['completion_tokens']} out")
        md.append("")
    if "lme_muse_own" in oc:
        x = oc["lme_muse_own"]
        md += ["## F8a. LongMemEval-S: the 8 withheld questions answered again by Muse 1.2 with their memory shown (revision 30)", "",
               f"FINAL's own prompt, memory shown, judged by Muse 1.3 as FINAL's were. Of the {x['withheld']}: {x['withheld_right_shown']} right with "
               f"memory, {x['withheld_right_decided']} as ICE decided ({x['turned_right']} turned right, {x['turned_wrong']} turned wrong). "
               f"ICE over the {x['n']}: {100 * x['shown']:.1f} with memory shown on all, {100 * x['as_ice_decided']:.1f} as ICE decided.", ""]
    if "lme_muse" in oc:
        x = oc["lme_muse"]["report"]
        md += ["## F8b. LongMemEval-S: Muse 1.2's answers (ICE's own prompt) under the official judge (revision 30)", "",
               "An unofficial reader under LongMemEval's official judge (" + ", ".join(oc["lme_muse"]["judge"]["served"]) + "). "
               "'Memory shown' = FINAL's 100 ICE answers with the 8 questions ICE's last check withheld re-answered by Muse 1.2 with "
               "that memory in FINAL's own prompt; 'as ICE decided' = FINAL's 100 as they are (judged by Muse 1.3 in FINAL: 88.0).", "",
               "| | official judge |", "|---|---|", f"| memory shown | {100 * x['forced']['accuracy']:.1f} |",
               f"| as ICE decided | {100 * x['as_ice_decided']['accuracy']:.1f} |", "",
               f"- the 8 withheld questions: {sum(x['withheld_forced'].values())} right with memory shown, "
               f"{sum(x['withheld_as_decided'].values())} as ICE decided (official judge); Muse 1.3 on the 8 re-answers: "
               f"{sum((oc['lme_muse'].get('muse_judged_forced') or {}).values())} right", ""]
    if oc.get("locomo_j"):
        md += ["## F9. LoCoMo J, Mem0's judge (revisions 26-28; external reference points)", "",
               "Mem0's ACCURACY_PROMPT verbatim (JSON mode, temperature 0) over revision 23's short answers to Mem0's "
               "memory-system prompt (ICE's retrieved memory only — no recent turns, no ICE system prompt), categories "
               "1–4, 1,540 questions per condition. Category labels by size (Mem0's paper does not map them). FINAL's own "
               "LoCoMo J (Muse answering ICE's own prompt, Muse judging) is in Part B.", "",
               "| answered by | judged by | condition | J | judged | unlabelled | mean prompt tokens (answer) | "
               + " | ".join(LOCOMO_CATEGORY[k] for k in ("4", "1", "2", "3")) + " |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for setup, x in oc["locomo_j"].items():
            judge = ", ".join(x["judge"]["served"]) or x["report"].get("judge")
            for cond, v in x["report"]["by_condition"].items():
                bc = v["by_category"]
                md.append(f"| {x['answerer']} | {judge} | {'ICE' if cond == 'full_default' else 'ICE, 2K budget'} | "
                          f"{100 * v['j']:.1f} | {v['judged']} | {v['unlabelled']} | "
                          f"{x['answers'].get(cond, {}).get('mean_prompt_tokens')} | "
                          + " | ".join(f"{100 * bc[k]['j']:.1f}" if k in bc else "—" for k in ("4", "1", "2", "3")) + " |")
        md.append("")
    names = {"bare_dated": "plain vector, dated", "bare_dated_b2000": "plain vector, dated, 2K", "bare_vector": "plain vector",
             "bare_b2000": "plain vector, 2K", "full_context": "full context", "all_evidence": "all evidence sessions"}
    if oc.get("lme_vector"):
        md += ["## F10. LongMemEval-S: plain vector with and without dates (revision 33; GPT-4o-mini reads, official GPT-4o judge)", "",
               "FINAL's 100-question slice, LongMemEval's own reader prompt; ICE on the same frame is F8 (lme).", "",
               "| condition | questions | official judge |", "|---|---|---|"]
        md += [f"| {names.get(c, c)} | {v['n']} | {100 * v['accuracy']:.1f} |" for c, v in oc["lme_vector"].items()]
        md += ["", "The same questions paired, ICE as it decided against plain vector:", "",
               "| pair | questions | ICE | vector | only ICE right | only vector right | McNemar p |", "|---|---|---|---|---|---|---|"]
        md += [f"| {k} | {v['n']} | {100 * v['ice']:.1f} | {100 * v['vector']:.1f} | {v['only_ice']} | {v['only_vector']} | {v['p']:.3f} |"
               for k, v in oc["lme_vector_paired"].items()]
        md.append("")
    if oc.get("locomo_vector"):
        md += ["## F11. LoCoMo: plain vector at 2,000 tokens with and without dates (revisions 34-35; GPT-4o-mini answers, Mem0's J)", "",
               "Mem0's memory-system prompt and judge as F9; ICE's rows there (ICE, ICE at 2K) are the comparison.", "",
               "| condition | J | judged | F1 (Mem0's code) | BLEU-1 | " + " | ".join(LOCOMO_CATEGORY[k] for k in ("4", "1", "2", "3")) + " (J) |",
               "|---|---|---|---|---|---|---|---|---|"]
        for c, v in oc["locomo_vector"].items():
            f = v.get("f1") or {}
            score = (f"{100 * f['f1']:.1f} | {100 * f['bleu1']:.1f}" if f.get("f1") is not None else "— | —")
            md.append(f"| {names.get(c, c)} | {100 * v['all']['j']:.1f} | {v['all']['n']} | {score} | "
                      + " | ".join(f"{100 * v[k]['j']:.1f}" if k in v else "—" for k in ("4", "1", "2", "3")) + " |")
        pair = oc.get("locomo_vector_paired")
        if pair:
            md += ["", f"ICE at 2K minus dated plain vector at 2K, the same {pair['n']} questions, {pair['conversations']} conversations resampled whole: "
                   f"{100 * pair['diff']:+.1f} J [{100 * pair['ci95'][0]:+.1f}, {100 * pair['ci95'][1]:+.1f}].", ""]
        md.append("")
    if oc.get("withdrawn_lme_muse_baselines") or oc.get("withdrawn_locomo_j_final"):
        md += ["## F12. WITHDRAWN revision 37, run by mistake (kept, not a result of the study)", "",
               "Revision 37 (FINAL's saved Muse 1.2 answers re-judged by the public benchmarks' own judges) was withdrawn "
               "by the maintainer on 2026-12-03 before any call, and started by mistake on 2026-12-08 (free allowance only, "
               "nothing paid; docs/PROVENANCE.md 2026-12-08). Kept as it stands; not continued, not compared, not in the papers.", ""]
        if oc.get("withdrawn_lme_muse_baselines"):
            md += ["LongMemEval-S, official GPT-4o judge over FINAL's Muse 1.2 baseline answers (complete):", "",
                   "| condition | questions | official judge |", "|---|---|---|"]
            md += [f"| {names.get(c, c)} | {v['n']} | {100 * v['accuracy']:.1f} |" for c, v in oc["withdrawn_lme_muse_baselines"].items()]
            md.append("")
        if oc.get("withdrawn_locomo_j_final"):
            x = oc["withdrawn_locomo_j_final"]
            md += [f"LoCoMo, Mem0's J (GPT-4o-mini) over FINAL's Muse 1.2 answers: PARTIAL, {x['judged']} of {x['of']:,} judged "
                   "when it stopped at the free cap; no score is computed from a partial run.", ""]
    return md


def refresh():
    for args in (["experiments/final/report.py", "--run", str(FINAL)], ["experiments/final/results_extra.py"],
                 ["experiments/final/sca_recheck.py"]):
        subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


IN_PARTS = ("ALL_RESULTS", "DEFERRED_QWEN_GLM", "CLAIMS_SIDE")   # already placed above (the whole file, Part H)


def writer_of(name):
    """The script(s) under experiments/final that name this result file (the one that writes it is among them)."""
    hits = sorted(f.name for f in (ROOT / "experiments/final").glob("*.py")
                  if f.name not in ("all_results.py", "run_final.py") and f"{name}." in f.read_text())
    return ", ".join(hits) or "no script names it"


def part_i():
    """Part I: every result file not already placed above, verbatim (headings demoted), so that ALL_RESULTS is the one
    file holding every result. Reports (.md) as written; JSON-only results in full, except per-ask files (summarised)."""
    from collections import Counter
    md = ["# Part I — every other result file, as its own script wrote it (added 2026-12-20)", "",
          "Copied from `experiments/final/results/` each time this file is generated; each file's own script owns it "
          "(re-run that script to change it, never here). Set-ups differ between files: each file says its own.", ""]
    reports = sorted(f for f in OUT.glob("*.md") if f.stem not in IN_PARTS)
    for i, f in enumerate(reports, 1):
        md += [f"## I{i}. {f.stem} ({writer_of(f.stem)})", "", demote(f.read_text().strip(), 2), ""]
    lone = sorted(f for f in OUT.glob("*.json") if f.stem not in IN_PARTS and not (OUT / f"{f.stem}.md").exists())
    for j, f in enumerate(lone, len(reports) + 1):
        data = json.loads(f.read_text())
        md += [f"## I{j}. {f.stem} (JSON only; {writer_of(f.stem)})", ""]
        if f.stat().st_size > 50_000 and isinstance(data, dict):      # per-ask rows: counted, not printed
            md += [f"{len(data):,} rows, one per ask; values counted:", "", "```",
                   json.dumps(dict(Counter(json.dumps(v) for v in data.values()).most_common(20)), indent=1), "```", ""]
        else:
            md += ["```json", json.dumps(data, indent=1, ensure_ascii=False), "```", ""]
    return md


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--no-refresh", action="store_true", help="use the three reports as they are on disk")
    args = parser.parse_args()
    if not args.no_refresh:
        refresh()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    b, md_b = part_b()
    c, md_c = part_c()
    d, md_d = part_d()
    reports = {n: ((FINAL / f"{n}.md").read_text(), load(FINAL / f"{n}.json"))
               for n in ("final-report", "final-results-extra", "final-sca-recheck")}
    head = [
        "# ALL RESULTS — FINAL (LSREP, LongMemEval-S, LoCoMo, BEAM) and Z4 (Mem0, A-Mem, Graphiti)", "",
        f"Generated {date.today().isoformat()} at commit `{commit}` by `experiments/final/all_results.py` — **do not edit "
        "by hand; re-run it.** **Version: v3** (`main` at the FINAL freeze) — not comparable with paper 1's v2 numbers.", "",
        "Grades: judge Muse 1.3, rubric grade-2 (correct / partial / incorrect / uncertain; ACC counts only "
        "'correct'); synthetic grades re-graded with SOURCES filled (pre-registration revision 21). Second-model "
        "checks: GPT-6 Luna answers, Claude Haiku 5.5 judges (revision 20).", "",
        "## Where each number comes from", "",
        "| source (under logs/, gitignored, kept locally) | holds |", "|---|---|",
        "| `final-run-main/grade-<history>/report.json` | per-question outcomes and every per-conversation measure |",
        "| `final-run-main/grade-<history>/grades.json` | the judge's verdicts, claim by claim |",
        "| `z4-run-main/grade-z4-<system>-<history>/report.json` | Mem0 / A-Mem / Graphiti on the same LSREP asks |",
        "| `final-run-main/grade-LOCOMO-*`, `grade-baseline-<system>-LOCOMO-*` | LoCoMo grades (J, F1, BLEU-1) |",
        "| `final-run-main/grade-BEAM-*`, `upper-grade-BEAM-500K-*` | BEAM grades; the 500K full-history upper bound |",
        "| `final-run-main/grade-lmes`, `explore-lmes-instr-grade` | LongMemEval-S; the memory-sentence explore run |",
        "| `final-run-main/subset-grade-*`, `crossjudge-*` | second-model checks (answerer subset, cross-family judge) |",
        "| `final-run-main/human-sample/` | the judge-vs-maintainer sample (key kept apart) |",
        "| `final-run-main/final-report.*` (report.py) | Part A: the pre-registered report |",
        "| `final-run-main/final-results-extra.*` (results_extra.py) | Part A: SCA parts, Z4 joined, detectable difference |",
        "| `final-run-main/final-sca-recheck.*` (sca_recheck.py) | Part A: SCA as a band, judged … rechecked |",
        "", "Run parameters, models and corpora: docs/PROVENANCE.md. What was decided before the results: "
        "docs/specs/FINAL_PREREGISTRATION.md.", "",
        "## Contents", "",
        "- **Part A** — the pre-registered report (A1), its additions (A2), SCA re-checked (A3)",
        "- **Part B** — computed by the run, never printed: B1 SCA@d · B2 ER/SPF/SFR · B3 cost · B4 by question type · "
        "B5 ungraded · B6 decay on vs neutral · B7 compressed-memory credit · B8 no-memory controls · B9 benchmarks per category",
        "- **Part C** — added after the results were opened: C1 repeated asks · C2 style invariance S1 vs S8 · "
        "C3 S9 parts on every measure · C4 accuracy per conversation, all systems",
        "- **Part D** — the judge checked by hand: D1 grades · D2 claim checker · D3 SCA calibrated · "
        "D4 never-said advice questions · D5 wrong references",
        "- **Part E** — still open",
        "- **Part F** — added 2026-12-02: F1 how the synthetic suite was generated · F2 memory-system run record · "
        "F3 LoCoMo answer length · F4 ICE answered locally · F4b at a 2K budget, locally · F4c ICE and vector at 2K, cloud · F5 LoCoMo short answers (plain-retrieval prompt) · F6 (memory-system prompt) · "
        "F7 (GPT-4o-mini answering) · F8 LongMemEval-S official protocol · F9 LoCoMo J under Mem0's judge",
        "- **Part G** — questions readers raised, answered from the saved grades (revision 31): partial credit · families as the unit · first/last ask · never said · the human sample by suite",
        "- **Part H** — added 2026-12-20, its own set-up (Qwen4 reader, GLM judge; never mixed with FINAL's): H1 the deferred runs on the six "
        "people and S9 · H2 made-up claims, side table",
        "- **Part I** — every other result file in experiments/final/results, as its own script wrote it (added 2026-12-20, so that this "
        "one file holds every result): reports first, then the JSON-only results", ""]
    body = head + ["# Part A — the pre-registered report and its additions", "",
                   "## A1. final-report (report.py)", "", demote(reports["final-report"][0], 2), "",
                   "## A2. final-results-extra (results_extra.py)", "", demote(reports["final-results-extra"][0], 2), "",
                   "## A3. final-sca-recheck (sca_recheck.py)", "", demote(reports["final-sca-recheck"][0], 2), ""]
    gen, runs, la, loc, ls, lz, lo = (synthetic_generation(), memory_system_runs(), locomo_answer_length(),
                                      local_answerer(), locomo_short(), locomo_short("zep"), locomo_short("zep4omini"))
    oc, l2, c2 = official_checks(), local_2k(), cloud_2k()
    body += (md_b + md_c + md_d + part_f(gen, runs, la, loc, ls, lz, lo) + part_f_local_2k(l2) + part_f_cloud_2k(c2)
             + part_f_official(oc))
    import experiments.final.reader_checks as reader_checks
    me = sys.modules[__name__]
    rc = reader_checks.compute(me)
    overlap = load(FINAL / "classifier-overlap.json")
    body += reader_checks.markdown(me, rc) + reader_checks.overlap_markdown(overlap)
    dated = reader_checks.dated(me) or reader_checks.dated(me, "dated-time")
    from experiments.final.everyday import results as everyday_results
    everyday = everyday_results()
    body += reader_checks.dated_markdown(me, dated) + reader_checks.everyday_markdown(me, everyday)
    prog, perc = reader_checks.token_progress(me), reader_checks.tokens_per_correct(me, c2)
    body += reader_checks.token_markdown(me, prog, perc)
    missed = reader_checks.intervals(me)
    body += reader_checks.intervals_markdown(me, missed)
    deferred = {n: ((OUT / f"{n}.md").read_text(), load(OUT / f"{n}.json")) for n in ("DEFERRED_QWEN_GLM", "CLAIMS_SIDE")
                if (OUT / f"{n}.md").exists()}
    body += ["# Part H — deferred runs, Qwen4 reader and GLM judge (added 2026-12-20; its own set-up)", ""]
    for i, (n, script) in enumerate((("DEFERRED_QWEN_GLM", "deferred_results.py"), ("CLAIMS_SIDE", "claims_side.py")), 1):
        if n in deferred:
            body += [f"## H{i}. {n} ({script})", "", demote(deferred[n][0], 2), ""]
    body += part_i()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ALL_RESULTS.md").write_text("\n".join(body) + "\n")
    (OUT / "ALL_RESULTS.json").write_text(json.dumps(dict(
        generated=date.today().isoformat(), commit=commit, version="v3",
        part_a={n: j for n, (_, j) in reports.items()}, part_b=b, part_c=c, part_d=d, datasets=datasets(), synthetic_generation=gen, memory_system_runs=runs, locomo_answer_length=la, local_answerer=loc, locomo_short=ls, locomo_short_zep=lz, locomo_short_zep4omini=lo, official_checks=oc, local_2k=l2, cloud_2k=c2, reader_checks=rc, classifier_overlap=overlap, dated_baselines=dated, everyday=everyday, token_progress=prog, tokens_per_correct=perc, intervals=missed, deferred={n: j for n, (_, j) in deferred.items()}), indent=1, ensure_ascii=False) + "\n")
    print(OUT / "ALL_RESULTS.md")


if __name__ == "__main__":
    main()
