"""Does the classifier's training on the author's histories change what ICE finds there? Read again with retrained heads (2026-12-20).

classifier_overlap.py (revision 32) showed that ICE's classifier head was trained on most of the author's five test histories' user
turns, and that a head retrained without them changes the fetch decision on 3 to 5 of 346 questions but the intent tags, which weight
the four searches before the reranker, on about 150 (63 to 75 from retraining alone). It never read the memory again with such a head.
An outside review asked for that: does the overlap move what reaches the prompt?

Here ICE, as tested (`full_default`), reads FINAL's own asks of the five histories again from FINAL's saved stores, once with a head
retrained WITHOUT every row of those conversations ("without") and once with the same recipe on EVERY row ("same", the retraining
noise). Each is compared with FINAL's saved read under the shipped head: fetch decision, identical selection, and evidence found
(anywhere, in the ten best pieces, in the first 2,000 tokens), paired per question with intervals over question families.

What it is not: the stores were written by ICE with the shipped head and are not rebuilt; only the read path's classifier is swapped
(the fetch decision and the search weights are where the classifier acts at read time). No answering model, no judge: evidence only.

    uv run --no-sync python experiments/final/classifier_reread.py --train    # GPU minutes: retrain, save both heads, check them
    run_final.py stages clf-reread-train, clf-reread-<head>-<h>             # the reads, ~2 h a head on one GPU
    uv run --no-sync python experiments/final/classifier_reread.py --report   # results/CLASSIFIER_REREAD.{json,md}
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.final import evidence_found as E  # noqa: E402
from experiments.final import retrieval_at_k as R  # noqa: E402
from experiments.final import union as U  # noqa: E402
from experiments.final.parts import paired  # noqa: E402
from experiments.final.parts_real import measure, unit  # noqa: E402

HEADS = ("without", "same")
DIR = U.FINAL / "clf-reread"
RESULTS = ROOT / "experiments/final/results"
PUBLISHED = U.FINAL / "classifier-overlap.json"
SLACK = 3        # the saved head's fetch-decision changes may differ from the published run's range by this much (GPU nondeterminism)


def head_path(name):
    return DIR / f"head-{name}.pt"


def out_dir(head, h):
    return U.FINAL / f"clf-reread-{head}-{h}"


def gate_changes(counts):
    """[gate changes of seed 42, of seed 7] for retraining without the test rows, and for retraining noise."""
    q = counts["questions_changed"]
    return [d["gate"] for d in q["without the test conversations"]], [d["gate"] for d in q["retraining noise"]]


def train():
    """Retrain both heads with classifier_overlap.py's recipe, save them, and check them against the published run before any read."""
    rc = subprocess.call([sys.executable, "experiments/final/classifier_overlap.py", "--save-heads", str(DIR.relative_to(ROOT))], cwd=ROOT)
    if rc:
        raise SystemExit(f"classifier_overlap.py exited {rc}")
    new, old = json.loads((DIR / "classifier-overlap.json").read_text()), json.loads(PUBLISHED.read_text())
    (nw, ns), (ow, on) = gate_changes(new), gate_changes(old)
    ok = (min(ow) - SLACK <= nw[0] <= max(ow) + SLACK and ns[0] <= max(on) + SLACK
          and new["rows_dropped"] == old["rows_dropped"] and new["training_rows"] == old["training_rows"])
    check = dict(ok=ok, fetch_changes_without=dict(saved_head=nw[0], published=ow), fetch_changes_noise=dict(saved_head=ns[0], published=on),
                 rows_dropped=[new["rows_dropped"], old["rows_dropped"]], heads=[str(head_path(n).relative_to(ROOT)) for n in HEADS])
    (DIR / "train-check.json").write_text(json.dumps(check, indent=1) + "\n")
    print(json.dumps(check, indent=1))
    if not ok or not all(head_path(n).exists() for n in HEADS):
        raise SystemExit("the saved heads do not reproduce the published retraining; no read should start")


def asks_of(h):
    from experiments.final.run_final import HISTORIES
    return ROOT / "logs/final-questions/B/asks.json" if h == "B" else HISTORIES[h].path("asks")


def compare(h, head):
    """Per ask of *h* read both ways: (gate changed, selection identical) and, on questions with evidence, the three measures each way."""
    occ, shipped, new = E.keys(h), U.FINAL / f"local-read-{h}", out_dir(head, h)
    gate, same, moved, ev_new, ev_old, n = 0, 0, 0, {}, {}, 0
    on_off = off_on = 0                                       # the fetch decision's flips, by direction
    for a in json.loads(asks_of(h).read_text()):
        p_old, p_new = unit(shipped, "full_default", a["id"]), unit(new, "full_default", a["id"])
        if not (p_old and p_new):
            continue
        s_old, s_new = (json.loads(p.read_text())["stage"] for p in (p_old, p_new))
        n += 1
        p = lambda st: (st.get("gate") or {}).get("classifier_p_ltm")
        moved += p(s_old) != p(s_new)                         # proof the swapped head was the one that read
        f_old, f_new = (bool((s.get("gate") or {}).get("final_retrieve")) for s in (s_old, s_new))
        gate += f_old != f_new
        on_off += f_old and not f_new
        off_on += f_new and not f_old
        sel_old, sel_new = s_old.get("selected") or [], s_new.get("selected") or []
        same += [x.get("text") for x in sel_old] == [x.get("text") for x in sel_new]
        o = occ.get(a["id"])
        if a.get("kind", "question") == "question" and o and not o.get("expected_abstention") and (ev := R.cited(o)):
            ev_old[f"{h}|{a['id']}"], ev_new[f"{h}|{a['id']}"] = measure(sel_old, ev)[:3], measure(sel_new, ev)[:3]
    return dict(read=n, head_p_differs=moved, fetch_changed=gate, fetch_on_to_off=on_off, fetch_off_to_on=off_on,
                selection_identical=same), ev_new, ev_old


def report():
    out, md = {}, ["# The author's histories read again with retrained classifier heads (classifier_reread.py)", "",
                   "Evidence only; FINAL's saved stores; ICE as tested. *without*: head retrained without the test conversations; "
                   "*same*: the same recipe on every row (retraining noise). Differences: retrained minus shipped, points, paired per "
                   "question, 95% interval over question families.", "",
                   "| head | asks read (probability moved) | fetch decision changed (on to off / off to on) | selection identical | evidence changed | found | in ten | in first 2K |", "|---|---|---|---|---|---|---|---|"]
    for head in HEADS:
        counts, new, old = dict(read=0, head_p_differs=0, fetch_changed=0, fetch_on_to_off=0, fetch_off_to_on=0, selection_identical=0), {}, {}
        for h in U.PRIVATE:
            c, a, b = compare(h, head)
            for k in counts:
                counts[k] += c[k]
            new.update(a)
            old.update(b)
        if not counts["read"]:
            md.append(f"| {head} | not read | | | | | | |")
            continue
        if not counts["head_p_differs"]:
            md.append(f"| {head} | {counts['read']} | **NOT SWAPPED: every classifier probability equals the shipped read's; void** | | | | | |")
            continue
        diffs = {m: paired({k: v[i] for k, v in new.items()}, {k: v[i] for k, v in old.items()}) for i, m in enumerate(("found", "top10", "first2k"))}
        changed = sorted(k for k in new if new[k] != old[k])          # asks whose evidence (any of the three measures) moved
        out[head] = dict(counts, questions_with_evidence=len(new), evidence_changed=len(changed), evidence_changed_asks=changed, diff=diffs)
        cell = lambda d: f"{100 * d['diff']:+.1f} [{100 * d['ci95'][0]:+.1f}, {100 * d['ci95'][1]:+.1f}]"
        md.append(f"| {head} | {counts['read']} ({counts['head_p_differs']}) | {counts['fetch_changed']} ({counts['fetch_on_to_off']} / {counts['fetch_off_to_on']}) | "
                  f"{counts['selection_identical']} | {len(changed)} of {len(new)} | "
                  + " | ".join(cell(diffs[m]) for m in ("found", "top10", "first2k")) + " |")
    (RESULTS / "CLASSIFIER_REREAD.json").write_text(json.dumps(out, indent=1) + "\n")
    (RESULTS / "CLASSIFIER_REREAD.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()
    if args.train:
        train()
    if args.report:
        report()


if __name__ == "__main__":
    main()
