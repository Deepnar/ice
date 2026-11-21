"""A turn with no text at all (a blank message) gives no facts and no error.

2026-11-21: LongMemEval-S question gpt4_7fce9456 has back-to-back empty user turns;
the fact writer raised ``missing_source_windows`` on the one with nothing in it,
rolled the turn's post-flight back and failed the question on every replay.
"""
from types import SimpleNamespace

import pytest

from src.memory.source import chat_provenance
from src.memory.summary_support import original_units, source_windows


def _turn(user, assistant):
    raw = f"User: {user}\n\nAssistant: {assistant}"
    return SimpleNamespace(id="t1", raw_text=raw, source_spans=chat_provenance(user, assistant),
                           is_document=False, timestamp=None, ts_provenance="original",
                           representation_verification=None, is_private=False)


def _no_tokens(text, **_):
    return {"offset_mapping": [], "input_ids": []}


def test_a_source_with_no_text_still_raises_by_default():
    with pytest.raises(ValueError, match="missing_source_windows"):
        source_windows([], tokenizer=_no_tokens)


def test_allow_empty_returns_no_windows():
    assert source_windows([], tokenizer=_no_tokens, allow_empty=True) == []
    # text that tokenizes to nothing (a lone zero-width space, as in LongMemEval-S)
    unit = {"id": "t1:0", "role": "assistant", "text": "​", "start": 0}
    assert source_windows([unit], tokenizer=_no_tokens, allow_empty=True) == []


def test_a_blank_turn_has_no_units():
    assert original_units([_turn("", "")]) == []


def test_the_claim_pass_returns_none_for_a_blank_turn_without_calling_the_model(monkeypatch):
    from src.workers import fact_extractor, post_flight

    def never(*a, **k):
        raise AssertionError("the model was called for a blank turn")
    monkeypatch.setattr(post_flight, "_summary_llm_call", never)
    assert fact_extractor._claim_record(_turn("", ""), "m") is None


class _Query:
    def __init__(self, result):
        self.result = result

    def filter_by(self, **_):
        return self

    def first(self):
        return self.result


class _Session:
    def __init__(self, turn):
        self.turn, self.added, self.commits = turn, [], 0

    def query(self, model):
        from src.memory.models import EpisodicMemory
        return _Query(self.turn if model is EpisodicMemory else None)

    def add(self, row):
        self.added.append(row)

    def commit(self):
        self.commits += 1

    def rollback(self):
        raise AssertionError("rolled back")

    def close(self):
        pass


def test_extract_facts_skips_a_blank_turn_commits_and_says_so(monkeypatch):
    from src.memory import facts
    from src.memory.models import IdempotencyKey
    from src.workers import fact_extractor
    from src.memory.summary_support import METHOD_V4

    session = _Session(_turn("", ""))
    events = []
    monkeypatch.setattr(fact_extractor, "current_method", lambda: METHOD_V4)
    monkeypatch.setattr(fact_extractor, "SessionLocal", lambda: session)
    monkeypatch.setattr(facts, "write_turn_facts",
                        lambda *a, **k: (_ for _ in ()).throw(AssertionError("facts written")))

    class _Log:
        def bind(self, **_):
            return self

        def info(self, event, **_):
            events.append(event)

        warning = info
    monkeypatch.setattr(fact_extractor, "logger", _Log())
    fact_extractor.extract_facts("00000000-0000-0000-0000-000000000001")
    assert events == ["facts_skipped_empty_turn"]
    assert session.commits == 1 and isinstance(session.added[0], IdempotencyKey)
