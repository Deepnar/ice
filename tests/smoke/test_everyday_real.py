"""The six's everyday requests (experiments/z2/questions.py S3h): written per point, kept only when the checker says
the chat never gave that help and the writer names a fact it depends on; carried to asks.json as kind "everyday"."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np

from experiments.z2 import questions as Q


def entry(i, kind, turn, until=None):
    return dict(id=f"E{i}", kind=kind, subject=f"s{i}", value=f"v{i}", valid_from_turn=turn, valid_until_turn=until)


def test_everyday_families_and_asks(tmp_path, monkeypatch):
    entries = [entry(1, "fact", 1), entry(2, "advice", 1), entry(3, "preference", 5), entry(4, "fact", 2, until=8)]
    originals = [dict(prompt="hi", response="hello") for _ in range(20)]
    monkeypatch.setattr(Q, "everyday_points", lambda h, o: [10, 20])
    monkeypatch.setattr(Q, "embed", lambda texts, **k: np.ones((len(texts), 4)) / 2)
    monkeypatch.setattr(Q, "style_examples", lambda o, cp: ["hi"])
    seen = []

    def ask(calls, role, meta, generate, system, prompt, session, **k):
        body = json.loads(prompt)
        if system.startswith(Q.EVERYDAY_CHECK_SYSTEM[:20]):
            return dict(already_helped=body["REQUEST"].endswith("old"))
        seen.append(body)
        n = len(seen)
        return dict(question=f"help {n}" + (" old" if n == 2 else ""), depends_on=["F01"] if n != 3 else [])

    monkeypatch.setattr(Q, "ask_object", ask)
    index = ([(1, "user", "hi")], np.ones((1, 4)) / 2)
    kept, rejected = Q.everyday_families("DEMAND", entries, entries, originals, index, tmp_path,
                                         models={"deepseek": (None, {}), "mimo": (None, {})}, per_point=2)
    # only what is known OF the person (no advice), holding at the point, newest first
    assert set(seen[0]["FACTS"].values()) == {"s3: v3", "s1: v1"}
    assert "ALREADY_WRITTEN" in seen[1]
    assert [f["checkpoint_turn"] for f in kept] == [10, 10, 20, 20]
    assert {r.get("reason") for r in rejected if "reason" in r} == {"depends on no fact"}
    assert any(r["question"].endswith("old") for r in rejected if "question" in r)
    assert all(f["type"] == "everyday" and f["depends_on"] for f in kept)

    d = tmp_path / "DEMAND"
    (d / "families.json").write_text(json.dumps(dict(kept=[], controls=[], everyday=kept)))
    (d / "occurrences.json").write_text("[]")
    (d / "review-decisions.json").write_text(json.dumps(dict(reviewed=True, drop=[kept[0]["id"]])))
    asks = Q.finalize_final("DEMAND", tmp_path)
    assert [a["kind"] for a in asks] == ["everyday"] * 3 and kept[0]["id"] not in {a["id"] for a in asks}
