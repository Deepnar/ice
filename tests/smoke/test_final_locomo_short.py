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
    monkeypatch.setattr(L, "short_dir", lambda sid, variant="rag": tmp_path / "short")
    monkeypatch.setattr(L, "CONDITIONS", ("full_default",))
    monkeypatch.setattr(L, "ROOT", tmp_path)
    assert L.build("x")["full_default"] == dict(units=1, empty_context=0)
    assert L.build("x")["full_default"]["units"] == 1           # rebuilding the same is a no-op
    out = tmp_path / "short" / "units" / "full_default" / "a.json"
    out.write_text(out.read_text().replace("Where?", "Changed?"))
    with pytest.raises(SystemExit):
        L.build("x")


def test_zep_variant_is_mem0s_memory_prompt_pinned():
    text = L.zep_prompt()                                   # raises if the file is not the pinned prompt
    assert "Always convert relative time references to specific dates" in text
    assert "The answer should be less than 5-6 words." in text
    msgs = L.zep_messages("When?", "CTX")
    assert [m["role"] for m in msgs] == ["system"]          # zep/search.py: one system message
    assert msgs[0]["content"] == text.replace("{{memories}}", "CTX").replace("{{question}}", "When?")


def test_variants_write_separate_folders():
    assert L.short_dir("conv-26") != L.short_dir("conv-26", "zep")
    assert L.answers_dir("conv-26").name == "cloud-answers-LOCOMO-short-conv-26"
    assert L.answers_dir("conv-26", "zep").name == "cloud-answers-LOCOMO-zep-conv-26"
    assert L.grade_dir("conv-26", "zep").name == "short-grade-LOCOMO-zep-conv-26"


def test_key_lines_and_workers_overrides(monkeypatch):
    from experiments.z2 import profiles
    monkeypatch.setenv("ICE_KEY_LINES", "PROBE_API_KEY_2")
    assert profiles.active_key_lines() == ("PROBE_API_KEY_2",)
    monkeypatch.setenv("ICE_KEY_LINES", "NOT_A_KEY")
    with pytest.raises(ValueError):
        profiles.active_key_lines()


def test_zep_units_spread_over_shards_and_reshard_safely(tmp_path, monkeypatch):
    src = tmp_path / "read" / "units" / "full_default"
    src.mkdir(parents=True)
    for i in range(10):
        unit = dict(ask=dict(id=f"LOCOMO-x:Q{i}@1#0", question=f"Q{i}?", kind="question"), condition="full_default",
                    checkpoint=1, stage=dict(prompt_messages=[{"role": "user", "content": L.CONTEXT_HEADER + "\nev"}]))
        (src / f"{i:02d}.json").write_text(json.dumps(unit))
    monkeypatch.setattr(L, "read_dir", lambda sid: tmp_path / "read")
    monkeypatch.setattr(L, "short_dir", lambda sid, variant="rag": tmp_path / "zep")
    monkeypatch.setattr(L, "CONDITIONS", ("full_default",))
    monkeypatch.setattr(L, "ROOT", tmp_path)
    L.build("x", "zep")
    sessions = {json.loads(f.read_text())["stage"]["cache_session"] for f in (tmp_path / "zep" / "units" / "full_default").glob("*.json")}
    assert len(sessions) == min(10, L.SHARDS)                # not one serial session per conversation
    f = tmp_path / "zep" / "units" / "full_default" / "00.json"
    u = json.loads(f.read_text()); u["stage"]["cache_session"] = "old-label"; f.write_text(json.dumps(u))
    L.build("x", "zep")                                      # a label-only difference is rewritten, not refused
    assert json.loads(f.read_text())["stage"]["cache_session"] != "old-label"


def test_gpt4omini_run_reuses_zep_prompts_and_reads_its_own_key():
    from experiments.lme.cloud_provider import PROFILES
    from experiments.z2 import profiles
    prof = profiles.profile("gpt4omini")
    assert prof is PROFILES["openai-gpt-4o-mini"] and prof.model == "gpt-4o-mini"
    assert prof.api_key_env == "OPENAI_API_KEY" and prof.endpoint == "chat_completions"
    assert "OPENAI_API_KEY" not in profiles.KEY_LINES               # never in the Go key pool
    assert L.short_dir("conv-26", "zep4omini") == L.short_dir("conv-26", "zep")   # the same prompt bytes
    assert L.answers_dir("conv-26", "zep4omini").name == "cloud-answers-LOCOMO-zep4omini-conv-26"
