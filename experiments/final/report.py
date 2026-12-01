"""FINAL report (FINAL_PREREGISTRATION r2; FINAL_experiments.md §2.1): one table per dataset,
never pooled.

Per history, from grade-<h>/report.json's `scoring` (experiments/z2/scoring.py): M1 accuracy,
M2 supported current accuracy overall and on out-of-window questions, the hallucination rates,
prompt tokens and TUR; the primary tests' verdicts (§3), hallucination non-inferiority, M2 by
evidence distance, update accuracy, turn-cited evidence recall, context precision and — for B
and S9 — the fidelity audit; the judge's 1–5 as a descriptive column. Then: BEAM nugget means
per tier; LongMemEval-S (upstream yes/no + grade); run-to-run variance (S1 replayed twice, in
M1/M2); the cloud-answerer subset (does ICE keep its margin under a non-Meta answerer?); the
cross-family judge check (does Muse 1.3 grade Muse 1.2's answers more leniently?); and the
judge's agreement with the maintainer's blind sample.

    uv run --no-sync python experiments/final/report.py --run logs/final-run-main
"""

import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _load(path):
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else None


def condition_summary(report):
    """Per condition: weighted mean score and hallucination measures across question types."""
    out = {}
    for cond, kinds in (report or {}).get("by_condition_and_type", {}).items():
        cells = [c for c in kinds.values() if c.get("graded")]
        graded = sum(c["graded"] for c in cells)
        weighted = lambda field: (round(sum(c[field] * c["graded"] for c in cells if c.get(field) is not None)
                                        / max(1, sum(c["graded"] for c in cells if c.get(field) is not None)), 3)
                                  if any(c.get(field) is not None for c in cells) else None)
        out[cond] = dict(graded=graded, mean_score=weighted("mean_score"), superseded_rate=weighted("superseded_rate"),
                         invented_rate=weighted("invented_rate"),
                         abstention_accuracy=kinds.get("negative", {}).get("abstention_accuracy") or weighted("abstention_accuracy"),
                         attribution_score=(kinds.get("attribution") or {}).get("mean_score"))
    return out


def costs(read_dir, answers_dir, units=None):
    """Per condition: mean prompt tokens per answer (read passes) and mean answer seconds."""
    from experiments.z2.report import unit_index
    if units is None:
        units = unit_index(read_dir) if Path(read_dir).exists() else {}
    secs = {}
    if (Path(answers_dir) / "answers.jsonl").exists():
        rows = {json.loads(l)["prompt_sha256"]: json.loads(l) for l in (Path(answers_dir) / "answers.jsonl").read_text().splitlines() if l.strip()}
        index = json.loads((Path(answers_dir) / "index.json").read_text())["index"]
        for key, sha in index.items():
            if sha in rows and rows[sha].get("seconds"):
                secs.setdefault(key.split("|", 1)[0], []).append(rows[sha]["seconds"])
    toks = {}
    for key, meta in units.items():
        if meta.get("prompt_tokens"):
            toks.setdefault(key.split("|", 1)[0], []).append(meta["prompt_tokens"])
    return {c: dict(prompt_tokens=round(statistics.fmean(toks[c])) if toks.get(c) else None,
                    answer_seconds=round(statistics.fmean(secs[c]), 1) if secs.get(c) else None)
            for c in sorted(set(toks) | set(secs))}


def beam(run):
    out = {}
    for tier in ("100K", "500K"):              # the 1M tier was dropped 2026-10-28
        cells = {}
        for path in sorted(Path(run).glob(f"grade-BEAM-{tier}-*/beam-report.json")):
            for cond, kinds in json.loads(path.read_text())["by_condition_and_type"].items():
                for c in kinds.values():
                    acc = cells.setdefault(cond, [0.0, 0])
                    if c["graded"] and c["mean_score"] is not None:
                        acc[0] += c["mean_score"] * c["graded"]
                        acc[1] += c["graded"]
        out[tier] = {c: dict(graded=n, mean_score=round(s / n, 4) if n else None) for c, (s, n) in cells.items()}
        for cond, toks in beam_prompt_tokens(run, tier).items():      # added 2026-12-01: cost beside the score
            out[tier].setdefault(cond, dict(graded=None, mean_score=None))["prompt_tokens"] = toks
    return out


def beam_prompt_tokens(run, tier):
    """Mean prompt tokens per condition on one BEAM tier: local-read-BEAM-<tier>-* for every condition,
    upper-read-BEAM-<tier>-* for the full history (added 2026-12-01)."""
    return prompt_tokens_of(*sorted(Path(run).glob(f"local-read-BEAM-{tier}-*")),
                            *sorted(Path(run).glob(f"upper-read-BEAM-{tier}-*")))


# Headline suites (pre-registration r2 §3, revised 2026-10-28): pooled first; each conversation is
# a deep dive under the aspect it was built to test. B is pooled with the held-out chats, stated
# plainly: Z2 used B to test the system and find bugs — its findings shaped fix-pass changes, but
# no hyper-parameter sweep ran on it — and its FINAL questions are sealed. D, the v3
# hyper-parameter tuning history, was dropped from FINAL (2026-10-28).
# S8 is S1's style twin (same questions) — counted once, through S1.
# The synthetic suite carries the claims — anyone can inspect it (plans, questions, answer keys and
# conversations are released); the private suite checks them on real chats and is not releasable
# (maintainer, 2026-10-28).
SUITES = {
    "LSREP synthetic — carries the claims (releasable)": ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"),
    "LSREP private — real-world check, not releasable (A, SW, LAP, ICE2 held out; B tested in Z2, its questions sealed)":
        ("A", "SW", "LAP", "ICE2", "B"),
}

# The named measures (pre-registration §2, 2026-10-28): ACC accuracy · SCA supported current
# accuracy · SCA-BW SCA beyond the window · UA update accuracy · OVR outdated-value rate · ICR
# invented-claim rate · NSR never-said answer rate · AER attribution-error rate · TUR token utility
# ratio (correct answers per 1,000 prompt tokens) · SPF supporting-fragment precision · SFR
# stale-fragment rate · ER evidence recall.
LABELS = {"full": "ICE, decay neutral (the parts test's reference)", "full_context": "full context",
          "all_evidence": "oracle setting (answer sessions only)",
          "full_default": "ICE", "full_b2000": "ICE at a 2K memory budget", "bare_vector": "plain vector search",
          "long_context": "long context (256K)", "recent_only": "recent turns only", "graphiti": "Graphiti",
          "mem0": "Mem0", "amem": "A-Mem", "full_history": "full history"}

HEADLINE = ("graded", "m1", "m2", "outdated", "invented", "confident_never_said", "attribution_wrong",
            "prompt_tokens", "tur", "tokens_per_correct")


def headline(scoring):
    """Per condition: the r2 headline numbers, with M2 on out-of-window questions beside them."""
    if not scoring:
        return {}
    out = {}
    for cond, row in scoring["by_condition"].items():
        out[cond] = {k: row.get(k) for k in HEADLINE}
        out[cond]["m2_out_of_window"] = scoring["by_window"][cond]["out"]["m2"]
        out[cond]["update_m2"] = scoring["update_accuracy"][cond]["m2"]
    return out


def history_table(run, h, read_dir, answers_dir):
    from experiments.final import decision_report
    from experiments.z2.histories import HISTORIES
    from experiments.z2.report import unit_index
    report = _load(run / f"grade-{h}" / "report.json") or {}
    sc = report.get("scoring")
    units = unit_index(read_dir) if Path(read_dir).exists() else {}
    turns = HISTORIES[h.removesuffix("-repeat")].turns
    return dict(headline=headline(sc), primary_tests=(sc or {}).get("primary_tests"),
                noninferiority=(sc or {}).get("hallucination_noninferiority"),
                by_distance=(sc or {}).get("by_distance"), evidence_recall=(sc or {}).get("evidence_recall"),
                context_precision=(sc or {}).get("context_precision"),
                fidelity={c: f["state"] for c, f in ((sc or {}).get("fidelity") or {}).items()
                          if f["state"] != "not ablated here"} or None,
                write_cost=(sc or {}).get("write_cost"), window_rule=(sc or {}).get("window_rule"),
                questions=(sc or {}).get("questions"), out_of_window=(sc or {}).get("out_of_window"),
                descriptive_1_5=condition_summary(report), costs=costs(read_dir, answers_dir, units),
                memory_decision=decision_report.history(units, _load(run / f"grade-{h}" / "grades.json"), turns,
                                                        "full_default"))


def memory_decision_benchmarks(run):
    """Revision 5 on the benchmarks: every question needs memory, so MDM only, by their own question
    types — and LoCoMo's no-memory controls, ICE and the three memory systems (MDF, NMH)."""
    from experiments.final import decision_report as D
    from experiments.z2.report import unit_index
    run = Path(run)

    def pooled(dirs):
        index = {}
        for d in dirs:
            for key, row in unit_index(d).items():
                cond, ask = key.split("|", 1)
                index[f"{cond}|{d.name}:{ask}"] = row
        return index
    out = {}
    for name, dirs, ice in (("LongMemEval-S", [run / "local-lmes"], "full"),
                            ("BEAM", sorted(run.glob("local-read-BEAM-*")), "full_default"),
                            ("LoCoMo", sorted(run.glob("local-read-LOCOMO-*")), "full_default")):
        dirs = [d for d in dirs if (d / "units").exists()]
        if dirs:
            out[name] = D.decision(pooled(dirs), ice)
    verdicts = {}
    for path in sorted(run.glob("grade-*LOCOMO-*/locomo-controls.json")):
        for key, v in json.loads(path.read_text())["verdicts"].items():
            cond, ask = key.split("|", 1)
            verdicts[f"{cond}|{path.parent.name}:{ask}"] = v
    if verdicts and "LoCoMo" in out:
        out["LoCoMo"]["no_memory_harm"] = D.harm(verdicts)
    return out or None


def cross_judge(run):
    """Muse 1.3 vs the cross-family judge on the subset contexts, pooled over the subset's
    histories (ask ids carry their history)."""
    from experiments.final.run_final import SUBSET
    from experiments.z2.scoring import judge_family_check
    graded = lambda path: ((_load(path) or {}).get("graded") or {})
    muse_main, other_main, muse_sub, other_sub = {}, {}, {}, {}
    for h in SUBSET:
        theirs_main = graded(run / f"crossjudge-{h}-main" / "grades.json")
        other_main.update(theirs_main)
        muse_main.update({k: v for k, v in graded(run / f"grade-{h}" / "grades.json").items() if k in theirs_main})
        other_sub.update(graded(run / f"crossjudge-{h}-subset" / "grades.json"))
        muse_sub.update(graded(run / f"subset-grade-{h}" / "grades.json"))
    if not (other_main and other_sub):
        return None
    return judge_family_check(muse_main, other_main, muse_sub, other_sub)


def locomo(run, exports=ROOT / "logs/final-locomo"):
    """LoCoMo (an extra table, prereg r2 §4), pooled over its 10 conversations, per ICE condition and
    per memory system, the way memory papers report it — Mem0's protocol (experiments/locomo/
    grade.py): J, F1 and BLEU-1 on categories 1–4 — with each system's prompt size and its share of
    the conversation beside them (a short conversation can be "remembered" by reading most of it)."""
    from experiments.z2.report import unit_index
    from src.memory.tokens import count
    run, rows, context, length = Path(run), {}, {}, {}
    for store in sorted(run.glob("grade-*LOCOMO-*/locomo-grades.jsonl")):
        name = store.parent.name                  # grade-LOCOMO-<id> | grade-baseline-<system>-LOCOMO-<id>
        sid = name.split("LOCOMO-", 1)[1]
        graded = set()
        for line in store.read_text().splitlines():
            r = json.loads(line) if line.strip() else None
            if r and r["status"] == "graded":
                rows.setdefault(r["condition"], []).append(r)
                graded.add(r["key"])
        units = run / (f"local-read-LOCOMO-{sid}" if name.startswith("grade-LOCOMO") else name.replace("grade-", "local-", 1))
        if units.exists():
            if sid not in length:
                originals = json.loads((Path(exports) / sid / "originals.json").read_text())
                length[sid] = sum(count(r["prompt"] + "\n" + r["response"]) for r in originals)
            for key, u in unit_index(units).items():
                if u.get("prompt_tokens") and key in graded:
                    context.setdefault(key.split("|", 1)[0], []).append((u["prompt_tokens"], u["prompt_tokens"] / length[sid]))
    out = {}
    for cond, rs in rows.items():
        ctx = context.get(cond) or []
        out[cond] = dict(graded=len(rs), j=round(statistics.fmean(r["j"] for r in rs), 4),
                         f1=round(statistics.fmean(r["f1"] for r in rs), 4),
                         bleu1=round(statistics.fmean(r["bleu1"] for r in rs), 4),
                         prompt_tokens=round(statistics.fmean(t for t, _ in ctx)) if ctx else None,
                         share_of_conversation=round(statistics.fmean(sh for _, sh in ctx), 3) if ctx else None)
    return out or None


def prompt_tokens_of(*dirs):
    """Mean / median prompt tokens per condition over saved reads (the same source as LoCoMo's column)."""
    from experiments.z2.report import unit_index
    toks = {}
    for d in dirs:
        if Path(d).is_dir():
            for key, u in unit_index(Path(d)).items():
                if u.get("prompt_tokens"):
                    toks.setdefault(key.split("|", 1)[0], []).append(u["prompt_tokens"])
    return {c: dict(mean=round(statistics.fmean(v)), median=round(statistics.median(v)), reads=len(v))
            for c, v in toks.items()}


def longmemeval_s(run):
    """LongMemEval-S as the field reports it: its own judge's accuracy per condition, overall and
    by question type (oracle.py --upstream-only)."""
    grades = _load(Path(run) / "grade-lmes" / "oracle-grades.json")
    if not grades:
        return None
    cells = {}
    for key, r in grades.items():
        if r.get("status") != "graded" or r.get("upstream") is None:
            continue
        cond = key.split("|", 1)[0]
        for bucket in ("all", "abstention" if r.get("abstention") else r.get("type")):
            cells.setdefault(cond, {}).setdefault(bucket, []).append(bool(r["upstream"]))
    return {c: {b: dict(n=len(v), accuracy=round(sum(v) / len(v), 4)) for b, v in sorted(bs.items())}
            for c, bs in cells.items()}


def upper_bound(run):
    """BEAM's 500K tier: ICE as it runs, long context (256K) and the full history, all answered by
    Muse 1.2 on the same questions — BEAM scores, and paired differences per question with a 95%
    interval over questions (ICE − full history, long context − full history, ICE − long context)."""
    from experiments.z2.scoring import family_interval
    per_ask = {}
    stores = sorted(Path(run).glob("upper-grade-*/beam-grades.jsonl"))
    for store in stores:
        key = store.parent.name.removeprefix("upper-grade-")
        for main in (store, Path(run) / f"grade-{key}" / "beam-grades.jsonl"):
            if not main.exists():
                continue
            for line in main.read_text().splitlines():
                row = json.loads(line) if line.strip() else None
                if row and row["status"] == "graded":
                    cond, ask = row["key"].split("|", 1)
                    per_ask.setdefault(ask, {})[cond] = row["beam_score"]
    if not stores:
        return None
    conds = ("full_default", "long_context", "full_history")
    means = {c: round(statistics.fmean(v[c] for v in per_ask.values() if c in v), 4)
             for c in conds if any(c in v for v in per_ask.values())}
    out = dict(mean_score=means)
    for a, b in (("full_default", "full_history"), ("long_context", "full_history"), ("full_default", "long_context")):
        diffs = {q: v[a] - v[b] for q, v in per_ask.items() if a in v and b in v}
        out[f"{a} minus {b}"] = dict(questions=len(diffs), diff=round(statistics.fmean(diffs.values()), 4) if diffs else None,
                                     ci95=family_interval(diffs) if len(diffs) > 1 else None)
    return out


def build(run):
    run = Path(run)
    from experiments.final.run_final import PRIVATE
    from experiments.z2.histories import SYNTHETIC
    ours = set(PRIVATE) | set(SYNTHETIC) | {"S1-repeat"}       # deep dives are our own data only
    histories = sorted(p.name.removeprefix("grade-") for p in run.glob("grade-*")
                       if (p / "report.json").exists() and p.name.removeprefix("grade-") in ours)
    tables = {h: history_table(run, h, run / f"local-read-{h}", run / f"cloud-answers-{h}") for h in histories}
    variance = None
    if "S1" in tables and "S1-repeat" in tables:
        a, b = tables["S1"]["headline"], tables["S1-repeat"]["headline"]
        variance = {c: {m: round(b[c][m] - a[c][m], 4) for m in ("m1", "m2") if a[c][m] is not None and b[c][m] is not None}
                    for c in a if c in b}
    from experiments.z2.scoring import pool
    suites = {}
    for name, members in SUITES.items():
        parts = {h: (_load(run / f"grade-{h}" / "report.json") or {}).get("scoring") for h in members}
        parts = {h: sc for h, sc in parts.items() if sc}
        if parts:
            pooled = pool(parts)
            suites[name] = dict(histories=sorted(parts), missing=sorted(set(members) - set(parts)),
                                questions=pooled["questions"], out_of_window=pooled["out_of_window"],
                                headline=headline(dict(pooled, update_accuracy=pooled["update_accuracy"])),
                                primary_tests=pooled["primary_tests"], noninferiority=pooled["hallucination_noninferiority"],
                                by_distance=pooled["by_distance"])
    subset = {}
    for p in sorted(run.glob("subset-grade-*")):
        sc = (_load(p / "report.json") or {}).get("scoring")
        if sc:
            subset[p.name.removeprefix("subset-grade-")] = dict(headline=headline(sc), primary_tests=sc["primary_tests"])
    return dict(label="FINAL — suites pooled first, public benchmarks in their own scoring, then each conversation",
                suites=suites, histories=tables, beam=beam(run),
                longmemeval_s=longmemeval_s(run),
                longmemeval_s_prompt_tokens=prompt_tokens_of(Path(run) / "local-lmes"),
                run_to_run_variance_S1=variance, cloud_answerer_subset=subset or None,
                cross_family_judge=cross_judge(run), locomo=locomo(run), full_history_upper_bound=upper_bound(run),
                memory_decision_benchmarks=memory_decision_benchmarks(run),
                judge_vs_human=_load(run / "human-sample" / "agreement.json"))


def _pct(x):
    return "—" if x is None else f"{100 * x:.1f}"


def markdown(report):
    lines = [f"# {report['label']}", "",
             "M1 = correct; M2 = correct, current, nothing invented (declines never-said questions); "
             "out-of-window M2 = evidence beyond the long-context window. Percentages.", ""]

    def headline_table(head):
        out = ["| condition | graded | ACC | SCA | SCA-BW | UA | OVR | ICR | NSR | prompt tokens | TUR |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for c, v in head.items():
            out.append(f"| {LABELS.get(c, c)} | {v['graded']} | {_pct(v['m1'])} | {_pct(v['m2'])} | {_pct(v['m2_out_of_window'])} | "
                       f"{_pct(v['update_m2'])} | {_pct(v['outdated'])} | {_pct(v['invented'])} | "
                       f"{_pct(v['confident_never_said'])} | {v['prompt_tokens']} | {v['tur']} |")
        return out

    def test_lines(tests, noninferior):
        out = []
        for name, test in (tests or {}).items():
            if test.get("pairs") and test.get("p_holm") is None:
                out.append(f"- **{name}**: {test['verdict']} ({test['pairs']} pairs)")
            elif test.get("pairs"):
                out.append(f"- **{name}**: {test['verdict']} — difference {_pct(test['diff'])} points, 95% CI "
                           f"{[_pct(x) for x in test['ci95'] or []]}, Holm p {test['p_holm']:.4g}, {test['pairs']} pairs "
                           f"(detectable ≈ {_pct(test['detectable'])})")
        for measure, test in (noninferior or {}).items():
            if test.get("pairs"):
                out.append(f"- non-inferiority, {measure}: {'shown' if test['non_inferior'] else 'NOT shown'} "
                           f"(upper bound {_pct((test['ci95'] or [None, None])[1])} points)")
        return out

    if report.get("suites"):
        lines += ["# 1. Suites (pooled)", ""]
        for name, sv in report["suites"].items():
            lines += [f"## {name}", "", f"{', '.join(sv['histories'])} — {sv['questions']} questions, "
                      f"{sv['out_of_window']} out of window" + (f"; not yet graded: {', '.join(sv['missing'])}" if sv["missing"] else ""), ""]
            lines += headline_table(sv["headline"]) + [""] + test_lines(sv["primary_tests"], sv["noninferiority"]) + [""]
        lines += ["# 2. Public benchmarks (each in its own scoring) — below", "", "# 3. Each conversation (deep dives)", ""]
    for h, t in report["histories"].items():
        lines += [f"## {h}", "", f"{t['questions']} questions, {t['out_of_window']} out of window ({t['window_rule']}).", "",
                  "| condition | graded | M1 | M2 | M2 out-of-window | M2 on updates | outdated | invented | "
                  "confident never-said | prompt tokens | TUR | 1–5 (descriptive) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for c, v in t["headline"].items():
            lines.append(f"| {c} | {v['graded']} | {_pct(v['m1'])} | {_pct(v['m2'])} | {_pct(v['m2_out_of_window'])} | "
                         f"{_pct(v['update_m2'])} | {_pct(v['outdated'])} | {_pct(v['invented'])} | "
                         f"{_pct(v['confident_never_said'])} | {v['prompt_tokens']} | {v['tur']} | "
                         f"{(t['descriptive_1_5'].get(c) or {}).get('mean_score')} |")
        lines.append("")
        for name, test in (t["primary_tests"] or {}).items():
            if test.get("pairs") and test.get("p_holm") is None:
                lines.append(f"- **{name}**: {test['verdict']} ({test['pairs']} pairs)")
            elif test.get("pairs"):
                lines.append(f"- **{name}**: {test['verdict']} — difference {_pct(test['diff'])} points, 95% CI "
                             f"{[_pct(x) for x in test['ci95'] or []]}, Holm p {test['p_holm']:.4g}, {test['pairs']} pairs "
                             f"(detectable ≈ {_pct(test['detectable'])})")
        for measure, test in (t["noninferiority"] or {}).items():
            if test.get("pairs"):
                lines.append(f"- non-inferiority, {measure}: {'shown' if test['non_inferior'] else 'NOT shown'} "
                             f"(upper bound {_pct((test['ci95'] or [None, None])[1])} points)")
        if t["fidelity"]:
            lines.append("- fidelity: " + "; ".join(f"{c} {state}" for c, state in t["fidelity"].items()))
        lines.append("")
    for tier, conds in report["beam"].items():
        if conds:
            lines += [f"## BEAM {tier} (BEAM's own protocol, non-official judge)", ""] + \
                     [f"- {c}: " + (f"{v['mean_score']} over {v['graded']}" if v.get("mean_score") is not None
                                    else "not scored in this table")
                      + (f"; prompt tokens mean {v['prompt_tokens']['mean']}, median {v['prompt_tokens']['median']}"
                         f" ({v['prompt_tokens']['reads']} reads)" if v.get("prompt_tokens") else "")
                      for c, v in conds.items()] + [""]
    if report["run_to_run_variance_S1"]:
        lines += ["## Run-to-run variance (S1 replayed twice; second minus first, points)", ""] + \
                 [f"- {c}: M1 {_pct(d.get('m1'))}, M2 {_pct(d.get('m2'))}" for c, d in report["run_to_run_variance_S1"].items()] + [""]
    if report["cloud_answerer_subset"]:
        lines += ["## Cloud-answerer subset (non-Meta answerer)", ""]
        for h, sub in report["cloud_answerer_subset"].items():
            for name, test in sub["primary_tests"].items():
                if test.get("pairs") and test.get("p_holm") is not None:
                    lines.append(f"- {h} {name}: {test['verdict']} ({_pct(test['diff'])} points, {test['pairs']} pairs)")
        lines.append("")
    if report.get("locomo"):
        lines += ["## LoCoMo — Mem0's protocol, categories 1–4 (J by FINAL's judge, non-official; ~6% of LoCoMo's "
                  "answer key is wrong and J is generous by design)", "",
                  "| system | graded | J | F1 | BLEU-1 | prompt tokens | share of the conversation |",
                  "|---|---|---|---|---|---|---|"]
        for c, v in report["locomo"].items():
            lines.append(f"| {LABELS.get(c, c)} | {v['graded']} | {_pct(v['j'])} | {_pct(v['f1'])} | {_pct(v['bleu1'])} | "
                         f"{v['prompt_tokens']} | {_pct(v['share_of_conversation'])} |")
        lines.append("")
    if report.get("longmemeval_s"):
        lines += ["## LongMemEval-S — its own judge (prompts verbatim; judged by FINAL's model, non-official)", "",
                  "| condition | answered | accuracy | mean prompt tokens |", "|---|---|---|---|"]
        lt = report.get("longmemeval_s_prompt_tokens") or {}
        for c, bs in report["longmemeval_s"].items():
            lines.append(f"| {'ICE' if c == 'full' else LABELS.get(c, c)} | {bs['all']['n']} | {_pct(bs['all']['accuracy'])} | "
                         f"{lt.get(c, {}).get('mean', '—')} |")
        lines.append("")
    if report.get("full_history_upper_bound"):
        u = report["full_history_upper_bound"]
        lines += ["## Full history vs long context vs ICE (BEAM 500K tier, all answered by Muse 1.2)", "",
                  "- mean BEAM score: " + ", ".join(f"{c} {v}" for c, v in u["mean_score"].items())]
        lines += [f"- {k}: {v['diff']} over {v['questions']} questions, 95% CI {v['ci95']}"
                  for k, v in u.items() if k != "mean_score"] + [""]
    if report["cross_family_judge"]:
        j = report["cross_family_judge"]
        lines += ["## Cross-family judge (does Muse 1.3 favour Muse 1.2's answers?)", "",
                  f"- {j['reading']}: family effect {_pct(j['family_effect'])} points, 95% CI {[_pct(x) for x in j['ci95'] or []]}",
                  f"- agreement on Muse answers {j['on_muse_answers']['agreement']} (kappa {j['on_muse_answers']['kappa']}); "
                  f"on other-family answers {j['on_other_family_answers']['agreement']} (kappa {j['on_other_family_answers']['kappa']})", ""]
    lines += memory_decision_markdown(report)
    if report["judge_vs_human"]:
        j = report["judge_vs_human"]
        lines += ["## Judge vs the maintainer", "", f"- n {j['n']}, exact {j['exact']}, Cohen's kappa {j['cohen_kappa']}", ""]
    return "\n".join(lines) + "\n"


def memory_decision_markdown(report):
    """Revision 5: MDM misses, MDF false alarms, NMH no-memory harm, POS by history quarter."""
    lines = ["## The memory decision (revision 5) — MDM misses · MDF false alarms · NMH no-memory harm", "",
             "| data | questions | MDM | controls | MDF | memory tokens on a false alarm | read s fetching / skipping |",
             "|---|---|---|---|---|---|---|"]
    rows = [(h, t["memory_decision"]["decision"]) for h, t in report["histories"].items() if t.get("memory_decision")]
    rows += list((report.get("memory_decision_benchmarks") or {}).items())
    for name, d in rows:
        lines.append(f"| {name} | {d['questions']} | {_pct(d['mdm'])} | {d['controls']} | {_pct(d['mdf'])} | "
                     f"{d['mdf_memory_tokens']} | {d['read_seconds_fetching']} / {d['read_seconds_skipping']} |")
    lines.append("")
    for name, d in (report.get("memory_decision_benchmarks") or {}).items():
        lines.append(f"- {name} MDM by its question types: " + ", ".join(
            f"{t} {_pct(v['mdm'])} of {v['n']}" for t, v in d["mdm_by_type"].items()))
    harms = [(h, t["memory_decision"]["no_memory_harm"]) for h, t in report["histories"].items()
             if (t.get("memory_decision") or {}).get("no_memory_harm")]
    harms += [("LoCoMo", d["no_memory_harm"]) for d in [(report.get("memory_decision_benchmarks") or {}).get("LoCoMo") or {}]
              if d.get("no_memory_harm")]
    for name, by in harms:
        lines.append(f"- NMH {name}: " + ", ".join(f"{LABELS.get(c, c)} {_pct(v['nmh'])} worse / {_pct(v['better'])} "
                                                   f"better of {v['n']}" for c, v in by.items()))
    lines += ["", "**POS** — prompt tokens ICE minus the other condition, first vs last quarter of each history "
              "(mean, 95% CI, share where ICE is cheaper); SCA / MDM / MDF per quarter. Observational.", ""]
    for h, t in report["histories"].items():
        pos = (t.get("memory_decision") or {}).get("position")
        if not pos:
            continue
        for q in ("Q1", "Q4"):
            cell = pos[q]
            parts = [f"vs {LABELS.get(b, b)} {v['mean_delta']:+} {v['interval']} (ICE cheaper {_pct(v['ice_cheaper'])})"
                     for b, v in ((b, cell.get(f"tokens_vs_{b}")) for b in ("bare_vector", "long_context")) if v]
            lines.append(f"- {h} {q}: {cell['questions']} questions, SCA {_pct(cell['sca'])}, MDM {_pct(cell['mdm'])}, "
                         f"MDF {_pct(cell['mdf'])}; " + "; ".join(parts))
    return lines + [""]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    report = build(args.run)
    (args.run / "final-report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    (args.run / "final-report.md").write_text(markdown(report))
    print(args.run / "final-report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
