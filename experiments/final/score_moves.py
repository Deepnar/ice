"""How far a memory score moves when one thing that is not the memory changes, from saved answers and grades (2026-12-16; no model call).

changes   the same memory, or the same answers, with one thing changed: the answer prompt, the answering model, the judge, the dates shown. Paired per
          question; intervals resample LoCoMo's ten conversations whole, or LongMemEval's questions.
orders    the three memory systems against each other on LoCoMo (this study's J) and on LSREP's registered questions, paired.
printed   what the systems' own papers print (read 2026-12-16 from arXiv 2504.19413, 2502.12110, 2501.13956), with LoCoMo's overall scores recomputed
          from the printed categories. Mem0's paper prints its categories under other headings than A-Mem's paper does: the rows it copies from A-Mem's
          paper stand under different names in the two, and for all six systems its printed overall J follows from its categories only under A-Mem's
          names (those of the data: category 1 cites 3.1 turns a question, category 4 one).

    uv run --no-sync python experiments/final/score_moves.py      writes experiments/final/results/SCORE_MOVES.{json,md}
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import breakdowns as B  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.z2.scoring import mcnemar  # noqa: E402

F = U.FINAL
SIZE = {"multi-hop": 282, "temporal": 321, "open-domain": 96, "single-hop": 841}                       # LoCoMo's categories 1-4
AS_HEADED = ("single-hop", "multi-hop", "open-domain", "temporal")                                     # Mem0's Table 1, left to right
MEANT = ("multi-hop", "open-domain", "single-hop", "temporal")                                         # the same columns under the data's names
MEM0_TABLE = {  # F1 and J as printed in Mem0's Table 1, and the overall J of its Table 2
    "Mem0": ((38.72, 28.64, 47.65, 48.93), (67.13, 51.15, 72.93, 55.51), 66.88), "Mem0, graph": ((38.09, 24.32, 49.27, 51.55), (65.71, 47.19, 75.71, 58.13), 68.44),
    "Zep": ((35.74, 19.37, 49.56, 42.00), (61.70, 41.35, 76.60, 49.31), 65.99), "LangMem": ((35.51, 26.04, 40.91, 30.75), (62.23, 47.92, 71.12, 23.43), 58.10),
    "OpenAI": ((34.30, 20.09, 39.31, 14.04), (63.79, 42.92, 62.29, 21.71), 52.90), "A-Mem, re-run by Mem0's authors": ((20.76, 9.22, 33.34, 35.40), (39.79, 18.85, 54.05, 49.91), 48.38)}
AMEM_TABLE = {"A-Mem": dict(zip(("multi-hop", "temporal", "open-domain", "single-hop"), (27.02, 45.85, 12.14, 44.65))),
              "Whole conversation": dict(zip(("multi-hop", "temporal", "open-domain", "single-hop"), (25.02, 18.41, 12.04, 40.36)))}     # GPT-4o-mini rows


def rows(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def locomo(pattern, condition, field):
    """{(conversation, question): score} of one saved LoCoMo run."""
    out = {}
    for p in sorted(F.glob(pattern)):
        for r in rows(p):
            if r["condition"] == condition and r.get("status", "graded") == "graded" and r.get(field) is not None:
                ask = r["key"].split("|")[-1]
                out[(ask.split(":")[0], ask)] = r[field]
    return out


def paired(before, after, unit=lambda k: k[0]):
    both = sorted(before.keys() & after.keys())
    per = defaultdict(list)
    for k in both:
        per[unit(k)].append(after[k] - before[k])
    groups, rng, n = list(per.values()), random.Random(0), len(both)
    mean = lambda g: sum(map(sum, g)) / sum(map(len, g))
    draws = sorted(mean(rng.choices(groups, k=len(groups))) for _ in range(10_000))
    out = dict(n=n, units=len(groups), before=round(sum(before[k] for k in both) / n, 4), after=round(sum(after[k] for k in both) / n, 4),
               diff=round(mean(groups), 4), ci95=[round(draws[250], 4), round(draws[9749], 4)])
    if set(before.values()) | set(after.values()) <= {0, 1, True, False}:
        out["p"] = mcnemar(sum(after[k] > before[k] for k in both), sum(before[k] > after[k] for k in both))
    return out


def lme(path, condition):
    return {(r["question"],): float(r["correct"]) for r in rows(path) if r["condition"] == condition}


def changes():
    short, ice = "short-grade-LOCOMO-{}conv-*/short-grades.jsonl", "full_default"
    plain, zep, mini = (locomo(short.format(v), ice, "f1") for v in ("", "zep-", "zep4omini-"))
    j_mini, j_muse = (locomo(f"{d}/j.jsonl", ice, "j") for d in ("locomo-j-official", "locomo-j-zep-gpt4omini"))
    own = {(k.split("|", 1)[1],): float(bool(v["upstream"])) for k, v in json.loads((F / "grade-lmes/oracle-grades.json").read_text()).items()
           if k.startswith("full|") and v.get("status") == "graded"}
    vec = F / "official-dated-judge-lme/judge.jsonl"
    dated = {c: locomo(f"official-dated-judge-locomo-{c}/j.jsonl", c, "j") for c in ("bare_b2000", "bare_dated_b2000")}
    return {"prompt: LoCoMo F1, Mem0's plain-retrieval prompt to its memory-system prompt": paired(plain, zep),
            "answering model: LoCoMo F1, GPT-4o-mini to Muse Spark 1.2": paired(mini, zep),
            "answering model: LoCoMo J, GPT-4o-mini to Muse Spark 1.2": paired(j_mini, j_muse),
            "judge: LongMemEval, Muse Spark 1.3 to the official GPT-4o, the same answers": paired(own, lme(F / "lme-official-judge-muse/judge.jsonl", "full")),
            "dates: LongMemEval, vector search": paired(lme(vec, "bare_vector"), lme(vec, "bare_dated")),
            "dates: LongMemEval, vector search at 2,000 tokens": paired(lme(vec, "bare_b2000"), lme(vec, "bare_dated_b2000")),
            "dates: LoCoMo J, vector search at 2,000 tokens": paired(dated["bare_b2000"], dated["bare_dated_b2000"])}


def orders():
    out = {}
    systems = ("mem0", "amem", "graphiti")
    lo = {s: locomo(f"grade-baseline-{s}-LOCOMO-conv-*/locomo-grades.jsonl", s, "j") for s in systems}
    ls = {}
    for name, hs in (("synthetic", U.SYNTHETIC), ("private", U.PRIVATE)):
        ls[name] = {s: {(f"{h}|{a}",): q["outcomes"][s]["m1"] for h in hs for a, q in U.per_question(U.Z4 / f"grade-z4-{s}-{h}").items()
                        if (q["outcomes"].get(s) or {}).get("m1") is not None} for s in systems}
    for a, b in (("mem0", "amem"), ("graphiti", "mem0"), ("graphiti", "amem")):
        out[f"LoCoMo J, {b} minus {a}"] = paired(lo[a], lo[b])
        for name in ls:
            out[f"LSREP {name}, {b} minus {a}"] = paired(ls[name][a], ls[name][b], unit=lambda k: U.family(k[0]))
    return out


def vector_and_long():
    """Plain vector search minus long context on the real conversations: no system of the author's in it."""
    obs, facts, _ = U.observations(U.REAL + U.PRIVATE)
    of = lambda s, keep: {(U.family(k), k): o["m1"] for (n, k), o in obs.items() if n == s and keep(k)}
    led = lambda k: all((s, k) in obs for s in U.LED)
    at = B.points(U.REAL + U.PRIVATE)
    fams = [f for f in at["25"] if all(f in at[p] and led(at[p][f]) for p in U.SHARES)]
    out = {}
    for name, keep in (("at 25%", {at["25"][f] for f in fams}.__contains__), ("at 100%", {at["100"][f] for f in fams}.__contains__),
                       ("evidence inside 256K", lambda k: led(k) and facts[k].get("window") == "in"), ("evidence beyond 256K", lambda k: led(k) and facts[k].get("window") == "out")):
        out[name] = paired(of("long context", keep), of("vector", keep))
    return out


def printed():
    over = lambda cats: round(sum(SIZE[c] * v for c, v in cats.items()) / sum(SIZE.values()), 2)
    out = {}
    for s, (f1, j, total) in MEM0_TABLE.items():
        out[s] = dict(f1=over(dict(zip(MEANT, f1))), j_printed=total, j_as_headed=over(dict(zip(AS_HEADED, j))), j_as_meant=over(dict(zip(MEANT, j))))
    for s, cats in AMEM_TABLE.items():
        out[s] = dict(f1=over(cats))
    return out


def markdown(res):
    pc = lambda x: f"{100 * x:.1f}"
    line = lambda k, t: f"| {k} | {t['n']} | {pc(t['before'])} | {pc(t['after'])} | {100 * t['diff']:+.1f} [{100 * t['ci95'][0]:+.1f}, {100 * t['ci95'][1]:+.1f}] | {t.get('p', '—')} |"
    head = ["| what changed | questions | before | after | change | McNemar p |", "|" + "---|" * 6]
    out = ["# How far a score moves when the memory does not", "", "Written by `experiments/final/score_moves.py`; do not edit by hand.", "", "## One thing changed", "", *head]
    out += [line(k, t) for k, t in res["changes"].items()] + ["", "## The three memory systems against each other (first, then second)", "", *head]
    out += [line(k, t) for k, t in res["orders"].items()]
    out += ["", "## Real conversations: long context, then vector search", "", *head] + [line(k, t) for k, t in res["vector_long"].items()]
    out += ["", "## What the papers print for LoCoMo (GPT-4o-mini)", "", "| system | overall F1, from the categories | overall J printed | J from the categories as headed | J under the data's names |", "|" + "---|" * 5]
    out += [f"| {s} | {t['f1']} | {t.get('j_printed', '—')} | {t.get('j_as_headed', '—')} | {t.get('j_as_meant', '—')} |" for s, t in res["printed"].items()]
    return "\n".join(out) + "\n"


def main():
    res = dict(changes=changes(), orders=orders(), vector_long=vector_and_long(), printed=printed())
    (U.OUT / "SCORE_MOVES.json").write_text(json.dumps(res, indent=1) + "\n")
    (U.OUT / "SCORE_MOVES.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
