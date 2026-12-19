"""S9's "without the reranking model" row without the lost rescue (deferred run D4, maintainer 2026-12-20; TRAPS 187, S9_GATE).

`loo_rerank` (whole ICE, reranker off) also loses the rescue of a question the fetch decision held back, so 27 of its 271 S9 prompts got
no memory. `loo_rerank_fetch` reads those 27 again with memory always fetched (read_passes.py); everywhere else it is `loo_rerank`'s own
read (the fetch decision said yes, so the read is the same, as parts_real.py's live_loo_rerank_fetch). Whole ICE (`full`) and the fixed row
are then answered by one reader and graded by one judge.

    uv run --no-sync python experiments/final/s9_fix.py asks       # logs/final-fourpoint/S9/asks-s9fix.json (the 27 empty asks)
    uv run --no-sync python experiments/final/s9_fix.py assemble   # logs/final-run-main/s9-fix-units/units/{full,loo_rerank_fetch}/
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RUN = ROOT / "logs/final-run-main"
SRC = RUN / "local-read-S9" / "units"
ASKS = ROOT / "logs/final-fourpoint/S9/asks-s9fix.json"
READ = RUN / "s9-fix-read"                 # the 27 read again
OUT = RUN / "s9-fix-units"
FIX = "loo_rerank_fetch"


def empty_units():
    return [p for p in sorted((SRC / "loo_rerank").glob("*.json")) if not (json.loads(p.read_text())["stage"].get("selected") or [])]


def asks():
    ASKS.write_text(json.dumps([json.loads(p.read_text())["ask"] for p in empty_units()], indent=1, ensure_ascii=False) + "\n")
    print(f"{len(empty_units())} asks: {ASKS.relative_to(ROOT)}")


def assemble():
    from experiments.z2 import read_passes as R
    fresh = {json.loads(p.read_text())["ask"]["id"]: p for p in (READ / "units" / FIX).glob("*.json")}
    n = dict(full=0, kept=0, read_again=0)
    for p in sorted((SRC / "full").glob("*.json")):
        (OUT / "units" / "full").mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, OUT / "units" / "full" / p.name)
        n["full"] += 1
    for p in sorted((SRC / "loo_rerank").glob("*.json")):
        unit = json.loads(p.read_text())
        aid = unit["ask"]["id"]
        if not (unit["stage"].get("selected") or []):
            if aid not in fresh:
                raise SystemExit(f"{aid}: empty under loo_rerank and not read again")
            unit, n["read_again"] = json.loads(fresh[aid].read_text()), n["read_again"] + 1
        else:
            unit, n["kept"] = dict(unit, condition=FIX, s9_fix="loo_rerank's own read (the fetch decision said yes)"), n["kept"] + 1
        R.write_unit(OUT / "units" / FIX / p.name, unit)
    (OUT / "report.json").write_text(json.dumps(n, indent=1) + "\n")
    print(n)


if __name__ == "__main__":
    {"asks": asks, "assemble": assemble}[sys.argv[1]]()
