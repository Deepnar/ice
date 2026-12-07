"""The four-point gate applies the review file (experiments/final/four_points.py gates): keep releases a walk-queued
ask, drop holds any ask, referent_reject keeps the ledger's key over a referent "yes"."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from experiments.final import four_points as F


def ask(family, cp, required):
    return dict(family=family, checkpoint_turn=cp, repeat_index=100, type="update", question="q",
                reference=dict(required=[required], citations=[dict(turn=1, role="user")]))


def write(d, name, data):
    (d / name).write_text(json.dumps(data))


def test_review_keep_drop_and_referent_reject(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "OUT", tmp_path)
    d = tmp_path / "A"
    d.mkdir()
    walked, dropped, moved, plain = (ask("A:f1", 10, "old"), ask("A:f2", 10, "old"), ask("A:f3", 10, "old"),
                                     ask("A:f4", 10, "old"))
    write(d, "walk-audit.json", dict(queue=[dict(family="A:f1", checkpoint=10)]))
    yes = dict(moved="yes", citation=dict(turn=5, role="user"), reply=dict(new_answer="newer"))
    write(d, "referent.json", dict(decisions={f"A:f{i}@10#100": dict(moved="no") for i in (1, 2, 4)}
                                   | {"A:f3@10#100": yes}))
    _, out, held = F.gates("A", [walked, dropped, moved, plain])
    assert [o["family"] for o in out] == ["A:f2", "A:f3", "A:f4"] and out[1]["reference"]["required"] == ["newer"]
    assert held == {"walk disagrees with the ledger (review)": 1}

    write(d, "review-decisions.json", dict(keep=["A:f1@10#100"], drop=["A:f2@10#100"],
                                           referent_reject=["A:f3@10#100"]))
    _, out, held = F.gates("A", [walked, dropped, moved, plain])
    assert [o["family"] for o in out] == ["A:f1", "A:f3", "A:f4"]
    assert all(o["reference"]["required"] == ["old"] for o in out) and not any(o.get("referent_moved") for o in out)
    assert held == {"dropped in review": 1}

    fixed = dict(required=["new"], citations=[dict(turn=7, role="user")], superseded=["old"], source="review")
    write(d, "review-decisions.json", dict(rekey={"A:f1@10#100": fixed, "A:f3@10#100": fixed}))
    _, out, held = F.gates("A", [walked, dropped, moved, plain])
    assert [o["family"] for o in out] == ["A:f1", "A:f2", "A:f3", "A:f4"] and held == {}
    by = {o["family"]: o for o in out}
    for f in ("A:f1", "A:f3"):          # the review's key wins over both the walk's hold and the referent's re-key
        assert by[f]["reference"]["required"] == ["new"] and by[f]["reference"]["earlier"] == ["old"]
        assert by[f]["review_rekeyed"] and "referent_moved" not in by[f]
