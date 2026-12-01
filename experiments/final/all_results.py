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
the S9 parts test on every measure and on prompt tokens. Part D is what is still pending.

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
         "full_context": "full context", "all_evidence": "oracle (all evidence)", "full_b2000": "ICE, 2K budget",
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


# ---------- Part D: pending ----------

def part_d():
    human = load(FINAL / "human-sample" / "agreement.json")
    md = ["# Part D — pending", ""]
    if human:
        md += ["## Judge vs the maintainer (pre-registered §4)", "", "```json", json.dumps(human, indent=1), "```", ""]
    else:
        md += ["- **Judge vs the maintainer** (pre-registered §4, revision 12's stratified 162-answer sample): grading "
               "in progress; `human_sample.py agree FILE` writes logs/final-run-main/human-sample/agreement.json, "
               "and this file picks it up on the next run.", ""]
    md += ["- **Claim checker** — SCA stays a band [judged, rechecked] until the claim check, which shows its "
           "judge at most CLAIM_PASSAGES passages per answer, is fixed and re-run (found 2026-11-30; "
           "experiments/final/sca_recheck.py).",
           "- **S9 codex and SCA** — removing the codex raises SCA against `full` (C3), but not against "
           "`full_default`, and adding it in the build-up ladder leaves SCA unchanged: unconfirmed until the claim "
           "checker is fixed.", ""]
    return dict(judge_vs_human=human), md


def refresh():
    for args in (["experiments/final/report.py", "--run", str(FINAL)], ["experiments/final/results_extra.py"],
                 ["experiments/final/sca_recheck.py"]):
        subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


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
        "- **Part D** — pending", ""]
    body = head + ["# Part A — the pre-registered report and its additions", "",
                   "## A1. final-report (report.py)", "", demote(reports["final-report"][0], 2), "",
                   "## A2. final-results-extra (results_extra.py)", "", demote(reports["final-results-extra"][0], 2), "",
                   "## A3. final-sca-recheck (sca_recheck.py)", "", demote(reports["final-sca-recheck"][0], 2), ""]
    body += md_b + md_c + md_d
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ALL_RESULTS.md").write_text("\n".join(body) + "\n")
    (OUT / "ALL_RESULTS.json").write_text(json.dumps(dict(
        generated=date.today().isoformat(), commit=commit, version="v3",
        part_a={n: j for n, (_, j) in reports.items()}, part_b=b, part_c=c, part_d=d), indent=1, ensure_ascii=False) + "\n")
    print(OUT / "ALL_RESULTS.md")


if __name__ == "__main__":
    main()
