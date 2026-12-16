"""How ICE read: the time before an answer, how often the fetch rule said no, where its lead comes from, what a right answer costs (2026-12-16).

Saved reads and grades only, no model call; exploratory. Asked for by an independent review of paper 2.

  seconds  ICE's whole read (classifier, searches, reranking, packing) as timed when the prompts were built, on one laptop GPU; the first read of each
           history only (the repeats at the four points were read beside other jobs), and other work may have shared the GPU there too
  rule     of the questions with evidence and of the prompts that need no memory: the rule said fetch, or no and the reranker's check let memory in, or none
  wider    how often one wider vector search replaced the four (no topic and no intent above 0.75)
  lead     ICE minus dated vector search on real questions with evidence, split over whose words the answer is in
  kinds    the same comparison by kind of question, real conversations pooled

    uv run --no-sync python experiments/final/ice_read.py      writes experiments/final/results/ICE_READ.json
"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.question_mix import side  # noqa: E402

SUITES = {"six": U.REAL, "priv": U.PRIVATE, "real": U.REAL + U.PRIVATE, "syn": U.SYNTHETIC, "all": U.REAL + U.PRIVATE + U.SYNTHETIC}


def reads(h):
    """[(kind, needs memory, gate, pieces kept)] of ICE's saved reads of one history, each ask once."""
    seen = {}
    for units, cond in E.selections(h)["ICE"]:
        for path in (units / "units" / cond).glob("*.json"):
            u = json.loads(path.read_text())
            seen.setdefault(u["ask"]["id"], (u["ask"].get("kind", "question"), u["stage"]["gate"], len(u["stage"]["selected"]), u["stage"].get("generated_by_leg") or {}))
    return seen


def gate(rows):
    said = Counter()
    for _, g, kept, _ in rows:
        said["fetch" if g["b2_retrieve"] else "no, let in by the check" if g["final_retrieve"] else "no"] += 1
    return dict(n=len(rows), **{k: said[k] for k in ("fetch", "no, let in by the check", "no")})


def main():
    by = {h: reads(h) for h in SUITES["all"]}
    out = dict(legs_seen=sorted({leg for r in by.values() for v in r.values() for leg in v[3]}))
    out["gate"] = {s: {kind: gate([v for h in hs for v in by[h].values() if v[0] == kind]) for kind in ("question", "control") if any(v[0] == kind for h in hs for v in by[h].values())}
                   for s, hs in SUITES.items()}
    first = lambda h: [u["stage"]["gate"]["read_seconds"] for p in (U.FINAL / f"local-read-{h}" / "units/full_default").glob("*.json")
                       if (u := json.loads(p.read_text()))["stage"]["gate"].get("read_seconds") and u["ask"].get("kind", "question") == "question"]
    out["seconds"] = {}
    for s, hs in SUITES.items():
        secs = sorted(x for h in hs for x in first(h))
        mids = [statistics.median(first(h)) for h in hs]
        out["seconds"][s] = dict(n=len(secs), median=round(statistics.median(secs), 1), p90=round(secs[int(0.9 * len(secs))], 1), lowest_history=round(min(mids), 1), highest_history=round(max(mids), 1))
    out["wider_search"] = {s: dict(n=sum(len(by[h]) for h in hs), only_vector=sum(set(k for k, v in x[3].items() if v) <= {"vector"} and bool(x[3].get("vector")) for h in hs for x in by[h].values()))
                           for s, hs in SUITES.items()}

    obs, facts, _ = U.observations(SUITES["real"])
    keys = [k for k in facts if ("ICE", k) in obs and ("vector", k) in obs]
    occ = {h: E.keys(h) for h in SUITES["real"]}
    gap = lambda ks: sum(obs[("ICE", k)]["m1"] - obs[("vector", k)]["m1"] for k in ks)
    parts = defaultdict(list)
    for k in keys:
        h, a = k.split("|", 1)
        parts[side(occ[h][a]) or "no evidence"].append(k)
    whole = defaultdict(lambda: [0, 0])
    for k in keys:
        h, a = k.split("|", 1)
        if side(occ[h][a]) == "assistant":
            whole[U.family(k)][0] += gap([k])
        whole[U.family(k)][1] += gap([k])
    out["lead"] = dict(n=len(keys), points=round(gap(keys) / len(keys), 4), by={s: dict(n=len(ks), net=int(gap(ks))) for s, ks in parts.items()},
                       replies_share=round(gap(parts["assistant"]) / gap(keys), 4),
                       replies_share_ci95=U.boot(whole, lambda g: sum(x[0] for x in g) / t if (t := sum(x[1] for x in g)) > 0 else None))
    kinds = defaultdict(list)
    for k in keys:
        kinds[facts[k].get("type")].append(k)
    out["kinds"] = {t: U.cut(obs, ks) for t, ks in sorted(kinds.items(), key=lambda i: -len(i[1]))}

    (U.OUT / "ICE_READ.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
