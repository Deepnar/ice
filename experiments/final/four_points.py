"""Every question asked again at four points of each history (pre-registration revision 38, maintainer 2026-12-04).

LSREP's first paper asks a question at every later checkpoint once it is introduced. FINAL asked most families one to
three times (Z2 D4). This adds, per history, the asks at four points: the existing session end nearest to 25%, 50%,
75% and 100% of its turns (no checkpoint is added). At each point every family introduced by then (first asked at or
before it) is asked, in the words of its FIRST ask. Not asked again (it stands for the point): an ask FINAL already made
at that checkpoint in those words, or a first ask at most 5% of the history before the point. A family whose fact has
ended by the point (empty key) is not asked there.

Keys are computed as FINAL's are: private from the ledger and its confirmed changes (questions.ground_truth), every
citation checked against the originals up to the point (ledger.problem); synthetic from the plan (synth.keys.reference).
Before an ask is released to the reads (asks.json), the checks FINAL's question chain ran on its own keys run on these
(`check`, cloud): every private key at a new point through the forward walk (walk_audit.audit, verifier MiMo as in
private_chain.sh: the judge's family writes no key) — a walk/ledger disagreement is held until the maintainer keeps it in
review-decisions.json; every private never-said question searched again up to the point with FINAL's own never-said
check (questions.NEG_CHECK_SYSTEM, the family's own checker model, the 8 nearest ledger entries of any status and the 8
nearest original passages up to the point) — released only when it finds the question still unanswered. Synthetic keys
come from the plan and need neither. occurrences.json holds every computed ask; asks.json only the released ones.

    four_points.py --history A          writes logs/final-fourpoint/<history>/{asks.json, occurrences.json, report.json}
    four_points.py --all
    four_points.py check --history A    the walk and the never-said search (cloud, Go); then build again
An ask id is FINAL's form `family@checkpoint#P` with P the point (25, 50, 75, 100), so it never meets a FINAL ask.
"""
import argparse
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

RUN = ROOT / "logs/final-run-main"
OUT = ROOT / "logs/final-fourpoint"
POLICY = "ice-lsrep-four-points-1"
SHARES = (25, 50, 75, 100)
NEAR = 0.05                                       # a first ask this share of the history before a point stands for it
REAL = ("STORY", "NOVEL", "VIDEO", "CIRCUIT", "STUDENT", "DEMAND")     # revision 36's six people: the same design
PRIVATE_QUESTIONS = {"A": "logs/final-questions", "SW": "logs/final-questions", "LAP": "logs/final-questions",
                     "ICE2": "logs/final-questions", "B": "logs/z2-questions-final",
                     **{k: "logs/final-questions" for k in REAL}}
SYNTHETIC = tuple(f"S{i}" for i in range(1, 10))
HISTORIES = (*PRIVATE_QUESTIONS, *SYNTHETIC)


def points(history, originals):
    """{share: checkpoint}: the session end nearest to each share of the turns (ties: the earlier one)."""
    from experiments.z2.clock import table
    ends = [s["last_turn"] for s in table(history, originals)["sessions"]]
    n = len(originals)
    return {p: min(ends, key=lambda e: (abs(e - n * p / 100), e)) for p in SHARES}


def final_asks(history):
    """FINAL's question asks as they were read and answered: {family: [(checkpoint, ask)]} in checkpoint order. The six
    people (not read yet): their reviewed asks.json, scheduled by the same Z2 D4 code (questions.py finalize-final)."""
    by = defaultdict(list)
    if history in REAL:
        for a in json.loads((ROOT / PRIVATE_QUESTIONS[history] / history / "asks.json").read_text()):
            if a.get("kind", "question") == "question":
                by[a["id"].split("@")[0]].append((int(a["checkpoint_turn"]), a))
        return {f: sorted(v, key=lambda x: x[0]) for f, v in by.items()}
    for path in sorted((RUN / f"local-read-{history}" / "units" / "full_default").glob("*.json")):
        u = json.loads(path.read_text())
        a = u["ask"]
        if a.get("kind", "question") != "question":
            continue
        by[a["id"].split("@")[0]].append((int(u["checkpoint"]), a))
    return {f: sorted(v, key=lambda x: x[0]) for f, v in by.items()}


def schedule(asks, pts, n):
    """[(share, checkpoint, family)] to ask, and {share: [(family, why)]} reused, from FINAL's asks."""
    new, reused = [], defaultdict(list)
    for fam, seen in asks.items():
        first, words = seen[0][0], seen[0][1]["question"]
        for share, cp in pts.items():
            if cp < first:
                continue
            there = [a for c, a in seen if c == cp and a["question"] == words]
            if there:
                reused[share].append((fam, "asked there", there[0]["id"]))
            elif cp - first <= NEAR * n:
                reused[share].append((fam, "first asked just before", seen[0][1]["id"]))
            else:
                new.append((share, cp, fam))
    return new, reused


def private_keys(history):
    from experiments.z2 import questions as Q
    from experiments.z2 import ledger_merge as M
    d = ROOT / PRIVATE_QUESTIONS[history] / history
    fams = {f["id"]: f for f in json.loads((d / "families.json").read_text())["kept"]}
    entries = [e for e in M.chain(json.loads((d / "ledger.json").read_text())["entries"]) if e["usable_for_questions"]] \
        if (d / "ledger.json").exists() else Q.usable(history, ROOT / "logs/z2-ledger-detail-2026-10-18-r2")
    if (d / "changes.json").exists():
        entries = Q.with_changes(entries, json.loads((d / "changes.json").read_text()))
    saved = {(o["family"], int(o["checkpoint_turn"])): o for o in json.loads((d / "occurrences.json").read_text())}
    return fams, {e["id"]: e for e in entries}, saved


def gates(history, occurrences):
    """(released, held: {reason: n}) — the walk, its review and the never-said search applied (private only)."""
    if history not in PRIVATE_QUESTIONS:
        return occurrences, {}
    d = OUT / history
    load = lambda name, default: json.loads((d / name).read_text()) if (d / name).exists() else default
    walk, review, never = load("walk-audit.json", None), load("review-decisions.json", {}), load("never-said.json", {})
    queued = {(q["family"], int(q["checkpoint"])) for q in (walk or {}).get("queue", []) if "checkpoint" in q}
    keep = set(review.get("keep", []))
    out, held = [], defaultdict(int)
    for o in occurrences:
        key = f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}"
        if o.get("needs_search"):
            if never.get(key, {}).get("answered") is False:
                out.append(o)
            else:
                held["never-said: not searched yet" if key not in never else "never-said: answered by the conversation"] += 1
        elif walk is None:
            held["forward walk not run yet"] += 1
        elif (o["family"], o["checkpoint_turn"]) in queued and key not in keep:
            held["walk disagrees with the ledger (review)"] += 1
        else:
            out.append(o)
    return out, dict(held)


def check(history):
    """The forward walk over this history's new private keys, and the never-said search, through FINAL's own code."""
    import uuid
    from experiments.lme.cloud_provider import load_selected_env
    from experiments.z2 import ledger as L
    from experiments.z2 import ledger_merge as M
    from experiments.z2 import questions as Q
    from experiments.z2 import walk_audit as W
    from experiments.z2.profiles import generator, metadata
    if history not in PRIVATE_QUESTIONS:
        raise SystemExit(f"{history}: synthetic keys come from the plan; nothing to check")
    load_selected_env()
    build(history)
    occ = json.loads((OUT / history / "occurrences.json").read_text())
    fams, by_id, _ = private_keys(history)
    originals = L.load_history(history)
    d = ROOT / PRIVATE_QUESTIONS[history] / history
    # the passage index in this folder, started from the grader's own copy (same passages, same encoder): FINAL's files
    # are never written to
    cache = OUT / history / "passages-index.npz"
    if not cache.exists() and (RUN / f"grade-{history}" / "claim-passages.npz").exists():
        shutil.copyfile(RUN / f"grade-{history}" / "claim-passages.npz", cache)
    index = Q.passage_index(originals, cache=cache)
    models = {r: (generator(r).generate, metadata(r)) for r in ("mimo", "deepseek")}
    facts = [o for o in occ if not o.get("needs_search")]
    W.audit(history, list(fams.values()), facts, by_id, originals, index, OUT, models=models, verifier="mimo")
    negs = [o for o in occ if o.get("needs_search")]
    if negs:
        ledger_root = d if (d / "ledger.json").exists() else ROOT / "logs/z2-ledger-detail-2026-10-18-r2" / history
        everything = json.loads((ledger_root / "ledger.json").read_text())["entries"]
        all_vec = Q.embed([Q.entry_text(e) for e in everything])
        rows, vectors = index
        calls = M.Calls(OUT / history / "never-said-raw.jsonl")
        found = {}
        for o, qv in zip(negs, Q.embed([o["question"] for o in negs])):
            checker = fams[o["family"]].get("verifier") or "deepseek"
            cp = o["checkpoint_turn"]
            led = sorted((j for j, e in enumerate(everything) if e["valid_from_turn"] <= cp), key=lambda j: -float(all_vec[j] @ qv))[:8]
            orig = sorted((j for j, (t, _, _) in enumerate(rows) if t <= cp), key=lambda j: -float(vectors[j] @ qv))[:8]
            passages = ([dict(id=f"L{k}", text=everything[j]["value"]) for k, j in enumerate(led)]
                        + [dict(id=f"O{k}", text=rows[j][2]) for k, j in enumerate(orig)])
            session = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{POLICY}|{history}|never|{checker}"))
            v = Q.ask_object(calls, checker, models[checker][1], models[checker][0], Q.NEG_CHECK_SYSTEM,
                             json.dumps(dict(QUESTION=o["question"], PASSAGES=passages), ensure_ascii=False),
                             session, max_output_tokens=4000) or {}
            found[f"{o['family']}@{cp}#{o['repeat_index']}"] = dict(answered=v.get("answered"), checker=checker, reply=v)
        (OUT / history / "never-said.json").write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n")
    return build(history)


def build(history):
    from experiments.z2 import ledger as L
    originals = L.load_history(history)
    n, pts, asks = len(originals), points(history, L.load_history(history)), final_asks(history)
    new, reused = schedule(asks, pts, n)
    occurrences, skipped, checks = [], defaultdict(int), defaultdict(int)
    if history in PRIVATE_QUESTIONS:
        from experiments.z2 import questions as Q
        fams, by_id, saved = private_keys(history)
        for fam_id, seen in asks.items():            # every saved key must come out of the same code again
            for cp, _ in seen:
                if (fam_id, cp) in saved and fams.get(fam_id) and fams[fam_id]["type"] != "negative":
                    same = Q.ground_truth(fams[fam_id], by_id, cp)["required"] == saved[(fam_id, cp)]["reference"]["required"]
                    checks["saved keys reproduced" if same else "SAVED KEY DIFFERS"] += 1
        for share, cp, fam_id in new:
            fam, first = fams[fam_id], asks[fam_id][0][1]
            if fam["type"] == "negative":
                occurrences.append(dict(family=fam_id, type="negative", checkpoint_turn=cp, repeat_index=share,
                                        question=first["question"], reference=dict(required=[], citations=[]),
                                        expected_abstention=True, needs_search=True))
                continue
            gt = Q.ground_truth(fam, by_id, cp)
            if not gt["required"]:
                skipped["fact ended by the point"] += 1
                continue
            bad = [c for c in gt["citations"] if L.problem(originals, c, cp)]
            if bad:
                raise SystemExit(f"{fam_id}@{cp}: {len(bad)} citation(s) fail: {L.problem(originals, bad[0], cp)}")
            checks["citations checked"] += len(gt["citations"])
            occurrences.append(dict(family=fam_id, type=fam["type"], checkpoint_turn=cp, repeat_index=share,
                                    question=first["question"], reference=gt, expected_abstention=False))
    else:
        from experiments.synth import keys as K
        plan = json.loads((ROOT / f"experiments/synth/plans/{history}.json").read_text())
        facts = {f"{history}:{f['id']}": f for f in plan["facts"]}
        events = {f"{history}:{e['id']}": e for e in plan.get("events") or []}
        saved = {(o["family"], int(o["checkpoint_turn"]), int(o["repeat_index"])): o for o in
                 json.loads((ROOT / f"experiments/synth/plans/{history}.final-occurrences.json").read_text())}
        for (fam_id, cp, _), o in saved.items():
            if fam_id in facts:
                ref, abstain = K.reference(facts[fam_id], cp)
                same = ref["required"] == o["reference"]["required"] and abstain == o["expected_abstention"]
                checks["saved keys reproduced" if same else "SAVED KEY DIFFERS"] += 1
        for share, cp, fam_id in new:
            first = asks[fam_id][0][1]
            if fam_id in facts:
                ref, abstain = K.reference(facts[fam_id], cp)
                kind = K.kind_of(facts[fam_id])
            elif fam_id in events:
                e = events[fam_id]
                ref, abstain, kind = dict(required=[f"{e['what']} on {e['date']}"], superseded=[],
                                          citations=[dict(turn=e["told_turn"], role="user")], date=e["date"]), False, "temporal"
            else:                                    # never-said: asked at the last checkpoint only, nothing new
                skipped["never-said (asked at the end already)"] += 1
                continue
            occurrences.append(dict(family=fam_id, type=first.get("type") or kind, checkpoint_turn=cp, repeat_index=share,
                                    question=first["question"], reference=ref, expected_abstention=abstain))
    if checks.get("SAVED KEY DIFFERS"):
        raise SystemExit(f"{history}: {checks['SAVED KEY DIFFERS']} saved keys do not come out again")
    out = OUT / history
    out.mkdir(parents=True, exist_ok=True)
    released, held = gates(history, occurrences)
    ask_rows = [dict(id=f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}", checkpoint_turn=o["checkpoint_turn"],
                     question=o["question"], kind="question", type=o["type"], family=o["family"],
                     expected_abstention=o["expected_abstention"], point=o["repeat_index"])
                for o in sorted(released, key=lambda o: (o["checkpoint_turn"], o["family"]))]
    (out / "asks.json").write_text(json.dumps(ask_rows, ensure_ascii=False, indent=1) + "\n")
    (out / "occurrences.json").write_text(json.dumps(occurrences, ensure_ascii=False, indent=1) + "\n")
    if history in REAL:
        # the six are read once over both sets: their reviewed asks (questions and controls) and the released points;
        # graded against both sets' keys
        d = ROOT / PRIVATE_QUESTIONS[history] / history
        (out / "asks-union.json").write_text(json.dumps(json.loads((d / "asks.json").read_text()) + ask_rows,
                                                        ensure_ascii=False, indent=1) + "\n")
        kept = {a["id"].split("@")[0] for a in json.loads((d / "asks.json").read_text())}
        chain = [o for o in json.loads((d / "occurrences.json").read_text()) if o["family"] in kept]
        released_keys = {r["id"] for r in ask_rows}
        (out / "occurrences-union.json").write_text(json.dumps(
            chain + [o for o in occurrences if f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}" in released_keys],
            ensure_ascii=False, indent=1) + "\n")
    # which ask is each family's observation at each point: a FINAL ask that stands for it, or the new one
    (out / "points-map.json").write_text(json.dumps(
        {s: {**{fam: ask for fam, _, ask in reused.get(s, [])},
             **{o["family"]: f"{o['family']}@{o['checkpoint_turn']}#{o['repeat_index']}" for o in occurrences if o["repeat_index"] == s}}
         for s in SHARES}, indent=1) + "\n")
    report = dict(policy=POLICY, history=history, turns=n, points=pts, families=len(asks),
                  final_asks=sum(len(v) for v in asks.values()), new_asks=len(occurrences),
                  new_by_point={s: sum(1 for o in occurrences if o["repeat_index"] == s) for s in SHARES},
                  reused_by_point={s: len(v) for s, v in sorted(reused.items())},
                  needs_search=sum(1 for o in occurrences if o.get("needs_search")),
                  released=len(ask_rows), held=held,
                  skipped=dict(skipped), checks=dict(checks))
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("command", nargs="?", choices=("build", "check"), default="build")
    parser.add_argument("--history", choices=HISTORIES)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    if not (args.history or args.all):
        parser.error("--history or --all")
    for h in (HISTORIES if args.all else (args.history,)):
        if args.command == "check" and h not in PRIVATE_QUESTIONS:
            continue
        if h in REAL and not (ROOT / PRIVATE_QUESTIONS[h] / h / "asks.json").exists():
            print(json.dumps(dict(history=h, skipped="no reviewed questions yet (asks.json)")), flush=True)
            continue
        print(json.dumps(check(h) if args.command == "check" else build(h)), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
