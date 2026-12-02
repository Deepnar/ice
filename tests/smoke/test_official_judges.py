"""Official-protocol checks (pre-registration revision 26): LongMemEval's reader prompt verbatim, the withheld rule
applied to every withheld question alike, the official roles, and the free-allowance guard that pauses OpenAI
calls before the day's free quota instead of paying."""
import json
from types import SimpleNamespace

import pytest

from experiments.final import official_judges as O
from experiments.z2 import profiles as P


def test_reader_prompt_is_longmemeval_con_verbatim():
    p = O.lme_prompt("HIST", "2023/05/30 (Tue) 23:16", "Where?")
    assert p.startswith("I will give you several history chats between you and a user. Please answer the question "
                        "based on the relevant chat history. Answer the question step by step: first extract all the "
                        "relevant information, and then reason over the information to get the answer.\n\n\n"
                        "History Chats:\n\nHIST\n\nCurrent Date: 2023/05/30 (Tue) 23:16\nQuestion: Where?\n")
    assert p.endswith("Answer (step by step):")


def test_withheld_is_a_rule_on_the_read_not_on_the_answer_key():
    assert O.withheld(dict(selected=[]))
    assert not O.withheld(dict(selected=[{"text": "x"}]))


def test_official_roles():
    assert P.profile("gpt4o-judge").model == "gpt-4o-2024-08-06"
    assert P.profile("gpt4omini-lme").model == "gpt-4o-mini"
    assert P.profile("gpt4omini-json").model == "gpt-4o-mini"
    assert {P.free_group("gpt-4o-mini"), P.free_group("gpt-4o-2024-08-06")} == {"mini", "large"}


def _fake(tokens):
    calls = []

    def generate(messages, **kw):
        calls.append(messages)
        return SimpleNamespace(text="yes", usage=dict(prompt_tokens=tokens, completion_tokens=1))
    return SimpleNamespace(generate=generate), calls


def test_free_guard_counts_real_usage_and_pauses_before_the_quota(tmp_path, monkeypatch):
    from experiments.lme.cloud_provider import ProviderAccessError
    monkeypatch.setattr(P, "FREE_LEDGER", tmp_path / "ledger.json")
    monkeypatch.setattr(P, "FREE_QUOTA", {"large": 1000, "mini": 1000})
    gen, calls = _fake(400)
    guarded = P._free_guard(gen, "gpt4o-judge")
    msg = [{"role": "user", "content": "x" * 600}]
    guarded.generate(msg, max_output_tokens=10)
    guarded.generate(msg, max_output_tokens=10)
    day = json.loads((tmp_path / "ledger.json").read_text())
    assert list(day.values())[0]["large"] == 802             # prompt + completion, as reported
    with pytest.raises(ProviderAccessError) as exc:          # 802 + 210 > 980: the third call is not sent
        guarded.generate(msg, max_output_tokens=10)
    assert exc.value.kind == "usage" and len(calls) == 2
    gen2, calls2 = _fake(1)                                  # the mini group has its own count
    P._free_guard(gen2, "gpt4omini-lme").generate(msg, max_output_tokens=10)
    assert len(calls2) == 1


def test_guard_wraps_only_openai_roles(monkeypatch):
    seen = []
    monkeypatch.setattr(P, "_free_guard", lambda gen, role: seen.append(role) or gen)
    monkeypatch.setattr(P, "_text_generator", lambda role, key=None: SimpleNamespace(generate=lambda *a, **k: None))
    P.generator("gpt4omini-lme")
    assert seen == ["gpt4omini-lme"]


def test_gpt41mini_run_reuses_the_zep_prompts_and_its_own_folders():
    from experiments.final import locomo_short as L
    assert P.profile("gpt41mini").model == P.profile("gpt41mini-json").model == "gpt-4.1-mini-2025-04-14"
    assert P.free_group("gpt-4.1-mini-2025-04-14") == "mini"
    assert L.short_dir("conv-26", "zep41mini") == L.short_dir("conv-26", "zep")      # the same prompt bytes
    assert L.answers_dir("conv-26", "zep41mini") != L.answers_dir("conv-26", "zep4omini")
    assert O.J_SETUPS["41mini"][:2] == ("zep41mini", "gpt41mini-json")
    assert O.J_SETUPS["4omini"][2] == "locomo-j-official"                           # revision 26's folder unchanged


def test_paid_budget_spends_only_past_the_free_cap_and_never_past_the_budget(tmp_path, monkeypatch):
    from experiments.lme.cloud_provider import ProviderAccessError
    monkeypatch.setattr(P, "FREE_LEDGER", tmp_path / "ledger.json")
    monkeypatch.setattr(P, "FREE_QUOTA", {"large": 1000, "mini": 1000})
    monkeypatch.setattr(P, "PRICES", {"gpt-4.1-mini-2025-04-14": (400_000.0, 1_600_000.0)})   # $0.40 per token
    monkeypatch.setenv("ICE_OPENAI_PAID_USD", "1000")
    gen, calls = _fake(400)                                   # 400 prompt + 1 completion per call
    guarded = P._free_guard(gen, "gpt41mini")
    msg = [{"role": "user", "content": "x" * 600}]           # estimate 200 + 10
    guarded.generate(msg, max_output_tokens=10)              # free (0 + 210 <= 980)
    guarded.generate(msg, max_output_tokens=10)              # free (401 + 210 <= 980)
    assert "paid_usd" not in json.loads((tmp_path / "ledger.json").read_text())
    guarded.generate(msg, max_output_tokens=10)              # paid: 802 + 210 > 980; est $96, actual $161.6
    assert json.loads((tmp_path / "ledger.json").read_text())["paid_usd"] == pytest.approx(161.6)
    with pytest.raises(ProviderAccessError):                 # 161.6 + 96 + ... the next stays inside? est 80+16=96
        for _ in range(10):
            guarded.generate(msg, max_output_tokens=10)
    spent = json.loads((tmp_path / "ledger.json").read_text())["paid_usd"]
    assert spent <= 1000
    monkeypatch.setenv("ICE_OPENAI_PAID_USD", "0")
    gen2, calls2 = _fake(1)
    with pytest.raises(ProviderAccessError):                 # budget 0: past the free cap nothing is sent
        P._free_guard(gen2, "gpt41mini").generate(msg, max_output_tokens=10)
    assert calls2 == []
