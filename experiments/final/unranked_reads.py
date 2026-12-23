"""Saved ICE reads the reranker never scored (R5; found 2026-12-23), and the six people's headline numbers without them.

A read counts as unranked when every shown piece carries a fusion score (0 to 0.2) and not the reranker's logit; the run logs
say why (`retrieval_rerank_degraded reason=OutOfMemoryError`). Reads saved files only, prints counts and percentages, no text.

    uv run --no-sync python experiments/final/unranked_reads.py
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import deferred_results as D  # noqa: E402
from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import union as U  # noqa: E402

HISTORIES = (*D.SIX, "A", "SW", "LAP", "ICE2", "B", *(f"S{i}" for i in range(1, 10)))


def unranked(selected):
    scores = [p["score"] for p in selected or [] if p.get("score") is not None]
    return bool(scores) and all(0 <= s < 0.2 for s in scores)


def scan(job):
    history, name, folder, condition = job
    reads, bad = 0, []
    for path in (Path(folder) / "units" / condition).glob("*.json"):
        unit = json.loads(path.read_text())
        reads += 1
        if unranked(unit["stage"].get("selected")):
            bad.append(unit["ask"]["id"])
    return history, name, Path(folder).name, reads, bad


def muse(condition):
    cells = {}
    for h in D.SIX:
        for ask, q in U.per_question(U.FINAL / f"grade-real-{h}").items():
            o = q["outcomes"].get(condition)
            if o and o.get("m1") is not None:
                cells[(h, ask)] = (bool(o["m1"]), 0, 0, None)
    return cells


def qwen(grades, answers):
    cells = {}
    for h in D.SIX:
        cells.update(D.load(f"{grades}-{h}", f"{answers}-{h}", h)[0])
    return cells


def main():
    jobs = [(h, n, str(f), c) for h in HISTORIES for n in ("ICE", "ICE 2K") for f, c in E.selections(h)[n]]
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(scan, jobs))
    for h, n, folder, reads, bad in rows:
        if bad:
            print(f"{h:8} {n:7} {folder:26} reads {reads:4} unranked {len(bad)}")
    for n in ("ICE", "ICE 2K"):
        for label, inside in (("six people", True), ("other histories", False)):
            some = [r for r in rows if r[1] == n and (r[0] in D.SIX) == inside]
            print(f"{n}, {label}: {sum(len(r[4]) for r in some)} of {sum(r[3] for r in some)}")
    bad = {(h, ask) for h, n, _, _, asks in rows if n == "ICE" for ask in asks}
    small, full = qwen("vgrade-l2k", "dfr-answers-l2k"), qwen("vgrade-real", "dfr-answers-real")
    for title, ice, vector in (("2K, Qwen4 and GLM", D.by(small, "full_b2000"), D.by(small, "bare_dated_b2000")),
                               ("full size, Qwen4 and GLM", D.by(full, "full_default"), D.by(full, "bare_dated")),
                               ("full size, Muse", muse("full_default"), muse("bare_dated"))):
        print(f"ICE minus vector search, {title}")
        for label, keep in (("all reads", lambda k: True), ("without them", lambda k: k not in bad), ("only them", lambda k: k in bad)):
            p = D.paired({k: v for k, v in ice.items() if keep(k)}, vector)
            print(f"   {label:13} {100 * p['diff']:+.1f} {D.ci(p['ci95'], True)} on {p['n']}")


if __name__ == "__main__":
    main()
