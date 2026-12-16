"""How much of the real-synthetic disagreement is the mix of questions (whose words hold the answer)? ICE minus vector search on questions whose
evidence is one side's only, real conversations, with the two kinds weighted as they come and weighted as in the synthetic suite. No model call.
Also what a review of 2026-12-16 asked for: vector search against long context at the first and last point, with intervals, and
vector search's evidence found counted by message instead of by turn.

    uv run --no-sync python experiments/final/question_mix.py      writes experiments/final/results/QUESTION_MIX.json
"""
import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import breakdowns as B  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import human_sample as H  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.who_is_asked import LONG  # noqa: E402
from experiments.z2.ledger import load_history  # noqa: E402

DRAWS = 10_000


def side(o):
    """user | assistant | both | None: whose messages the key's turns are."""
    roles = {c.get("role") for c in (o.get("reference") or {}).get("citations") or [] if c.get("turn") is not None} - {None}
    return None if not roles or o.get("expected_abstention") else roles.pop() if len(roles) == 1 else "both"


def gather(hs):
    """{family: {side: [sum of ICE minus vector, asks]}}"""
    obs, facts, _ = U.observations(hs)
    occ = {h: E.keys(h) for h in hs}
    out = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for k in facts:
        h, ask = k.split("|", 1)
        a, b = obs.get(("ICE", k)), obs.get(("vector", k))
        s = side(occ[h][ask])
        if a and b and s in ("user", "assistant"):
            cell = out[U.family(k)][s]
            cell[0] += a["m1"] - b["m1"]
            cell[1] += 1
    return out


def found_by_side(hs):
    """Evidence found by vector search, which stores each message alone: a cited turn counts if either of its messages came back (the measure of
    every table), or only if the message that holds the answer did. ICE's whole exchanges hold both sides."""
    _, facts, _ = U.observations(hs)
    out = defaultdict(lambda: [0, 0.0, 0.0])
    for h in hs:
        occ, places = E.keys(h), E.selections(h)["vector"]
        for k in facts:
            if not k.startswith(h + "|"):
                continue
            ask = k.split("|", 1)[1]
            s = side(occ[ask])
            pieces = B.selection(places, ask) if s else None
            if pieces is None:
                continue
            cites = {(int(c["turn"]), c["role"]) for c in occ[ask]["reference"]["citations"] if c.get("turn") is not None}
            got = {(t, p.get("role")) for p in pieces for t in R.source_turns(p)}
            turns = {t for t, _ in cites}
            out[s][0] += 1
            out[s][1] += len(turns & {t for t, _ in got}) / len(turns)
            out[s][2] += len(cites & got) / len(cites)
    return {s: dict(questions=n, turn=round(a / n, 4), message=round(b / n, 4)) for s, (n, a, b) in out.items()}


def found_by_length(hs):
    """found_by_side for questions about the assistant's words, by the mean length in words of the replies cited (who_is_asked.LONG's bins)."""
    _, facts, _ = U.observations(hs)
    out = defaultdict(lambda: [0, 0.0, 0.0])
    for h in hs:
        turns, occ, places = load_history(h), E.keys(h), E.selections(h)["vector"]
        for k in facts:
            if not k.startswith(h + "|") or side(occ[k.split("|", 1)[1]]) != "assistant":
                continue
            ask = k.split("|", 1)[1]
            pieces = B.selection(places, ask)
            if pieces is None:
                continue
            ev = {int(c["turn"]) for c in occ[ask]["reference"]["citations"] if c.get("turn") is not None}
            long = sum(len((turns[t - 1]["response"] or "").split()) for t in ev) / len(ev)
            got = {(t, p.get("role")) for p in pieces for t in R.source_turns(p)}
            cell = out[next(str(a) for a, b in LONG if a <= long < b)]
            cell[0] += 1
            cell[1] += len(ev & {t for t, _ in got}) / len(ev)
            cell[2] += sum((t, "assistant") in got for t in ev) / len(ev)
    return {a: dict(questions=n, turn=round(x / n, 4), message=round(y / n, 4)) for a, (n, x, y) in sorted(out.items(), key=lambda i: int(i[0]))}


def words_found(hs):
    """The same for every system: are the words the key quotes as evidence in the text the memory returned? On questions with a quote, by side."""
    _, facts, _ = U.observations(hs)
    out = defaultdict(lambda: defaultdict(list))
    for h in hs:
        occ, places = E.keys(h), E.selections(h)
        for k in facts:
            if not k.startswith(h + "|"):
                continue
            ask = k.split("|", 1)[1]
            s = side(occ[ask])
            quotes = [B.words(c["quote"]) for c in occ[ask]["reference"].get("citations") or [] if c.get("turn") is not None and c.get("quote")] if s else []
            if not quotes:
                continue
            got = {}
            for name in ("ICE", "vector", "Mem0", "A-Mem", "Graphiti"):
                pieces = B.selection(places[name], ask) if name in places else None
                if pieces is not None:
                    text = B.words(" \n ".join(p.get("text") or "" for p in pieces))
                    got[name] = sum(q in text for q in quotes) / len(quotes)
            if "ICE" in got and "vector" in got:
                for name, v in got.items():
                    out[s][name].append(v)
    return {s: dict(questions=len(v["ICE"]), **{n: dict(share=round(sum(x) / len(x), 4), n=len(x)) for n, x in v.items()}) for s, v in out.items()}


def cited_lengths(hs):
    """Words in the replies that questions about the assistant's words rest on, each question counted once per ask: the median."""
    _, facts, _ = U.observations(hs)
    out = []
    for h in hs:
        turns, occ = load_history(h), E.keys(h)
        for k in facts:
            if k.startswith(h + "|") and side(occ[k.split("|", 1)[1]]) == "assistant":
                ev = {int(c["turn"]) for c in occ[k.split("|", 1)[1]]["reference"]["citations"] if c.get("turn") is not None}
                out.append(sum(len((turns[t - 1]["response"] or "").split()) for t in ev) / len(ev))
    return round(statistics.median(out))


def by_kind(hs, kinds):
    """ACC of the three systems on some kinds of question, pooled over *hs*, with the families' interval."""
    obs, facts, _ = U.observations(hs)
    keys = [k for k in facts if facts[k].get("type") in kinds and all((s, k) in obs for s in U.LED)]
    avg, out = (lambda g: sum(map(sum, g)) / sum(map(len, g))), dict(n=len(keys))
    for s in U.LED:
        fams = defaultdict(list)
        for k in keys:
            fams[U.family(k)].append(int(obs[(s, k)]["m1"]))
        out[s] = dict(share=round(avg(list(fams.values())), 4), ci95=U.boot(fams, avg))
    return out


def by_discordant(n, only_a, only_b):
    """The bootstrap interval of a paired difference when all that is kept is how many questions only one side had right."""
    rng, d = random.Random(1), [1] * only_a + [-1] * only_b + [0] * (n - only_a - only_b)
    b = sorted(sum(rng.choices(d, k=n)) / n for _ in range(DRAWS))
    return dict(n=n, diff=(only_a - only_b) / n, ci95=[b[int(q * DRAWS)] for q in (0.025, 0.975)])


def agreement(hs_all):
    """People against the judge, the answers weighted as they come in the suites: the sample was drawn in equal parts from never-said questions, answers
    with a flagged claim and answers without one (human_sample.stratum), and the first kind is rare and easy to judge."""
    load = lambda p: json.loads(p.read_text())
    second = next(p for p in (H.SECOND / "verdicts.json", *sorted(H.SECOND.glob("*verdicts*.json"))) if p.exists())
    rounds = [(load(H.OUT / "key.json"), [load(H.OUT / "verdicts.json"), load(second)]),
              (load(H.SIX_OUT / "key.json"), [H.read_six(H.SIX_OUT / f"grader-{n}-verdicts.json") for n in (1, 2)])]
    obs, _, _ = U.observations(hs_all)
    suite = lambda h: "six people" if h in U.REAL else "private" if h in U.PRIVATE else "synthetic"
    mix, cells, people_n, six_between = defaultdict(int), defaultdict(lambda: [0, 0]), [0, 0], [0, 0]
    for (s, k), o in obs.items():
        if s in U.LED:
            mix[(suite(k.split("|")[0]), "never_said" if o["never_said"] else "invented" if o["invented"] else "none")] += 1
    ok = lambda g: g == "correct"
    for key, people in rounds:
        for i, k in key.items():
            given = [(n, (p.get(i) or {}).get("grade")) for n, p in enumerate(people)]
            given = [(n, g) for n, g in given if g in H.GRADES]
            for n, g in given:
                people_n[n] += 1
                cell = cells[(suite(k["history"]), k["stratum"])]
                cell[0] += ok(g) == ok(k["judge_grade"])
                cell[1] += 1
            if k["history"] in U.REAL and len(given) == 2:
                six_between[0] += ok(given[0][1]) == ok(given[1][1])
                six_between[1] += 1
    total = sum(mix.values())
    return dict(cells={f"{s}, {v}": dict(agree=a, verdicts=n, answers=mix[(s, v)]) for (s, v), (a, n) in sorted(cells.items())},
                weighted=sum(mix[c] / total * a / n for c, (a, n) in cells.items()) / sum(mix[c] / total for c in cells), covered=sum(mix[c] for c in cells) / total,
                verdicts_by_the_author=people_n[0], verdicts=sum(people_n), six_people_graders_agree=six_between)


def gaps(families):
    t = {s: [sum(f[s][i] for f in families if s in f) for i in (0, 1)] for s in ("user", "assistant")}
    return {s: a / n if n else 0.0 for s, (a, n) in t.items()}, {s: n for s, (_, n) in t.items()}


def main():
    real, syn = gather(U.REAL + U.PRIVATE), gather(U.SYNTHETIC)
    _, n_syn = gaps(list(syn.values()))
    weight = n_syn["assistant"] / sum(n_syn.values())                      # the synthetic suite's share of questions about the assistant's words

    def stat(families):
        g, n = gaps(families)
        own = n["assistant"] / sum(n.values())
        return dict(as_asked=own * g["assistant"] + (1 - own) * g["user"], synthetic_mix=weight * g["assistant"] + (1 - weight) * g["user"],
                    between=g["assistant"] - g["user"])
    groups, rng = list(real.values()), random.Random(1)
    boots = [stat(rng.choices(groups, k=len(groups))) for _ in range(DRAWS)]
    _, n_real = gaps(groups)
    out = dict(questions=n_real, synthetic_share_assistant=round(weight, 4),
               **{k: dict(diff=v, ci95=[sorted(b[k] for b in boots)[int(q * DRAWS)] for q in (0.025, 0.975)]) for k, v in stat(groups).items()})
    hs = U.REAL + U.PRIVATE
    obs, _, _ = U.observations(hs)
    at = B.points(hs)
    first, last = U.SHARES[0], U.SHARES[-1]
    fams = [f for f in at[first] if all(f in at[s] and all((x, at[s][f]) in obs for x in ("ICE", "vector", "long context")) for s in U.SHARES)]
    out["followed"] = dict(n=len(fams))
    for name, share in (("first", first), ("last", last)):
        for a, b in (("vector", "long context"), ("ICE", "long context")):
            d = [obs[(a, at[share][f])]["m1"] - obs[(b, at[share][f])]["m1"] for f in fams]
            bs = sorted(sum(rng.choices(d, k=len(d))) / len(d) for _ in range(DRAWS))
            out["followed"][f"{name} {a} minus {b}"] = dict(diff=sum(d) / len(d), ci95=[bs[int(q * DRAWS)] for q in (0.025, 0.975)])
    out["cited_reply_words"] = dict(real=cited_lengths(hs), synthetic=cited_lengths(U.SYNTHETIC))
    paired = json.loads((U.OUT / "ALL_RESULTS.json").read_text())["official_checks"]["lme_vector_paired"]
    out["longmemeval_dated"] = {n: by_discordant(*(paired[k][x] for x in ("n", "only_ice", "only_vector")))
                                for n, k in (("own", "full vs bare_dated"), ("undated", "full vs bare_vector"), ("2k", "full_b2000 vs bare_dated_b2000"))}
    out["threads_and_counting"] = by_kind(hs, ("cumulative", "aggregation"))
    out["agreement"] = agreement(U.REAL + U.PRIVATE + U.SYNTHETIC)
    out["vector_found_by_length"] = dict(real=found_by_length(hs), synthetic=found_by_length(U.SYNTHETIC))
    out["words_found"] = dict(real=words_found(hs), synthetic=words_found(U.SYNTHETIC))
    out["vector_found"] = dict(real=found_by_side(hs), synthetic=found_by_side(U.SYNTHETIC))
    (ROOT / "experiments/final/results/QUESTION_MIX.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
