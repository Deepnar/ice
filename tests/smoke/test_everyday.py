"""Everyday questions (pre-registration revision 34): the facts are the ones that hold at the turn, the key is frozen before scoring,
and a reply fits only when it helps, contradicts nothing and respects every key fact."""
import json

import pytest

from experiments.final import everyday as E


def test_the_47_questions_and_their_facts_at_the_turn():
    qs = E.questions()
    assert len(qs) == 47 and len({(h, a) for h, a, *_ in qs}) == 47
    early, late = E.facts("S6", 10), E.facts("S6", 300)
    assert early["F001"]["now"].startswith("dislikes coriander") and not early["F001"]["before"]
    assert "raw" in late["F001"]["now"] and late["F001"]["before"] == ["dislikes coriander, picks it out of everything"]


@pytest.mark.parametrize("verdict, key, want", [
    (dict(answers=True, key={}, conflicts=[]), [], (True, True, True)),
    (dict(answers=True, key={"F1": "respected"}, conflicts=[]), ["F1"], (True, True, True)),
    (dict(answers=True, key={"F1": "ignored"}, conflicts=[]), ["F1"], (True, True, False)),
    (dict(answers=True, key={"F1": "violated"}, conflicts=[]), ["F1"], (True, False, False)),
    (dict(answers=True, key={}, conflicts=["F2"]), [], (True, False, False)),
    (dict(answers=False, key={}, conflicts=[]), [], (False, True, False)),
    (dict(answers=True, key={}, conflicts=[]), ["F1"], None),
    (None, [], None)])
def test_score(verdict, key, want):
    assert E.score(verdict, key) == want


def test_the_key_is_locked_whole_and_once(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "OUT", tmp_path)
    given = {f"{h}|{a}": dict(facts=[], done=True) for h, a, *_ in E.questions()}
    path = tmp_path / "given.json"
    first = next(iter(given))
    path.write_text(json.dumps({**given, first: dict(facts=["F999"], done=True)}))
    with pytest.raises(SystemExit):
        E.lock(path)
    path.write_text(json.dumps({**given, first: dict(facts=[], done=False)}))
    with pytest.raises(SystemExit):
        E.lock(path)
    path.write_text(json.dumps(given))
    E.lock(path)
    real = next(iter(E.facts(first.split("|")[0], 10 ** 6)))
    path.write_text(json.dumps({**given, first: dict(facts=[real], done=True)}))
    with pytest.raises(SystemExit):                       # another key: refused
        E.lock(path)
