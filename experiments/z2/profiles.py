"""Z2 cloud model roles (spec Z2_EVALUATION D6), all on OpenCode Go.

Profiles are defined here rather than in `experiments/lme/cloud_provider.py`,
whose bytes are fingerprinted by frozen tuning and judging bundles (TRAPS 131).
The free Zen variants are refused to API clients (D6b, 2026-10-17), so none
appear here. Every call records the profile's public metadata.
"""

import json
import os
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.lme.cloud_provider import PROFILES, ProviderProfile
from experiments.z2 import meta_route, openrouter_route


def _go(name, model):
    return ProviderProfile(name=name, endpoint="chat_completions", model=model,
                           base_url_env="PROBE_API_BASE_URL", api_key_env="PROBE_API_KEY")


Z2_PROFILES = {
    "deepseek": PROFILES["opencode-deepseek-v41-flash"],
    "mimo": _go("opencode-mimo26-flash", "mimo-v2.6-flash"),
    "longcat": PROFILES["opencode-longcat20"],
    "luna": PROFILES["opencode-luna6"],
    "muse": PROFILES["opencode-muse13"],
    # Z2's answerer from 2026-10-27 (spec D6d): Muse 1.2 on the Responses API, like 1.3.
    "muse12": ProviderProfile(name="opencode-muse12", endpoint="responses", model="muse-spark-1.2-contributor",
                              base_url_env="PROBE_API_BASE_URL", api_key_env="PROBE_API_KEY"),
    # A cheap non-Meta cloud candidate for FINAL's cross-family judge — not chosen: the judge is
    # picked at the time, local or cloud (Z3 D13, revised 2026-10-27), and qualified first (D6a).
    "glm": _go("opencode-glm53-flash", "glm-5.3-flash"),
    # FINAL's cross-family judge (pre-registration revision 20): Claude Haiku 5.5 on OpenCode Go's
    # chat completions. It rejects a temperature (models.dev; a call without one answered on
    # 2026-11-30), so none is sent; its thinking stays at the provider's default.
    "gpt4omini": PROFILES["openai-gpt-4o-mini"],       # revision 23's third run (OpenAI key, not the Go pool)
    "gpt4omini-lme": PROFILES["openai-gpt-4o-mini"],   # LongMemEval's reader settings (answers.py cap 800)
    "gpt4omini-json": PROFILES["openai-gpt-4o-mini"],  # Mem0's LoCoMo J judge: JSON mode (llm_judge.py)
    "gpt4o-judge": PROFILES["openai-gpt-4o-2024-08-06"],  # LongMemEval's official judge
    "gpt41mini": PROFILES["openai-gpt-4.1-mini-2025-04-14"],       # revision 27: LoCoMo answers
    "gpt41mini-json": PROFILES["openai-gpt-4.1-mini-2025-04-14"],  # revision 27: Mem0's J, judged by GPT-4.1-mini
    # Revision 42's candidates for grading the second answering model: the newer small models of the free allowance's
    # 2.5M group (OpenAI's help page, read 2026-12-16). Responses API, thinking at the provider's default, no temperature.
    **{role: ProviderProfile(name=f"openai-{model}", endpoint="responses", model=model, base_url="https://api.openai.com/v1",
                             api_key_env="OPENAI_API_KEY", timeout_seconds=180.0, supports_temperature=False)
       for role, model in (("gpt54mini", "gpt-5.4-mini-2026-03-17"), ("gpt56luna", "gpt-5.6-luna"), ("gpt56terra", "gpt-5.6-terra"))},
    "haiku": ProviderProfile(name="opencode-haiku55", endpoint="chat_completions", model="claude-haiku-5-5",
                             base_url_env="PROBE_API_BASE_URL", api_key_env="PROBE_API_KEY",
                             supports_temperature=False),
}

# FINAL's synthetic conversations on the cloud (maintainer, 2026-10-28): the two writer models
# only, writing plain chat text — thinking off, no JSON mode (the writers' JSON mode would turn
# a chat message into an object). The user side is whichever writes more like a person
# (experiments/synth/speaker_trial.py); the assistant side is the other.
SPEAKERS = {
    "deepseek_chat": PROFILES["opencode-deepseek-v41-flash"],
    "mimo_chat": _go("opencode-mimo26-flash", "mimo-v2.6-flash"),
}
Z2_PROFILES.update(SPEAKERS)
SPEAKER_EXTRA_BODY = {"reasoning_effort": "none"}

# D6: the two ledger/question writer families; each verifies the other. Muse 1.3
# breaks ties (maintainer, 2026-10-18: on 34 reviewed dev disputes Muse matched the
# maintainer's keep/drop 29/34 and erred strict; LongCat 28/34, erred lenient).
# Writers never answer or judge.
WRITERS = ("deepseek", "mimo")
TIE_BREAK = "muse"


# Writers run with thinking off. With it left to the model, DeepSeek V4.1 Flash
# once spent a whole 16,000-token reply thinking and returned no text (dev window
# 1, 2026-10-17); a run before it on the same window had not thought at all.
# `reasoning_effort: "none"` turns it off on both writer families (measured).
# JSON mode (2026-10-18): MiMo closed long replies with a missing or extra brace —
# 14 unparseable replies on history B, 4 windows lost after the retry; replies are
# never repaired, so the provider is asked for valid JSON instead (both accept it).
WRITER_EXTRA_BODY = {"reasoning_effort": "none", "response_format": {"type": "json_object"}}


class _Injecting:
    """Adds fixed request fields to every chat completion (TextGenerator has no
    hook for them, and its module is fingerprinted, so it is not edited)."""

    def __init__(self, client, extra_body):
        self._client, self._extra = client, extra_body
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        kwargs["extra_body"] = {**self._extra, **(kwargs.get("extra_body") or {})}
        return self._client.chat.completions.create(**kwargs)


def profile(role):
    """A named cloud role, or "local:<ollama model>" — a model on this machine's Ollama (e.g. a
    FINAL judge run as the last, local pass)."""
    if role.startswith("local:"):
        model = role.split(":", 1)[1]
        return ProviderProfile(name=f"ollama-{model}", endpoint="chat_completions", model=model,
                               base_url=os.environ.get("OLLAMA_OPENAI_BASE", "http://localhost:11434/v1"))
    if role in meta_route.MODELS and meta_route.on():      # ICE_MUSE_ROUTE=meta: the same model, from Meta directly
        return meta_route.profile(role)
    if role in openrouter_route.MODELS:                    # the deferred runs' cheap candidates (DEFERRED_RUNS.md), capped
        return openrouter_route.profile(role)
    return Z2_PROFILES[role]


def _thinking_off(role):
    """Writers, and any chat-completions tie-breaker, run with thinking off. Muse
    is served on the Responses API, which this wrapper does not cover; it runs
    with the provider's default reasoning, recorded in its metadata as such."""
    return (role in WRITERS or role == TIE_BREAK) and profile(role).endpoint == "chat_completions"


# Transient provider failures are retried, never quota or auth (ProviderAccessError
# stops the run for operator action). One MiMo call returned HTTP 500 at dev window
# 5 of 5 (2026-10-18) and, with no retry, stopped the whole run.
RETRY_WAITS = (10, 30, 60)


def transient(exc) -> bool:
    import openai
    from experiments.lme.cloud_provider import CloudCompletionError
    if isinstance(exc, (openai.APIConnectionError, openai.APITimeoutError)):
        return True
    # the gateway's own dropped upstream connection, reported as a 400 (ICE2's question chain,
    # 2026-11-05: "Connection prematurely closed BEFORE response ... [400] Request failed") — not a
    # refusal of the request; a 400 that names a cause ("requires Global regions") stays fatal
    if isinstance(exc, openai.BadRequestError) and re.search(r"prematurely closed|Upstream request failed: \[\d+\] Request failed", str(exc)):
        return True
    # A generation the provider aborted mid-way (status "abort", 2026-10-19 on B's
    # change detection) is transient; a length cut is not (it would cut again).
    if isinstance(exc, CloudCompletionError) and "abort" in str(exc):
        return True
    # "the cell is at capacity; retry shortly" — a 429 that is the provider's load, not a limit of
    # the plan (FINAL private chain, 2026-10-28: it stopped A's ledger)
    from experiments.lme.cloud_provider import ProviderAccessError
    if isinstance(exc, ProviderAccessError) and re.search(r"(?i)at capacity|retry shortly|admission_refused", str(exc)):
        return True
    return isinstance(exc, openai.APIStatusError) and getattr(exc, "status_code", 0) >= 500


QUOTA_WAIT = 600
QUOTA_WAIT_MAX = 6 * 3600     # the longest wait of a key refused again and again
KEY_PAUSE = 30                # a key answered 429 rests 30 s, then 60, 90, 120 ... until a call succeeds (2026-12-15: most
                              # are Muse's brief rate limits, and each cost its key 10 min; a spent plan still backs off)


def retrying(generate, role, *, waits=RETRY_WAITS, sleep=None):
    """Transient failures retried a few times; a plan's usage limit waited out, every time it is hit
    (Z3 2026-11-04: a limit raised through the private chain, and the detail pass recorded every
    remaining turn as failed and went on — an answer key with gaps). Authentication is not waited."""
    import sys
    import time
    from experiments.lme.cloud_provider import ProviderAccessError
    sleep = sleep or time.sleep

    def call(*args, **kwargs):
        attempt = 0
        while True:
            try:
                return generate(*args, **kwargs)
            except Exception as exc:                          # noqa: BLE001
                if isinstance(exc, ProviderAccessError) and exc.kind != "authentication" and not transient(exc):
                    print(f"WARNING: {role} usage limit ({exc.status_code}); waiting {QUOTA_WAIT} s, then retrying "
                          f"— nothing is skipped", file=sys.stderr, flush=True)
                    sleep(QUOTA_WAIT)
                    continue
                wait = waits[attempt] if attempt < len(waits) else None
                attempt += 1
                if wait is None or not transient(exc):
                    raise
                print(f"WARNING: {role} call attempt {attempt} failed "
                      f"({type(exc).__name__} {getattr(exc, 'status_code', '')}); retrying in {wait}s",
                      file=sys.stderr, flush=True)
                sleep(wait)
    return call


# ── Cloud keys (2026-11-21) ──────────────────────────────────────────────────────────────────
# Every cloud key lives in .env, one per line below; a blank or commented line is no key. Each key
# gets its own PER_KEY call slots, so two keys carry twice the calls in flight, side by side. A key
# its provider refuses (usage limit, or rejected) has its slots closed for a while (KEY_PAUSE; rejected: QUOTA_WAIT) and the calls go
# through the other key; with every key closed the call waits, warning each time. .env is re-read
# whenever it is saved, so a replaced key is used by the next call, without a restart. A key never
# enters a call's identity (ProviderProfile.metadata cannot hold one), so no saved call changes.
KEY_LINES = ("PROBE_API_KEY", "PROBE_API_KEY_2")
PER_KEY = 32


def per_key():
    """Calls in flight per key: ICE_JUDGE_WORKERS (1-32) on a lane's command, else PER_KEY."""
    raw = os.environ.get("ICE_JUDGE_WORKERS", "").strip()
    if not raw:
        return PER_KEY
    n = int(raw)
    if not 1 <= n <= 32:
        raise ValueError(f"ICE_JUDGE_WORKERS={raw}: one of 1-32")
    return n


def active_key_lines():
    """KEY_LINES, or only those named in ICE_KEY_LINES (comma-separated, e.g. PROBE_API_KEY_2) — a lane can
    run on one key while another is spent (maintainer 2026-12-02)."""
    raw = os.environ.get("ICE_KEY_LINES", "").strip()
    if not raw:
        return KEY_LINES
    picked = tuple(x.strip() for x in raw.split(",") if x.strip())
    unknown = [x for x in picked if x not in KEY_LINES]
    if unknown or not picked:
        raise ValueError(f"ICE_KEY_LINES={raw}: each one of {', '.join(KEY_LINES)}")
    return picked


def _key_lines(path):
    """{line name: key} for the uncommented, non-blank active key lines in the .env file at `path`."""
    lines = active_key_lines()
    keys = {}
    if path.is_file():
        for raw in path.read_text().splitlines():
            name, sep, value = raw.strip().partition("=")
            value = value.strip().strip('"').strip("'")
            if sep and name.strip() in lines and value:
                keys[name.strip()] = value
    return keys


def cloud_key_count(path=None):
    """How many cloud keys .env holds now (at least 1: a run with none fails on its first call)."""
    from experiments.lme.cloud_provider import MAIN_ENV
    if path is None and meta_route.on():
        return 1                                  # Meta's limits are per account, not per key
    return max(1, len(_key_lines(path or MAIN_ENV)))


class KeyPool:
    """The cloud keys from .env and their call slots, shared by every generator in the process."""

    def __init__(self, path, *, per_key=PER_KEY, clock=None, say=None):
        import threading
        import time
        self.path, self.per_key = Path(path), per_key
        self.clock, self.say = clock or time.monotonic, say or (lambda m: print(m, file=sys.stderr, flush=True))
        self.cond = threading.Condition()
        self.keys, self.stamp = {}, None
        self.busy, self.closed = {}, {}       # line -> calls in flight; line -> (reopens at, key it closed)
        # line -> refusals since its last success. A key out of its weekly or monthly allowance answers
        # every call 429 — and the error does not say which limit — so each refusal in a row lengthens its
        # wait (429: KEY_PAUSE more each time; rejected: doubled), and a reopened key gets ONE call until one succeeds, never a
        # burst of per_key calls that all bounce (maintainer, 2026-12-01: stop trying a finished key).
        self.strikes, self.probing = {}, set()

    def _reload(self):
        try:
            stat = self.path.stat()
            stamp = (stat.st_mtime_ns, stat.st_size)
        except FileNotFoundError:
            stamp = None
        if stamp == self.stamp:
            return
        self.stamp, keys = stamp, _key_lines(self.path)
        for line, key in keys.items():
            if self.keys.get(line) not in (None, key):
                self.say(f"cloud key {line} changed in .env; its calls now use the new key")
                self.strikes.pop(line, None)
                self.probing.discard(line)
        self.keys = keys                     # a replaced key opens at once (acquire drops its closure)
        self.cond.notify_all()

    def acquire(self):
        """A key line with a free slot, waiting while none is open; returns (line, key)."""
        with self.cond:
            warned = None
            while True:
                self._reload()
                now = self.clock()
                for line, (until, key) in list(self.closed.items()):
                    if now >= until or self.keys.get(line) != key:
                        del self.closed[line]
                        if self.keys.get(line) == key:
                            self.probing.add(line)       # reopened on time: one call first
                open_lines = [line for line in self.keys if line not in self.closed]
                free = [line for line in open_lines
                        if self.busy.get(line, 0) < (1 if line in self.probing else self.per_key)]
                if free:
                    line = min(free, key=lambda n: self.busy.get(n, 0))
                    self.busy[line] = self.busy.get(line, 0) + 1
                    return line, self.keys[line]
                if not open_lines and warned != self.stamp:
                    warned = self.stamp
                    lines = ", ".join(KEY_LINES)
                    self.say(f"WARNING: no usable cloud key in .env ({lines} all blank, at a usage limit or "
                             f"rejected); calls wait — each key is retried after its pause and whenever .env is saved")
                reopen = min((u for u, _ in self.closed.values()), default=now + 5)
                self.cond.wait(timeout=max(0.05, min(5.0, reopen - now)))

    def release(self, line):
        with self.cond:
            self.busy[line] = max(0, self.busy.get(line, 0) - 1)
            self.cond.notify_all()

    def ok(self, line):
        """A call on *line* succeeded: its refusals are forgotten and it takes its full slots again."""
        with self.cond:
            if self.strikes.pop(line, None) is not None or line in self.probing:
                self.probing.discard(line)
                self.cond.notify_all()

    def close(self, line, key, reason, seconds=None, rejected=False):
        with self.cond:
            if line in self.closed and self.closed[line][1] == key:
                return                               # calls already in flight bouncing: one strike, not 32
            self.strikes[line] = self.strikes.get(line, 0) + 1
            if seconds is None:
                n = self.strikes[line]
                seconds = min(QUOTA_WAIT * 2 ** (n - 1) if rejected else KEY_PAUSE * n, QUOTA_WAIT_MAX)
            self.probing.discard(line)
            self.closed[line] = (self.clock() + seconds, key)
            others = [n for n in self.keys if n not in self.closed]
            self.say(f"WARNING: cloud key {line} {reason}; its calls are closed for {seconds} s"
                     + (f" — continuing on {', '.join(others)}" if others else " — no other key open; waiting"))
            self.cond.notify_all()


_POOL = None


def key_pool():
    global _POOL
    if _POOL is None:
        from experiments.lme.cloud_provider import MAIN_ENV
        _POOL = KeyPool(MAIN_ENV, per_key=per_key())
    return _POOL


class _Pooled:
    """One role's generator over every key in the pool: each call takes a slot on an open key; a
    usage limit or a rejected key closes that key and the same call goes again on another."""

    def __init__(self, role, pool, build):
        import threading
        self.role, self.pool, self.build = role, pool, build
        self.lock, self.by_key = threading.Lock(), {}
        self.profile = profile(role)

    def _for(self, key):
        with self.lock:
            if key not in self.by_key:
                self.by_key[key] = self.build(key)
            return self.by_key[key]

    def generate(self, *args, **kwargs):
        from experiments.lme.cloud_provider import ProviderAccessError
        while True:
            line, key = self.pool.acquire()
            try:
                out = self._for(key).generate(*args, **kwargs)
                self.pool.ok(line)
                return out
            except ProviderAccessError as exc:
                if transient(exc):
                    raise                       # the provider's load, retried by `retrying`
                what = "was rejected" if exc.kind == "authentication" else "hit a usage limit"
                self.pool.close(line, key, f"{what} ({exc.status_code}) on {self.role}",
                                rejected=exc.kind == "authentication")
            finally:
                self.pool.release(line)


def _text_generator(role, key=None):
    from experiments.lme.cloud_provider import TextGenerator
    prof = profile(role)
    client = None
    if key is not None:
        from openai import OpenAI
        client = OpenAI(base_url=prof.resolved_base_url(), api_key=key,
                        timeout=prof.timeout_seconds, max_retries=prof.max_retries)
    gen = TextGenerator(prof, client=client)
    if role in ("gpt4omini-json", "gpt41mini-json"):  # Mem0's llm_judge.py: response_format json_object
        from openai import OpenAI as _OpenAI
        gen.client = _Injecting(gen.client or _OpenAI(base_url=prof.resolved_base_url(), api_key=prof.resolved_api_key(),
                                                      timeout=prof.timeout_seconds, max_retries=prof.max_retries),
                                {"response_format": {"type": "json_object"}})
    if _thinking_off(role):
        gen.client = _Injecting(gen.client, WRITER_EXTRA_BODY)
    elif role in SPEAKERS:
        gen.client = _Injecting(gen.client, SPEAKER_EXTRA_BODY)
    return gen


# OpenAI's free daily allowance for traffic shared with OpenAI (maintainer's public-benchmark project,
# 2026-12-02): 250K tokens/day for the large group (gpt-4o …), 2.5M for the mini group (gpt-4o-mini,
# gpt-4.1-mini …), reset 00:00 UTC; a request that would cross the day's quota is billed IN FULL, at the
# normal rate. The guard counts tokens per UTC day in a ledger shared by all processes and keeps every call
# inside FREE_SHARE of the quota; past it a call is PAID, allowed only while the run's total paid estimate
# stays within ICE_OPENAI_PAID_USD (default 0: never pay) — otherwise it raises a usage-limit error, which
# `retrying` waits out (QUOTA_WAIT) until the day resets, or, with ICE_OPENAI_STOP_AT_CAP=1, ends the process:
# saved calls stay, the run stops, and only a rerun continues it. Paid spend is a running total, never reset.
FREE_QUOTA = {"large": 250_000, "mini": 2_500_000}
# 0.92, was 0.98 (2026-12-22): calls in flight were not counted until they returned, nor was a call that failed on the
# server, so 16 at once ended the day at 2,472,293 by this ledger and past the quota by OpenAI's ($0.25 billed). Now a
# call holds its estimate while it runs, a failed one is counted at its estimate, and the margin covers other processes.
FREE_SHARE = 0.92
HOLD_OUTPUT = 2_000            # held for a running call's reply: the longest of 1,204 verdicts was 1,837, the limit is 16,000
_IN_FLIGHT = {"large": 0, "mini": 0, "usd": 0.0}
_FLIGHT_LOCK = threading.Lock()
FREE_LEDGER = ROOT / "logs" / "openai-free-ledger.json"
# USD per 1M tokens (input, output), OpenAI's price page as the maintainer showed it 2026-12-02. A model not
# listed is never paid for.
# gpt-5.6-terra: input at the cache-write price, which its calls are billed at (price page and the bill of 2026-12-22).
PRICES = {"gpt-5.6-terra": (2.50, 12.00), "gpt-4.1-mini-2025-04-14": (0.40, 1.60), "gpt-4o-mini": (0.15, 0.60), "gpt-4o-2024-08-06": (2.50, 10.00)}


def free_share():
    """FREE_SHARE, or ICE_OPENAI_FREE_SHARE (0-1) for a run that pays past the line and so wants the free part used up first."""
    return min(1.0, max(0.0, float(os.environ.get("ICE_OPENAI_FREE_SHARE") or FREE_SHARE)))


def free_group(model):
    return "mini" if "mini" in model or "nano" in model or model in ("gpt-5.6-luna", "gpt-5.6-terra") else "large"


def paid_budget():
    try:
        return max(0.0, float(os.environ.get("ICE_OPENAI_PAID_USD", "0")))
    except ValueError:
        return 0.0


def _free_guard(gen, role):
    import datetime as _dt
    import fcntl
    from experiments.lme.cloud_provider import ProviderAccessError
    prof = profile(role)
    group = free_group(prof.model)
    price = PRICES.get(prof.model)
    real = gen.generate

    def ledger(tokens=None, paid=None):
        FREE_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with open(FREE_LEDGER, "a+") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            fh.seek(0)
            raw = fh.read()
            data = json.loads(raw) if raw.strip() else {}
            day = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
            used, spent = data.get(day, {}).get(group, 0), data.get("paid_usd", 0.0)
            if tokens is not None:
                data.setdefault(day, {})[group] = used + tokens
                if paid is not None:
                    data["paid_usd"] = round(spent + paid, 6)
                fh.seek(0)
                fh.truncate()
                fh.write(json.dumps(data, indent=1))
            return used, spent

    def generate(messages, **kwargs):
        prompt_est = sum(len(m.get("content") or "") for m in messages) // 3
        out_max = int(kwargs.get("max_output_tokens") or 0)
        out_hold = min(out_max, HOLD_OUTPUT)
        hold = prompt_est + out_hold
        with _FLIGHT_LOCK:
            used, spent = ledger()
            paid = used + _IN_FLIGHT[group] + hold > FREE_QUOTA[group] * free_share()
            usd = (prompt_est * price[0] + out_hold * price[1]) / 1e6 if paid and price else 0.0
            spent += _IN_FLIGHT["usd"]
            _IN_FLIGHT[group] += hold
            _IN_FLIGHT["usd"] += usd
        try:
            return _counted(messages, kwargs, prompt_est, out_hold, spent, paid)
        finally:
            with _FLIGHT_LOCK:
                _IN_FLIGHT[group] -= hold
                _IN_FLIGHT["usd"] -= usd

    def _counted(messages, kwargs, prompt_est, out_max, spent, paid):
        if paid and (price is None or spent + (prompt_est * price[0] + out_max * price[1]) / 1e6 > paid_budget()):
            why = (f"free daily {group} allowance used and paid budget ${paid_budget():.2f} "
                   f"(${spent:.4f} spent) would be exceeded")
            if os.environ.get("ICE_OPENAI_STOP_AT_CAP") == "1":     # the maintainer restarts it; nothing resumes alone
                raise SystemExit(f"{why}; stopping (ICE_OPENAI_STOP_AT_CAP) — rerun the same command after 00:00 UTC")
            raise ProviderAccessError(prof.name, "usage", None, f"{why}; pausing until 00:00 UTC")
        try:
            result = real(messages, **kwargs)
        except Exception as error:
            if getattr(error, "status_code", None) not in (400, 401, 403, 404, 429):    # refused calls use no tokens
                ledger(prompt_est, prompt_est * price[0] / 1e6 if paid else None)
            raise
        usage = result.usage if isinstance(result.usage, dict) else {}
        # chat completions and the Responses API name the same counts differently; a call counted as 0 would lift the cap
        n_in = usage.get("prompt_tokens") or usage.get("input_tokens") or 0
        n_out = usage.get("completion_tokens") or usage.get("output_tokens") or 0
        if not n_in:
            raise RuntimeError(f"{prof.name}: the reply carries no token count; stopping before the free allowance is passed unseen")
        ledger(n_in + n_out, (n_in * price[0] + n_out * price[1]) / 1e6 if paid else None)
        return result
    gen.generate = generate
    return gen


def generator(role):
    from experiments.lme.cloud_provider import load_selected_env
    load_selected_env()
    if role in meta_route.MODELS and meta_route.on():
        gen = meta_route.generator(role)
    elif role in openrouter_route.MODELS:
        gen = openrouter_route.generator(role)
    elif profile(role).api_key_env == "PROBE_API_KEY":
        gen = _Pooled(role, key_pool(), lambda key: _text_generator(role, key))
    else:
        gen = _text_generator(role)     # a local model: no key, no pool
        if profile(role).api_key_env == "OPENAI_API_KEY":
            gen = _free_guard(gen, role)
    gen.generate = retrying(gen.generate, role)
    return gen


def metadata(role):
    """Public identity of a role's calls, including any fixed request fields."""
    meta = dict(profile(role).metadata())
    if role in openrouter_route.MODELS:
        meta["extra_body"] = openrouter_route.extra_body(role)
    elif _thinking_off(role):
        meta["extra_body"] = WRITER_EXTRA_BODY
    elif role in SPEAKERS:
        meta["extra_body"] = SPEAKER_EXTRA_BODY
    return meta
