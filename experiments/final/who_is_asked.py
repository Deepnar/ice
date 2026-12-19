"""Whose words do memory benchmarks ask about? Counted from LongMemEval's own evidence marks (2026-12-16; no model call).

LongMemEval marks the messages that hold each answer (`has_answer`, oracle file, 500 questions). LSREP's share is in BREAKDOWNS (speaker). LoCoMo's two
speakers are both people, so it has no assistant to ask about. Also: how long the user's messages and the assistant's replies are, real against synthetic.

    uv run --no-sync python experiments/final/who_is_asked.py      writes experiments/final/results/WHO_IS_ASKED.json
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.z2.ledger import load_history  # noqa: E402


def lengths(hs):
    turns = [t for h in hs for t in load_history(h)]
    return dict(turns=len(turns), **{who: dict(median_words=statistics.median(len((t[field] or "").split()) for t in turns))
                                     for who, field in (("user", "prompt"), ("assistant", "response"))})


LONG = ((0, 150), (150, 400), (400, 800), (800, 10**9))


def by_reply_length(hs):
    """Questions that rest on the assistant's words alone, by the mean length in words of the replies cited: evidence found and ACC, ICE and vector search."""
    obs, groups = U.observations(hs)[0], defaultdict(dict)
    for h in hs:
        turns, occ, places = load_history(h), E.keys(h), E.selections(h)
        for ask in sorted({a for folder, conds in U.sources(h) if "full_default" in conds for a in U.per_question(folder)}):   # sorted: a set's order changes per process
            o, k = occ[ask], f"{h}|{ask}"
            cites = [c for c in (o.get("reference") or {}).get("citations") or [] if c.get("turn") is not None]
            if o.get("expected_abstention") or {str(c.get("role")) for c in cites} != {"assistant"}:
                continue
            ev = {int(c["turn"]) for c in cites}
            long = sum(len((turns[t - 1]["response"] or "").split()) for t in ev) / len(ev)
            sel = {s: next((p for u, c in places[s] if (p := R.ranking(u, c, ask)) is not None), None) for s in ("ICE", "vector")}
            if all(p is not None and (s, k) in obs for s, p in sel.items()):
                name = next(f"{a}-{b}" if b < 10**9 else f"{a}+" for a, b in LONG if a <= long < b)
                groups[name][k] = {s: (len(set().union(*p) & ev) / len(ev) if p else 0.0, obs[(s, k)]["m1"]) for s, p in sel.items()}
    out = {}
    for name, rows in groups.items():
        fams = defaultdict(list)
        for k, r in rows.items():
            fams[U.family(k)].append(r["ICE"][1] - r["vector"][1])
        mean = lambda s, i: round(sum(r[s][i] for r in rows.values()) / len(rows), 4)
        avg = lambda g: sum(map(sum, g)) / sum(map(len, g))
        out[name] = dict(questions=len(rows), diff=round(avg(list(fams.values())), 4), ci95=U.boot(fams, avg), **{s: dict(found=mean(s, 0), acc=mean(s, 1)) for s in ("ICE", "vector")})
    return out


def main():
    data = json.loads((ROOT / "experiments/lme/data/longmemeval_oracle").read_text())
    held = Counter()
    for q in data:
        roles = {m["role"] for s in q["haystack_sessions"] for m in s if m.get("has_answer")}
        held["+".join(sorted(roles)) or "none marked"] += 1
    marked = sum(v for k, v in held.items() if k != "none marked")
    res = dict(longmemeval=dict(questions=len(data), marked=marked, held=dict(held), assistant_only=round(held["assistant"] / marked, 4),
                                user_only=round(held["user"] / marked, 4), types=dict(Counter(q["question_type"] for q in data))))
    res["words"] = {n: lengths(hs) for n, hs in (("real", U.REAL + U.PRIVATE), ("six people", U.REAL), ("synthetic", U.SYNTHETIC))}
    said = [(m["role"], bool(m.get("has_answer")), len(m["content"].split())) for q in data for s in q["haystack_sessions"] for m in s]
    res["words"]["LongMemEval, the sessions that hold the answers"] = {r: dict(messages=sum(x == r for x, _, _ in said), median_words=statistics.median(n for x, _, n in said if x == r)) for r in ("user", "assistant")}
    res["words"]["LongMemEval, the marked messages"] = {r: dict(messages=sum(x == r and a for x, a, _ in said), median_words=statistics.median(n for x, a, n in said if x == r and a)) for r in ("user", "assistant")}
    locomo = json.loads((ROOT / "logs/g28_candidate/locomo10.json").read_text())
    res["words"]["LoCoMo, either speaker"] = dict(median_words=statistics.median(len(t["text"].split()) for c in locomo for k, s in c["conversation"].items() if isinstance(s, list) for t in s))
    res["by_reply_length"] = {n: by_reply_length(hs) for n, hs in (("real", U.REAL + U.PRIVATE), ("six people", U.REAL), ("synthetic", U.SYNTHETIC))}
    (ROOT / "experiments/final/results/WHO_IS_ASKED.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
