"""The claim check again, for the claims it called invented — each shown its own evidence (ROADMAP sca-rerun).

grade.check_claims shows its judge one pool of at most CLAIM_PASSAGES (36) passages per answer, shared by
all of that answer's claims (~8), so the passage stating a claim is often never shown: the blind human
check found 94 of 105 decidable "confirmed invented" flags stated in the conversation (ALL_RESULTS D2).
This asks the same judge (Muse 1.3), with the same CLAIMS_SYSTEM prompt word for word, about the flagged
claims only, at most CLAIMS_PER_CALL a call, each with its own PER_CLAIM_ENTRIES ledger entries, and shown
WHAT THE ANSWERER SAW, as the original conversation (option 3, maintainer 2026-12-01): every turn the
answer's prompt carried anything from — the recent turns it was given and every retrieved piece's source
turns — each shown as its passage nearest the claims (a short turn is one passage; a long paste is not shown
whole), up to VIEW_PASSAGES. A model-written piece (an ICE codex fact; a Mem0 / A-Mem / Graphiti memory) is
never shown itself, only the turn it came from, so a claim copied from a wrong note is still checked
against what was said; text with no source turn (ICE's two persistent-context slots) is left out — the
strict direction. Long context saw ~143k tokens of raw conversation per answer, so its claims are shown
instead the turns its context pieces point to (POINTER_PASSAGES) and their PER_CLAIM_PASSAGES nearest
passages. Only the evidence shown changes.

Left as they are: claims the check accepted (the human labels found them stated 250 times of 251), and
minute-dated claims, which grade.py decides by code (a turn at that minute or not) — not a passage-cap
fault. Answers and grades are unchanged; grades.json is never rewritten. Verdicts go to
<grade dir>/claims-recheck.json, calls to <grade dir>/claims-recheck-raw.jsonl (durable, resumable).

The bar is set here, before any result is seen: on the human sample (`sample`, then `validate`) the
re-check must clear at least BAR_STATED_SHARE of the flags the maintainer marked stated and at most
BAR_REAL_CLEARED of those marked not stated; the runner's full stages wait for a pass.

    uv run --no-sync python experiments/final/claim_recheck.py plan                  # calls, no judge call
    uv run --no-sync python experiments/final/claim_recheck.py sample                # the human sample's answers
    uv run --no-sync python experiments/final/claim_recheck.py validate              # against the human labels
    uv run --no-sync python experiments/final/claim_recheck.py all                   # every folder, one pool
    uv run --no-sync python experiments/final/claim_recheck.py run --grades DIR --history H   # one folder
(through the runner: run_final.py run --only recheck-claims-sample, then --only recheck-claims)
"""
import argparse
import json
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.z2 import grade as G  # noqa: E402

POLICY = "ice-final-claim-recheck-2"           # 2: option 3, what the answerer saw (was 1: nearest passages)
PER_CLAIM_PASSAGES, PER_CLAIM_ENTRIES, CLAIMS_PER_CALL = 12, 8, 4
VIEW_PASSAGES = 120             # cap on an answer's seen-turn passages (~45k tokens), nearest the claims first
SEARCHED = ("long_context",)    # conditions whose claims are searched rather than shown the whole view
TURN_TAG = re.compile(r"Verified conversation order: (\d+)")
# The answerer's own context as a pointer (maintainer, 2026-12-01): the pieces it was shown that share
# the most words with a claim lead to the turns they came from (each piece's source_turns), and those
# turns' passages are shown first — the original conversation, never the piece itself, so a claim copied
# from a wrong codex fact or a system's rewritten memory is still checked against what was said.
POINTER_PIECES, POINTER_PASSAGES, POINTER_MIN_WORDS = 3, 4, 2
BAR_STATED_SHARE, BAR_REAL_CLEARED = 2 / 3, 3          # fixed 2026-12-01, before the first re-check call
FINAL, Z4 = ROOT / "logs/final-run-main", ROOT / "logs/z4-run-main"
HUMAN = FINAL / "human-sample"
VALIDATION = HUMAN / "claims-validation.json"
SYNTHETIC = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")
PRIVATE = ("A", "SW", "LAP", "ICE2", "B")
SYSTEMS = ("mem0", "amem", "graphiti")
CHECKPOINT = re.compile(r"@(\d+)#")
DAY = re.compile(r"(20\d\d-\d\d-\d\d)")


def grade_dirs():
    """[(history, grade dir)] — FINAL's LSREP histories, then Z4's three systems on them."""
    out = [(h, FINAL / f"grade-{h}") for h in PRIVATE + SYNTHETIC]
    out += [(h, Z4 / f"grade-z4-{s}-{h}") for s in SYSTEMS for h in PRIVATE + SYNTHETIC if h != "S8"]
    return [(h, d) for h, d in out if (d / "grades.json").exists()]


def checkpoint(ask):
    return int(CHECKPOINT.search(ask).group(1))


def flagged(graded, keys=None):
    """[(checkpoint, claims, answer keys)]: each answer's undated claims the check called invented —
    identical answers once, as grade.py groups them, with every answer that gave them."""
    groups = {}
    for k, r in graded.items():
        if r.get("status") != "graded" or (keys is not None and k not in keys):
            continue
        claims = tuple(sorted(c for c, v in (r.get("claims") or {}).items()
                              if v == "confirmed_invented" and not G.MINUTE.search(c)))
        if claims:
            groups.setdefault((checkpoint(k.split("|", 1)[1]), claims), []).append(k)
    return [(cp, claims, tuple(sorted(ks))) for (cp, claims), ks in sorted(groups.items())]


def calls_of(groups):
    return [(cp, claims[i:i + CLAIMS_PER_CALL], keys) for cp, claims, keys in groups
            for i in range(0, len(claims), CLAIMS_PER_CALL)]


def units_dir(grade_dir, history):
    """The read folder holding the contexts the answers were given (FINAL local-read-<h>; Z4's wrap)."""
    name = grade_dir.name
    if name.startswith("grade-z4-"):
        system = name.removeprefix("grade-z4-").rsplit("-", 1)[0]
        return Z4 / f"local-z4-wrap-{system}-{history}"
    return FINAL / f"local-read-{history}"


def context_pieces(units, answer_key):
    """[(text, source turns)] the answerer was shown for one answer ("condition|ask id")."""
    import hashlib
    cond, ask = answer_key.split("|", 1)
    for path in (units / "units" / cond / (hashlib.sha256(ask.encode()).hexdigest()[:24] + ".json"),
                 units / "units" / cond / f"{ask}.json"):
        if path.exists():
            unit = json.loads(path.read_text())
            return [(p.get("text") or "", tuple(p.get("source_turns") or ()))
                    for p in (unit.get("stage") or {}).get("selected") or []]
    return []


def seen_turns(units, answer_key, cp):
    """Every turn (by the checkpoint) the answer's prompt carried anything from: the turns its messages are
    tagged with (the recent turns given verbatim) and every retrieved piece's source turns. None when the
    answer's context is not on disk."""
    import hashlib
    cond, ask = answer_key.split("|", 1)
    for path in (units / "units" / cond / (hashlib.sha256(ask.encode()).hexdigest()[:24] + ".json"),
                 units / "units" / cond / f"{ask}.json"):
        if path.exists():
            stage = json.loads(path.read_text()).get("stage") or {}
            turns = {t for p in stage.get("selected") or [] for t in (p.get("source_turns") or ())}
            for m in (stage.get("prompt_messages") or [])[1:]:
                turns |= {int(t) for t in TURN_TAG.findall(m.get("content") or "")}
            return tuple(sorted(t for t in turns if 0 < t <= cp))
    return None


def pointed_turns(claim, pieces, cp):
    """The source turns (by the checkpoint) of the POINTER_PIECES pieces sharing the most words with the claim."""
    mine = G._words(claim)
    scored = sorted(((len(mine & G._words(text)), turns) for text, turns in pieces), key=lambda x: -x[0])
    turns = [t for n, ts in scored[:POINTER_PIECES] if n >= POINTER_MIN_WORDS for t in ts if t <= cp]
    return tuple(dict.fromkeys(turns))


def ledger_of(history):
    from experiments.final.run_final import references
    from experiments.z2.bg_audit import load_ledger
    args = references(history)["ledger"]
    path = args[args.index("--ledger") + 1]
    changes = args[args.index("--changes") + 1] if "--changes" in args else None
    return load_ledger(ROOT / path, ROOT / changes if changes else None)


_BASES, _BASE_LOCK = {}, threading.Lock()


def base_of(history):
    """A history's passages (grade.py's cached index — FINAL's folder; the Z4 folders hold the same),
    their words, dates and ledger: loaded once, shared by every folder of that history."""
    with _BASE_LOCK:
        if history not in _BASES:
            import numpy as np
            from experiments.z2 import questions as Q
            from experiments.z2.ledger import load_history
            rows, vectors = Q.passage_index(load_history(history), cache=FINAL / f"grade-{history}" / "claim-passages.npz")
            vectors = np.asarray(vectors)
            dates = G.turn_dates(history)
            turn_rows, day_rows = {}, {}
            for i, (turn, _, _) in enumerate(rows):
                turn_rows.setdefault(turn, []).append(i)
            for turn, label in (dates or {}).items():
                day_rows.setdefault(label[:10], []).extend(turn_rows.get(turn, []))
            _BASES[history] = dict(rows=rows, vectors=vectors / (np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-12),
                                   words=[G._words(text) for _, _, text in rows], dates=dates,
                                   ledger=ledger_of(history), day_rows=day_rows)
        return _BASES[history]


class Evidence:
    """One folder's flagged claims searched in their history's passages and ledger, per claim."""

    def __init__(self, history, grade_dir, claims):
        import numpy as np
        b = base_of(history)
        self.rows, self.vectors, self.words = b["rows"], b["vectors"], b["words"]
        self.dates, self.ledger, self.day_rows = b["dates"], b["ledger"], b["day_rows"]
        texts = sorted(set(claims))
        vec = self._vectors(grade_dir, texts) if texts else []
        self.vec = {c: np.asarray(v) / (np.linalg.norm(v) + 1e-12) for c, v in zip(texts, vec)}

    @staticmethod
    def _vectors(grade_dir, texts):
        import hashlib
        import numpy as np
        from experiments.z2.questions import embed
        path = grade_dir / "claims-recheck-vectors.npz"
        digest = hashlib.sha256("\n".join(texts).encode()).hexdigest()
        if path.exists():
            saved = np.load(path)
            if str(saved["digest"]) == digest:
                return saved["vectors"]
        vectors = embed(texts)
        np.savez(path, digest=digest, vectors=vectors)
        return vectors

    def passages(self, claim, cp, pointed=()):
        """The claim's own nearest passages: those of the turns its answerer's context points to (up to
        POINTER_PASSAGES, nearest the claim), then a day it names (two nearest that day), then grade.py's
        word search and meaning search taken in turn."""
        q = self.vec[claim]
        within = [i for i, (turn, _, _) in enumerate(self.rows) if turn <= cp]
        score = lambda i: -float(self.vectors[i] @ q)
        wanted = set(pointed)
        first = sorted((i for i in within if self.rows[i][0] in wanted), key=score)[:POINTER_PASSAGES]
        allowed, dated = set(within), []
        for day in DAY.findall(claim):
            dated += sorted((i for i in self.day_rows.get(day, ()) if i in allowed), key=score)[:2]
        by_vec = sorted(within, key=score)[:PER_CLAIM_PASSAGES]
        mine = G._words(claim)
        by_word = sorted((i for i in within if mine & self.words[i]),
                         key=lambda i: (-len(mine & self.words[i]), i))[:PER_CLAIM_PASSAGES] if mine else []
        rest = [i for i in G.in_turn([list(dict.fromkeys(dated)), by_word, by_vec], PER_CLAIM_PASSAGES + len(first))
                if i not in first]
        return first + rest[:PER_CLAIM_PASSAGES]

    def view(self, claims, cp, turns):
        """One passage per seen turn — the one nearest any of the claims — at most VIEW_PASSAGES, nearest first."""
        qs = [self.vec[c] for c in claims]
        score = lambda i: max(float(self.vectors[i] @ q) for q in qs)
        wanted, best = set(turns), {}
        for i, (turn, _, _) in enumerate(self.rows):
            if turn in wanted and turn <= cp and (turn not in best or score(i) > best[turn][0]):
                best[turn] = (score(i), i)
        picked = sorted(best.values(), reverse=True)[:VIEW_PASSAGES]
        return sorted((i for _, i in picked), key=lambda i: (self.rows[i][0], i))

    def entries(self, claim, cp):
        live = [e for e in self.ledger if e["valid_from_turn"] <= cp]
        return sorted(live, key=lambda e: -G._overlap(claim, e["value"]))[:PER_CLAIM_ENTRIES]

    def prompt(self, cp, claims, pointers=None, seen=None):
        """CLAIMS_SYSTEM's input, as grade.py builds it: with *seen* (turns), the answerer's view of the
        conversation; without, each claim's own searched evidence (long context)."""
        shown, entries = ([] if seen is None else self.view(claims, cp, seen)), []
        for c in claims:
            if seen is None:
                shown += [i for i in self.passages(c, cp, (pointers or {}).get(c, ())) if i not in shown]
            entries += [e for e in self.entries(c, cp) if all(e is not x for x in entries)]
        alias = {f"E{n}": e for n, e in enumerate(entries, 1)}
        ids = {f"C{n}": c for n, c in enumerate(claims, 1)}
        body = json.dumps(dict(
            CLAIMS=[dict(id=i, text=c) for i, c in ids.items()],
            ENTRIES=[dict(id=a, text=e["value"]) for a, e in alias.items()],
            PASSAGES=[dict(index=n, turn=self.rows[i][0], role=self.rows[i][1],
                           **({"date": self.dates[self.rows[i][0]]} if self.rows[i][0] in (self.dates or {}) else {}),
                           text=self.rows[i][2]) for n, i in enumerate(shown)]), ensure_ascii=False)
        return ids, alias, body


def verdicts_from(reply, ids, alias):
    """grade.py's mapping: ledger entry (usable) → in_ledger, (unusable) → unconfirmed_source; passage →
    ledger_miss; neither → confirmed_invented."""
    items = {str(item.get("id")): item for item in (reply or {}).get("claims") or [] if isinstance(item, dict)}
    if set(items) < set(ids):
        raise ValueError(f"verdicts for {len(set(items) & set(ids))} of {len(ids)} claims")
    out = {}
    for cid, claim in ids.items():
        hits = [alias[a] for a in items[cid].get("stated_by") or [] if a in alias]
        out[claim] = ("in_ledger" if any(e.get("usable_for_questions") for e in hits) else "unconfirmed_source" if hits
                      else "ledger_miss" if items[cid].get("found") is True else "confirmed_invented")
    return out


def judge(history, grade_dir):
    from experiments.lme.cloud_provider import load_selected_env
    from experiments.z2 import ledger_merge as M
    from experiments.z2.profiles import generator, metadata
    load_selected_env()

    def refresh():
        load_selected_env()
        return generator(G.JUDGE).generate
    return G.judge_caller(M.Calls(grade_dir / "claims-recheck-raw.jsonl"),
                          G.waiting(generator(G.JUDGE).generate, refresh), metadata(G.JUDGE), history, role=G.JUDGE)


class Job:
    """One grade folder's re-check: its calls, evidence, judge (its own durable raw file) and errors."""

    def __init__(self, history, grade_dir, keys=None, ask=None):
        graded = json.loads((grade_dir / "grades.json").read_text())["graded"]
        self.dir, self.work = grade_dir, calls_of(flagged(graded, keys))
        self.ev = Evidence(history, grade_dir, [c for _, cs, _ in self.work for c in cs])
        self.units, self.pointed, self.viewed = units_dir(grade_dir, history), 0, 0
        self.errors, self.lock = G.Errors(grade_dir / "claims-recheck-errors.json"), threading.Lock()
        self.ask = ask or judge(history, grade_dir)
        self.verdicts, self.pending, self.given_up = {}, 0, 0

    def one(self, item):
        cp, claims, answers = item
        key = G._sha(POLICY, cp, *claims)
        if self.errors.given_up(key):
            # failed MAX_ERRORS times (a reply cut at the 16k output cap, ~3% of the first check's calls):
            # its claims keep their "invented" flag — the strict direction — and the run goes on
            with self.lock:
                self.given_up += 1
            return {}
        try:
            viewed = [a for a in answers if a.split("|", 1)[0] not in SEARCHED]
            seen = None
            if viewed:                                  # identical answers: the union of what they saw
                views = [seen_turns(self.units, a, cp) for a in viewed]
                if all(v is not None for v in views):
                    seen = tuple(sorted({t for v in views for t in v}))
            pointers = {}
            if seen is None:                            # long context, or a context not on disk: searched
                pieces = [p for a in answers for p in context_pieces(self.units, a)]
                pointers = {c: pointed_turns(c, pieces, cp) for c in claims}
            with self.lock:
                self.pointed += sum(bool(t) for t in pointers.values())
                self.viewed += seen is not None
            ids, alias, body = self.ev.prompt(cp, claims, pointers, seen)
            return {G._sha(c, cp): v for c, v in verdicts_from(self.ask(G.CLAIMS_SYSTEM, body), ids, alias).items()}
        except Exception as exc:                                   # noqa: BLE001 — retried next attempt
            with self.lock:
                self.errors.failed(key, exc)
            return None


def run_jobs(jobs, say=print):
    """Every job's calls through ONE pool (every key's slots busy at once, not one folder at a time),
    the folders' calls interleaved so each moves; each folder's verdicts written as it finishes."""
    from itertools import zip_longest
    items = [x for tier in zip_longest(*[[(j, w) for w in j.work] for j in jobs]) for x in tier if x]
    left = {id(j): len(j.work) for j in jobs}
    say(f"{len(items)} calls over {len(jobs)} folders, {G.CLAIM_WORKERS} in flight")
    with ThreadPoolExecutor(max_workers=G.CLAIM_WORKERS) as pool:
        for (job, _), result in zip(items, pool.map(lambda x: x[0].one(x[1]), items)):
            if result is None:
                job.pending += 1
            else:
                job.verdicts.update(result)
            left[id(job)] -= 1
            if not left[id(job)]:
                write(job.dir / "claims-recheck.json", job.verdicts, job.pending, len(job.work), job.given_up)
    for j in jobs:
        if not j.work:
            write(j.dir / "claims-recheck.json", {}, 0, 0, 0)
    return sum(j.pending for j in jobs)


def recheck(history, grade_dir, keys=None, ask=None, say=print):
    """{"<sha(claim, cp)>": verdict} for one grade dir (only *keys*' answers when given), pending, calls —
    without writing the folder's claims-recheck.json (the dry run and `sample` use it)."""
    job = Job(history, grade_dir, keys, ask)
    say(f"{grade_dir.name}: {len(job.work)} calls")
    with ThreadPoolExecutor(max_workers=G.CLAIM_WORKERS) as pool:
        for result in pool.map(job.one, job.work):
            if result is None:
                job.pending += 1
            else:
                job.verdicts.update(result)
    return job.verdicts, job.pending, len(job.work), job.given_up


def write(path, verdicts, pending, calls, given_up=0):
    """*pending*: calls that failed and are retried on the next attempt (not finished); *given_up*: calls
    that failed MAX_ERRORS times — their claims stay flagged, and the folder still finishes."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(dict(policy=POLICY, passages_per_claim=PER_CLAIM_PASSAGES,
                                   entries_per_claim=PER_CLAIM_ENTRIES, claims_per_call=CLAIMS_PER_CALL,
                                   calls=calls, pending=pending, given_up=given_up, finished=not pending,
                                   verdicts=verdicts), indent=1) + "\n")
    tmp.replace(path)


def overlay(graded, recheck_file):
    """grades.json's graded answers with the re-checked verdicts in place (each answer's `invented`
    recounted) — what SCA is computed from once the re-check exists."""
    data = json.loads(Path(recheck_file).read_text()) if Path(recheck_file).exists() else None
    if not data:
        return graded
    new = data["verdicts"]
    out = {}
    for k, r in graded.items():
        if r.get("status") == "graded" and r.get("claims"):
            cp = checkpoint(k.split("|", 1)[1])
            claims = {c: new.get(G._sha(c, cp), v) if v == "confirmed_invented" else v for c, v in r["claims"].items()}
            r = dict(r, claims=claims, invented=sum(v == "confirmed_invented" for v in claims.values()))
        out[k] = r
    return out


def sample_keys():
    key = json.loads((HUMAN / "key.json").read_text())
    by = {}
    for k in key.values():
        by.setdefault(k["history"], set()).add(k["key"])
    return by


# Muse 1.3 on OpenCode Go, measured 2026-12-01: list = allowance, $0.10 / $0.20 per million input / output
# tokens; one claim-check call of 4 claims on a 4.4k-token prompt wrote 10,632 output tokens (reasoning).
PRICE_IN, PRICE_OUT, OUT_PER_CLAIM = 0.10e-6, 0.20e-6, (1_500, 2_700)


def cmd_plan(a):
    """Calls per folder; with --tokens every prompt is built with a stub judge (nothing written to the grade
    folders, no judge call) and the input tokens and cost are estimated."""
    import statistics
    import tempfile
    total, tokens, claims, viewed, searched, sizes = 0, 0, 0, 0, 0, []
    scratch = Path(tempfile.mkdtemp())
    for h, d in grade_dirs():
        graded = json.loads((d / "grades.json").read_text())["graded"]
        if not a.tokens:
            n = len(calls_of(flagged(graded)))
            total += n
            print(f"{d.relative_to(ROOT)}: {n}")
            continue
        bodies = []

        def stub(system, body):
            bodies.append(len(body) / 4)
            return {"claims": [{"id": c["id"], "stated_by": [], "found": False} for c in json.loads(body)["CLAIMS"]]}
        job = Job(h, d, ask=stub)
        job.errors = G.Errors(scratch / f"{d.name}-errors.json")
        for item in job.work:
            job.one(item)
        failed = len(job.errors.counts)
        total, tokens, claims = total + len(job.work), tokens + sum(bodies), claims + sum(len(cs) for _, cs, _ in job.work)
        viewed, searched, sizes = viewed + job.viewed, searched + len(job.work) - job.viewed, sizes + bodies
        print(f"{d.relative_to(ROOT)}: {len(job.work)} calls, {sum(bodies) / max(1, len(bodies)):,.0f} tokens a prompt, "
              f"{job.viewed} shown the answerer's view" + (f", {failed} FAILED to build" if failed else ""), flush=True)
    graded_of = lambda h: json.loads((FINAL / f"grade-{h}" / "grades.json").read_text())["graded"]
    sample = sum(len(calls_of(flagged(graded_of(h), keys))) for h, keys in sample_keys().items())
    print(f"all: {total} calls · human sample: {sample} calls")
    if a.tokens:
        lo, hi = (tokens * PRICE_IN + claims * o * PRICE_OUT for o in OUT_PER_CLAIM)
        print(f"{viewed} calls shown the answerer's view, {searched} searched (long context / no context on disk)")
        print(f"input {tokens / 1e6:.1f}M tokens (median prompt {statistics.median(sizes):,.0f}, max {max(sizes):,.0f}) "
              f"· {claims:,} claims · Muse 1.3 estimate ${lo:.0f}–{hi:.0f} "
              f"(input ${tokens * PRICE_IN:.2f} + output at {OUT_PER_CLAIM[0]:,}–{OUT_PER_CLAIM[1]:,} tokens a claim)")


def cmd_run(a):
    from experiments.z2 import ledger_merge as M
    d = Path(a.grades).resolve()
    if not d.is_relative_to((ROOT / "logs").resolve()):
        raise ValueError("grades are private: keep them under logs/")
    lock = M.one_writer(d)  # noqa: F841 — held until exit, before Calls opens the saved calls
    verdicts, pending, calls = recheck(a.history, d)
    write(d / "claims-recheck.json", verdicts, pending, calls)
    print(json.dumps(dict(calls=calls, pending=pending)))
    return 3 if pending else 0


def cmd_all(_):
    """Every LSREP grade folder of FINAL and Z4 at once (the runner's `recheck-claims`)."""
    from experiments.z2 import ledger_merge as M
    passed = VALIDATION.exists() and json.loads(VALIDATION.read_text()).get("passed") is True
    if not passed:
        raise SystemExit(f"{VALIDATION.relative_to(ROOT)} has not passed — the full re-check waits for it")
    dirs = [(h, d) for h, d in grade_dirs()
            if not (d / "claims-recheck.json").exists() or not json.loads((d / "claims-recheck.json").read_text()).get("finished")]
    locks = [M.one_writer(d) for _, d in dirs]   # noqa: F841 — held until exit, before any Calls opens
    pending = run_jobs([Job(h, d) for h, d in dirs])
    print(json.dumps(dict(folders=len(dirs), pending=pending)))
    return 3 if pending else 0


def cmd_sample(_):
    from experiments.z2 import ledger_merge as M
    out, pending, calls, given_up = {}, 0, 0, 0
    for h, keys in sorted(sample_keys().items()):
        d = FINAL / f"grade-{h}"
        lock = M.one_writer(d)
        v, p, n, g = recheck(h, d, keys=keys)    # calls saved in the dir's own raw file: the full run reuses them
        lock.close()
        out[h], pending, calls, given_up = v, pending + p, calls + n, given_up + g
    write(HUMAN / "claims-recheck.json", {f"{h}|{s}": v for h, vs in out.items() for s, v in vs.items()},
          pending, calls, given_up)
    print(json.dumps(dict(calls=calls, pending=pending, given_up=given_up)))
    return 3 if pending else 0


def cmd_validate(_):
    """The re-check's verdicts on the claims the maintainer labelled, against the bar fixed above."""
    from experiments.final.all_results import human_check
    key, items, verdicts = human_check()
    data = json.loads((HUMAN / "claims-recheck.json").read_text())
    if not data.get("finished"):
        raise SystemExit("the sample re-check is not finished (pending calls) — run `sample` again")
    new, rows = data["verdicts"], []
    for i, k in key.items():
        graded = json.loads((FINAL / f"grade-{k['history']}" / "grades.json").read_text())["graded"][k["key"]]
        cp = checkpoint(k["key"].split("|", 1)[1])
        for n, v in enumerate(k["claim_verdicts"]):
            label = ((verdicts.get(i) or {}).get("claims") or {}).get(str(n))
            if v != "confirmed_invented" or label not in ("stated", "not_stated"):
                continue
            claim = next(c for c in graded["unsupported_claims"] if c.startswith(items[i]["claims"][n]["text"][:60])) \
                if items[i]["claims"][n]["text"] not in graded["unsupported_claims"] else items[i]["claims"][n]["text"]
            after = new.get(f"{k['history']}|{G._sha(claim, cp)}", "confirmed_invented")   # dated: left as it was
            rows.append(dict(item=i, label=label, dated=bool(G.MINUTE.search(claim)), after=after))
    stated = [r for r in rows if r["label"] == "stated"]
    real = [r for r in rows if r["label"] == "not_stated"]
    cleared = lambda rs: sum(r["after"] != "confirmed_invented" for r in rs)
    res = dict(bar=dict(stated_share_min=round(BAR_STATED_SHARE, 4), real_cleared_max=BAR_REAL_CLEARED),
               stated=len(stated), stated_cleared=cleared(stated), real=len(real), real_cleared=cleared(real),
               dated_stated_left=sum(r["dated"] for r in stated))
    res["passed"] = res["stated_cleared"] >= BAR_STATED_SHARE * res["stated"] and res["real_cleared"] <= BAR_REAL_CLEARED
    VALIDATION.write_text(json.dumps(dict(res, rows=rows), indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0 if res["passed"] else 4


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan").add_argument("--tokens", action="store_true",
                                        help="build every prompt with a stub judge and estimate the cost")
    sub.add_parser("sample")
    sub.add_parser("validate")
    sub.add_parser("all")
    r = sub.add_parser("run")
    r.add_argument("--grades", required=True)
    r.add_argument("--history", required=True)
    a = p.parse_args()
    return dict(plan=cmd_plan, run=cmd_run, sample=cmd_sample, validate=cmd_validate, all=cmd_all)[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
