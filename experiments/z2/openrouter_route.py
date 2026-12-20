"""Cheap answerers and judges bought through OpenRouter, behind a hard dollar cap (maintainer, 2026-12-20).

The candidates for the deferred runs (docs/DEFERRED_RUNS.md): never Google, Meta, OpenAI (the judge's family), DeepSeek or MiMo (they
wrote the test). Each role is one model under OpenRouter's name for it, served by any provider whose price is at or below the ceiling
here (OpenRouter's `max_price`, USD per 1M tokens), so a dearer provider is never used.

- **Key:** OPENROUTER_API_KEY in `.env.openrouter` (gitignored; apart from `.env`, whose Settings reject unknown lines).
- **The cap:** one ledger for every process (logs/openrouter-spend.json, locked). A call reserves the most it can cost before it is
  sent (every prompt character a token, the whole output cap) and is settled to OpenRouter's own charge after; a call whose cost is
  unknown stays counted in full. Spent + reserved never passes ICE_OPENROUTER_CAP_USD (default 1.5, the tests; never above HARD_CAP).
- **Private text:** the author's histories never go here without the maintainer's yes for this provider (memory: private text to a new
  provider). The test scripts send synthetic and six-people text only.
- Too fast (429, or 402 in_flight) waits and slows down; out of credit (402) stops; a refused key stops; a model served under another
  name stops. A stop ends the process (SystemExit): what is saved stays saved, and the same command carries on.

    uv run --no-sync python experiments/z2/openrouter_route.py status    # what has been spent
    uv run --no-sync python experiments/z2/openrouter_route.py check     # one tiny call per model (well under a cent)
"""
import fcntl
import json
import os
import random
import re
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

BASE_URL = "https://openrouter.ai/api/v1"
KEY_NAME = "OPENROUTER_API_KEY"
ENV_FILE = ROOT / ".env.openrouter"
LEDGER = ROOT / "logs" / "openrouter-spend.json"
# role -> OpenRouter model id (the maintainer's screenshots, 20 Dec 2026)
MODELS = {"or-qwen37flash": "qwen/qwen3.7-flash", "or-hy4flash": "tencent/hy4-flash", "or-qwen4a3b": "qwen/qwen4-35b-a3b",
          "or-glm53flash": "z-ai/glm-5.3-flash", "or-qwen4a3b-nothink": "qwen/qwen4-35b-a3b",
          "or-qwen4a3b-low": "qwen/qwen4-35b-a3b",   # judge candidate only (maintainer, 20 Dec)
          "or-glm53flash-low": "z-ai/glm-5.3-flash", "or-glm53flash-nothink": "z-ai/glm-5.3-flash"}   # cheaper GLM judge? (20 Dec)
FAMILY = {"or-qwen37flash": "qwen", "or-hy4flash": "tencent", "or-qwen4a3b": "qwen", "or-glm53flash": "zai", "or-qwen4a3b-nothink": "qwen", "or-qwen4a3b-low": "qwen",
          "or-glm53flash-low": "zai", "or-glm53flash-nothink": "zai"}
# USD per 1M tokens, (prompt, completion): the dearest provider allowed. Listed 20 Dec: Qwen3.7 Flash 0.03/0.13 (US region
# 0.0345/0.1495); Hy4 flash 0.035/0.1405 (Fireworks Spot) to 0.07/0.281; Qwen4 35B A3B 0.02-0.06/0.15-0.36 (the 0.12/0.72 "Fast" tier excluded).
# GLM 5.3 Flash 20 Dec: from 0.042/0.184; Hyperbolic 0.064/0.218, Cohere 0.074/0.24, Pearl 0.07/0.24, Fireworks Spot and KT 0.075/0.25.
PRICES = {"or-qwen37flash": (0.035, 0.15), "or-hy4flash": (0.07, 0.281), "or-qwen4a3b": (0.06, 0.36), "or-glm53flash": (0.075, 0.25),
          "or-qwen4a3b-nothink": (0.06, 0.36), "or-qwen4a3b-low": (0.06, 0.36),
          "or-glm53flash-low": (0.075, 0.25), "or-glm53flash-nothink": (0.075, 0.25)}
LOW_THINKING = {"or-qwen4a3b-low", "or-glm53flash-low"}      # OpenRouter's reasoning.effort=low: brief thinking
NO_THINKING = {"or-qwen4a3b-nothink", "or-glm53flash-nothink"}   # thinking switched off (OpenRouter's reasoning.enabled=false): is it as good and cheaper?
DEFAULT_CAP, HARD_CAP = 1.5, 40.0  # the maintainer's limit for the deferred runs (ledger total, tests included)
RPM = (120, 600)                    # calls a minute per model: start, most (12 workers on ~6-13 s calls: ~55-120 a minute)
WAITS = (5, 10, 20, 40, 60)


def cap_usd():
    raw = os.environ.get("ICE_OPENROUTER_CAP_USD", "").strip()
    return min(HARD_CAP, max(0.0, float(raw)) if raw else DEFAULT_CAP)


def key():
    for raw in ENV_FILE.read_text().splitlines() if ENV_FILE.is_file() else []:
        name, sep, value = raw.strip().partition("=")
        if sep and name.strip() == KEY_NAME and value.strip().strip("\"'"):
            return value.strip().strip("\"'")
    raise SystemExit(f"OPENROUTER STOP: no key. Put it after {KEY_NAME}= in {ENV_FILE}")


def extra_body(role):
    """Fixed request fields: the price ceiling, the provider's own charge in the reply, and the data policy (allow unless
    ICE_OPENROUTER_DATA=deny: only public and synthetic text is sent; deny may leave a model with no provider)."""
    p_in, p_out = PRICES[role]
    data = "deny" if os.environ.get("ICE_OPENROUTER_DATA", "").strip() == "deny" else "allow"
    body = {"provider": {"max_price": {"prompt": p_in, "completion": p_out}, "allow_fallbacks": True, "data_collection": data},
            "usage": {"include": True}}
    if role in NO_THINKING:
        body["reasoning"] = {"enabled": False}
    elif role in LOW_THINKING:
        body["reasoning"] = {"effort": "low"}
    return body


class Ledger:
    """Spent and reserved dollars, shared by every process through one locked file."""

    def __init__(self, path=None):
        self.path = Path(path or LEDGER)

    def _edit(self, change):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.with_suffix(".lock"), "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            data = json.loads(self.path.read_text()) if self.path.exists() else {}   # unreadable raises: no call, never a reset count
            for name, default in (("spent_usd", 0.0), ("calls", 0), ("held", {}), ("next", {}), ("rpm", {}), ("stopped", None),
                                  ("by_model", {})):
                data.setdefault(name, default)
            for rid, (pid, usd) in list(data["held"].items()):    # a dead process's calls: counted in full
                if not Path(f"/proc/{pid}").exists():
                    data["spent_usd"] += usd
                    del data["held"][rid]
            out = change(data)
            fresh = self.path.with_suffix(".tmp")
            with open(fresh, "w") as fh:
                fh.write(json.dumps(data))
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(fresh, self.path)
            return out

    def read(self):
        return self._edit(lambda d: dict(d, held_usd=sum(u for _, u in d["held"].values())))

    def stop(self, why):
        self._edit(lambda d: d.update(stopped=why))
        raise SystemExit(f"OPENROUTER STOP: {why}")

    def reserve(self, model, usd):
        rid = f"{os.getpid()}-{threading.get_ident()}-{time.monotonic_ns()}"

        def change(d):
            if d["stopped"]:
                return None
            held = sum(u for _, u in d["held"].values())
            if d["spent_usd"] + held + usd > cap_usd():
                d["stopped"] = f"the spending limit of ${cap_usd():.2f} is reached (ICE_OPENROUTER_CAP_USD)"
                return None
            d["held"][rid] = [os.getpid(), usd]
            now = time.time()
            at = max(now, d["next"].get(model, 0))
            d["next"][model] = at + 60 / d["rpm"].get(model, RPM[0])
            return at - now
        wait = self._edit(change)
        if wait is None:
            raise SystemExit(f"OPENROUTER STOP: {self.read()['stopped']}. Everything answered so far is saved.")
        return rid, wait

    def slower(self, model):
        self._edit(lambda d: d["rpm"].update({model: max(5, d["rpm"].get(model, RPM[0]) * 0.6)}))

    def settle(self, rid, usd, model, answered=False):
        def change(d):
            if answered:
                d["rpm"][model] = min(d["rpm"].get(model, RPM[0]) + 0.5, RPM[1])
            if d["held"].pop(rid, None) is not None:
                d["spent_usd"] += usd
                d["calls"] += 1
                d["by_model"][model] = round(d["by_model"].get(model, 0.0) + usd, 6)
        self._edit(change)


def cost(role, usage):
    """Dollars of one call: OpenRouter's own charge when the reply has it, else the tokens at the ceiling price; None when neither."""
    usage = usage if isinstance(usage, dict) else {}
    theirs = usage.get("cost")
    if isinstance(theirs, (int, float)):
        return float(theirs)
    n_in = usage.get("prompt_tokens") or usage.get("input_tokens")
    n_out = usage.get("completion_tokens") or usage.get("output_tokens")
    if not isinstance(n_in, int) or not isinstance(n_out, int):
        return None
    return (n_in * PRICES[role][0] + n_out * PRICES[role][1]) / 1e6


def guarded(real, role, *, ledger=None, sleep=time.sleep):
    """*real* (TextGenerator.generate) behind the cap, the pace and OpenRouter's refusals."""
    import openai
    from experiments.lme.cloud_provider import CloudCompletionError, ProviderAccessError
    ledger, model = ledger or Ledger(), MODELS[role]

    def generate(messages, **kwargs):
        chars = sum(len(str(m.get("content") or "")) for m in messages)
        worst = ((chars + 500) * PRICES[role][0] + int(kwargs["max_output_tokens"]) * PRICES[role][1]) / 1e6
        refused = 0
        while True:
            rid, wait = ledger.reserve(model, worst)
            paid, answered, pause = worst, False, 0.0
            try:
                if wait > 0:
                    sleep(wait)
                result = real(messages, **kwargs)
                known = cost(role, result.usage)
                paid = worst if known is None else known
                answered = True
                served = str((result.usage or {}).get("served_model") or "")
                if served and not served.startswith(model):          # a dated suffix is the same model
                    ledger.stop(f"OpenRouter served {served}, not {model}")
                return result
            except CloudCompletionError as exc:
                known = cost(role, (exc.receipt or {}).get("usage"))
                paid = worst if known is None else known
                raise
            except ProviderAccessError as exc:
                paid = 0.0                                    # refused before any token
                text = str(exc).lower()
                if exc.status_code == 429 or (exc.status_code == 402 and "in_flight" in text):
                    refused += 1
                    ledger.slower(model)
                    pause = WAITS[min(refused, len(WAITS)) - 1] * (1 + random.random() / 4)
                    print(f"WARNING: openrouter {exc.status_code} too fast on {model} (try {refused}); waiting {pause:.0f} s",
                          file=sys.stderr, flush=True)
                elif exc.status_code == 402:
                    ledger.stop("the credit is used up. Add credit and run the same command: it carries on from here")
                elif exc.status_code == 404 or "no endpoints" in text:
                    ledger.stop(f"no provider serves {model} under the price ceiling / data policy: {str(exc)[:200]}")
                else:
                    ledger.stop(f"OpenRouter refused the key ({exc.status_code}): {str(exc)[:200]}")
            except openai.NotFoundError as exc:
                paid = 0.0
                ledger.stop(f"OpenRouter has no {model} for this account: {str(exc)[:200]}")
            except openai.APIStatusError:
                paid = 0.0
                raise
            finally:
                ledger.settle(rid, paid, model, answered)
            if pause:
                sleep(pause)
    return generate


def profile(role):
    from experiments.lme.cloud_provider import ProviderProfile
    return ProviderProfile(name=f"openrouter-{MODELS[role].replace('/', '-')}", endpoint="chat_completions", model=MODELS[role],
                           base_url=BASE_URL, api_key_env=KEY_NAME, timeout_seconds=600.0)


def generator(role):
    from openai import OpenAI
    from experiments.lme.cloud_provider import TextGenerator
    from experiments.z2.profiles import _Injecting
    prof = profile(role)
    client = OpenAI(base_url=BASE_URL, api_key=key(), timeout=prof.timeout_seconds, max_retries=0)
    gen = TextGenerator(prof, client=_Injecting(client, extra_body(role)))
    gen.generate = guarded(gen.generate, role)
    return gen


def status_line():
    d = Ledger().read()
    line = f"OpenRouter: ${d['spent_usd']:.4f} spent of ${cap_usd():.2f} (${d['held_usd']:.4f} held for calls in flight), {d['calls']:,} calls"
    if d["by_model"]:
        line += "; " + ", ".join(f"{m}: ${u:.4f}" for m, u in sorted(d["by_model"].items()))
    return line + (f"\nSTOPPED: {d['stopped']}" if d["stopped"] else "")


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "status"
    if what == "check":
        Ledger()._edit(lambda d: d.update(stopped=None, rpm={}, next={}))     # a new start, after whatever stopped the last one
        for role, model in MODELS.items():
            out = generator(role).generate([{"role": "user", "content": "Reply with the word ok."}], temperature=0,
                                           max_output_tokens=2000)
            print(f"{role} ({model}): answered {out.text[:20]!r}, served as {(out.usage or {}).get('served_model')}, "
                  f"cost ${cost(role, out.usage) or 0:.6f}, reasoning tokens "
                  f"{((out.usage or {}).get('completion_tokens_details') or {}).get('reasoning_tokens')}")
    elif what == "reset":                       # clear a stop (credit added, cap raised); the spent count stays
        Ledger()._edit(lambda d: d.update(stopped=None, rpm={}, next={}))
    elif what != "status":
        raise SystemExit("status | check | reset")
    print(status_line())


if __name__ == "__main__":
    main()
