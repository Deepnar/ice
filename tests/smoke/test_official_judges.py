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
    with pytest.raises(ProviderAccessError) as exc:          # 802 + 210 > 920: the third call is not sent
        guarded.generate(msg, max_output_tokens=10)
    assert exc.value.kind == "usage" and len(calls) == 2
    gen2, calls2 = _fake(1)                                  # the mini group has its own count
    P._free_guard(gen2, "gpt4omini-lme").generate(msg, max_output_tokens=10)
    assert len(calls2) == 1


def test_free_guard_counts_calls_in_flight_and_calls_that_failed(tmp_path, monkeypatch):
    import threading
    import time
    from experiments.lme.cloud_provider import ProviderAccessError
    monkeypatch.setattr(P, "FREE_LEDGER", tmp_path / "ledger.json")
    monkeypatch.setattr(P, "FREE_QUOTA", {"large": 1000, "mini": 10_000})
    monkeypatch.delenv("ICE_OPENAI_PAID_USD", raising=False)
    monkeypatch.delenv("ICE_OPENAI_STOP_AT_CAP", raising=False)
    msg = [{"role": "user", "content": "x" * 300}]                                   # estimate 100 + 100

    def slow(messages, **kwargs):
        time.sleep(0.02)
        return SimpleNamespace(usage={"input_tokens": 100, "output_tokens": 100})

    def worker():
        guarded = P._free_guard(SimpleNamespace(generate=slow), "gpt56terra")
        for _ in range(10):
            try:
                guarded.generate(msg, max_output_tokens=100)
            except ProviderAccessError:
                pass
    threads = [threading.Thread(target=worker) for _ in range(16)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    used = list(json.loads((tmp_path / "ledger.json").read_text()).values())[0]["mini"]
    assert used <= 10_000 * P.FREE_SHARE and P._IN_FLIGHT["mini"] == 0                # 16 at once never pass the line

    def broken(messages, **kwargs):
        raise RuntimeError("500 from the server")
    with pytest.raises(RuntimeError):
        P._free_guard(SimpleNamespace(generate=broken), "gpt4o-judge").generate(msg, max_output_tokens=100)
    assert list(json.loads((tmp_path / "ledger.json").read_text()).values())[0]["large"] == 100


def test_paid_calls_in_flight_never_pass_the_money_limit(tmp_path, monkeypatch):
    import threading
    import time
    from experiments.lme.cloud_provider import ProviderAccessError
    monkeypatch.setattr(P, "FREE_LEDGER", tmp_path / "ledger.json")
    monkeypatch.setattr(P, "FREE_QUOTA", {"large": 1000, "mini": 5000})
    monkeypatch.setattr(P, "PRICES", {"gpt-5.6-terra": (1000.0, 1000.0)})              # $0.20 a call
    monkeypatch.setenv("ICE_OPENAI_PAID_USD", "5")
    monkeypatch.setenv("ICE_OPENAI_FREE_SHARE", "0.96")
    monkeypatch.delenv("ICE_OPENAI_STOP_AT_CAP", raising=False)

    def slow(messages, **kwargs):
        time.sleep(0.02)
        return SimpleNamespace(usage={"input_tokens": 100, "output_tokens": 100})

    def worker():
        guarded = P._free_guard(SimpleNamespace(generate=slow), "gpt56terra")
        for _ in range(10):
            try:
                guarded.generate([{"role": "user", "content": "x" * 300}], max_output_tokens=100)
            except ProviderAccessError:
                pass
    threads = [threading.Thread(target=worker) for _ in range(12)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    data = json.loads((tmp_path / "ledger.json").read_text())
    day = next(v for k, v in data.items() if k != "paid_usd")["mini"]
    assert 4.5 < data["paid_usd"] <= 5.0                                             # used, never passed
    assert day - data["paid_usd"] / 0.2 * 200 <= 5000 * 0.96 + 1e-6                   # the free part came first
    assert day - data["paid_usd"] / 0.2 * 200 >= 5000 * 0.96 - 200 * 12
    assert abs(P._IN_FLIGHT["usd"]) < 1e-9


def test_free_guard_counts_the_responses_api_too_and_refuses_an_uncounted_reply(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "FREE_LEDGER", tmp_path / "ledger.json")
    reply = SimpleNamespace(text="{}", usage=dict(input_tokens=700, output_tokens=50))
    P._free_guard(SimpleNamespace(generate=lambda m, **k: reply), "gpt56luna").generate([{"role": "user", "content": "x"}], max_output_tokens=10)
    assert list(json.loads((tmp_path / "ledger.json").read_text()).values())[0] == {"mini": 750}
    silent = SimpleNamespace(generate=lambda m, **k: SimpleNamespace(text="{}", usage=None))
    with pytest.raises(RuntimeError, match="no token count"):
        P._free_guard(silent, "gpt54mini").generate([{"role": "user", "content": "x"}], max_output_tokens=10)
    assert {P.free_group(P.profile(r).model) for r in ("gpt54mini", "gpt56luna", "gpt56terra")} == {"mini"}
    assert {P.free_group(m) for m in ("gpt-6-luna", "gpt-5.4-2026-03-05")} == {"large"}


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
    guarded.generate(msg, max_output_tokens=10)              # free (0 + 210 <= 920)
    guarded.generate(msg, max_output_tokens=10)              # free (401 + 210 <= 920)
    assert "paid_usd" not in json.loads((tmp_path / "ledger.json").read_text())
    guarded.generate(msg, max_output_tokens=10)              # paid: 802 + 210 > 920; est $96, actual $161.6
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


def test_vector_2k_cut_is_the_greedy_rule_and_never_passes_the_budget():
    from experiments.final import vector_2k as V
    from experiments.v3_repair.bare_vector import Chunk
    pieces = [dict(turn=i, role="user", score=1 - i / 10, tokens=t, text=f"p{i}") for i, t in enumerate((1500, 900, 400, 200, 90))]
    assert [p["turn"] for p in V.cut(pieces, 2000)] == [0, 2, 4]           # 900 does not fit: passed over, not stopped at
    assert sum(p["tokens"] for p in V.cut(pieces, 2000)) <= 2000
    recent = dict(prompt_messages=[{"role": "system", "content": "s"}, {"role": "user", "content": "q?"}])
    from experiments.z2.read_passes import bare_messages
    chunk = Chunk(3, "user", 0, 5, "hello")
    saved = [dict(text=chunk.render(), tokens=5, score=0.9, turn=3, role="user")]
    assert V.messages_of(recent, saved, "q?") == bare_messages(recent, [(chunk, 0.9)], "q?")   # FINAL's prompt, byte for byte
    assert V.CONDITION == "bare_b2000" and V.BUDGET == 2000


def test_new_stages_are_registered_and_write_new_folders_only():
    from experiments.final import run_final as F
    groups = {g.key: g for g in F.cloud_2k_stages() + F.lme_muse_stages()}
    assert list(groups) == ["vec-2k-read", "cloud-2k-answers", "grade-cloud-2k", "cloud-2kvec-answers", "grade-cloud-2kvec",
                            "lme-muse-forced", "lme-muse-official"]
    assert groups["cloud-2kvec-answers"].needs == ("vec-2k-read",) and groups["lme-muse-official"].needs == ("lme-muse-forced",)
    for key in ("cloud-2k-answers", "cloud-2kvec-answers"):
        assert all(m.answerer == F.Z.ANSWERER for m in groups[key].members)       # the model of record
        assert len(groups[key].members) == len(F.LOCAL_RUN)


def test_stop_at_cap_ends_the_process_instead_of_waiting(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "FREE_LEDGER", tmp_path / "ledger.json")
    monkeypatch.setattr(P, "FREE_QUOTA", {"large": 100, "mini": 100})
    monkeypatch.delenv("ICE_OPENAI_PAID_USD", raising=False)
    monkeypatch.setenv("ICE_OPENAI_STOP_AT_CAP", "1")
    gen, calls = _fake(1)
    guarded = P.retrying(P._free_guard(gen, "gpt41mini").generate, "gpt41mini")      # through the waiting wrapper
    with pytest.raises(SystemExit):
        guarded([{"role": "user", "content": "x" * 600}], max_output_tokens=10)
    assert calls == []                                                               # nothing sent, nothing paid


def test_agreed_order_of_the_openai_stages():
    from experiments.final import run_final as F
    src = F.__file__ and open(F.__file__).read()
    assert "lme_muse_stages()[:1] + mini[:2] + lme_muse_stages()[1:] + mini[2:]" in src
    keys = [g.key for g in F.lme_muse_stages()[:1] + F.locomo_41mini_stages()[:2] + F.lme_muse_stages()[1:] + F.locomo_41mini_stages()[2:]]
    assert keys == ["lme-muse-forced", "dry-locomo-41mini", "locomo-41mini", "lme-muse-official", "locomo-j-muse"]
