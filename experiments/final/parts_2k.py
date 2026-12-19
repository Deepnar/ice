"""ICE's parts at a real 2,000-token memory budget on the six people, as answerable prompts (deferred run D2, maintainer 2026-12-20;
docs/DEFERRED_RUNS.md). Each version's saved full read (parts-real-<h>; whole ICE from local-read-real-<h>) is re-packed at 2,000 tokens by
ICE's own budget code (experiments/final/ice_2k.py unit_at_2k: the read's own budget must reproduce its saved prompt first, else the ask is
left out and counted). Not read again; no model.

    uv run --no-sync python experiments/final/parts_2k.py --history NOVEL    # writes logs/final-run-main/parts-2k-NOVEL/units/<version>_b2000/
"""
import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import ice_2k as K  # noqa: E402
from experiments.final import parts_real as P  # noqa: E402
from experiments.final import union as U  # noqa: E402

VERSIONS = (P.WHOLE, "warm_vector", "add_1_bm25", "add_2_rerank", *P.MORE)    # 10: whole ICE, the build-up, meaning, one part added


def out_dir(h):
    return U.FINAL / f"parts-2k-{h}"


def conditions():
    return tuple(f"{c}_b2000" for c in VERSIONS)


def build(h):
    from experiments.z2 import read_passes as R
    db, tally, failed = K.store(h), collections.Counter(), []
    whole_dir, parts_dir = U.FINAL / f"local-read-real-{h}", P.out_dir(h)
    for a in P.questions(h):
        for c in VERSIONS:
            p = P.unit(whole_dir if c == P.WHOLE else parts_dir, c, a["id"])
            if p is None:
                tally[f"{c}: no saved read"] += 1
                continue
            new, why = K.unit_at_2k(json.loads(p.read_text()), db)
            if new is None:
                tally[f"{c}: {why}"] += 1
                failed.append(dict(version=c, ask=a["id"], reason=why))
                continue
            new["condition"] = f"{c}_b2000"
            new["rebuilt"]["source_condition"] = c
            R.write_unit(out_dir(h) / "units" / f"{c}_b2000" / p.name, new)
            tally[f"{c}: written"] += 1
    db.close()
    report = dict(history=h, budget=K.BUDGET, versions=VERSIONS, tally=dict(sorted(tally.items())), not_rebuilt=failed)
    (out_dir(h) / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report["tally"], indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", required=True, choices=P.PEOPLE)
    build(ap.parse_args().history)
