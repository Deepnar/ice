#!/usr/bin/env python3
"""The laptop heat check (PUBLISHING.md §1 laptop changes log, 13 Dec 2026): does the GPU hold its clock under a
long load, in a given laptop setting?

Load: P20's real work — Ollama `qwen3.8:27b` answering the speed test's 20 saved FINAL prompts in turn, FINAL's local
settings (thinking on, temperature 0, seed 0, 49,152 window), each answer capped at 4,000 output tokens so the loop
keeps cycling between reading (prefill) and writing (decode). The answers are thrown away; only the machine is
measured. Every 5 s one sample: GPU temperature, SM clock, power, utilisation, the LIVE throttle flags (thermal =
0x20 software or 0x40 hardware; the driver's cumulative counter is not used — it rises at idle, 13 Dec), CPU package
temperature and average clock, the three fans. Per answer: Ollama's own prefill and decode tokens/s.

Modes (the setting is checked before starting; a mismatch stops with the command to set it):
  everyday   fans automatic (targets 0), CPU turbo on
  runmode    fans forced to max (5,200 / 5,400 / 6,500), CPU turbo off — the setting the long runs used

    uv run --no-sync python experiments/final/thermal_check.py --mode everyday     # via run_final.py laptop-thermal-*

Writes logs/final-run-main/thermal/<mode>.samples.jsonl, <mode>.answers.jsonl and <mode>.summary.json. The GPU must
be free; it first cools below 60 C, so every check starts from the same state.
"""
import argparse
import json
import statistics
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import local_speed as L  # noqa: E402

OUT = ROOT / "logs/final-run-main/thermal"
MINUTES, WARMUP_MIN, EVERY_S = 15, 5, 5
FAN_MAX = (5200, 5400, 6500)
MODES = {"everyday": dict(fans="auto", no_turbo=0), "runmode": dict(fans="max", no_turbo=1)}


def _hwmon(name):
    for d in Path("/sys/class/hwmon").glob("hwmon*"):
        if (d / "name").exists() and (d / "name").read_text().strip() == name:
            return d
    return None


def settings():
    fans = _hwmon("lenovo_wmi_other")
    targets = tuple(int((fans / f"{f}_target").read_text()) for f in ("fan1", "fan2", "fan4")) if fans else None
    no_turbo = int(Path("/sys/devices/system/cpu/intel_pstate/no_turbo").read_text())
    profile = Path("/sys/firmware/acpi/platform_profile").read_text().strip()
    return dict(fan_targets=targets, no_turbo=no_turbo, platform_profile=profile)


def check_mode(mode, s):
    want = MODES[mode]
    fans_ok = (s["fan_targets"] == (0, 0, 0)) if want["fans"] == "auto" else (s["fan_targets"] == FAN_MAX)
    if fans_ok and s["no_turbo"] == want["no_turbo"]:
        return None
    return (f"the laptop is not in '{mode}' mode (fans {s['fan_targets']}, no_turbo {s['no_turbo']}); "
            "set it with the commands in docs/PUBLISHING.md §1 (laptop restore block), then run again")


def sample():
    row = dict(t=round(time.time(), 1), **L.machine_state())
    q = "utilization.gpu,power.limit"
    try:
        u, lim = subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"],
                                capture_output=True, text=True, timeout=20).stdout.strip().split(", ")
        row.update(gpu_util=int(float(u)), power_limit=lim)
    except Exception:                                  # noqa: BLE001 — a reading is a note, never a stop
        pass
    return row


def thermal(row):
    try:
        return bool(int(row.get("throttle", "0x0"), 16) & 0x60)
    except ValueError:
        return False


def load(deadline, answers_path):
    """Answer the 20 prompts in turn until *deadline*; record Ollama's own speeds per answer."""
    from experiments.z2.answers import LOCAL_MODEL, LOCAL_SEED
    picks = L.pick_units(out_dir=L.OUT_DIR)
    i = 0
    with answers_path.open("a") as f:
        while time.time() < deadline:
            u = picks[i % len(picks)]
            i += 1
            body = dict(model=LOCAL_MODEL, messages=u["messages"], stream=False, think=True, keep_alive="30m",
                        options=dict(num_ctx=L.NUM_CTX, temperature=0, seed=LOCAL_SEED, num_predict=4000))
            req = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
            t = time.time()
            try:
                with urllib.request.urlopen(req, timeout=1800) as r:
                    out = json.load(r)
            except Exception as exc:                   # noqa: BLE001 — recorded, the loop goes on
                f.write(json.dumps(dict(error=str(exc)[:200])) + "\n")
                continue
            pe, pd = out.get("prompt_eval_count") or 0, (out.get("prompt_eval_duration") or 0) / 1e9
            ee, ed = out.get("eval_count") or 0, (out.get("eval_duration") or 0) / 1e9
            f.write(json.dumps(dict(t=round(t, 1), wall_s=round(time.time() - t, 1), prompt_tokens=pe,
                                    prefill_tok_s=round(pe / pd, 1) if pd else None, output_tokens=ee,
                                    decode_tok_s=round(ee / ed, 1) if ed else None)) + "\n")
            f.flush()


def summarise(mode, s, samples, answers, start):
    warm = [r for r in samples if r["t"] - start >= WARMUP_MIN * 60 and r.get("sm_mhz")]
    warm_answers = [a for a in answers if a.get("t", 0) - start >= WARMUP_MIN * 60 and a.get("decode_tok_s")]
    clocks = sorted(r["sm_mhz"] for r in warm)
    med = lambda xs: round(statistics.median(xs), 1) if xs else None   # noqa: E731
    return dict(mode=mode, settings=s, minutes=MINUTES, warmup_minutes=WARMUP_MIN, samples_after_warmup=len(warm),
                gpu_clock_median=med(clocks), gpu_clock_p10=clocks[len(clocks) // 10] if clocks else None,
                gpu_clock_min=clocks[0] if clocks else None,
                gpu_temp_max=max((r["gpu_c"] for r in warm), default=None),
                thermal_throttle_share=round(sum(thermal(r) for r in warm) / len(warm), 3) if warm else None,
                gpu_watts_median=med([r["watts"] for r in warm if r.get("watts") is not None]),
                cpu_temp_max=max((r.get("cpu_c") or 0 for r in warm), default=None),
                cpu_mhz_median=med([r["cpu_mhz"] for r in warm if r.get("cpu_mhz")]),
                fans_rpm_median=[med([r["fans_rpm"][k] for r in warm if r.get("fans_rpm")]) for k in range(3)],
                answers_after_warmup=len(warm_answers),
                decode_tok_s_median=med([a["decode_tok_s"] for a in warm_answers]),
                prefill_tok_s_median=med([a["prefill_tok_s"] for a in warm_answers if a.get("prefill_tok_s")]))


def main():
    global OUT, MINUTES, WARMUP_MIN
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mode", choices=MODES, required=True)
    ap.add_argument("--minutes", type=float, default=MINUTES)
    ap.add_argument("--out", type=Path, default=OUT, help="output folder (default: the run's; a trial uses a scratch one)")
    args = ap.parse_args()
    OUT, MINUTES, WARMUP_MIN = args.out, args.minutes, min(WARMUP_MIN, args.minutes / 3)
    s = settings()
    problem = check_mode(args.mode, s)
    if problem:
        raise SystemExit(problem)
    OUT.mkdir(parents=True, exist_ok=True)
    samples_path, answers_path = OUT / f"{args.mode}.samples.jsonl", OUT / f"{args.mode}.answers.jsonl"
    for p in (samples_path, answers_path):
        if p.exists():
            p.rename(p.with_suffix(f".{int(p.stat().st_mtime)}.jsonl"))   # an earlier check is kept, never overwritten
    L.free_the_gpu()
    L.cool_down()
    start = time.time()
    deadline = start + args.minutes * 60
    print(f"heat check '{args.mode}' for {args.minutes:g} min; settings {s}", flush=True)
    worker = threading.Thread(target=load, args=(deadline, answers_path), daemon=True)
    worker.start()
    samples = []
    with samples_path.open("w") as f:
        while time.time() < deadline:
            row = sample()
            samples.append(row)
            f.write(json.dumps(row) + "\n")
            f.flush()
            if len(samples) % 12 == 0:
                print(f"{int((row['t'] - start) / 60):>3} min  GPU {row.get('sm_mhz')} MHz {row.get('gpu_c')} C "
                      f"{row.get('watts')} W  thermal-throttle {'YES' if thermal(row) else 'no'}  CPU {row.get('cpu_c')} C "
                      f"{row.get('cpu_mhz')} MHz  fans {row.get('fans_rpm')}", flush=True)
            time.sleep(EVERY_S)
    worker.join(timeout=1800)                         # the answer in flight finishes; it is past the deadline
    try:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/generate", json.dumps(
            dict(model="qwen3.8:27b", keep_alive=0)).encode(), {"Content-Type": "application/json"}), timeout=120)
    except Exception:                                  # noqa: BLE001
        pass
    answers = [json.loads(x) for x in answers_path.read_text().splitlines() if x.strip()]
    summary = summarise(args.mode, s, samples, answers, start)
    (OUT / f"{args.mode}.summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
