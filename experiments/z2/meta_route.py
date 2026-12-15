"""Muse 1.2 and 1.3 bought from Meta directly, with a hard spending stop (maintainer, 2026-12-16).

OpenCode Go stopped being available to this study on 16 Dec. Meta sells the same two models under the same names
(`muse-spark-1.2-contributor`, `muse-spark-1.3-contributor`, $0.10 / $0.20 per 1M tokens) until
2026-12-16 08:00 PT; afterwards only at 12-21x that price. `ICE_MUSE_ROUTE=meta` on a command sends the
roles `muse12` and `muse` there; `ICE_MUSE_ROUTE=openrouter` sends them through OpenRouter, which passes each call to
Meta (pinned: no other provider) at the same price, from credits paid beforehand. The key is META_API_KEY or
OPENROUTER_API_KEY in `.env.meta` (apart from `.env`: ICE's Settings reject unknown lines there). The spending stop:

- one ledger for every process (logs/meta-spend.json, locked): a call reserves the most it can cost
  before it is sent, and is settled to its real tokens after; a call whose cost is unknown (timeout, a killed
  process) stays counted in full. Spent + reserved never passes CAP_INR.
- no call after STOP_AT (five minutes before Meta's price change), and none for a model with no price here.
- an answer served by a model that is not the contributor one stops everything.
- calls are spaced per model across processes. The pace starts at RPM's first number, rises with every answer to its
  second, and drops when the provider says too fast: OpenRouter gives new accounts a limit it does not publish, and
  refuses (402, in_flight) more calls at once than a share of the balance covers. Both wait and try again.
A stop ends the process (SystemExit): what is saved stays saved and nothing is marked failed.

    uv run --no-sync python experiments/z2/meta_route.py status      # what has been spent
    uv run --no-sync python experiments/z2/meta_route.py check       # one tiny call per model (under 1 rupee)
"""
import datetime as dt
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

BASE_URL = "https://api.meta.ai/v1"
ROUTES = {"meta": (BASE_URL, "META_API_KEY"), "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY")}
ENV_FILE = ROOT / ".env.meta"
LEDGER = ROOT / "logs" / "meta-spend.json"
MODELS = {"muse12": "muse-spark-1.2-contributor", "muse": "muse-spark-1.3-contributor"}
PRICES = {model: (0.10, 0.20) for model in MODELS.values()}      # USD per 1M tokens, dev.meta.ai, 16 Dec 2026
CAP_INR = 2500.0            # the maintainer's limit; ICE_META_CAP_INR can only lower it
INR_PER_USD = 92.3          # 15 Dec 2026
STOP_AT = dt.datetime(2026, 12, 16, 15, 55, tzinfo=dt.timezone.utc)      # 21:25 India time
RPM = {"meta": (140, 140), "openrouter": (120, 600)}      # (start, most) a minute per model; Meta allows 150
WAITS = (5, 10, 20, 40, 60)
EMPTY_TRIES = 4             # an empty reply without a token count is asked again this often, then kept as it came


def route():
    name = os.environ.get("ICE_MUSE_ROUTE", "").strip()
    if name and name not in ROUTES:
        raise ValueError(f"ICE_MUSE_ROUTE={name}: one of {', '.join(ROUTES)} (or unset: OpenCode Go)")
    return name


def on():
    return bool(route())


def cap_usd():
    raw = os.environ.get("ICE_META_CAP_INR", "").strip()
    return min(CAP_INR, max(0.0, float(raw)) if raw else CAP_INR) / INR_PER_USD


def key():
    wanted = ROUTES[route() or "meta"][1]
    for raw in ENV_FILE.read_text().splitlines() if ENV_FILE.is_file() else []:
        name, sep, value = raw.strip().partition("=")
        if sep and name.strip() == wanted and value.strip().strip("\"'"):
            return value.strip().strip("\"'")
    raise SystemExit(f"META STOP: no key. Put it after {wanted}= in {ENV_FILE}")


class Ledger:
    """Spent and reserved dollars, shared by every process through one locked file."""

    def __init__(self, path=None):
        self.path = Path(path or LEDGER)

    def _edit(self, change):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path.with_suffix(".lock"), "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            # an unreadable ledger raises: better no call than a count that starts again from zero
            data = json.loads(self.path.read_text()) if self.path.exists() else {}
            for name, default in (("spent_usd", 0.0), ("calls", 0), ("held", {}), ("next", {}), ("rpm", {}), ("most", {}), ("slowed", {}), ("stopped", None)):
                data.setdefault(name, default)
            for rid, (pid, usd) in list(data["held"].items()):   # a dead process's calls: counted in full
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
        raise SystemExit(f"META STOP: {why}")

    def reserve(self, model, usd):
        """(reservation id, seconds to wait before sending), or a stop when the cap would be passed."""
        rid = f"{os.getpid()}-{threading.get_ident()}-{time.monotonic_ns()}"

        def change(d):
            if d["stopped"]:                          # another process stopped: all of them do
                return None
            held = sum(u for _, u in d["held"].values())
            if d["spent_usd"] + held + usd > cap_usd():
                d["stopped"] = f"the spending limit of Rs {cap_usd() * INR_PER_USD:.0f} is reached"
                return None
            d["held"][rid] = [os.getpid(), usd]
            now = time.time()
            at = max(now, d["next"].get(model, 0))
            d["next"][model] = at + 60 / d["rpm"].get(model, RPM[route() or "meta"][0])
            return at - now
        wait = self._edit(change)
        if wait is None:
            raise SystemExit(f"META STOP: {self.read()['stopped']}. Everything answered so far is saved.")
        return rid, wait

    def slower(self, model, limit=None):
        """Too fast: 40% slower, at most once in 15 s (calls refused together are one refusal). *limit*: the number
        a minute the provider named."""
        def change(d):
            now = time.time()
            if limit:
                d["most"][model] = max(1, limit * 0.95)
            if now - d["slowed"].get(model, 0) >= 15:
                d["slowed"][model] = now
                d["rpm"][model] = max(5, d["rpm"].get(model, RPM[route() or "meta"][0]) * 0.6)
            if limit:
                d["rpm"][model] = min(d["rpm"].get(model, limit), d["most"][model])
        self._edit(change)

    def settle(self, rid, usd, faster=None):
        def change(d):
            if faster:                                # an answer came: half a call a minute more
                start, most = RPM[route() or "meta"]
                d["rpm"][faster] = min(d["rpm"].get(faster, start) + 0.5, most, d["most"].get(faster, most))
            if d["held"].pop(rid, None) is not None:
                d["spent_usd"] += usd
                d["calls"] += 1
        self._edit(change)


def cost(model, usage):
    """Dollars of one call from the provider's own token counts; None when it gave none."""
    usage = usage if isinstance(usage, dict) else {}
    n_in, n_out = usage.get("input_tokens"), usage.get("output_tokens")
    if not isinstance(n_in, int) or not isinstance(n_out, int):
        return None
    ours = (n_in * PRICES[model][0] + n_out * PRICES[model][1]) / 1e6
    theirs = usage.get("cost")                    # OpenRouter's own charge for the call, when it says one
    return max(ours, theirs) if isinstance(theirs, (int, float)) else ours


def _too_fast(exc):
    """(wait in seconds, the limit it names) when the provider only wants fewer calls; None when it wants money."""
    text = str(exc).lower()
    if exc.status_code == 402:
        if "in_flight" not in text:
            return None
    elif exc.status_code != 429 or (route() != "openrouter" and any(w in text for w in ("billing", "credit", "payment"))):
        return None
    headers = getattr(getattr(exc.__cause__, "response", None), "headers", None) or {}
    try:
        wait = min(120.0, float(headers.get("retry-after") or 0))
    except ValueError:
        wait = 0.0
    named = re.search(r"limited to (\d+)", text)
    return wait, int(named.group(1)) if named else None


def guarded(real, model, *, ledger=None, sleep=time.sleep, now=lambda: dt.datetime.now(dt.timezone.utc)):
    """*real* (TextGenerator.generate) behind the cap, the deadline, the pace and Meta's 429s."""
    import openai
    from experiments.lme.cloud_provider import CloudCompletionError, ProviderAccessError
    ledger = ledger or Ledger()
    if model not in PRICES:
        raise SystemExit(f"META STOP: {model} has no price here, so it is never called")

    def generate(messages, **kwargs):
        chars = sum(len(str(m.get("content") or "")) for m in messages)
        worst = ((chars + 500) * PRICES[model][0] + int(kwargs["max_output_tokens"]) * PRICES[model][1]) / 1e6
        refused = empty = 0
        while True:
            answered = None
            if now() >= STOP_AT:
                ledger.stop("Meta's cheap price ends at 21:30 India time; no call after 21:25")
            rid, wait = ledger.reserve(model, worst)      # one token a character at most: never too little
            paid = worst                                  # unless the call proves otherwise
            try:
                if wait > 0:
                    sleep(wait)
                    if now() >= STOP_AT:
                        paid = 0.0
                        ledger.stop("Meta's cheap price ends at 21:30 India time; no call after 21:25")
                result = real(messages, **kwargs)
                known = cost(model, result.usage)
                paid = worst if known is None else known
                answered = model
                served = (result.usage or {}).get("served_model")
                if served and "contributor" not in served:
                    ledger.stop(f"Meta served {served}, not {model}: it may cost more")
                if (result.text or "").strip() or result.usage or empty == EMPTY_TRIES:
                    return result
                empty += 1                                # "completed" with no text and no tokens: nothing was answered
                pause = 5 * empty
                print(f"WARNING: {model} sent an empty reply without tokens (try {empty}); asking again",
                      file=sys.stderr, flush=True)
            except CloudCompletionError as exc:
                known = cost(model, (exc.receipt or {}).get("usage"))
                paid = worst if known is None else known
                raise
            except ProviderAccessError as exc:
                paid = 0.0                                # refused before any token
                if exc.status_code == 403 and any(w in str(exc).lower() for w in ("moderation", "flagged")):
                    raise RuntimeError(f"prompt refused by moderation: {str(exc)[:200]}") from exc      # this prompt only
                fast = _too_fast(exc)
                if fast:
                    refused += 1
                    ledger.slower(model, fast[1])
                    pause = max(fast[0], WAITS[min(refused, len(WAITS)) - 1]) * (1 + random.random() / 4)
                    print(f"WARNING: {route() or 'meta'} {exc.status_code} too fast on {model} (try {refused}); waiting "
                          f"{pause:.0f} s: {str(exc)[-300:]}", file=sys.stderr, flush=True)
                elif exc.status_code == 402:
                    ledger.stop("the credit is used up. Add credit and run the same command: it carries on from here"
                                f" ({str(exc)[:300]})")
                else:
                    ledger.stop(f"{route() or 'meta'} refused the key or the payment ({exc.status_code}): {str(exc)[:200]}")
            except openai.NotFoundError as exc:
                paid = 0.0
                ledger.stop(f"{route() or 'meta'} has no {model} for this account at this price: {str(exc)[:200]}")
            except openai.APIStatusError:
                paid = 0.0                                # an error reply carries no tokens
                raise
            finally:
                ledger.settle(rid, paid, faster=answered)
            sleep(pause)
    return generate


def profile(role):
    from experiments.lme.cloud_provider import ProviderProfile
    name = route() or "meta"
    url, key_name = ROUTES[name]
    return ProviderProfile(name=f"{name}-{role}", endpoint="responses", model=MODELS[role], base_url=url, api_key_env=key_name)


class _ThroughOpenRouter:
    """The same request under OpenRouter's name for the model, served by Meta only and never above today's price.
    The saved rows keep the model's own name, so they join the answers Meta's model already gave."""

    def __init__(self, client):
        self._client, self.responses = client, self

    def create(self, **request):
        model = request["model"]
        limits = dict(prompt=PRICES[model][0], completion=PRICES[model][1])
        pinned = dict(provider=dict(only=["meta"], allow_fallbacks=False, max_price=limits))
        return self._client.responses.create(**{**request, "model": f"meta/{model}", "extra_body": pinned})


def generator(role):
    from openai import OpenAI
    from experiments.lme.cloud_provider import TextGenerator
    prof = profile(role)
    client = OpenAI(base_url=prof.base_url, api_key=key(), timeout=prof.timeout_seconds, max_retries=0)
    gen = TextGenerator(prof, client=_ThroughOpenRouter(client) if route() == "openrouter" else client)
    gen.generate = guarded(gen.generate, prof.model)
    return gen


def status_line():
    d, cap = Ledger().read(), cap_usd() * INR_PER_USD
    line = (f"Muse: Rs {d['spent_usd'] * INR_PER_USD:,.0f} spent of {cap:,.0f}"
            f" (Rs {d['held_usd'] * INR_PER_USD:,.0f} held for calls in flight), {d['calls']:,} calls")
    if d["rpm"]:
        line += "; pace now " + ", ".join(f"{m.split('-')[2]}: {r:.0f}/min" for m, r in sorted(d["rpm"].items()))
    return line + (f"\nSTOPPED: {d['stopped']}" if d["stopped"] else "")


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "status"
    if what == "check":
        Ledger()._edit(lambda d: d.update(stopped=None, rpm={}, most={}, next={}))       # a new start, after whatever stopped the last one
        for role, model in MODELS.items():
            out = generator(role).generate([{"role": "user", "content": "Reply with the word ok."}], temperature=0,
                                           max_output_tokens=2000)
            print(f"{model}: answered {out.text[:20]!r}, served as {(out.usage or {}).get('served_model')}")
    elif what != "status":
        raise SystemExit("status | check")
    print(status_line())


if __name__ == "__main__":
    main()
