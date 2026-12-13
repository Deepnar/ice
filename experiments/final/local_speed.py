#!/usr/bin/env python3
"""Timetable row 8b(a) / PAPERS_PENDING P20: which local server answers P20's ~7,000 questions — the 20-question
speed test. The same 20 saved FINAL prompts (ICE `full_default` and vector `bare_vector`, the two conditions P20
answers) go through each backend with D6c's settings: Qwen3.8 27B, thinking on, temperature 0, seed 0, a 49,152-token
window, and an output cap of whatever the window leaves after the prompt (16,000 down to 8,000).

Backends
  ollama       `qwen3.8:27b` (Q4_K_M) through experiments/z2/answers.LocalAnswerer, unchanged — FINAL's own path
  sglang       `RedHatAI/Qwen3.8-27B-INT4` on SGLang 1.0.0 (~/Programs/sglang-judge), one request at a time
  sglang-mtp   the same build with its MTP layer as a speculative draft (SGLang NEXTN). DOES NOT FIT 24 GB: the draft
               builds its own unquantized vocabulary layer (2.37 GB) beside the 17.65 GB of weights, leaving no room
               for the window (out of memory at start, 13 Dec) — kept for a larger GPU, not in the runner
  vllm         the same INT4 build on vLLM 0.22.0 (the repo's own .venv) — P20's decided candidate (PAPERS_PENDING).
               Fits the window with a 16-bit KV cache (50,556 tokens at 0.92), so no fp8 as SGLang needs (13 Dec)
  ollama-coder `qwen3-coder:30b-a3b-q4_K_M` (MoE, 3B active) through the same LocalAnswerer, a different model on
               FINAL's settings. It has NO thinking mode (Ollama refuses think=true: "does not support thinking"), so
               `think` is left unset — the model's default (maintainer, 13 Dec). Window 40,960 from the measured
               prompt sizes (CODER_CTX), which fits the GPU whole; every row records Ollama's CPU/GPU split
  ollama-inkling `inkling-2-mini:26b-a5b` (Thinking Machines, 26B MoE, 5.4B active, looped layers, IQ4_NL, built-in
               draft model), thinking on — identical to its default level "high" (unset/true/"high" gave the same
               output, 13 Dec). FINAL's 49,152 window, measured: the largest of the 20 is 35,982 of its tokens and fits
               100% GPU at 23.15 of 24.0 GB; 65,536 ran out of memory (Ollama cannot size the draft model). Ollama >= 0.40.18
  ollama-inkling-nothink  the same with thinking OFF (think=false), everything else identical (maintainer, 13 Dec)
  ollama-0.40-nothink  qwen3.8:27b with thinking OFF (think=false); otherwise FINAL's settings (maintainer, 13 Dec).
               A DEPARTURE from FINAL's answerer, which thinks — measured here, not adopted
  ollama-qwen36  `hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ4_XS` (Qwen3.6 35B MoE, 3B active, 17.73 GB — the
               Ollama library's Q4_K_M is 22 GB and cannot hold the window on 24 GB), thinking on, FINAL's settings
  ollama-qwen36-4lane  the same, four questions at a time (Ollama already holds 4 slots, OLLAMA_NUM_PARALLEL=4):
               measures whether parallel lanes raise throughput. Per-answer seconds overlap, so compare `elapsed_s`
               (first start to last finish) — every row records started_at/finished_at (maintainer, 13 Dec)
  ollama-qwen36-nothink / ollama-qwen36-4lane-nothink  the same two with thinking OFF (maintainer, 13 Dec)
  ollama-qwen36-2lane-nothink  thinking off, two at once — the lane count between (maintainer, 13 Dec)
  ollama-0.40  `qwen3.8:27b` again, unchanged settings, on Ollama 0.40.22 + NVIDIA 620.85.02 (13 Dec update) — the
               `ollama` row ran on Ollama 0.32.13 + 620.73.04, so a new model is compared on the same stack

Each backend writes logs/final-run-main/local-speed/<backend>.jsonl, one row per prompt (wall seconds, prompt and
output tokens, thinking length, how it ended), and resumes from it. The answers are kept so their quality can be
graded later; this test measures speed and whether answers finish, not quality. The GPU must be free: refused while a
Z4 run is alive; Ollama's models are unloaded before an SGLang backend starts, and its server is stopped at the end.

    uv run --no-sync python experiments/final/local_speed.py --backend ollama     # via run_final.py local-speed-*
"""
import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

OUT_DIR = ROOT / "logs" / "final-run-main" / "local-speed"
UNITS = ROOT / "logs" / "final-run-main"
CONDITIONS = ("full_default", "bare_vector")
HISTORIES = ("S1", "S3", "S5", "S7", "S9", "A", "B", "LAP", "ICE2", "SW")   # synthetic and private, mixed
N = 20
BACKENDS = ("ollama", "sglang", "sglang-mtp", "vllm", "ollama-coder", "ollama-inkling", "ollama-0.40", "ollama-inkling-nothink", "ollama-0.40-nothink",
            "ollama-qwen36", "ollama-qwen36-4lane", "ollama-qwen36-nothink", "ollama-qwen36-4lane-nothink",
            "ollama-qwen36-2lane-nothink")
CODER = "qwen3-coder:30b-a3b-q4_K_M"
# The coder's window from MEASURED token counts, not 49,152: the 20 prompts' largest is 35,837 tokens in its own
# (Qwen3) tokenizer, and with no thinking its answers are short — 40,960 leaves ~3,300 for the largest answer and
# fits the GPU whole (100% GPU, 22.6 GB; at 49,152 Ollama spilled 3% onto the CPU), 13 Dec.
CODER_CTX, CODER_MIN_OUTPUT = 40_960, 2_048
INKLING = "inkling-2-mini:26b-a5b"
QWEN36 = "hf.co/unsloth/Qwen3.6-35B-A3B-GGUF:UD-IQ4_XS"
# backend → LocalAnswerer arguments (model, think, window, output floor); absent keys keep FINAL's defaults
OLLAMA_RUNS = {
    "ollama": {},
    "ollama-0.40": {},
    "ollama-coder": dict(model=CODER, think=None, num_ctx=CODER_CTX, min_output=CODER_MIN_OUTPUT),
    "ollama-inkling": dict(model=INKLING, think=True),
    "ollama-inkling-nothink": dict(model=INKLING, think=False),
    "ollama-0.40-nothink": dict(think=False),
    "ollama-qwen36": dict(model=QWEN36, think=True),
    "ollama-qwen36-4lane": dict(model=QWEN36, think=True),
    "ollama-qwen36-nothink": dict(model=QWEN36, think=False),
    "ollama-qwen36-4lane-nothink": dict(model=QWEN36, think=False),
    "ollama-qwen36-2lane-nothink": dict(model=QWEN36, think=False),
}
LANES = {"ollama-qwen36-4lane": 4, "ollama-qwen36-4lane-nothink": 4, "ollama-qwen36-2lane-nothink": 2}      # questions in flight at once; absent = 1
INT4 = "RedHatAI/Qwen3.8-27B-INT4"
JUDGE_PY = Path(os.environ.get("SGLANG_PY", Path.home() / "Programs/sglang-judge/bin/python"))
PORT = 8006
NUM_CTX = 49_152
MAX_OUTPUT = 16_000
SERVER = [str(JUDGE_PY), "-m", "sglang.launch_server", "--model-path", INT4, "--port", str(PORT),
          "--host", "127.0.0.1", "--context-length", str(NUM_CTX), "--mem-fraction-static", "0.88",
          "--max-running-requests", "1", "--reasoning-parser", "qwen3",
          # 24 GB: the INT4 weights take 17.65 GB. At 0.88 with a 16-bit KV cache the pool held 44,697 tokens
          # (< the window) and the first request ran out of memory in the prefill CUDA graph (13 Dec): fp8 KV and
          # no prefill graph (decode keeps its graphs); 0.84 starved the linear-attention state cache.
          "--kv-cache-dtype", "fp8_e4m3", "--disable-prefill-cuda-graph",
          # the hybrid model splits memory between linear-attention state and the KV pool; the state's prefix-cache
          # buffers (7 slots, 1.1 GB) left the pool at 44,697 tokens, under the window. One request at a time, no
          # shared prefixes: no state buffering, 3 slots (the minimum no_buffer takes for one request), the rest to the pool.
          "--mamba-radix-cache-strategy", "no_buffer", "--max-mamba-cache-size", "3",
          "--disable-overlap-schedule"]              # no_buffer requires it; nothing to overlap at one request
MTP = ["--speculative-algorithm", "NEXTN", "--speculative-num-steps", "3", "--speculative-eagle-topk", "1",
       "--speculative-num-draft-tokens", "4"]


VLLM_SERVER = [str(ROOT / ".venv/bin/python"), "-m", "vllm.entrypoints.openai.api_server", "--model", INT4,
        "--port", str(PORT), "--host", "127.0.0.1", "--max-model-len", str(NUM_CTX), "--gpu-memory-utilization", "0.92",
        "--max-num-seqs", "1", "--reasoning-parser", "qwen3", "--seed", "0",
        "--limit-mm-per-prompt", json.dumps({"image": 0, "video": 0})]          # text only: no vision memory


def pick_units(n=N, out_dir=None):
    """The fixed prompts, chosen once and cached in <out>/picks.json (private text: logs/ is gitignored), so every
    backend answers exactly the same ones. n prompts, half ICE and half vector, spread from short to long: every unit of the chosen histories that
    fits the window, sorted by prompt size, then n evenly spaced picks (fixed — the same 20 for every backend)."""
    cache = (out_dir or OUT_DIR) / "picks.json"
    if cache.exists():
        return json.loads(cache.read_text())
    from experiments.z2.answers import load_units
    pool = []
    for h in HISTORIES:
        d = UNITS / f"local-read-{h}"
        if not d.exists():
            continue
        for cond, ask, messages, _ in load_units(d, conditions=list(CONDITIONS)):
            size = sum(len(m["content"]) for m in messages)
            if size < NUM_CTX * 3:                    # ~3 chars a token: leaves room for 8,000 output
                key = hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()
                pool.append(dict(history=h, condition=cond, ask=ask, chars=size, sha=key, messages=messages))
    # FINAL's own rule decides what fits: the window must leave 8,000 output tokens after the estimated prompt
    # (prompts under 90,000 characters always do; the larger ones are measured with its tokenizer)
    from experiments.z2.answers import LocalAnswerer
    counter = LocalAnswerer()
    pool = [u for u in pool if u["chars"] < 90_000
            or counter.estimate_tokens(u["messages"]) * 1.05 + 8_000 <= NUM_CTX]
    picks = []
    for cond in CONDITIONS:
        side = sorted((u for u in pool if u["condition"] == cond), key=lambda u: (u["chars"], u["sha"]))
        step = max(1, len(side) // (n // 2))
        picks += side[step // 2::step][: n // 2]
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(picks, ensure_ascii=False))
    return picks


class SGLang:
    name, log_name = "SGLang", "sglang-server.log"

    def command(self):
        return SERVER + (MTP if self.mtp else [])

    def body_extra(self):
        return dict(separate_reasoning=True)

    def __init__(self, mtp=False):
        self.mtp, self.proc = mtp, None
        from experiments.z2.answers import LocalAnswerer
        self.counter = LocalAnswerer()                # its token estimate and window rule, unchanged

    def up(self):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/v1/models", timeout=5) as r:
                return INT4 in r.read().decode()
        except Exception:                             # noqa: BLE001 — not up yet
            return False

    def start(self):
        free_the_gpu()
        log = OUT_DIR / ("sglang-mtp-server.log" if self.mtp else self.log_name)
        print(f"starting {self.name} ({INT4}{' + MTP' if self.mtp else ''}) on :{PORT}; log: {log}", flush=True)
        with log.open("w") as f:
            self.proc = subprocess.Popen(self.command(), stdout=f, stderr=subprocess.STDOUT,
                                         start_new_session=True)
        for _ in range(240):                          # up to 20 min (first start compiles)
            if self.proc.poll() is not None:
                raise SystemExit(f"the {self.name} server exited (code {self.proc.returncode}); last lines:\n"
                                 + "\n".join(log.read_text(errors="replace").splitlines()[-25:]))
            if self.up():
                print("server ready", flush=True)
                return
            time.sleep(5)
        self.stop()
        raise SystemExit(f"the {self.name} server did not answer in 20 min")

    def stop(self):
        if self.proc is not None and self.proc.poll() is None:
            os.killpg(self.proc.pid, signal.SIGTERM)
            try:
                self.proc.wait(60)
            except subprocess.TimeoutExpired:
                os.killpg(self.proc.pid, signal.SIGKILL)
            print("server stopped", flush=True)

    def answer(self, messages):
        estimate = self.counter.estimate_tokens(messages)
        cap = min(MAX_OUTPUT, NUM_CTX - int(estimate * 1.05))
        if cap < 8_000:
            return dict(ended="too_long", prompt_estimate=estimate)
        body = dict(model=INT4, messages=messages, temperature=0, seed=0, max_tokens=cap,
                    chat_template_kwargs=dict(enable_thinking=True), **self.body_extra())
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        t = time.time()
        with urllib.request.urlopen(req, timeout=3600) as r:
            out = json.load(r)
        wall = time.time() - t
        choice, usage = out["choices"][0], out.get("usage") or {}
        msg = choice.get("message") or {}
        return dict(ended=choice.get("finish_reason"), wall_s=round(wall, 2), output_cap=cap,
                    prompt_tokens=usage.get("prompt_tokens"), output_tokens=usage.get("completion_tokens"),
                    thinking_chars=len(msg.get("reasoning_content") or msg.get("reasoning") or ""), answer=(msg.get("content") or "").strip())


class VLLM(SGLang):
    """The same server handling; vLLM's command, and its reasoning parser separates thinking by itself."""
    name, log_name = "vLLM", "vllm-server.log"

    def command(self):
        return VLLM_SERVER

    def body_extra(self):
        return {}


class Ollama:
    def __init__(self, model=None, think=True, **window):
        from experiments.z2.answers import LocalAnswerer
        self.a = LocalAnswerer(**(dict(model=model) if model else {}), think=think, **window)

    def start(self):
        busy = subprocess.run(["pgrep", "-f", "experiments/z4/run_z4.py run"], capture_output=True, text=True)
        if busy.stdout.split():
            raise SystemExit("a Z4 run is still going — this needs the GPU; run it again after.")

    def stop(self):
        self.a.close()

    def answer(self, messages):
        from experiments.z2.answers import Incomplete, TooLong
        t = time.time()
        try:
            r = self.a.generate(messages, temperature=0, max_output_tokens=MAX_OUTPUT)
            ended, text, usage = "stop", r.text, r.usage
        except TooLong as e:
            return dict(ended="too_long", detail=str(e)[:200])
        except Incomplete as e:
            return dict(ended="length", wall_s=round(time.time() - t, 2), detail=str(e)[:300])
        return dict(ended=ended, wall_s=round(time.time() - t, 2), output_cap=usage.get("output_cap"),
                    prompt_tokens=usage.get("prompt_tokens"), output_tokens=usage.get("output_tokens"),
                    thinking_chars=usage.get("thinking_chars"), prefill_s=usage.get("prefill_s"),
                    generate_s=usage.get("generate_s"), answer=text)


COOL_C = 60          # a backend starts only below this GPU temperature (13 Dec: SGLang ran at 500 of 3,090 MHz, 89 C)


def gpu_state():
    """Temperature, SM clock and active throttle reasons now — recorded with every answer, so a slow answer can be
    put down to the backend or to heat (the laptop throttles: MODELS.md, laptop-restore notes)."""
    q = "temperature.gpu,clocks.sm,clocks_throttle_reasons.active,power.draw"
    try:
        out = subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=20).stdout.strip().split(", ")
        return dict(gpu_c=round(float(out[0]), 1), sm_mhz=int(float(out[1])), throttle=out[2], watts=float(out[3]))
    except Exception:                                  # noqa: BLE001 — a reading is a note, never a stop
        return {}


def machine_state():
    """gpu_state() plus the CPU (package temperature, average clock, turbo) and the three fans — the CPU schedules
    every generated token, so its clock can slow a backend too (13 Dec: SGLang's scheduler held one core at 99%)."""
    from pathlib import Path as P
    row = gpu_state()
    try:
        for d in P("/sys/class/hwmon").glob("hwmon*"):
            name = (d / "name").read_text().strip()
            if name == "coretemp":
                row["cpu_c"] = int((d / "temp1_input").read_text()) / 1000
            elif name == "lenovo_wmi_other":
                row["fans_rpm"] = [int((d / f"{f}_input").read_text()) for f in ("fan1", "fan2", "fan4")]
        mhz = [float(x.split(":")[1]) for x in P("/proc/cpuinfo").read_text().splitlines() if x.startswith("cpu MHz")]
        row["cpu_mhz"] = round(sum(mhz) / len(mhz)) if mhz else None
        row["no_turbo"] = int(P("/sys/devices/system/cpu/intel_pstate/no_turbo").read_text())
    except Exception:                                  # noqa: BLE001 — a reading is a note, never a stop
        pass
    return row


def cool_down(limit=COOL_C, longest=1800):
    """Wait (up to 30 min) until the GPU is below *limit* C, so every backend starts from the same state."""
    t = time.time()
    while (gpu_state().get("gpu_c") or 0) >= limit and time.time() - t < longest:
        time.sleep(15)
    print(f"GPU at {gpu_state().get('gpu_c')} C after {int(time.time() - t)} s cooling", flush=True)


def free_the_gpu():
    busy = subprocess.run(["pgrep", "-f", "experiments/z4/run_z4.py run"], capture_output=True, text=True)
    if busy.stdout.split():
        raise SystemExit("a Z4 run is still going — this needs the GPU; run it again after.")
    for line in subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout.splitlines()[1:]:
        if line.split():
            subprocess.run(["ollama", "stop", line.split()[0]], capture_output=True)
            print(f"unloaded {line.split()[0]} from Ollama", flush=True)
    time.sleep(5)


def ollama_split():
    """Ollama's PROCESSOR column for the loaded model ("100% GPU", "3%/97% CPU/GPU") — a model that spills onto the
    CPU is slower for that reason, not the model's."""
    try:
        lines = subprocess.run(["ollama", "ps"], capture_output=True, text=True, timeout=20).stdout.splitlines()
        head, row = lines[0], lines[1]
        start = head.index("PROCESSOR")
        return row[start:head.index("CONTEXT")].strip() if "CONTEXT" in head else row[start:].split("  ")[0].strip()
    except Exception:                                  # noqa: BLE001 — a reading is a note, never a stop
        return None


def done(backend, out_dir=None):
    path = (out_dir or OUT_DIR) / f"{backend}.jsonl"
    if not path.exists():
        return {}
    return {r["sha"]: r for r in map(json.loads, filter(str.strip, path.read_text().splitlines()))}


def summary(backend, out_dir=None):
    rows = [r for r in done(backend, out_dir).values() if r.get("wall_s")]
    fin = [r for r in rows if r["ended"] == "stop"]
    tps = [r["output_tokens"] / r["wall_s"] for r in fin if r.get("output_tokens") and r["wall_s"]]
    walls = sorted(r["wall_s"] for r in rows)
    timed = [r for r in done(backend, out_dir).values() if r.get("started_at") and r.get("finished_at")]
    return dict(backend=backend, answered=len(rows), finished=len(fin),
                median_wall_s=walls[len(walls) // 2] if walls else None, total_wall_s=round(sum(walls), 1),
                mean_output_tok_s=round(sum(tps) / len(tps), 1) if tps else None,
                elapsed_s=round(max(r["finished_at"] for r in timed) - min(r["started_at"] for r in timed), 1)
                if timed else None)


def sheet(out_dir):
    """compare.md + compare.json in *out_dir*: per prompt, what FINAL's judge is given (experiments/z2/grade.py:
    QUESTION, REQUIRED, SOURCES with the replay clock's dates, SUPERSEDED, EXPECT_ABSTENTION), FINAL's own verdict on
    its cloud answer to the same question (grade-<h>/grades.json: grade, outdated, invented — what papers 2/3
    report as M1/M2), then every backend's answer. For reading the answers under grade-2's rules; private text
    (logs/ is gitignored)."""
    import re
    from experiments.final import run_final as F
    from experiments.z2 import grade as G
    from experiments.z2.ledger import load_history
    rows = {b: done(b, out_dir) for b in BACKENDS}
    keys_of, dates_of, items, lines = {}, {}, [], []
    for n, u in enumerate(pick_units(out_dir=OUT_DIR), 1):
        h, cond, ask = u["history"], u["condition"], u["ask"]
        if h not in keys_of:
            q = F.references(h)["questions"]
            if q[0] == "--occurrences":
                keys_of[h] = G.fill_quotes(json.loads((ROOT / q[1]).read_text()), load_history(h))
            else:
                keys_of[h] = json.loads((ROOT / q[1] / h / "occurrences.json").read_text())
            dates_of[h] = G.turn_dates(h)
        occ = {f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}": o for o in keys_of[h]}[ask]
        ref = occ["reference"]
        unit = next(x for x in map(lambda p: json.loads(p.read_text()),
                                   (UNITS / f"local-read-{h}/units/{cond}").glob("*.json")) if x["ask"]["id"] == ask)
        final = {}
        for g in (UNITS / f"grade-{h}/grades.json", UNITS / f"grade-{h}-special/grades.json"):
            if g.exists():
                final = json.loads(g.read_text())["graded"].get(f"{cond}|{ask}") or final
        item = dict(n=n, history=h, condition=cond, ask=ask, question=unit["ask"]["question"],
                    required=ref.get("required", []), superseded=ref.get("superseded", []),
                    expect_abstention=bool(occ.get("expected_abstention")), sources=G.sources(ref, dates_of[h]),
                    final=dict((k, final.get(k)) for k in ("grade", "superseded_used", "invented", "abstained", "reason")),
                    answers={b: dict((k, rows[b][u["sha"]].get(k)) for k in ("ended", "wall_s", "output_tokens", "answer"))
                             for b in BACKENDS if u["sha"] in rows[b]})
        items.append(item)
        lines += [f"## {n}. {h} · {cond} · {ask}", "", f"**QUESTION** {item['question']}", "",
                  "**REQUIRED**", *[f"- {r}" for r in item["required"]], "",
                  f"**SUPERSEDED** {item['superseded'] or '—'} · **EXPECT_ABSTENTION** {item['expect_abstention']}", "",
                  "**SOURCES**", *[f"- turn {c['turn']} {c['role']} {c.get('date', '')}: "
                                   + re.sub(r"\s+", " ", c["text"] or "")[:700] for c in item["sources"]], "",
                  f"**FINAL's verdict (cloud answer)** {item['final']}", ""]
        for b, a in item["answers"].items():
            lines += [f"### {b} — {a['ended']}, {a['wall_s']} s, {a['output_tokens']} tokens", "", a["answer"] or "(none)", ""]
    (out_dir / "compare.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
    (out_dir / "compare.md").write_text("\n".join(lines))
    return len(items), sum(len(i["answers"]) for i in items)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--backend", choices=BACKENDS, help="required except with --sheet")
    ap.add_argument("--summary", action="store_true", help="print every backend's summary and stop")
    ap.add_argument("--sheet", action="store_true", help="write compare.md/json: every answer beside what the judge sees")
    ap.add_argument("--limit", type=int, help="answer only this many (a smoke test; use with --out)")
    ap.add_argument("--out", type=Path, default=OUT_DIR, help="output directory (default: the run's)")
    args = ap.parse_args()
    out_dir = args.out
    if not args.sheet and not args.backend:
        ap.error("--backend is required")
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.sheet:
        print("compare sheet: %d prompts, %d answers" % sheet(out_dir))
        return 0
    if args.summary:
        for b in BACKENDS:
            print(json.dumps(summary(b)))
        return 0
    units, have = pick_units(out_dir=OUT_DIR), done(args.backend, out_dir)
    todo = [u for u in units if u["sha"] not in have]
    print(f"{args.backend}: {len(units)} prompts, {len(units) - len(todo)} done", flush=True)
    todo = todo[: args.limit]
    if not todo:
        print(json.dumps(summary(args.backend)))
        return 0
    backend = (Ollama(**OLLAMA_RUNS[args.backend]) if args.backend in OLLAMA_RUNS else VLLM() if args.backend == "vllm"
               else SGLang(mtp=args.backend == "sglang-mtp"))
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    cool_down()
    backend.start()
    lanes, lock, count = LANES.get(args.backend, 1), threading.Lock(), iter(range(1, len(todo) + 1))
    if isinstance(backend, Ollama):
        backend.a.estimate_tokens(todo[0]["messages"])       # load the tokenizer once, before any lanes share it

    def one(u, f):
        started = time.time()
        row = backend.answer(u["messages"])
        row.update(sha=u["sha"], history=u["history"], condition=u["condition"], ask=u["ask"], chars=u["chars"],
                   backend=args.backend, lanes=lanes, started_at=round(started, 2), finished_at=round(time.time(), 2),
                   gpu_after=machine_state())
        if isinstance(backend, Ollama):
            row["ollama_split"] = ollama_split()
        with lock:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[{next(count)}/{len(todo)}] {u['history']} {u['condition']} {row['ended']} "
                  f"{row.get('wall_s')} s, {row.get('output_tokens')} out, GPU {row['gpu_after']}", flush=True)

    try:
        with (out_dir / f"{args.backend}.jsonl").open("a") as f, ThreadPoolExecutor(lanes) as pool:
            for fut in [pool.submit(one, u, f) for u in todo]:
                fut.result()
    finally:
        backend.stop()
    print(json.dumps(summary(args.backend, out_dir)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
