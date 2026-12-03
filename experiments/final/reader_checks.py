"""Part G of ALL_RESULTS: questions readers of the drafts raised, answered from the saved grades (2026-12-02; no new
model call; exploratory, pre-registration revision 31). Nothing here replaces a pre-registered number.

  partial_credit   ACC as registered (only 'correct') beside ACC counting 'partial' as correct, every system, and
                   ICE's paired difference both ways (families resampled whole)
  clustered        the primary ACC comparisons tested with whole families sign-flipped (a question asked several times
                   is one unit), on the per-question and on the family-mean difference
  leave_one_out    ICE minus baseline with one history left out at a time
  by_ask           ACC on every ask, on each family's first ask only and on its last ask only
  never_said       never-said questions split: never in the conversation / asked before the fact was said; declined
  human_by_suite   the blind human sample: judge and human 'correct' by suite and system, and what the human gave the
                   judge's 'partial' and 'incorrect'
  moving           how many scored questions come after a change, and every system's ACC on them
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

PERMUTATIONS, SEED = 20_000, 1


def sign_flip_p(families, per_question):
    """Two-sided p of the total difference when each family's sign is arbitrary (families independent, asks within not)."""
    import numpy as np
    v = np.array([sum(f) if per_question else sum(f) / len(f) for f in families], float)
    signs = np.random.default_rng(SEED).choice([-1, 1], size=(PERMUTATIONS, len(v)))
    return float((np.sum(np.abs(signs @ v) >= abs(v.sum()) - 1e-9) + 1) / (PERMUTATIONS + 1))


def graded(A, histories):
    """{(condition, "h|ask"): the judge's grade} for the conditions and asks outcomes() scores."""
    out = {}
    for h in histories:
        files = [(A.FINAL / f"grade-{h}/grades.json", A.MAIN)] + [(A.Z4 / f"grade-z4-{s}-{h}/grades.json", (s,)) for s in A.SYSTEMS]
        for path, conds in files:
            for key, v in json.loads(path.read_text())["graded"].items():
                c, ask = key.split("|", 1)
                if c in conds and v.get("status") == "graded":
                    out[(c, f"{h}|{ask}")] = v["grade"]
    return out


def suite_checks(A, histories):
    out, facts = A.outcomes(histories)
    grades = graded(A, histories)
    conds = (*A.MAIN, *A.SYSTEMS)
    mean = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    res = dict(questions=len(facts), families=len({q["family"] for q in facts.values()}))

    rates = {}
    for c in conds:
        g = [grades[(c, k)] for k in facts if (c, k) in grades]
        rates[c] = dict(n=len(g), strict=mean([x == "correct" for x in g]), lenient=mean([x in ("correct", "partial") for x in g]),
                        partial=sum(x == "partial" for x in g), uncertain=sum(x == "uncertain" for x in g))
    diffs = {}
    for b in conds[1:]:
        diffs[b] = {}
        for how, ok in (("strict", ("correct",)), ("lenient", ("correct", "partial"))):
            fam = collections.defaultdict(list)
            for k, q in facts.items():
                x, y = grades.get(("full_default", k)), grades.get((b, k))
                if x and y:
                    fam[q["family"]].append((x in ok) - (y in ok))
            diffs[b][how] = dict(diff=mean([d for f in fam.values() for d in f]), ci95=A.cluster_interval(fam))
    res["partial_credit"] = dict(rates=rates, ice_minus=diffs)

    res["clustered"], res["leave_one_out"] = {}, {}
    for b in ("bare_vector", "long_context"):
        fam, pairs = collections.defaultdict(list), {}
        for k, q in facts.items():
            x, y = out.get(("full_default", k)), out.get((b, k))
            if x and y:
                pairs[k] = int(bool(x["m1"])) - int(bool(y["m1"]))
                fam[q["family"]].append(pairs[k])
        fams = list(fam.values())
        res["clustered"][b] = dict(families=len(fams), questions=len(pairs), per_question=mean(list(pairs.values())),
                                   p_per_question=sign_flip_p(fams, True), family_mean=mean([sum(f) / len(f) for f in fams]),
                                   p_family_mean=sign_flip_p(fams, False))
        res["leave_one_out"][b] = {h: mean([v for k, v in pairs.items() if not k.startswith(h + "|")]) for h in histories}

    byfam = collections.defaultdict(list)
    for k, q in facts.items():
        byfam[q["family"]].append((int(k.split("@")[-1].split("#")[0]), k))
    asks = {"every ask": list(facts), "first ask": [sorted(v)[0][1] for v in byfam.values()],
            "last ask": [sorted(v)[-1][1] for v in byfam.values()]}
    res["by_ask"] = {n: dict(questions=len(ks), acc={c: mean([bool(out[(c, k)]["m1"]) for k in ks if (c, k) in out]) for c in conds})
                     for n, ks in asks.items()}

    ns = [k for k, q in facts.items() if q["never_said"]]
    groups = {"never in the conversation": [k for k in ns if ":NEG" in k or ":neg" in k],
              "asked before it was said": [k for k in ns if ":NEG" not in k and ":neg" not in k]}
    res["never_said"] = {g: dict(questions=len(ks), declined={c: sum(bool(out[(c, k)]["m1"]) for k in ks if (c, k) in out) for c in conds})
                         for g, ks in groups.items()}
    recheck = A.load(A.FINAL / "never-said-recheck/verdicts.json") or {}
    answered = {k for k, x in recheck.items() if x.get("answered") is True}
    scored = groups["never in the conversation"]
    if answered & set(scored):
        left = [k for k in scored if k not in answered]
        res["never_said"]["private, without those the conversation answers"] = dict(
            scored=len(scored), answered=len(answered & set(scored)), questions=len(left),
            declined={c: sum(bool(out[(c, k)]["m1"]) for k in left if (c, k) in out) for c in conds})

    moved = [k for k, q in facts.items() if q["updated"]]
    res["moving"] = dict(after_a_change=len(moved), of=len(facts),
                         acc={c: mean([bool(out[(c, k)]["m1"]) for k in moved if (c, k) in out]) for c in conds})
    return res


def human_by_suite(A):
    key = json.loads((A.HUMAN / "key.json").read_text())
    human = json.loads((A.HUMAN / "verdicts.json").read_text())
    human = human.get("verdicts", human)
    cell = collections.defaultdict(collections.Counter)
    given = collections.defaultdict(collections.Counter)
    for item, k in key.items():
        g = (human.get(item) or {}).get("grade")
        if g not in ("correct", "partial", "incorrect") or k["judge_grade"] not in ("correct", "partial", "incorrect"):
            continue
        suite = "private" if k["history"] in A.PRIVATE else "synthetic"
        for c in (k["condition"], "all"):
            cell[f"{suite}|{c}"].update(dict(n=1, judge=int(k["judge_grade"] == "correct"), human=int(g == "correct")))
        given[k["judge_grade"]][g] += 1
    return dict(cells={k: dict(v) for k, v in cell.items()}, human_given_judge={k: dict(v) for k, v in given.items()})


def compute(A):
    return dict(suites={s: suite_checks(A, hs) for s, hs in A.SUITES.items()}, human=human_by_suite(A))


def markdown(A, x):
    p, name = A.pct, A.name
    md = ["# Part G — questions readers raised, answered from the saved grades (revision 31; exploratory)", "",
          "No new model call. Nothing here replaces a pre-registered number.", ""]
    for s, r in x["suites"].items():
        conds = list(r["partial_credit"]["rates"])
        md += [f"## {s}: {r['questions']} questions, {r['families']} families", "", "**G1. Partial credit.** ACC as registered "
               "(only 'correct') and counting 'partial' as correct; ICE minus each, 95% interval (families resampled whole).", ""]
        md += A.table(["system", "graded", "strict", "partial = correct", "partials", "uncertain", "ICE minus, strict", "ICE minus, partial = correct"],
                      [[name(c), v["n"], p(v["strict"]), p(v["lenient"]), v["partial"], v["uncertain"],
                        *[(lambda t: f"{100 * t['diff']:+.1f} [{A.ci(t['ci95'])}]")(r["partial_credit"]["ice_minus"][c][h]) if c != "full_default" else "—"
                          for h in ("strict", "lenient")]] for c, v in r["partial_credit"]["rates"].items()]) + [""]
        md += ["**G2. Families as the unit.** Sign-flip test over whole families.", ""]
        md += A.table(["ICE minus", "families", "questions", "per question", "p", "family mean", "p"],
                      [[name(b), v["families"], v["questions"], p(v["per_question"]), f"{v['p_per_question']:.4f}", p(v["family_mean"]),
                        f"{v['p_family_mean']:.4f}"] for b, v in r["clustered"].items()]) + [""]
        md += ["One history left out, ICE minus: " + "; ".join(f"{name(b)} " + " ".join(f"−{h} {100 * d:+.1f}" for h, d in v.items())
                                                             for b, v in r["leave_one_out"].items()) + ".", ""]
        md += ["**G3. Which asks are scored.** ACC.", ""]
        md += A.table(["asks", "questions", *map(name, conds)], [[n, v["questions"], *[p(v["acc"][c]) for c in conds]] for n, v in r["by_ask"].items()]) + [""]
        md += ["**G4. Never said.** Declined, of the questions.", ""]
        md += A.table(["group", "questions", *map(name, conds)], [[g, v["questions"], *[v["declined"][c] for c in conds]] for g, v in r["never_said"].items()]) + [""]
        m = r["moving"]
        md += [f"**G5. Asked after a change:** {m['after_a_change']} of {m['of']}. ACC: " + ", ".join(f"{name(c)} {p(v)}" for c, v in m["acc"].items()) + ".", ""]
    h = x["human"]
    md += ["## G6. The blind human sample by suite", ""]
    md += A.table(["suite | system", "answers", "judge correct", "human correct"],
                  [[k, v["n"], v.get("judge", 0), v.get("human", 0)] for k, v in sorted(h["cells"].items())]) + [""]
    md += ["What the human gave the judge's grades: " + "; ".join(f"{j} → " + ", ".join(f"{g} {n}" for g, n in v.items())
                                                                for j, v in h["human_given_judge"].items()) + ".", ""]
    return md


def overlap_markdown(x):
    """G7: the classifier head's training data and the private test histories (classifier_overlap.py, revision 32)."""
    if not x:
        return []
    turns, hit = sum(v["turns"] for v in x["overlap"].values()), sum(v["in_training"] for v in x["overlap"].values())
    md = ["## G7. The classifier's training data and the private histories (revision 32; `classifier_overlap.py`)", "",
          f"The head was trained on {x['training_rows']:,} prompts ({', '.join(f'{k} {v:,}' for k, v in x['by_source'].items())}). Of "
          f"{turns:,} private test-history user turns long enough to compare, {hit:,} are among them word for word ("
          + ", ".join(f"{h} {v['in_training']}/{v['turns']}" for h, v in x["overlap"].items())
          + f"); of {x['questions']} evaluation questions, {x['questions_in_training']}. Labels are topic, intent and context tags.", "",
          f"Retrained without every row of the {x['test_conversations']} test conversations ({x['rows_dropped']:,} rows), two seeds, against "
          f"the shipped head; the same recipe on every row, two seeds, is the retraining noise. FINAL's saved tags reproduced on "
          f"{x['saved_tags_reproduced'][0]} of {x['saved_tags_reproduced'][1]} questions. The rule said retrieve on {x['rule_says_retrieve']}.", "",
          "| changed decisions | n | topic tags | intent tags | creative flag | fetch decision |", "|---|---|---|---|---|---|"]
    for what in ("questions_changed", "turns_changed"):
        for k, runs in x[what].items():
            for r in runs:
                md.append(f"| {what.split('_')[0]}, {k} | {r['n']} | {r['topic']} | {r['intent']} | {r['creative']} | {r.get('gate', '—')} |")
    return md + [""]


def dated(A, tag="dated"):
    """Part G8 (revision 33): ICE and the baselines with dates, all questions and without time questions. Empty until every
    LSREP history is answered and graded — never some histories. tag "dated-time": the first part, time questions only."""
    part = tag == "dated-time"
    need = [A.FINAL / f"grade-{tag}-{h}" / "status.json" for hs in A.SUITES.values() for h in hs
            if not part or any(f["type"] == "temporal" for f in A.outcomes([h])[1].values())]
    if not all(p.exists() and json.loads(p.read_text()).get("finished") for p in need):
        return {}
    out = {}
    mean = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    for suite, hs in A.SUITES.items():
        final = graded(A, hs)
        _, facts = A.outcomes(hs)
        new = {}
        for h in hs:
            path = A.FINAL / f"grade-{tag}-{h}/grades.json"
            if part and not path.exists():
                continue
            for key, v in json.loads(path.read_text())["graded"].items():
                c, ask = key.split("|", 1)
                if v.get("status") == "graded":
                    new[(c, f"{h}|{ask}")] = v["grade"]
        for h in hs:                                         # ICE and plain vector at 2K: revision 29's grades
            for folder, cond in (("cloud-2k", "full_b2000"), ("cloud-2kvec", "bare_b2000")):
                for key, v in json.loads((A.FINAL / f"grade-{folder}-{h}/grades.json").read_text())["graded"].items():
                    c, ask = key.split("|", 1)
                    if c == cond and v.get("status") == "graded":
                        new[(c, f"{h}|{ask}")] = v["grade"]
        new.update({(c, k): g for (c, k), g in final.items() if c in ("full_default", "bare_vector", "long_context")})
        pairs = {"ICE vs vector, dated": ("full_default", "bare_dated"), "ICE vs long context, dated": ("full_default", "long_dated"),
                 "ICE vs vector at 2K, dated": ("full_b2000", "bare_dated_b2000"),
                 "ICE vs vector": ("full_default", "bare_vector"), "ICE vs long context": ("full_default", "long_context"),
                 "ICE vs vector at 2K": ("full_b2000", "bare_b2000"),
                 "what dates add, vector": ("bare_dated", "bare_vector"), "what dates add, long context": ("long_dated", "long_context"),
                 "what dates add, vector at 2K": ("bare_dated_b2000", "bare_b2000")}
        out[suite] = {}
        views = (("all", lambda q: True), ("time", lambda q: q["type"] == "temporal"), ("without time", lambda q: q["type"] != "temporal"))
        for view, keep in (views[1:2] if part else views):
            out[suite][view] = {}
            for name, (x, y) in pairs.items():
                fam, right = collections.defaultdict(list), [0, 0]
                for k, q in facts.items():
                    a, b = new.get((x, k)), new.get((y, k))
                    if keep(q) and a and b:
                        fam[q["family"]].append((a == "correct") - (b == "correct"))
                        right[0] += a == "correct"
                        right[1] += b == "correct"
                n = sum(map(len, fam.values()))
                if n:
                    out[suite][view][name] = dict(questions=n, acc=[round(r / n, 4) for r in right],
                                                  diff=mean([d for f in fam.values() for d in f]), ci95=A.cluster_interval(fam),
                                                  p=sign_flip_p(list(fam.values()), True))
    return out


def dated_markdown(A, x):
    if not x:
        return []
    md = ["## G8. The baselines with dates (revision 33; exploratory)", "",
          "Same retrieved pieces, ICE's own stamp in front of each, counted in the same budget. First minus second.", ""]
    for suite, views in x.items():
        md += [f"**{suite}**", ""]
        md += A.table(["comparison", "questions", "first", "second", "difference [95%]", "p (families)", "view"],
                      [[n, v["questions"], A.pct(v["acc"][0]), A.pct(v["acc"][1]), f"{100 * v['diff']:+.1f} [{A.ci(v['ci95'])}]",
                        f"{v['p']:.4f}", view] for view, rows in views.items() for n, v in rows.items()]) + [""]
    return md


def everyday_markdown(A, x):
    """G9: the 47 advice questions as everyday questions (revision 34)."""
    if not x:
        return []
    return ["## G9. Everyday questions (revision 34; exploratory)", "",
            f"{x['questions']} questions, {x['with_key']} with a fact a good reply must respect.", ""] + A.table(
        ["system", "replies", "answers", "consistent", "fits", "with a key fact", "fits, of those"],
        [[A.name(c), v["n"], A.pct(v["answers"]), A.pct(v["consistent"]), A.pct(v["fits"]), v["with_key"], A.pct(v["fits_with_key"])]
         for c, v in x["conditions"].items()]) + [""]
