"""Revisions 41-42: the judge is chosen by the written rule, and a suite is read out only when all of it is graded."""
from experiments.final import mini_judge as J
from experiments.final import second_model as S


def test_a_suite_with_a_missing_grade_is_not_reported():
    full = {"F1@100#0": True, "F2@100#0": False}
    assert S.questions(("X",), S.CELLS, lambda c, h: None if c == "qwen-vector" else full) is None
    rows = S.questions(("X",), S.CELLS, lambda c, h: full if c != "muse-vector" else {"F1@100#0": True})
    assert [fam for fam, _ in rows] == [("X", "F1")]                        # only questions every cell has
    rows = S.questions(("X",), S.CELLS, lambda c, h: full, time=lambda h: {"F1@100#0"})
    assert [fam for fam, _ in rows] == [("X", "F2")]                        # questions about time left out


def test_the_gap_is_read_under_each_answering_model():
    right = lambda qi, qv, mi, mv: dict(zip(S.CELLS, (qi, qv, mi, mv)))
    rows = [(("X", f"F{i}"), right(i < 60, i < 50, i < 90, i < 70)) for i in range(100)]
    m = S.measure(rows, draws=200)
    assert m["acc"] == {"qwen-ice": 60.0, "qwen-vector": 50.0, "muse-ice": 90.0, "muse-vector": 70.0}
    assert (m["qwen_gap"]["points"], m["muse_gap"]["points"], m["change"]["points"]) == (10.0, 20.0, -10.0)
    alone = S.measure([(f, {c: r[c] for c in S.CELLS[:2]}) for f, r in rows], draws=200)
    assert alone["qwen_gap"]["points"] == 10.0 and "change" not in alone


def test_the_judge_is_the_best_of_those_near_muse_and_level_between_the_systems():
    judges = {r: dict(all=dict(agreement=a)) for r, a in zip(J.ROUNDS[2], (0.90, 0.93, 0.95))}
    two = dict(near=list(J.ROUNDS[2]), level=list(J.ROUNDS[2][:2]), judges=judges)
    one = dict(near=[], level=[], judges={})
    assert J.choose({"1": one, "2": two}) == J.ROUNDS[2][1]                 # the third agrees best but favours a system
    assert J.choose({"1": one, "2": dict(two, near=[])}) is None
