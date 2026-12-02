"""LoCoMo short-answer protocol (pre-registration revision 23): the request is Mem0's rag.py verbatim,
the context is ICE's evidence block only, and a built unit is never overwritten with other content."""
import json

import pytest

from experiments.final import locomo_short as L


def test_request_is_mem0_rag_shape():
    msgs = L.short_messages("Where?", "ctx")
    assert [m["role"] for m in msgs] == ["system", "user"]
    assert msgs[0]["content"].startswith("You are a helpful assistant that can answer questions based on")
    assert msgs[0]["content"].endswith("Avoid using subjects in your answer.")
    assert "Provide the shortest possible answer." in msgs[0]["content"]
    assert msgs[1]["content"] == "\n# Question: \nWhere?\n\n# Context: \nctx\n\n# Short answer:\n"


def test_evidence_is_the_retrieved_block_only():
    msgs = [{"role": "system", "content": "sys"}, {"role": "user", "content": "recent turn"},
            {"role": "user", "content": L.CONTEXT_HEADER + "\npiece one\npiece two"},
            {"role": "assistant", "content": "ack"}, {"role": "user", "content": "Where?"}]
    assert L.evidence(msgs) == "piece one\npiece two"
    assert L.evidence(msgs[:2] + msgs[4:]) == ""                 # nothing retrieved: empty context


def test_build_never_overwrites_different_content(tmp_path, monkeypatch):
    src = tmp_path / "read" / "units" / "full_default"
    src.mkdir(parents=True)
    unit = dict(ask=dict(id="LOCOMO-x:Q1@1#0", question="Where?", kind="question"), condition="full_default",
                checkpoint=1, stage=dict(prompt_messages=[{"role": "user", "content": L.CONTEXT_HEADER + "\nev"}]))
    (src / "a.json").write_text(json.dumps(unit))
    monkeypatch.setattr(L, "read_dir", lambda sid: tmp_path / "read")
    monkeypatch.setattr(L, "short_dir", lambda sid: tmp_path / "short")
    monkeypatch.setattr(L, "CONDITIONS", ("full_default",))
    monkeypatch.setattr(L, "ROOT", tmp_path)
    assert L.build("x")["full_default"] == dict(units=1, empty_context=0)
    assert L.build("x")["full_default"]["units"] == 1           # rebuilding the same is a no-op
    out = tmp_path / "short" / "units" / "full_default" / "a.json"
    out.write_text(out.read_text().replace("Where?", "Changed?"))
    with pytest.raises(SystemExit):
        L.build("x")
