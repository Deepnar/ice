"""Blind integrity check of FINAL's local phase (pre-registration revision 11).

Run by hand beside `run_final.py status`, never by the runner. Read-only. It prints PASS / FAIL per
rule and operational counts (turns, files, warnings) — never a value that says how well ICE does:
no evidence coverage, prompt sizes, memory-gate rates, fragment counts, answers or grades
(revision 9). A FAIL names the stage and the rule; its cause is then found in that stage's log.

    uv run --no-sync python experiments/final/health.py            # run "main"
    uv run --no-sync python experiments/final/health.py --name maincheck
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import run_final as F  # noqa: E402
from experiments.z2 import run_z2 as Z  # noqa: E402

OFF_TABLES = ("batch_notes", "batch_summaries", "conversation_notes", "conversation_summaries", "procedural_memory")
STALL_MINUTES = 15              # a running stage whose log has not moved for this long
WARN_SHARE = 0.02               # a failure-type warning on more than 2% of replayed turns
LOG_EVENT = re.compile(r"\[(warning|error|critical)\s*\]\s+(\S+)")


class Report:
    def __init__(self):
        self.fails = 0

    def line(self, ok, stage, rule, detail=""):
        self.fails += not ok
        mark = "PASS" if ok else "FAIL"
        print(f" {mark}  {stage:<30} {rule}{'  — ' + detail if detail else ''}")

    def note(self, stage, text):
        print(f" ....  {stage:<30} {text}")


def psql(db, sql):
    out = subprocess.run(["docker", "exec", "ice_postgres", "psql", "-U", "ice", "-d", db, "-Atc", sql],
                         capture_output=True, text=True, timeout=60)
    if out.returncode:
        raise RuntimeError(out.stderr.strip().splitlines()[-1] if out.stderr.strip() else "psql failed")
    return out.stdout.strip()


def runner_events(run_dir):
    path = run_dir / "runner.log"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
    last_start = max((i for i, r in enumerate(rows) if r.get("msg") == "runner started"), default=-1)
    started, ended = set(), set()
    for r in rows[last_start:] if last_start >= 0 else []:
        if r.get("msg") == "stage started":
            started.add(r["stage"])
        elif r.get("msg") in ("stage done", "stage failed", "run stopped"):
            ended.add(r["stage"])
    return started - ended


def log_warnings(path):
    counts = Counter()
    if path.exists():
        with path.open(errors="replace") as handle:
            for line in handle:
                m = LOG_EVENT.search(line)
                if m:
                    counts[m.group(2)] += 1
    return counts


def check_processes(rep, name, running):
    procs = subprocess.run(["pgrep", "-af", f"run_final.py run --name {name} "], capture_output=True, text=True).stdout
    lanes = sorted(set(re.findall(r"--lane (\S+)", procs))) or (["(no lane)"] if procs.strip() else [])
    if running:
        rep.line(bool(lanes), "runner", "runner processes alive", ", ".join(lanes) or "none running")
    else:
        rep.note("runner", f"no stage in progress; runner processes: {', '.join(lanes) or 'none'}")


def check_replay(rep, ctx, stage, running):
    out, db = stage.out(ctx), stage.database(ctx)
    done, total = stage.done(ctx), stage.total(ctx)
    if not out.exists():
        return
    rep.note(stage.key, f"{done}/{total} turns" + ("  (running)" if stage.key in running else ""))
    log = ctx.dir / f"{stage.key}.log"
    if stage.key in running:
        age = (time.time() - log.stat().st_mtime) / 60 if log.exists() else 1e9
        rep.line(age < STALL_MINUTES, stage.key, f"log moved in the last {STALL_MINUTES} min", f"{age:.0f} min ago")
    try:
        rows = int(psql(db, "select count(*) from episodic_memory"))
        no_vec = int(psql(db, "select count(*) from episodic_memory where embedding is null"))
        off = {t: int(psql(db, f"select count(*) from {t}")) for t in OFF_TABLES}
        facts = int(psql(db, "select count(*) from codex_facts"))
    except Exception as exc:  # noqa: BLE001 — reported, never swallowed
        rep.line(False, stage.key, "database readable", str(exc))
        return
    # a turn still in post-flight may be one row behind the progress file
    rep.line(abs(rows - done) <= 1, stage.key, "stored turns match replayed turns", f"{rows} rows, {done} turns")
    rep.line(no_vec == 0, stage.key, "every stored turn has its embedding", f"{no_vec} without")
    rep.line(not any(off.values()), stage.key, "switched-off parts wrote nothing",
             ", ".join(f"{t}={n}" for t, n in off.items() if n))
    rep.line(done < 20 or facts > 0, stage.key, "facts are being written")
    warns = log_warnings(log)
    failing = {k: n for k, n in warns.items() if re.search(r"fail|fallback|error|skipped", k)}
    worst = max(failing.items(), key=lambda kv: kv[1], default=None)
    rep.line(not worst or worst[1] <= max(1, WARN_SHARE * done), stage.key,
             f"failure warnings ≤ {WARN_SHARE:.0%} of turns",
             ", ".join(f"{k}×{n}" for k, n in sorted(failing.items(), key=lambda kv: -kv[1])[:4]))


def check_read(rep, ctx, stage, running):
    out = stage.out(ctx)
    if not out.exists():
        return
    done, total = stage.done(ctx), stage.total(ctx)
    rep.note(stage.key, f"{done}/{total} contexts" + ("  (running)" if stage.key in running else ""))
    failures = out / "failures.json"
    if failures.exists():
        n = len(json.loads(failures.read_text()))
        rep.line(n == 0, stage.key, "no failed reads", f"{n} failed")
    bad, conds, asks, wrong_mode, no_question = [], Counter(), Counter(), 0, 0
    for path in (out / "units").glob("*/*.json"):
        try:
            unit = json.loads(path.read_text())
        except Exception:  # noqa: BLE001 — counted as a broken file
            bad.append(path.name)
            continue
        conds[unit.get("condition")] += 1
        asks[unit["ask"]["id"]] += 1
        stage_ = unit.get("stage") or {}
        messages = stage_.get("prompt_messages") or []
        if not messages:
            bad.append(path.name)
            continue
        question = (unit["ask"].get("question") or unit["ask"].get("message") or "").strip()
        if question and question[:60] not in json.dumps(messages, ensure_ascii=False):
            no_question += 1
        gate = stage_.get("gate") or {}
        if unit.get("condition", "").startswith("full") and gate.get("source_rescue_mode") not in (None, "reranker"):
            wrong_mode += 1
    rep.line(not bad, stage.key, "every unit parses and has a prompt", f"{len(bad)} bad")
    rep.line(no_question == 0, stage.key, "the ask is inside its prompt", f"{no_question} missing")
    rep.line(wrong_mode == 0, stage.key, "frozen settings used (rescue = reranker)", f"{wrong_mode} not")
    if asks:
        rep.line(len(set(asks.values())) == 1, stage.key, "every ask read under the same conditions",
                 f"conditions per ask: {sorted(set(asks.values()))}")


def check_machine(rep):
    try:
        gpu = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu,utilization.gpu,memory.used",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
        temp, util, mem = [int(x) for x in gpu.strip().split(",")]
        rep.line(temp < 92, "machine", "GPU temperature", f"{temp} °C, {util}% busy, {mem} MiB")
    except Exception as exc:  # noqa: BLE001
        rep.line(False, "machine", "GPU readable", str(exc))
    loaded = subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout
    rep.line("gemma4:e4b" in loaded, "machine", "background model loaded in Ollama")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", default="main")
    args = parser.parse_args()
    run_dir = ROOT / "logs" / f"final-run-{args.name}"
    if not run_dir.exists():
        print(f"no run at {run_dir}")
        return 2
    ctx = Z.Context(args.name, directory=run_dir)
    running = runner_events(run_dir)
    rep = Report()
    print(f"FINAL health — run '{args.name}', {time.strftime('%Y-%m-%d %H:%M')} (blind: PASS/FAIL and counts only)")
    check_processes(rep, args.name, running)
    for stage in F.final_stages():
        if isinstance(stage, F.FinalReplay):
            check_replay(rep, ctx, stage, running)
        elif isinstance(stage, F.FinalRead):
            check_read(rep, ctx, stage, running)
    check_machine(rep)
    print(f"\n{'ALL PASS' if not rep.fails else f'{rep.fails} FAIL'}")
    return 1 if rep.fails else 0


if __name__ == "__main__":
    sys.exit(main())
