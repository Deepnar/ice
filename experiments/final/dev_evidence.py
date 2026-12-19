"""What ICE's development showed about its parts, recomputed from the saved runs (2026-12-19; no model call).

Development evidence, not FINAL: the two development histories, WORLD (B) and C, which ICE was tuned on, and one development
store (the 67 reviewed questions of the v3 repair). Every paired difference is counted the way FINAL counts (per question,
95% interval resampling whole question families: experiments/final/parts.paired), so these numbers sit beside FINAL's in one
table; where an older note in experiments/z2/results disagrees, this file wins (docs/PAPERS_PENDING.md P63 has each row's
check and tier).

build_up  Z2 S11 (grade-1, v3 as Z2 ran it): each part added in a fixed order, and full ICE with one part removed. Scored
          per point (every required point covered, no replaced value given as current), which agrees with the fixed
          grade-2 judge on 90% (B) and 92% (C) of a checked sample (judge_check); the judge's own "correct" beside it.
          The source-check fault (F1, fixed afterwards) was live from the gate step on.
retests   Z3 judging run 2 (grade-2, fault fixed, 256 candidates): turn summaries off, conversation order, originals first,
          policy text, wider legs + originals, each against the shipped setting.
r7        the frozen candidate against plain search, budget-matched, grade-2.
clusters  audit A12: answer turns kept in scope by automatic cluster scoping, by similarity floor (one development store).
codex     the graph (legacy codex) against fact sentences and no codex, on the same store: answer turns in the prompt, tokens.
quality   audit S8: a judge model reads sampled stored items against their source turns (faithful, complete, current).
pool      R2: answer turns in the prompt by the reranker's candidate pool (64 / 128 / 256 / 512), fault fixed.

    uv run --no-sync python experiments/final/dev_evidence.py      writes experiments/final/results/DEV_EVIDENCE.{json,md}
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final.parts import paired  # noqa: E402
from experiments.final.union import OUT  # noqa: E402
from experiments.z2.judge_check import per_point  # noqa: E402
from experiments.z2.retest_coverage import read as coverage_read  # noqa: E402

LOGS = ROOT / "logs"
FIXPASS = ROOT.parent / "ice-worktrees" / "fix-pass" / "logs"                 # where Z3 judging, R2 and R7 ran
HISTORIES = ("B", "C")
STEPS = (("add_1_bm25", "warm_vector", "keyword search in, reranker off"), ("add_2_rerank", "add_1_bm25", "reranker"),   # warm_vector is reranked (TRAPS 185)
         ("add_3_codex", "add_2_rerank", "facts"), ("add_4_summaries", "add_3_codex", "turn summaries"),
         ("add_5_notes", "add_4_summaries", "conversation notes"), ("add_6_procedural", "add_5_notes", "procedures"),
         ("add_7_gate", "add_6_procedural", "source check (fault, fixed later)"), ("add_8_clusters", "add_7_gate", "clusters"),
         ("add_9_temporal", "add_8_clusters", "time leg"), ("full", "add_9_temporal", "maintenance"))
REMOVED = (("loo_bm25", "keyword search"), ("loo_rerank", "reranker"), ("loo_codex", "facts"), ("loo_summaries", "turn summaries"),
           ("loo_notes", "conversation notes"), ("loo_procedural", "procedures"), ("loo_gate", "source check (fault)"),
           ("loo_clusters", "clusters"), ("loo_temporal", "time leg"), ("loo_maintenance", "maintenance"))
RETESTS = ("retest_c256_no_summaries", "retest_c256_order", "retest_c256_originals_first", "retest_c256_policy", "retest_c256_wide_originals")
SHIPPED = "retest_cand256"
POOLS = ("retest_cand64", "retest_cand128", "retest_cand256", "retest_cand512")
KINDS = ("turn_summary", "conversation_note", "procedural", "session_summary", "codex_fact", "entity_link", "cluster")


def rate(d):
    return round(sum(d.values()) / len(d), 6) if d else None


def grades(path, score):
    """{condition: {"h|ask": 0 or 1}} for the questions (no-memory controls left out), from one grades.json."""
    g, out = json.loads(path.read_text()), defaultdict(dict)
    for k, r in g["graded"].items():
        cond, ask = k.split("|", 1)
        if ":ctl" in ask or "grade" not in r:
            continue
        out[cond][f"{ask.split(':', 1)[0]}|{ask}"] = int(score(r))
    return g["policy"], out


def build_up(h):
    path = LOGS / "z2-run-main" / f"s11-{h}" / "grades.json"
    res = {}
    for name, score in (("per_point", per_point), ("judge_correct", lambda r: r["grade"] == "correct")):
        policy, by = grades(path, score)
        res[name] = dict(policy=policy, rates={c: dict(score=rate(v), questions=len(v)) for c, v in sorted(by.items())},
                         added={n: paired(by[a], by[b]) for a, b, n in STEPS if a in by and b in by},
                         removed={n: paired(by["full"], by[c]) for c, n in REMOVED if c in by})
    return res


def graded_against(folder, base, conds):
    policy, by = grades(folder / "grades.json", lambda r: r["grade"] == "correct")
    return dict(policy=policy, rates={c: dict(score=rate(v), questions=len(v)) for c, v in sorted(by.items())},
                minus_base={c: paired(by[c], by[base]) for c in conds if c in by})


def judge_check(h):
    text = (FIXPASS / "z3-judging" / f"judge-check-{h}" / "report.txt").read_text()
    a, n = map(int, re.search(r"per-point rescoring of grade-1 on (\d+)/(\d+)", text).groups())
    i, m = map(int, re.search(r"invariance: grade unchanged after a true extra detail on (\d+)/(\d+)", text).groups())
    return dict(agree=a, compared=n, share=round(a / n, 4), invariance=i, invariance_n=m)


def clusters():
    rows = json.loads((LOGS / "audit-a12-clustering-2026-10-15-r1" / "results.json").read_text())
    return [dict(floor=r["floor"], clusters=r["clusters"], largest=r["largest"], kept=int(r["gold_in_scope"].split("/")[0]),
                 gold=int(r["gold_in_scope"].split("/")[1]), questions_losing=r["out"]) for r in rows]


def codex():
    base, out = LOGS / "codex-v4-qualification-2026-10-15-r1", {}
    for run, arms in (("retrieval-compare", ("legacy", "facts", "no_codex")), ("retrieval-compare-final", ("facts", "no_codex"))):
        rows = [json.loads(line) for line in (base / run / "probes.jsonl").read_text().splitlines() if line.strip()]
        for arm in arms:
            s = dict(questions=0, gold=0, answer_turns=0, all_found=0, codex_tokens=0, prompt_tokens=0)
            for r in rows:
                a = r.get(arm)
                if not a:
                    continue
                c = a["coverage"]
                s["questions"] += 1
                s["gold"] += c["gold_turns"]
                s["answer_turns"] += c["selected_or_source_note"]
                s["all_found"] += c["selected_or_source_note"] == c["gold_turns"]
                s["codex_tokens"] += sum(v["tokens"] for k, v in a["selected_by_leg"].items() if "codex" in k or k == "facts")
                s["prompt_tokens"] += a["selected_tokens"]
            out[f"{run}:{arm}"] = s
    return out


def quality(h):
    kinds = json.loads((LOGS / "z2-run-main" / f"s8-{h}" / "bg-audit.json").read_text())
    k, agree = kinds["kinds"], kinds["agreement"]
    return dict(second_judge=dict(same=agree["same"], compared=agree["compared"], share=agree["rate"]),
                kinds={n: {c: dict(yes=v["yes"], judged=v["yes"] + v["no"], share=v["yes_rate"], ci95=v["ci95"])
                           for c, v in k[n].get("criteria", {}).items() if v.get("yes_rate") is not None}
                       for n in KINDS if n in k})


def pool(h):
    occ = json.loads((LOGS / "z2-questions-final" / h / "occurrences.json").read_text())
    gold = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}":
            {int(c["turn"]) for c in o["reference"].get("citations", []) if c.get("turn") is not None} for o in occ}
    rows = coverage_read(FIXPASS / f"z2-retest-{h}" / "units", gold, only=set(POOLS))
    rows |= {f"z2:{c}": r for c, r in coverage_read(LOGS / "z2-run-main" / f"s9-{h}" / "units", gold, only={"bare_vector", "full_default"}).items()}
    return {c: dict(questions=len(r), answer_turns=round(sum(x[0] for x in r.values()) / len(r), 4)) for c, r in rows.items() if r}


def main():
    res = dict(histories={h: dict(build_up=build_up(h), judge_check=judge_check(h),
                                  retests=graded_against(FIXPASS / f"z2-retest-{h}-grades", SHIPPED, RETESTS),
                                  r7=graded_against(FIXPASS / f"z2-r7-{h}-grades", "bare_vector", ("r7_frozen",)),
                                  quality=quality(h), pool=pool(h)) for h in HISTORIES},
               clusters=clusters(), codex=codex())
    (OUT / "DEV_EVIDENCE.json").write_text(json.dumps(res, indent=1) + "\n")
    pc = lambda x: "—" if x is None else f"{100 * x:.1f}"
    iv = lambda t: f"{100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}]" if t and t["ci95"] else "—"
    md = ["# What ICE's development showed about its parts", "",
          "Written by `experiments/final/dev_evidence.py`; do not edit by hand. Development evidence: the two development histories "
          "(WORLD = B, and C), which ICE was tuned on. Intervals as FINAL's (per question, whole families resampled).", ""]
    for h, r in res["histories"].items():
        b = r["build_up"]
        jc = r["judge_check"]
        md += [f"## {h}", "", f"Per-point score agrees with the fixed judge on {jc['agree']} of {jc['compared']} checked answers; "
               f"a true extra detail changed no grade ({jc['invariance']} of {jc['invariance_n']}).", "",
               "| part added (fixed order) | per point | judge's correct |", "|---|---|---|"]
        md += [f"| {n} | {iv(b['per_point']['added'].get(n))} | {iv(b['judge_correct']['added'].get(n))} |" for _, _, n in STEPS]
        md += ["", "| part removed from full ICE (full minus without) | per point | judge's correct |", "|---|---|---|"]
        md += [f"| {n} | {iv(b['per_point']['removed'].get(n))} | {iv(b['judge_correct']['removed'].get(n))} |" for _, n in REMOVED]
        rates = b["per_point"]["rates"]
        md += ["", "Per point: " + ", ".join(f"{c} {pc(rates[c]['score'])}" for c in ("warm_vector", "add_1_bm25", "add_2_rerank", "add_3_codex", "full", "bare_vector") if c in rates), ""]
        t = r["retests"]
        md += ["| retest (grade-2) | correct | minus shipped |", "|---|---|---|", f"| shipped (256 candidates) | {pc(t['rates'][SHIPPED]['score'])} | — |"]
        md += [f"| {c} | {pc(t['rates'][c]['score'])} | {iv(t['minus_base'].get(c))} |" for c in RETESTS if c in t["rates"]]
        s = r["r7"]
        md += ["", f"Frozen ICE {pc(s['rates']['r7_frozen']['score'])}, plain search {pc(s['rates']['bare_vector']['score'])}: "
               f"{iv(s['minus_base']['r7_frozen'])} (grade-2, {s['rates']['r7_frozen']['questions']} questions).", ""]
        md += ["Answer turns in the prompt by candidate pool: " + ", ".join(f"{c.replace('retest_cand', '')} {pc(r['pool'][c]['answer_turns'])}" for c in (*POOLS, "z2:bare_vector") if c in r["pool"]), ""]
        q = r["quality"]
        md += [f"Stored items judged against their source turns (a second judge agrees on {pc(q['second_judge']['share'])}%):", "",
               "| kind | faithful | complete | current | valid |", "|---|---|---|---|---|"]
        md += [f"| {n} | " + " | ".join(f"{v[c]['yes']}/{v[c]['judged']}" if c in v else "—" for c in ("faithful", "complete", "current", "decision_valid")) + " |"
               for n, v in q["kinds"].items()] + [""]
    md += ["## One development store (67 reviewed questions)", "", "| automatic cluster scoping, floor | clusters | answer turns kept | questions losing one |", "|---|---|---|---|"]
    md += [f"| {c['floor']} | {c['clusters']} | {c['kept']}/{c['gold']} | {c['questions_losing']} |" for c in res["clusters"]]
    md += ["", "| codex arm | answer turns in the prompt | questions with every one | codex tokens |", "|---|---|---|---|"]
    md += [f"| {k} | {v['answer_turns']}/{v['gold']} | {v['all_found']}/{v['questions']} | {v['codex_tokens']:,} |" for k, v in res["codex"].items()]
    (OUT / "DEV_EVIDENCE.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
