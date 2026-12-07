"""The six's aggregation candidates (experiments/z2/questions.py, AGGREGATION_POLICY): the checker groups restatements,
one item per distinct thing is kept, and a candidate needs three distinct things over two sessions."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from experiments.z2 import questions as Q


def test_distinct_check_keeps_one_per_thing(tmp_path, monkeypatch):
    (tmp_path / "X").mkdir()
    es = {f"E{i}": dict(id=f"E{i}", subject=f"s{i}", value=f"v{i}", valid_from_turn=t)
          for i, t in enumerate((5, 6, 20, 40, 41), 1)}
    monkeypatch.setattr(Q, "checkpoints", lambda h: [10, 30, 60, 90])
    replies = iter([dict(groups=[["I1", "I2"], ["I3"], ["I4", "I5"]], kind="things"),    # 3 things, 3 sessions
                    dict(groups=[["I1", "I2", "I3"], ["I4"]])])                        # only 2 things
    monkeypatch.setattr(Q, "ask_object", lambda *a, **k: next(replies))
    cands = [dict(entries=list(es), first=60, needs_distinct_check=True),
             dict(entries=list(es)[:4], first=60, needs_distinct_check=True),
             dict(entries=["E1"], first=10)]                                           # an unchecked candidate passes
    kept = Q.distinct_check("X", cands, es, tmp_path, models={"mimo": (None, {})})
    assert kept[0]["entries"] == ["E1", "E3", "E4"] and kept[0]["kind"] == "things"
    assert len(kept) == 2 and kept[1]["entries"] == ["E1"]


def test_distinct_items_drops_restatements_and_same_turn():
    es = [dict(id="a", valid_from_turn=1), dict(id="b", valid_from_turn=2), dict(id="c", valid_from_turn=2),
          dict(id="d", valid_from_turn=2), dict(id="e", valid_from_turn=3)]
    close = {("b", "a"), ("a", "b")}
    sim = lambda x, y: 0.9 if (x["id"], y["id"]) in close else 0.1
    # b restates a (dropped); c takes turn 2, so d (same turn) is dropped; e is new
    assert [e["id"] for e in Q.distinct_items(es, sim, floor=0.85)] == ["a", "c", "e"]
