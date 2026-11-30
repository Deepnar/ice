"""Re-grade every synthetic-history grade with SOURCES filled (pre-registration revision 21, TRAPS 164).

FINAL's synthetic answer keys cite passages by turn only, so every judge call on S1-S9 reached the
judge with SOURCES empty (FINAL main + special + repeat, the second-model checks on S9/S5, Z4's three
memory systems). grade.load now fills the passages; this re-grades those stages through the runners'
own stages. Calls whose input did not change (claims, controls, abstention keys) come from each
folder's saved calls; only changed inputs are new calls.

    uv run --no-sync python experiments/final/regrade_sources.py start    # checks, then all lanes in the background, then the meter
    uv run --no-sync python experiments/final/regrade_sources.py watch    # the meter again (Ctrl-C leaves the lanes running)
    uv run --no-sync python experiments/final/regrade_sources.py stop     # stops every lane cleanly; `start` resumes

Nothing is lost: the originals are in logs/backup-grades-sources-empty_2026-11-30 (sha256 manifest),
checked before anything is touched; a stage's "finished" marks are cleared once, then each lane's
runner redoes only what is not finished, so `start` again after a stop, crash or sleep resumes.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

BACKUP = ROOT / "logs/backup-grades-sources-empty_2026-11-30"
STATE = ROOT / "logs/regrade-sources-2026-11-30"
NEW_PER_GRADE_CALL = 1.7      # new calls per grade-phase call, measured on Z4 graphiti S3 (113 / 66)

SYN = [f"S{i}" for i in range(1, 10)]
FINAL_LANES = {               # (keys in runner order, ICE_JUDGE_WORKERS); a history's passes stay together
    "rg_f1": (["grade-S9", "grade-S9-special"], 32),
    "rg_f2": ([f"grade-{h}{s}" for h in ("S4", "S6", "S3") for s in ("", "-special")], 10),
    "rg_f3": ([f"grade-{h}{s}" for h in ("S7", "S2") for s in ("", "-special")]
             + ["subset", "crossjudge-S9-main", "crossjudge-S9-subset", "crossjudge-S5-main", "crossjudge-S5-subset"], 10),
    "rg_f4": ([f"grade-{h}{s}" for h in ("S1", "S8") for s in ("", "-special")], 10),
    "rg_f5": (["grade-S1-repeat", "grade-S1-repeat-special", "grade-S5", "grade-S5-special"], 10),
}
Z4_LANES = {f"rg_z4_{s}": ([f"grade-z4-{s}-{h}" for h in SYN], 10) for s in ("mem0", "graphiti", "amem")}
RUNNERS = {"FINAL": ("experiments/final/run_final.py", ROOT / "logs/final-run-main", FINAL_LANES),
           "Z4": ("experiments/z4/run_z4.py", ROOT / "logs/z4-run-main", Z4_LANES)}
EXTRA_DIRS = ["subset", "subset-grade-S9", "subset-grade-S5"]     # the subset stage grades inside its own script


def stages():
    """{(run, key): stage} for every stage this re-grade covers, from the runners themselves."""
    import experiments.final.run_final as F
    import experiments.z4.run_z4 as Z4
    found = {}
    for run, all_stages in (("FINAL", F.final_stages()), ("Z4", Z4.z4_stages())):
        flat = {m.key: m for s in all_stages for m in getattr(s, "members", [s])}
        for lane, (keys, _) in RUNNERS[run][2].items():
            for k in keys:
                if k not in flat:
                    raise SystemExit(f"{run} has no stage {k}")
                found[(run, k)] = flat[k]
    return found


def ctx(run):
    return type("Ctx", (), {"dir": RUNNERS[run][1]})()


def out_dirs():
    """Every folder the re-grade writes into: [(run, folder)]."""
    dirs = {(run, s.out(ctx(run))) for (run, _), s in stages().items()}
    dirs |= {("FINAL", RUNNERS["FINAL"][1] / d) for d in EXTRA_DIRS}
    return sorted(dirs, key=lambda x: str(x[1]))


def rows(path):
    if not path.exists():
        return 0
    with open(path, "rb") as f:
        return sum(1 for line in f if line.strip())


def manifest():
    m = BACKUP / "MANIFEST.json"
    if not m.exists():
        raise SystemExit(f"no backup at {BACKUP} — refusing to touch any grade")
    return json.loads(m.read_text())["folders"]


def check_backup():
    """Every folder this touches is in the backup, with its files present there."""
    man = manifest()
    for run, d in out_dirs():
        rel = str(d.relative_to(ROOT / "logs"))
        if rel not in man:
            raise SystemExit(f"{rel} is not in the backup — refusing")
        missing = [f for f in man[rel]["files"] if not (BACKUP / rel / f).exists()]
        if missing:
            raise SystemExit(f"backup of {rel} lacks {missing[:3]} — refusing")


def check_fix():
    from experiments.z2 import grade as G
    try:
        G.sources(dict(citations=[dict(turn=1, role="user")]))
    except ValueError:
        return
    raise SystemExit("grade.py still accepts a citing key without text — the SOURCES fix is not in place")


def our_lanes():
    return {lane for run in RUNNERS.values() for lane in run[2]}


def runners_alive():
    """[(pid, lane or None, cmd)] for every run_final / run_z4 runner process."""
    out = subprocess.run(["pgrep", "-af", r"(run_final|run_z4)\.py run"], capture_output=True, text=True).stdout
    alive = []
    for line in out.splitlines():
        pid, _, cmd = line.partition(" ")
        if "pgrep" in cmd or not cmd.split()[0].endswith(("python", "python3")):
            continue                      # the uv wrapper and this search itself
        parts = cmd.split()
        lane = parts[parts.index("--lane") + 1] if "--lane" in parts else None
        alive.append((int(pid), lane, cmd))
    return alive


def wait_for_others():
    while True:
        others = [(p, l) for p, l, _ in runners_alive() if l not in our_lanes()]
        if not others:
            return
        who = ", ".join(f"lane {lane or 'main'}, pid {pid}" for pid, lane in others)
        print(f"waiting: another runner is still working ({who}); "
              "the re-grade starts when it ends — checking again in 30 s", flush=True)
        time.sleep(30)


def unmark_once():
    """Clear the finished marks of the covered stages — once; a second `start` keeps what finished since."""
    flag = STATE / "unmarked.json"
    if flag.exists():
        return
    cleared = []
    for run, d in out_dirs():
        for f in sorted(d.glob("status*.json")):
            f.unlink()
            cleared.append(str(f.relative_to(ROOT)))
    flag.write_text(json.dumps(dict(at=time.strftime("%F %T"), cleared=cleared), indent=1) + "\n")
    print(f"cleared {len(cleared)} finished marks (list in {flag.relative_to(ROOT)})", flush=True)


def launch():
    running = {l for _, l, _ in runners_alive()}
    for run, (script, _, lanes) in RUNNERS.items():
        for lane, (keys, workers) in lanes.items():
            if lane in running:
                print(f"{lane}: already running", flush=True)
                continue
            log = (STATE / f"{lane}.log").open("a")
            log.write(f"\n=== {time.strftime('%F %T')} start\n")
            log.flush()
            env = dict(os.environ, ICE_JUDGE_WORKERS=str(workers))
            subprocess.Popen(["uv", "run", "--no-sync", "python", script, "run", "--name", "main", "--lane", lane,
                              "--only", ",".join(keys)], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, start_new_session=True)
            print(f"{lane}: started ({len(keys)} stages, {workers} calls in flight)", flush=True)


def finished(run, key, stage):
    try:
        return stage.complete(ctx(run))
    except Exception:                     # noqa: BLE001 — a half-written mark reads as not yet
        return False


def table():
    man = manifest()
    st = stages()
    alive = {l for _, l, _ in runners_alive()}
    lines, tot_new, tot_est, done_n = [], 0, 0, 0
    for run, (_, _, lanes) in RUNNERS.items():
        for lane, (keys, workers) in lanes.items():
            dirs = {st[(run, k)].out(ctx(run)) for k in keys}
            if "subset" in keys:
                dirs |= {RUNNERS["FINAL"][1] / d for d in ("subset-grade-S9", "subset-grade-S5")}
            new = est = 0
            for d in dirs:
                rel = str(d.relative_to(ROOT / "logs"))
                base = man.get(rel, {}).get("raw_rows", 0)
                new += max(0, rows(d / "grade-raw.jsonl") - base)
                try:
                    g = json.loads((BACKUP / rel / "meter.json").read_text()).get("grade", 0)
                except (OSError, ValueError):
                    g = 0
                est += round(g * NEW_PER_GRADE_CALL)
            fin = sum(finished(run, k, st[(run, k)]) for k in keys)
            done_n += fin
            tot_new, tot_est = tot_new + new, tot_est + est
            state = "done" if fin == len(keys) else ("running" if lane in alive else "STOPPED")
            pct = min(100, new * 100 // max(est, 1))
            bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
            lines.append(f" {lane:11} {state:8} stages {fin:2}/{len(keys):<2}  new calls {new:6} of ~{est:<6} {bar} {pct:3}%")
    total = len(st)
    head = (f"Re-grade with SOURCES — {time.strftime('%H:%M:%S')}   stages finished {done_n}/{total}   "
            f"new calls {tot_new} of ~{tot_est} (estimate: 1.7 per grade call)")
    return head, lines, done_n == total


def watch():
    print("Ctrl-C leaves the lanes running; `watch` shows this again.", flush=True)
    try:
        while True:
            head, lines, all_done = table()
            sys.stdout.write("\x1b[H\x1b[J" if sys.stdout.isatty() else "\n")
            print(head)
            print("\n".join(lines))
            stopped = [l.split()[0] for l in lines if " STOPPED " in l]
            if stopped:
                print(f"\n lanes not running: {', '.join(stopped)} — run `start` again to resume them; "
                      f"their logs: {STATE.relative_to(ROOT)}/<lane>.log")
            print(" Ctrl-C leaves the lanes running.")
            if all_done:
                print("\nAll re-grades finished. Originals: " + str(BACKUP.relative_to(ROOT)))
                return
            time.sleep(20)
    except KeyboardInterrupt:
        print("\nmeter closed; lanes keep running in the background.")


def stop():
    for pid, lane, _ in runners_alive():
        if lane in our_lanes():
            os.kill(pid, signal.SIGINT)
            print(f"{lane}: stop sent (pid {pid}); it finishes its current calls and stops cleanly")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("action", choices=("start", "watch", "stop"))
    a = p.parse_args()
    STATE.mkdir(parents=True, exist_ok=True)
    if a.action == "stop":
        return stop()
    if a.action == "start":
        check_fix()
        check_backup()
        wait_for_others()
        unmark_once()
        launch()
        time.sleep(5)
    watch()


if __name__ == "__main__":
    raise SystemExit(main())
