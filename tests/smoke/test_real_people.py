"""Revision 36's histories: the building rules (no data needed) and the runner's stages."""
from datetime import datetime, timedelta, timezone

from experiments.real_people import build as B

T0 = datetime(2024, 1, 1, tzinfo=timezone.utc)


def chat(h, minutes, *texts, name="1M"):
    roles = ("user", "assistant")
    return (T0 + timedelta(minutes=minutes), h, [dict(role=roles[i % 2], content=t, timestamp=T0 + timedelta(minutes=minutes, seconds=i))
                                                 for i, t in enumerate(texts)], name)


def test_a_growing_copy_is_taken_once_and_a_short_repeat_is_kept():
    rows, count = B.pairs([chat("a", 0, "start a project", "ok", "continue", "one"),
                           chat("b", 5, "start a project", "ok", "continue", "one", "continue", "two")])
    assert [(r["prompt"], r["response"]) for r in rows] == [("start a project", "ok"), ("continue", "one"), ("continue", "two")]
    assert count["shared_messages"] == 4


def test_an_edited_branch_keeps_only_its_own_part():
    rows, _ = B.pairs([chat("a", 0, "q", "a1", "then this", "r1"), chat("b", 5, "q", "a1", "then that", "r2")])
    assert [r["prompt"] for r in rows] == ["q", "then this", "then that"]


def test_a_retry_keeps_the_last_reply_and_a_later_day_is_not_a_retry():
    p = "write the story of the two cities"
    rows, count = B.pairs([chat("a", 0, p, "first"), chat("b", 10, p, "second"), chat("c", 60 * 30, p, "third")])
    assert [r["response"] for r in rows] == ["second", "third"] and count["retried"] == 1


def test_private_detail_is_left_out_or_replaced():
    key = "sk-" + "a1B2" * 8
    rows, count = B.pairs([chat("a", 0, f"use {key} and mail me@site.org or +91 98765 43210, says Testname", "ok"),
                           chat("b", 5, "please shorten my resume", "done"),
                           chat("c", 9, "my cover letter " + "word " * 100, "done")], [r"Testname"])
    assert [r["prompt"] for r in rows] == ["use [KEY] and mail [EMAIL] or [PHONE], says [NAME]"]
    assert count["resume_pairs"] == 1 and count["resume"] == 1
    assert B.clean('api_key = "abcdef0123456789abcd"')[0] == 'api_key = "[KEY]"'


def test_the_resume_rule_does_not_fire_on_the_verb():
    assert not B.RESUME.search("resume the training from the checkpoint") and B.RESUME.search("this is my revised resume")


def test_pasted_files_go_and_times_never_go_back():
    rows, count = B.pairs([chat("a", 0, "x" * 60_001, "ok"), chat("b", 1, "one", "1"), chat("c", 1, "two", "2")])
    assert [r["prompt"] for r in rows] == ["one", "two"] and count["pasted_file"] == 1
    assert rows[0]["at"] < rows[1]["at"]


def test_the_cut():
    rows = [dict(at=T0 + timedelta(days=i)) for i in range(10)]
    assert B.cut(rows, [80_000] * 10) == (10, "whole")
    assert B.cut(rows, [100_000] * 10) == (9, "session end")
    one = [dict(at=T0 + timedelta(minutes=i)) for i in range(20)]            # one session, 2M tokens
    assert B.cut(one, [100_000] * 20) == (8, "inside a session")


def test_the_six_are_registered_and_their_replays_need_no_question():
    from experiments.final import run_final as F
    from experiments.z2.histories import HISTORIES, REAL
    assert list(REAL) == ["STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND"] == list(B.PEOPLE)
    assert all(HISTORIES[k].import_rows for k in REAL)
    stages = {s.key: s for s in F.real_stages()}
    # revision 38: a person's read waits for their own replay and their own four-point prep (asks, keys, checks)
    assert stages["local-replay-STORY"].needs == ()
    assert stages["local-read-STORY"].needs == ("local-replay-STORY", "real-prep-STORY")
