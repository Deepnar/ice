"""The dated baselines (pre-registration revision 33): the stamp is ICE's own, it is counted in the budget, and nothing is
built unless FINAL's undated prompt is reproduced."""
import pytest

from experiments.final import dated_baselines as D
from experiments.final import reader_checks as R
from experiments.v3_repair.bare_vector import Chunk
from experiments.z2 import read_passes as P

TIMES = ["2026-11-02T19:00:00+00:00", "2026-11-02T19:03:00+00:00"]
ICE = "[source recorded: 2026-11-02T19:03:00Z] [Verified conversation order: 2; calendar recorded separately] User: hi"
WORDS = lambda text: len(text.split())


def recent(question="when?"):
    return dict(prompt_messages=[dict(role="system", content="S"), dict(role="user", content="now"),
                                 dict(role="assistant", content="ok"), dict(role="user", content=question)])


def saved(question="when?", pieces=None, budget=100):
    pieces = pieces or [dict(turn=2, role="user", score=0.9, tokens=5, text="[User, turn 2] last friday"),
                        dict(turn=1, role="user", score=0.5, tokens=6, text="[User, turn 1] a b c")]
    return dict(selected=pieces, retrieval_budget=budget,
                prompt_messages=D.messages_of(recent(question), pieces, question))


def test_stamps_are_ices_label_and_the_replay_clock():
    s = D.stamps(TIMES, [ICE])
    assert s == {1: "[source recorded: 2026-11-02T19:00:00Z] ", 2: "[source recorded: 2026-11-02T19:03:00Z] "}


@pytest.mark.parametrize("prompts", [[ICE.replace("19:03", "19:04")], [], [ICE, ICE.replace("source recorded", "imported")]])
def test_a_stamp_that_is_not_ices_builds_nothing(prompts):
    with pytest.raises(SystemExit):
        D.stamps(TIMES, prompts)


def test_the_stamp_is_counted_in_the_same_budget():
    stamp = D.stamps(TIMES, [ICE])
    stages = D.vector_stages(recent(), saved(budget=10), "when?", stamp, WORDS, undated_2k=False)
    chosen = stages["bare_dated"]["selected"]                # 3 + 5 words, then 3 + 6 no longer fits in 10
    assert [p["turn"] for p in chosen] == [2]
    assert "[source recorded: 2026-11-02T19:03:00Z] [User, turn 2] last friday" in stages["bare_dated"]["prompt_messages"][-3]["content"]
    assert "bare_b2000" not in stages


def test_finals_prompt_must_be_reproduced_first():
    s = saved()
    s["prompt_messages"] = s["prompt_messages"][:-1] + [dict(role="user", content="other")]
    with pytest.raises(SystemExit):
        D.vector_stages(recent(), s, "when?", D.stamps(TIMES, [ICE]), WORDS, undated_2k=False)


def test_stamped_chunk_is_the_plain_chunk_with_the_stamp_in_front():
    plain = Chunk(2, "user", 0, 3, "abc")
    assert D.Stamped(2, "user", 0, 3, "abc", "[source recorded: T] ").render() == "[source recorded: T] " + plain.render()


def test_the_long_context_patch_reaches_its_chunks(monkeypatch):
    from unittest.mock import patch

    from experiments.v3_repair import bare_vector as B
    originals = [dict(turn_number=t, prompt=f"u{t}", response=f"a{t}") for t in (1, 2, 3)]
    stage = dict(prompt_messages=[dict(role="system", content="S"), dict(role="user", content="u3"),
                                  dict(role="assistant", content="a3"), dict(role="user", content="q")])
    plain = B.chunk_turns
    with patch.object(B, "chunk_turns", lambda turns, w: [D.Stamped(c.turn, c.role, c.start, c.end, c.text, f"<{c.turn}> ")
                                                          for c in plain(turns, w)]):
        out = P.long_context_stages("h", 3, {"a": stage}, originals, WORDS)
    block = out["a"]["prompt_messages"][1]["content"]
    assert "<1> [User, turn 1] u1" in block and "<2> [Assistant, turn 2] a2" in block


def test_sign_flip_is_about_families_not_asks():
    assert R.sign_flip_p([[1, 1, 1, 1]] * 2, True) > 0.2        # eight asks, two families: never significant
    assert R.sign_flip_p([[1]] * 12, True) < 0.01
